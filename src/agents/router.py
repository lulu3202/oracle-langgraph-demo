from langsmith import traceable
from openai import OpenAI
from src.graph.state import OrchestratorState
from src.utils.config import settings

# Initialize OpenAI client
client = OpenAI(api_key=settings.openai_api_key)

@traceable(name="llm_router_agent")
def route_query(state: OrchestratorState) -> OrchestratorState:
    """
    LLM-based router that decides whether to route to RAG or SQL.
    Uses GPT-4o-mini to classify the query intent.
    """
    query = state["user_query"]
    
    # System prompt for routing
    system_prompt = """You are a routing agent for a database query system.
Analyze the user query and respond with ONLY one word: either 'SQL' or 'RAG'.

Rules:
- Choose 'SQL' if the query mentions: customers, tickets, support, status, names, database records, or asks to show/list/find data
- Choose 'RAG' if the query asks about: concepts, documentation, how-to questions, features, explanations

Respond with only 'SQL' or 'RAG', nothing else."""

    try:
        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ],
            temperature=0,
            max_tokens=10
        )
        
        # Extract decision
        decision = response.choices[0].message.content.strip().upper()
        
        # Validate and map to route
        if decision == "SQL":
            state["route_decision"] = "sql"
        elif decision == "RAG":
            state["route_decision"] = "rag"
        else:
            # Fallback to RAG if unexpected response
            state["route_decision"] = "rag"
            state["error_message"] = f"Unexpected LLM response: {decision}, defaulting to RAG"
        
        print(f"🤖 LLM Router: {query[:50]}... → {state['route_decision'].upper()}")
        
    except Exception as e:
        # Fallback to RAG on error
        state["route_decision"] = "rag"
        state["error_message"] = f"Router LLM error: {str(e)}, defaulting to RAG"
        print(f"⚠️  Router error: {e}")
    
    return state