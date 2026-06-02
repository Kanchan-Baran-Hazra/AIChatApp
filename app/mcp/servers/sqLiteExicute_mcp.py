import os
import json
import aiosqlite
# from ...core.config import Config

# Set the path to your SQLite database file via environment variables
DB_PATH = os.getenv("SQLITE_DB_PATH", r"E:\1Altimade_chatbot\sakila.db")  # Default path if not set in .env

async def execute_sql_query(query: str) -> str:
    """
    Execute a read-only SQL query on the local SQLite database and return structured rows.

    Args:
        query: The SQL query string to run (e.g., 'SELECT * FROM users LIMIT 5;').
    """
    # Defensive programming: Block mutations at the application layer for basic security
    forbidden_keywords = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", "GRANT"]
    if any(keyword in query.upper() for keyword in forbidden_keywords):
        return json.dumps({
            "error": "Security Restriction: Only read-only operations (SELECT) are authorized via this MCP tool."
        }, indent=2)

    try:
        # Open an async connection to the SQLite database file
        async with aiosqlite.connect(DB_PATH) as db:
            # Configure row_factory to return results as dictionaries mapping column names to values
            db.row_factory = aiosqlite.Row
            
            async with db.execute(query) as cursor:
                # Fetch all rows matching the criteria
                rows = await cursor.fetchall()
                
                # Convert aiosqlite Row objects to standard Python dictionaries
                result_data = [dict(row) for row in rows]
                
                # Format output as a clean, structured JSON payload matching your ecosystem style
                return json.dumps({
                    "query_executed": query,
                    "row_count": len(result_data),
                    "results": result_data
                }, indent=2)

    except aiosqlite.OperationalError as e:
        return json.dumps({
            "error": f"SQL Syntax or Operational Error: {str(e)}"
        }, indent=2)
    except Exception as e:
        return json.dumps({
            "error": f"An unexpected error occurred while executing the query: {str(e)}"
        }, indent=2)