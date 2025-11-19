from src.mcp.sqlcl_client import sqlcl_client

class OracleClient:
    """
    High-level Oracle database interface.
    Abstracts SQL execution and result formatting.
    """
    def query_support_tickets(self, filter_clause: str = "1=1") -> list[dict]:
        """
        Query support_tickets table with optional filter.
        Example: filter_clause = "status = 'OPEN'"
        """
        sql = f"""
        SELECT ticket_id, customer_name, issue_description
        FROM support_tickets
        WHERE {filter_clause}
        ORDER BY ticket_id
        """
        return sqlcl_client.execute_query(sql)
    
    def get_ticket_by_id(self, ticket_id: int) -> dict:
        """Get specific ticket by ID"""
        results = self.query_support_tickets(f"ticket_id = {ticket_id}")
        return results[0] if results else {}

# Global instance
oracle_client = OracleClient()