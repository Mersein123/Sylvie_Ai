from typing import List, Dict, Any, Optional
from app.services.rag.vector_store import VectorStore
from app.services.llm.ollama_client import OllamaClient
from app.core.config import settings
from loguru import logger

class RAGRetriever:
    def __init__(self):
        self.vector_store = VectorStore()
        self.llm_client = OllamaClient()
    
    async def retrieve(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.7,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Récupère les documents pertinents avec filtrage"""
        
        results = self.vector_store.query(
            query_text=query,
            n_results=top_k,
            filter_metadata=filter_metadata
        )
        
        # Filtrer par score de similarité
        filtered_results = []
        for i, distance in enumerate(results["distances"]):
            # distance cosine: 0 = identique, 1 = opposé
            similarity = 1 - distance
            if similarity >= threshold:
                filtered_results.append({
                    "document": results["documents"][i],
                    "metadata": results["metadatas"][i],
                    "similarity": similarity,
                    "id": results["ids"][i]
                })
        
        return filtered_results
    
    async def answer_with_rag(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.7
    ) -> Dict[str, Any]:
        """Répond à une question en utilisant le RAG"""
        
        # Récupérer les documents pertinents
        documents = await self.retrieve(query, top_k, threshold)
        
        if not documents:
            return {
                "answer": "Je n'ai pas trouvé d'information pertinente dans la documentation.",
                "sources": [],
                "confidence": 0.0
            }
        
        # Construire le contexte
        context = "\n\n".join([
            f"Source: {doc['metadata'].get('source', 'Inconnue')}\n{doc['document']}"
            for doc in documents
        ])
        
        # Générer la réponse
        system_prompt = """
Tu es un expert réseau. Réponds UNIQUEMENT avec les informations du contexte.
Si la réponse n'est pas dans le contexte, dis-le clairement.
Structure ta réponse de manière claire et précise.
"""
        
        prompt = f"""
Contexte:
{context}

Question: {query}

Réponds avec précision en utilisant UNIQUEMENT les informations ci-dessus.
"""
        
        response = await self.llm_client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.1
        )
        
        # Calculer la confiance moyenne
        avg_similarity = sum([doc["similarity"] for doc in documents]) / len(documents)
        
        return {
            "answer": response["content"],
            "sources": [
                {
                    "source": doc["metadata"].get("source", "Inconnue"),
                    "similarity": doc["similarity"],
                    "text": doc["document"][:200] + "..."
                }
                for doc in documents
            ],
            "confidence": avg_similarity
        }