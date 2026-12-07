from datetime import datetime, timedelta
from typing import Callable
from uuid import UUID

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.auth import AppUser

_password_hasher = PasswordHasher()
_bearer_scheme = HTTPBearer(auto_error=False)


def _signing_key() -> str:
    if settings.SECRET_KEY is None:
        raise RuntimeError("SECRET_KEY must be configured")
    key = settings.SECRET_KEY.get_secret_value()
    if len(key) < 32 or key.startswith("replace-with-"):
        raise RuntimeError("SECRET_KEY must contain at least 32 non-placeholder characters")
    return key


def hash_password(password: str) -> str:
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _password_hasher.verify(password_hash, password)
    except (InvalidHashError, VerifyMismatchError):
        return False


def create_access_token(user: AppUser) -> str:
    expires_at = datetime.utcnow() + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    claims = {
        "sub": str(user.id),
        "ver": user.token_version,
        "exp": expires_at,
        "iat": datetime.utcnow(),
    }
    return jwt.encode(claims, _signing_key(), algorithm="HS256")


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> AppUser:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentification requise",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized

    try:
        claims = jwt.decode(
            credentials.credentials,
            _signing_key(),
            algorithms=["HS256"],
            options={"require": ["exp", "sub", "ver"]},
        )
        subject = UUID(claims["sub"])
        user = db.query(AppUser).filter(AppUser.id == subject).first()
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise unauthorized

    if (
        user is None
        or not user.is_active
        or user.token_version != claims["ver"]
    ):
        raise unauthorized
    return user


def require_roles(*roles: str) -> Callable:
    def role_dependency(user: AppUser = Depends(get_current_user)) -> AppUser:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permissions insuffisantes",
            )
        return user

    return role_dependency