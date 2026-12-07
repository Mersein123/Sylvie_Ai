from sqlalchemy import select, desc, func
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging
import uuid

from app.models.chat import ChatSession, ChatMessage
from app.core.database import SessionLocal

logger = logging.getLogger(__name__)


class ChatHistoryService:
    """Service de gestion de l'historique de chat"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def close(self):
        """Ferme la connexion"""
        self.db.close()
    
    # ============================================================
    # SESSIONS
    # ============================================================
    
    def create_session(self, title: str = "Nouvelle conversation", user_id: str = None) -> ChatSession:
        """Crée une nouvelle session de chat"""
        try:
            session_id = str(uuid.uuid4())
            
            session = ChatSession(
                title=title,
                session_id=session_id,
                user_id=user_id,
                is_active=True,
                message_count=0,
                last_message_at=datetime.now()
            )
            
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)
            
            logger.info(f"✅ Session créée: {session_id}")
            return session
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur création session: {e}")
            raise
    
    def get_session(
        self, session_id: str, user_id: str = None
    ) -> Optional[ChatSession]:
        """Récupère une session par son ID"""
        try:
            query = self.db.query(ChatSession).filter(
                ChatSession.session_id == session_id
            )
            if user_id is not None:
                query = query.filter(ChatSession.user_id == user_id)
            return query.first()
        except Exception as e:
            logger.error(f"❌ Erreur récupération session: {e}")
            return None
    
    def get_all_sessions(
        self, limit: int = 50, offset: int = 0,
        active_only: bool = False, user_id: str = None
    ) -> List[ChatSession]:
        """Récupère toutes les sessions"""
        try:
            query = self.db.query(ChatSession)
            
            if user_id is not None:
                query = query.filter(ChatSession.user_id == user_id)
            if active_only:
                query = query.filter(ChatSession.is_active == True)
            
            return query.order_by(desc(ChatSession.last_message_at)).offset(offset).limit(limit).all()
        except Exception as e:
            logger.error(f"❌ Erreur récupération sessions: {e}")
            return []
    
    def update_session(
        self, session_id: str, user_id: str = None, **kwargs
    ) -> Optional[ChatSession]:
        """Met à jour une session"""
        try:
            session = self.get_session(session_id, user_id)
            if not session:
                return None
            
            for key, value in kwargs.items():
                if hasattr(session, key):
                    setattr(session, key, value)
            
            self.db.commit()
            self.db.refresh(session)
            return session
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur mise à jour session: {e}")
            raise
    
    def delete_session(self, session_id: str, user_id: str = None) -> bool:
        """Supprime une session et ses messages"""
        try:
            session = self.get_session(session_id, user_id)
            if not session:
                return False
            
            self.db.delete(session)
            self.db.commit()
            logger.info(f"✅ Session supprimée: {session_id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur suppression session: {e}")
            raise
    
    # ============================================================
    # MESSAGES
    # ============================================================
    
    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        user_id: str = None,
        model: str = None,
        tokens: int = None,
        latency_ms: float = None,
        confidence: float = None,
        extra_info: Dict = None
    ) -> Optional[ChatMessage]:
        """Ajoute un message à une session"""
        try:
            session = self.get_session(session_id, user_id)
            if not session:
                logger.error(f"Session non trouvée: {session_id}")
                return None
            
            message = ChatMessage(
                session_id=session.id,
                role=role,
                content=content,
                model=model,
                tokens=tokens,
                latency_ms=latency_ms,
                confidence=confidence,
                extra_info=extra_info or {}
            )
            
            self.db.add(message)
            
            # Mettre à jour la session
            session.message_count += 1
            session.last_message_at = datetime.now()
            
            # Mettre à jour le titre si c'est le premier message utilisateur
            if role == "user" and session.message_count == 1:
                session.title = content[:50] + ("..." if len(content) > 50 else "")
            
            self.db.commit()
            self.db.refresh(message)
            
            logger.debug(f"✅ Message ajouté: {role} - {content[:30]}...")
            return message
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur ajout message: {e}")
            raise
    
    def get_messages(
        self,
        session_id: str,
        limit: int = 100,
        offset: int = 0,
        user_id: str = None,
    ) -> List[ChatMessage]:
        """Récupère les messages d'une session"""
        try:
            session = self.get_session(session_id, user_id)
            if not session:
                return []
            
            return self.db.query(ChatMessage).filter(
                ChatMessage.session_id == session.id
            ).order_by(ChatMessage.created_at).offset(offset).limit(limit).all()
        except Exception as e:
            logger.error(f"❌ Erreur récupération messages: {e}")
            return []
    
    def get_conversation(
        self, session_id: str, limit: int = 20, user_id: str = None
    ) -> List[Dict]:
        """Récupère la conversation formatée pour le LLM"""
        try:
            messages = self.get_messages(
                session_id, limit=limit, user_id=user_id
            )
            return [
                {
                    "role": msg.role,
                    "content": msg.content
                }
                for msg in messages
            ]
        except Exception as e:
            logger.error(f"❌ Erreur récupération conversation: {e}")
            return []
    
    def delete_message(self, message_id: str, user_id: str = None) -> bool:
        """Supprime un message"""
        try:
            query = self.db.query(ChatMessage).filter(
                ChatMessage.id == message_id
            )
            if user_id is not None:
                query = query.join(ChatSession).filter(
                    ChatSession.user_id == user_id
                )
            message = query.first()
            
            if not message:
                return False
            
            session = message.session
            self.db.delete(message)
            
            if session:
                session.message_count = max(0, session.message_count - 1)
            
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur suppression message: {e}")
            raise
    
    def clear_session(self, session_id: str, user_id: str = None) -> bool:
        """Efface tous les messages d'une session"""
        try:
            session = self.get_session(session_id, user_id)
            if not session:
                return False
            
            self.db.query(ChatMessage).filter(
                ChatMessage.session_id == session.id
            ).delete()
            
            session.message_count = 0
            self.db.commit()
            
            logger.info(f"✅ Session effacée: {session_id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur effacement session: {e}")
            raise
    
    # ============================================================
    # STATISTIQUES
    # ============================================================
    
    def get_stats(self, user_id: str = None) -> Dict[str, Any]:
        """Récupère les statistiques de chat"""
        try:
            sessions_query = self.db.query(ChatSession)
            if user_id is not None:
                sessions_query = sessions_query.filter(
                    ChatSession.user_id == user_id
                )
            session_ids = sessions_query.with_entities(ChatSession.id).subquery()
            total_sessions = sessions_query.count()
            total_messages = self.db.query(ChatMessage).filter(
                ChatMessage.session_id.in_(session_ids)
            ).count()
            
            # Messages par rôle
            user_messages = self.db.query(ChatMessage).filter(
                ChatMessage.session_id.in_(session_ids),
                ChatMessage.role == "user"
            ).count()
            assistant_messages = self.db.query(ChatMessage).filter(
                ChatMessage.session_id.in_(session_ids),
                ChatMessage.role == "assistant"
            ).count()
            
            # Sessions récentes
            recent_query = self.db.query(ChatSession).filter(
                ChatSession.last_message_at >= datetime.now() - timedelta(days=7)
            )
            if user_id is not None:
                recent_query = recent_query.filter(ChatSession.user_id == user_id)
            recent_sessions = recent_query.count()
            
            return {
                "total_sessions": total_sessions,
                "total_messages": total_messages,
                "user_messages": user_messages,
                "assistant_messages": assistant_messages,
                "recent_sessions_7d": recent_sessions,
                "avg_messages_per_session": round(total_messages / total_sessions, 2) if total_sessions > 0 else 0
            }
        except Exception as e:
            logger.error(f"❌ Erreur stats: {e}")
            return {}
    
    def cleanup_old_sessions(self, days: int = 30, user_id: str = None) -> int:
        """Supprime les sessions anciennes"""
        try:
            cutoff = datetime.now() - timedelta(days=days)
            
            query = self.db.query(ChatSession).filter(
                ChatSession.last_message_at < cutoff,
                ChatSession.is_active == False
            )
            if user_id is not None:
                query = query.filter(ChatSession.user_id == user_id)
            old_sessions = query.all()
            
            count = len(old_sessions)
            for session in old_sessions:
                self.db.delete(session)
            
            self.db.commit()
            logger.info(f"🧹 {count} sessions supprimées")
            return count
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur nettoyage: {e}")
            raise