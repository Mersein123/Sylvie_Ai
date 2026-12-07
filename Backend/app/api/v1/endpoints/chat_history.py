from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

from app.services.chat.chat_history_service import ChatHistoryService

router = APIRouter()


class SessionCreate(BaseModel):
    title: Optional[str] = "Nouvelle conversation"
    user_id: Optional[str] = None


class SessionUpdate(BaseModel):
    title: Optional[str] = None
    is_active: Optional[bool] = None


# ═══════════════════════════════════════════════════════════
# SESSIONS
# ═══════════════════════════════════════════════════════════

@router.post("/sessions")
async def create_session(request: SessionCreate):
    """Crée une nouvelle session de chat"""
    service = ChatHistoryService()
    try:
        session = service.create_session(request.title, request.user_id)
        return session.to_dict()
    finally:
        service.close()


@router.get("/sessions")
async def get_sessions(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    active_only: bool = False
):
    """Récupère toutes les sessions"""
    service = ChatHistoryService()
    try:
        sessions = service.get_all_sessions(limit, offset, active_only)
        stats = service.get_stats()
        return {
            "total": len(sessions),
            "stats": stats,
            "sessions": [s.to_dict() for s in sessions]
        }
    finally:
        service.close()


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Récupère une session spécifique"""
    service = ChatHistoryService()
    try:
        session = service.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session non trouvée")
        
        messages = service.get_messages(session_id)
        
        return {
            "session": session.to_dict(),
            "messages": [m.to_dict() for m in messages]
        }
    finally:
        service.close()


@router.put("/sessions/{session_id}")
async def update_session(session_id: str, request: SessionUpdate):
    """Met à jour une session"""
    service = ChatHistoryService()
    try:
        session = service.update_session(session_id, **request.dict(exclude_unset=True))
        if not session:
            raise HTTPException(status_code=404, detail="Session non trouvée")
        return session.to_dict()
    finally:
        service.close()


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Supprime une session"""
    service = ChatHistoryService()
    try:
        success = service.delete_session(session_id)
        if not success:
            raise HTTPException(status_code=404, detail="Session non trouvée")
        return {"status": "success", "message": "Session supprimée"}
    finally:
        service.close()


@router.post("/sessions/{session_id}/clear")
async def clear_session(session_id: str):
    """Efface tous les messages d'une session"""
    service = ChatHistoryService()
    try:
        success = service.clear_session(session_id)
        if not success:
            raise HTTPException(status_code=404, detail="Session non trouvée")
        return {"status": "success", "message": "Session effacée"}
    finally:
        service.close()


# ═══════════════════════════════════════════════════════════
# MESSAGES
# ═══════════════════════════════════════════════════════════

@router.get("/sessions/{session_id}/messages")
async def get_messages(
    session_id: str,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0)
):
    """Récupère les messages d'une session"""
    service = ChatHistoryService()
    try:
        messages = service.get_messages(session_id, limit, offset)
        return {
            "total": len(messages),
            "messages": [m.to_dict() for m in messages]
        }
    finally:
        service.close()


@router.delete("/messages/{message_id}")
async def delete_message(message_id: str):
    """Supprime un message"""
    service = ChatHistoryService()
    try:
        success = service.delete_message(message_id)
        if not success:
            raise HTTPException(status_code=404, detail="Message non trouvé")
        return {"status": "success", "message": "Message supprimé"}
    finally:
        service.close()


# ═══════════════════════════════════════════════════════════
# STATISTIQUES
# ═══════════════════════════════════════════════════════════

@router.get("/stats")
async def get_chat_stats():
    """Récupère les statistiques de chat"""
    service = ChatHistoryService()
    try:
        return service.get_stats()
    finally:
        service.close()


@router.post("/cleanup")
async def cleanup_old_sessions(days: int = 30):
    """Nettoie les sessions anciennes"""
    service = ChatHistoryService()
    try:
        count = service.cleanup_old_sessions(days)
        return {
            "status": "success",
            "deleted": count,
            "days": days
        }
    finally:
        service.close()