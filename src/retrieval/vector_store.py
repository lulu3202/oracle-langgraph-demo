import numpy as np
from pathlib import Path
from src.utils.config import settings
from src.retrieval.embeddings import embedding_service

class SimpleVectorStore:
    """
    Minimal in-memory vector store using cosine similarity.
    For production, replace with Chroma/FAISS/Oracle Vector Search.
    """
    def __init__(self, knowledge_base_path: str):
        self.kb_path = Path(knowledge_base_path)
        self.chunks = []
        self.embeddings = []
        self._load_knowledge_base()
    
    def _load_knowledge_base(self):
        """Split KB into chunks and embed"""
        content = self.kb_path.read_text()
        
        # Split by major sections (## headers) to keep content with headers
        import re
        sections = re.split(r'\n(?=##\s)', content)
        
        self.chunks = []
        for section in sections:
            section = section.strip()
            if section:
                # If section is very long (>2000 chars), split into smaller chunks
                if len(section) > 2000:
                    # Split but keep first substantial part (header + content)
                    parts = section.split('\n\n')
                    if len(parts) > 1:
                        # Take header + first 5-6 paragraphs for more context
                        chunk = '\n\n'.join(parts[:6])
                        self.chunks.append(chunk)
                        # If there's more content, create another chunk
                        if len(parts) > 6:
                            remaining = '\n\n'.join(parts[6:])
                            if len(remaining) > 200:  # Only if substantial
                                self.chunks.append(remaining)
                    else:
                        self.chunks.append(section)
                else:
                    self.chunks.append(section)
        
        self.embeddings = embedding_service.embed_batch(self.chunks)
        print(f"✅ Loaded {len(self.chunks)} chunks from knowledge base")
    
    def search(self, query: str, top_k: int = 1):
        """Find most similar chunk using cosine similarity"""
        query_embedding = np.array(embedding_service.embed_text(query))
        
        similarities = []
        for emb in self.embeddings:
            emb_array = np.array(emb)
            similarity = np.dot(query_embedding, emb_array) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(emb_array)
            )
            similarities.append(similarity)
        
        # Get top result
        top_idx = np.argmax(similarities)
        return {
            "chunk": self.chunks[top_idx],
            "similarity": float(similarities[top_idx])
        }

# Global instance
vector_store = SimpleVectorStore(settings.knowledge_base_path)