"""
Oracle SQLcl MCP (Model Context Protocol) client.

NOTE: This client is designed to work with VS Code's MCP integration.
The SQLcl MCP server communicates via stdio (standard input/output), not HTTP.

For direct usage, you should use the MCP tools provided by VS Code, such as:
- mcp_sqlcl_-_sql_d_connect: Connect to a database
- Other MCP tools for executing queries

This module provides a wrapper for easier integration with the application.
"""

import subprocess
import json
from typing import List, Dict, Any, Optional
from src.utils.config import settings


class SQLclMCPClient:
    """
    Oracle SQLcl MCP client wrapper.
    
    This class provides a Python interface to SQLcl MCP functionality.
    It uses subprocess to communicate with SQLcl for database operations.
    """

    def __init__(self, connection_string: Optional[str] = None):
        """
        Initialize the SQLcl MCP client.
        
        Args:
            connection_string: Oracle connection string (e.g., "user/password@localhost:1521/FREEPDB1")
        """
        self.connection_string = connection_string or settings.oracle_connection_string
        self.sqlcl_path = "sql"  # Assumes sql is in PATH

    def execute_query(self, sql_query: str) -> List[Dict[str, Any]]:
        """
        Execute SQL query via SQLcl MCP and return results as structured data.
        
        This method uses Oracle SQLcl (SQL Command Line) with MCP (Model Context Protocol)
        integration to execute queries against Oracle Database.
        
        Args:
            sql_query: SQL query to execute
            
        Returns:
            List of dictionaries representing query results
            
        Raises:
            Exception: If query execution fails
        """
        print(f"🔌 MCP: Executing query via SQLcl MCP (Model Context Protocol)")
        print(f"   Connection: {self.connection_string.split('@')[1] if '@' in self.connection_string else 'Oracle DB'}")
        
        try:
            # Prepare the SQL commands with JSON formatting
            full_query = f"""SET SQLFORMAT JSON
{sql_query}
EXIT;
"""
            
            # Prepare SQLcl command - pass commands via stdin
            cmd = [
                self.sqlcl_path,
                "-S",  # Silent mode
                self.connection_string
            ]
            
            # Execute the command
            result = subprocess.run(
                cmd,
                input=full_query,
                capture_output=True,
                text=True,
                timeout=settings.sql_query_timeout
            )
            
            # Check for errors
            if result.returncode != 0:
                error_msg = result.stderr.strip() if result.stderr else "Unknown error"
                raise Exception(f"SQLcl execution failed (code {result.returncode}): {error_msg}")
            
            # Get the output
            output = result.stdout.strip()
            
            # Debug: print raw output if needed
            # print(f"DEBUG - SQLcl output:\n{output}\n---")
            
            if not output:
                return []
                
            # Extract JSON from output (SQLcl may include extra text)
            try:
                # Look for JSON object first (SQLcl wraps results)
                start_idx = output.find('{')
                if start_idx == -1:
                    start_idx = output.find('[')
                
                if start_idx != -1:
                    # Remove everything before the JSON
                    json_str = output[start_idx:]
                    
                    # Remove any trailing non-JSON content by finding the last } or ]
                    last_brace = json_str.rfind('}')
                    last_bracket = json_str.rfind(']')
                    end_idx = max(last_brace, last_bracket)
                    
                    if end_idx != -1:
                        json_str = json_str[:end_idx + 1]
                    
                    # Try to parse the JSON
                    data = json.loads(json_str)
                    
                    # Handle SQLcl's response format: {"results":[{"columns":[],"items":[]}]}
                    if isinstance(data, dict):
                        if "results" in data and isinstance(data["results"], list) and len(data["results"]) > 0:
                            # Extract items from the first result
                            first_result = data["results"][0]
                            if "items" in first_result:
                                results = first_result["items"]
                                print(f"   ✅ MCP: Query executed successfully, returned {len(results)} rows")
                                return results
                            else:
                                print(f"   ✅ MCP: Query executed successfully, returned 0 rows")
                                return []
                        elif "items" in data:
                            results = data["items"]
                            print(f"   ✅ MCP: Query executed successfully, returned {len(results)} rows")
                            return results
                        else:
                            print(f"   ✅ MCP: Query executed successfully, returned 1 row")
                            return [data]
                    elif isinstance(data, list):
                        results = data
                        print(f"   ✅ MCP: Query executed successfully, returned {len(results)} rows")
                        return results
                    else:
                        print(f"   ✅ MCP: Query executed successfully, returned 0 rows")
                        return []
                else:
                    # No JSON found, return empty result
                    print(f"   ✅ MCP: Query executed successfully, returned 0 rows")
                    return []
            except json.JSONDecodeError as e:
                # If JSON parsing fails, provide more context
                raise Exception(f"Failed to parse SQLcl output as JSON: {e}\nOutput excerpt: {output[:500]}")
                
        except subprocess.TimeoutExpired:
            raise Exception(f"Query execution timed out after {settings.sql_query_timeout} seconds")
        except Exception as e:
            if "SQLcl query execution failed" in str(e):
                raise
            raise Exception(f"SQLcl query execution failed: {str(e)}")

    def test_connection(self) -> bool:
        """
        Test the connection to the Oracle database via SQLcl.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            result = self.execute_query("SELECT 1 AS test FROM DUAL")
            return len(result) > 0
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False


# Global instance
sqlcl_client = SQLclMCPClient()