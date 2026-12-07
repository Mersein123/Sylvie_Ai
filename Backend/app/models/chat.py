from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from .base import BaseModel
import uuid


class ChatSession(BaseModel):
    """Session de chat"""
    __tablename__ = "chat_sessions"
    
    title = Column(String(255), default="Nouvelle conversation")
    session_id = Column(String(100), unique=True, index=True, nullable=False)
    user_id = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    message_count = Column(Integer, default=0)
    last_message_at = Column(DateTime, nullable=True)
    extra_metadata = Column(JSON, default=dict)
    
    # Relations
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "title": self.title,
            "session_id": self.session_id,
            "user_id": self.user_id,
            "is_active": self.is_active,
            "message_count": self.message_count,
            "last_message_at": self.last_message_at.isoformat() if self.last_message_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "extra_metadata": self.extra_metadata
        }


class ChatMessage(BaseModel):
    """Message de chat"""
    __tablename__ = "chat_messages"
    
    session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id"), nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    model = Column(String(50), nullable=True)  # llama3.2:3b, etc.
    tokens = Column(Integer, nullable=True)
    latency_ms = Column(Float, nullable=True)
    confidence = Column(Float, nullable=True)
    extra_info = Column(JSON, default=dict)
    
    # Relations
    session = relationship("ChatSession", back_populates="messages")
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "session_id": str(self.session_id),
            "role": self.role,
            "content": self.content,
            "model": self.model,
            "tokens": self.tokens,
            "latency_ms": self.latency_ms,
            "confidence": self.confidence,
            "extra_info": self.extra_info,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }