import os
from langgraph.graph import StateGraph, START, END
from src.graph.state import OrchestratorState
from src.agents.router import route_query
from src.agents.rag_agent import handle_rag_query
from src.agents.sql_agent import handle_sql_query
from src.utils.config import settings

# Configure LangSmith tracing
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = settings.langsmith_api_key
os.environ["LANGCHAIN_PROJECT"] = settings.langsmith_project_id

def create_orchestrator_graph():
    """
    Build the LangGraph workflow with LLM-based routing:
    START → LLM Router → [RAG or SQL] → END
    """
    # Initialize graph
    builder = StateGraph(OrchestratorState)
    
    # Add nodes
    builder.add_node("llm_router", route_query)
    builder.add_node("rag_handler", handle_rag_query)
    builder.add_node("sql_handler", handle_sql_query)
    
    # Conditional routing function
    def route_to_handler(state: OrchestratorState) -> str:
        """Decide which handler to invoke based on LLM's route_decision"""
        if state["route_decision"] == "sql":
            return "sql_handler"
        return "rag_handler"
    
    # Define edges
    builder.add_edge(START, "llm_router")
    builder.add_conditional_edges(
        "llm_router",
        route_to_handler,
        {
            "rag_handler": "rag_handler",
            "sql_handler": "sql_handler"
        }
    )
    builder.add_edge("rag_handler", END)
    builder.add_edge("sql_handler", END)
    
    return builder.compile()

# Create graph instance
orchestrator_graph = create_orchestrator_graph()