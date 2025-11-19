from langsmith import traceable
from src.graph.state import OrchestratorState
from src.database.oracle_client import oracle_client

@traceable(name="sql_agent")
def handle_sql_query(state: OrchestratorState) -> OrchestratorState:
    """
    SQL path: query Oracle support_tickets table.
    Simple query generation (can be upgraded to text-to-SQL LLM).
    """
    query = state["user_query"].lower()
    
    try:
        # Simple pattern matching for demo
        # Check for ticket ID first (e.g., "ticket #1", "ticket 1", "ticket number 1")
        import re
        # Updated regex to handle: "ticket #1", "ticket 1", "ticket number 1", "ticket id 1"
        ticket_id_match = re.search(r'ticket\s*(?:#|number|id)?\s*(\d+)', query)
        
        print(f"🔍 SQL Agent Debug:")
        print(f"   Query (lowercase): '{query}'")
        print(f"   Ticket ID match: {ticket_id_match}")
        
        if ticket_id_match:
            ticket_id = ticket_id_match.group(1)
            filter_clause = f"ticket_id = {ticket_id}"
            print(f"   ✅ Matched ticket ID: {ticket_id}")
        # Search by customer name
        elif "john" in query:
            filter_clause = "LOWER(customer_name) LIKE '%john%'"
            print(f"   ✅ Matched customer: john")
        elif "jane" in query:
            filter_clause = "LOWER(customer_name) LIKE '%jane%'"
        elif "raj" in query:
            filter_clause = "LOWER(customer_name) LIKE '%raj%'"
        # Search by issue description
        elif "login" in query:
            filter_clause = "LOWER(issue_description) LIKE '%login%'"
        elif "payment" in query:
            filter_clause = "LOWER(issue_description) LIKE '%payment%'"
        elif "crash" in query:
            filter_clause = "LOWER(issue_description) LIKE '%crash%'"
        else:
            filter_clause = "1=1"  # All tickets
            print(f"   ℹ️  No specific match, returning all tickets")
        
        print(f"   📝 Filter clause: {filter_clause}")
        
        # Execute query via SQLcl MCP
        results = oracle_client.query_support_tickets(filter_clause)
        
        state["sql_query"] = f"SELECT * FROM support_tickets WHERE {filter_clause}"
        state["sql_results"] = results
        state["mcp_tool_used"] = "SQLcl MCP (Model Context Protocol)"
        state["mcp_method"] = "sqlcl_client.execute_query()"
        
        print(f"   📊 Results returned: {len(results)} rows")
        
        # Format response
        if results:
            response = f"Found {len(results)} ticket(s):\n\n"
            for ticket in results[:10]:  # Show max 10
                response += f"- Ticket #{ticket['ticket_id']}: {ticket['customer_name']} - {ticket['issue_description']}\n"
            state["final_response"] = response
        else:
            state["final_response"] = "No tickets found matching criteria."
    
    except Exception as e:
        state["error_message"] = str(e)
        state["final_response"] = f"Error querying database: {str(e)}"
    
    print(f"🗄️  SQL Results: {len(state['sql_results'])} rows")
    return state