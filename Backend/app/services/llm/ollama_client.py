import httpx
import json
import asyncio
from typing import Optional, List, Dict, Any, AsyncGenerator
from loguru import logger
from app.core.config import settings

class OllamaClient:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.embedding_model = settings.OLLAMA_EMBEDDING_MODEL
        self.client = httpx.AsyncClient(timeout=120.0)
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 2048,
        stream: bool = False,
        tools: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """Génère une réponse du LLM avec support d'outils"""
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": stream,
            "max_tokens": max_tokens
        }
        
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            
            if stream:
                return result  # Streaming géré par la route FastAPI
            
            # Gérer les appels d'outils
            if "message" in result and "tool_calls" in result["message"]:
                return result["message"]
            
            return {"role": "assistant", "content": result["message"]["content"]}
            
        except httpx.HTTPError as e:
            logger.error(f"Erreur Ollama: {e}")
            return {"role": "assistant", "content": f"Erreur: {str(e)}"}
    
    async def generate_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1
    ) -> AsyncGenerator[str, None]:
        """Génère une réponse en streaming"""
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": True
        }
        
        async with self.client.stream(
            "POST",
            f"{self.base_url}/api/chat",
            json=payload
        ) as response:
            async for line in response.aiter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        if "message" in data:
                            yield data["message"]["content"]
                    except json.JSONDecodeError:
                        continue
    
    async def embed(self, text: str) -> List[float]:
        """Génère un embedding pour une requête RAG"""
        
        payload = {
            "model": self.embedding_model,
            "prompt": text
        }
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/embeddings",
                json=payload
            )
            response.raise_for_status()
            return response.json()["embedding"]
        except httpx.HTTPError as e:
            logger.error(f"Erreur embedding: {e}")
            return []
    
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Génère des embeddings en batch"""
        tasks = [self.embed(text) for text in texts]
        return await asyncio.gather(*tasks)
    
    async def list_models(self) -> List[str]:
        """Liste les modèles disponibles"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            models = response.json().get("models", [])
            return [model["name"] for model in models]
        except httpx.HTTPError as e:
            logger.error(f"Erreur listage modèles: {e}")
            return []
    
    async def close(self):
        await self.client.aclose()