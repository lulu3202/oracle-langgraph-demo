from typing import TypedDict, Literal

class OrchestratorState(TypedDict):
    """
    Central state that flows through the graph.
    Each node reads from and writes to this state.
    """
    # Input
    user_query: str
    
    # Routing decision
    route_decision: Literal["rag", "sql", "unknown"]
    
    # RAG path outputs
    rag_context: str
    rag_similarity_score: float
    
    # SQL path outputs
    sql_query: str
    sql_results: list
    mcp_tool_used: str  # Indicates MCP tool usage (e.g., "SQLcl MCP")
    mcp_method: str     # MCP method called (e.g., "sqlcl_client.execute_query()")
    
    # Final output
    final_response: str
    error_message: str