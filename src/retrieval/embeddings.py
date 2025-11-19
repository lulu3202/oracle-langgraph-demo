from openai import OpenAI
from src.utils.config import settings

class EmbeddingService:
    """
    Handles text-to-vector conversion using OpenAI embeddings.
    Singleton pattern to reuse client.
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.client = OpenAI(api_key=settings.openai_api_key)
        return cls._instance
    
    def embed_text(self, text: str) -> list[float]:
        """Convert text to embedding vector using OpenAI"""
        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding
    
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Batch embed multiple texts using OpenAI"""
        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=texts
        )
        return [item.embedding for item in response.data]

# Global instance
embedding_service = EmbeddingService()