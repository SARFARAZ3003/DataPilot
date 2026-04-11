from crewai.tools import tool
import json
from foundation.connectors.connector_factory import get_current_connector

@tool("SQL Executor Tool")
def sql_executor_tool(query: str) -> str:
    """
    Executes a SELECT SQL query against the connected dataset natively parsing syntax against DuckDB boundaries.
    Only execute read-only queries!
    """
    connector = get_current_connector()
    if not connector:
        return json.dumps({
            "status": "error",
            "message": "No active dataset connected! SQL execution aborted."
        })
        
    try:
        result_df = connector.execute_query(query)
        
        # Format explicitly via pandas to guarantee JSON serialization for timestamps/nulls seamlessly
        data_records = json.loads(result_df.head(100).to_json(orient="records", date_format="iso"))
        
        return json.dumps({
            "status": "success",
            "query": query,
            "row_count": len(result_df),
            "data_sample": data_records
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"Query execution failed inherently with backend bounds: {str(e)}"
        })
