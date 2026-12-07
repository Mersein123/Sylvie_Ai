from sqlalchemy import Boolean, Column, DateTime, Integer, String

from app.models.base import BaseModel


class AppUser(BaseModel):
    __tablename__ = "app_users"

    email = Column(String(320), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="viewer")
    is_active = Column(Boolean, nullable=False, default=True)
    token_version = Column(Integer, nullable=False, default=0)


class UserInvitation(BaseModel):
    __tablename__ = "user_invitations"

    email = Column(String(320), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    token_hash = Column(String(64), nullable=False, unique=True)
    created_by = Column(String(36), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
