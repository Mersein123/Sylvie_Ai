from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import httpx
import re
import time
from datetime import datetime

from app.services.chat.chat_history_service import ChatHistoryService

router = APIRouter()

# Configuration Ollama
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2:1b"


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    context: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str
    model: str
    confidence: float
    timestamp: str


def clean_response(text: str) -> str:
    """Nettoie la réponse en supprimant les caractères de formatage"""
    if not text:
        return text
    
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    text = re.sub(r'__(.*?)__', r'\1', text)
    text = re.sub(r'_(.*?)_', r'\1', text)
    text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^[-*+]\s+', '• ', text, flags=re.MULTILINE)
    text = re.sub(r'^\d+\.\s+', '• ', text, flags=re.MULTILINE)
    text = re.sub(r'`(.*?)`', r'\1', text)
    text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
    text = re.sub(r'^[-*]{3,}\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Endpoint de chat avec Ollama et historique"""
    history_service = ChatHistoryService()
    
    try:
        # 1. Créer ou récupérer la session
        if request.session_id:
            session = history_service.get_session(request.session_id)
            if not session:
                session = history_service.create_session()
        else:
            session = history_service.create_session()
        
        session_id = session.session_id
        
        # 2. Sauvegarder le message utilisateur
        history_service.add_message(
            session_id=session_id,
            role="user",
            content=request.message
        )
        
        # 3. Récupérer l'historique de la conversation
        conversation = history_service.get_conversation(session_id, limit=10)
        
        # 4. Construire les messages pour Ollama
        messages = [
            {
                "role": "system",
                "content": request.context or """Tu es un expert en réseau et infrastructure informatique.
                Tu aides à diagnostiquer et résoudre les problèmes réseau.
                Réponds de manière claire, structurée et professionnelle.
                Utilise un langage naturel et fluide sans caractères spéciaux de formatage."""
            }
        ]
        
        # Ajouter l'historique
        for msg in conversation[:-1]:  # Exclure le dernier message (déjà dans le nouveau)
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # Ajouter le message actuel
        messages.append({
            "role": "user",
            "content": request.message
        })
        
        # 5. Appeler Ollama
        start_time = time.time()
        
        payload = {
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "temperature": 0.7,
            "max_tokens": 2048,
        }
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(OLLAMA_URL, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if "message" in result and "content" in result["message"]:
                    raw_content = result["message"]["content"]
                    cleaned_content = clean_response(raw_content)
                    
                    latency_ms = (time.time() - start_time) * 1000
                    
                    # 6. Sauvegarder la réponse de l'assistant
                    history_service.add_message(
                        session_id=session_id,
                        role="assistant",
                        content=cleaned_content,
                        model=OLLAMA_MODEL,
                        latency_ms=latency_ms,
                        confidence=0.95
                    )
                    
                    return ChatResponse(
                        response=cleaned_content,
                        session_id=session_id,
                        model=OLLAMA_MODEL,
                        confidence=0.95,
                        timestamp=datetime.now().isoformat()
                    )
            
            # Fallback si Ollama échoue
            fallback_response = f"Message reçu: {request.message}"
            history_service.add_message(
                session_id=session_id,
                role="assistant",
                content=fallback_response,
                model="fallback"
            )
            
            return ChatResponse(
                response=fallback_response,
                session_id=session_id,
                model="fallback",
                confidence=0.5,
                timestamp=datetime.now().isoformat()
            )
            
    except httpx.TimeoutException:
        return ChatResponse(
            response="Le modèle met trop de temps à répondre.",
            session_id=request.session_id or "error",
            model=OLLAMA_MODEL,
            confidence=0.0,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        history_service.close()


@router.get("/")
async def chat_get():
    return {"message": "Utilisez POST pour envoyer un message"}