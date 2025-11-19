from langsmith import traceable
from src.graph.state import OrchestratorState
from src.retrieval.vector_store import vector_store
from src.utils.config import settings

@traceable(name="rag_agent")
def handle_rag_query(state: OrchestratorState) -> OrchestratorState:
    """
    RAG path: search knowledge base and return context if similarity high enough.
    """
    query = state["user_query"]
    
    # Search vector store
    result = vector_store.search(query)
    
    state["rag_context"] = result["chunk"]
    state["rag_similarity_score"] = result["similarity"]
    
    # Check threshold
    if result["similarity"] >= settings.similarity_threshold:
        state["final_response"] = f"From Knowledge Base:\n\n{result['chunk']}"
    else:
        state["final_response"] = "No relevant information found in knowledge base."
        state["error_message"] = f"Similarity {result['similarity']:.2f} below threshold"
    
    print(f"📚 RAG Score: {result['similarity']:.4f}")
    return state