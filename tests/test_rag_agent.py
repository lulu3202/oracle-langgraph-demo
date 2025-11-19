import pytest
from src.agents.rag_agent import RagAgent
from src.retrieval.embeddings import load_embeddings
from src.retrieval.vector_store import VectorStore

@pytest.fixture
def rag_agent():
    agent = RagAgent()
    agent.load_embeddings("data/knowledge_base.md")
    return agent

def test_load_embeddings(rag_agent):
    assert isinstance(rag_agent.vector_store, VectorStore)
    assert len(rag_agent.vector_store.embeddings) > 0

def test_query_knowledge_base(rag_agent):
    query = "What is the purpose of the project?"
    result = rag_agent.query_knowledge_base(query)
    assert result is not None
    assert "purpose" in result.lower()

def test_similarity_threshold(rag_agent):
    query = "Explain the MVP."
    result = rag_agent.query_knowledge_base(query, threshold=0.7)
    assert result is not None
    assert "mvp" in result.lower() or "minimum viable product" in result.lower()