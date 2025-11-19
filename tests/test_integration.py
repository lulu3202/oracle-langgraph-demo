"""
Integration tests for Oracle LangGraph Demo
"""
import pytest
from src.graph.state import OrchestratorState
from src.agents.router import route_query
from src.agents.rag_agent import handle_rag_query
from src.agents.sql_agent import handle_sql_query

def test_state_structure():
    """Verify state can be instantiated"""
    state: OrchestratorState = {
        "user_query": "Show me open tickets",
        "route_decision": "sql",
        "rag_context": "",
        "rag_similarity_score": 0.0,
        "sql_query": "",
        "sql_results": [],
        "final_response": "",
        "error_message": ""
    }
    assert state["user_query"] == "Show me open tickets"
    assert state["route_decision"] == "sql"

def test_router_initialization():
    """Test router can be imported"""
    assert route_query is not None

def test_rag_agent_initialization():
    """Test RAG agent can be imported"""
    assert handle_rag_query is not None

def test_sql_agent_initialization():
    """Test SQL agent can be imported"""
    assert handle_sql_query is not None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
