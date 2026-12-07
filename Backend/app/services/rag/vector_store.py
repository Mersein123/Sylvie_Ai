import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import uuid
from loguru import logger
from app.core.config import settings

class VectorStore:
    def __init__(self):
        self.client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=settings.CHROMA_PERSIST_DIR
        ))
        self.collection_name = settings.CHROMA_COLLECTION_NAME
        self.collection = self._get_or_create_collection()
    
    def _get_or_create_collection(self):
        try:
            return self.client.get_collection(self.collection_name)
        except Exception:
            return self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """Ajoute des documents à la collection"""
        
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in documents]
        
        try:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            logger.info(f"Added {len(documents)} documents to vector store")
            return ids
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            return []
    
    def query(
        self,
        query_text: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Recherche les documents les plus pertinents"""
        
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where=filter_metadata
            )
            return {
                "documents": results["documents"][0] if results["documents"] else [],
                "metadatas": results["metadatas"][0] if results["metadatas"] else [],
                "distances": results["distances"][0] if results["distances"] else [],
                "ids": results["ids"][0] if results["ids"] else []
            }
        except Exception as e:
            logger.error(f"Error querying vector store: {e}")
            return {"documents": [], "metadatas": [], "distances": [], "ids": []}
    
    def delete_documents(self, ids: List[str]) -> bool:
        """Supprime des documents"""
        try:
            self.collection.delete(ids=ids)
            return True
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            return False
    
    def update_document(
        self,
        document_id: str,
        new_document: str,
        new_metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Met à jour un document"""
        try:
            if new_metadata:
                self.collection.update(
                    ids=[document_id],
                    documents=[new_document],
                    metadatas=[new_metadata]
                )
            else:
                self.collection.update(
                    ids=[document_id],
                    documents=[new_document]
                )
            return True
        except Exception as e:
            logger.error(f"Error updating document: {e}")
            return False
    
    def count(self) -> int:
        """Retourne le nombre de documents"""
        return self.collection.count()
    
    def reset(self):
        """Réinitialise la collection"""
        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self._get_or_create_collection()
            return True
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            return False