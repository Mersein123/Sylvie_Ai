import hashlib
import secrets
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_roles,
    verify_password,
)
from app.models.auth import AppUser, UserInvitation

router = APIRouter()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class InvitationRequest(BaseModel):
    email: EmailStr
    role: str = Field(pattern="^(admin|operator|viewer)$")


class InvitationAcceptance(BaseModel):
    token: str = Field(min_length=32, max_length=128)
    password: str = Field(min_length=12, max_length=256)


class UserUpdate(BaseModel):
    role: str | None = Field(default=None, pattern="^(admin|operator|viewer)$")
    is_active: bool | None = None


def _public_user(user: AppUser) -> dict:
    return {"id": str(user.id), "email": user.email, "role": user.role}


@router.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(AppUser).filter(
        AppUser.email == request.email.lower()
    ).first()
    if user is None or not user.is_active or not verify_password(
        request.password, user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Adresse e-mail ou mot de passe invalide",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "access_token": create_access_token(user),
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": _public_user(user),
    }


@router.get("/me")
def get_me(user: AppUser = Depends(get_current_user)):
    return _public_user(user)


@router.post("/logout")
def logout(
    user: AppUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user.token_version += 1
    db.commit()
    return {"status": "logged_out"}


@router.post("/invitations", status_code=status.HTTP_201_CREATED)
def create_invitation(
    request: InvitationRequest,
    user: AppUser = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    email = request.email.lower()
    if db.query(AppUser).filter(AppUser.email == email).first():
        raise HTTPException(status_code=409, detail="Cet utilisateur existe déjà")

    raw_token = secrets.token_urlsafe(32)
    invitation = UserInvitation(
        email=email,
        role=request.role,
        token_hash=hashlib.sha256(raw_token.encode("utf-8")).hexdigest(),
        created_by=str(user.id),
        expires_at=datetime.utcnow() + timedelta(hours=24),
    )
    db.add(invitation)
    db.commit()
    return {
        "email": email,
        "role": request.role,
        "invitation_token": raw_token,
        "expires_at": invitation.expires_at.isoformat(),
    }


@router.get("/users")
def list_users(
    _user: AppUser = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    users = db.query(AppUser).order_by(AppUser.email).all()
    return {"users": [_public_user(item) | {"is_active": item.is_active} for item in users]}


@router.patch("/users/{user_id}")
def update_user(
    user_id: UUID,
    request: UserUpdate,
    user: AppUser = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    target = db.query(AppUser).filter(AppUser.id == user_id).first()
    if target is None:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    if target.id == user.id:
        raise HTTPException(
            status_code=409,
            detail="Un administrateur ne peut pas modifier son propre compte ici",
        )

    changes = request.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="Aucune modification fournie")
    if (
        target.role == "admin"
        and target.is_active
        and (changes.get("role", target.role) != "admin"
             or changes.get("is_active", target.is_active) is False)
    ):
        active_admins = db.query(AppUser).filter(
            AppUser.role == "admin",
            AppUser.is_active.is_(True),
            AppUser.id != target.id,
        ).count()
        if active_admins == 0:
            raise HTTPException(
                status_code=409,
                detail="Impossible de désactiver ou rétrograder le dernier administrateur",
            )

    for field, value in changes.items():
        setattr(target, field, value)
    target.token_version += 1
    db.commit()
    return _public_user(target) | {"is_active": target.is_active}


@router.post("/accept-invitation", status_code=status.HTTP_201_CREATED)
def accept_invitation(
    request: InvitationAcceptance,
    db: Session = Depends(get_db),
):
    token_hash = hashlib.sha256(request.token.encode("utf-8")).hexdigest()
    invitation = db.query(UserInvitation).filter(
        UserInvitation.token_hash == token_hash,
        UserInvitation.used_at.is_(None),
        UserInvitation.expires_at > datetime.utcnow(),
    ).first()
    if invitation is None:
        raise HTTPException(status_code=400, detail="Invitation invalide ou expirée")

    new_user = AppUser(
        email=invitation.email,
        password_hash=hash_password(request.password),
        role=invitation.role,
        is_active=True,
    )
    invitation.used_at = datetime.utcnow()
    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Cet utilisateur existe déjà")
    return {"user": _public_user(new_user)}
