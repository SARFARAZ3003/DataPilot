from crewai.tools import tool
import json
from foundation.connectors.connector_factory import get_current_connector

@tool("Database Executor Tool")
def sql_executor_tool(query: str) -> str:
    """
    Executes a query against the connected dataset natively.
    IMPORTANT: The argument MUST be exactly named 'query'.
    If the active dataset is SQL/CSV, pass a valid SELECT SQL string.
    If the active dataset is MongoDB/NoSQL, pass a valid serialized JSON string representing the aggregation pipeline. 
    Example: {"collection": "sales", "pipeline": [{"$group": {"_id": None, "total": {"$sum": "$revenue"}}}]}
    CRITICAL RESTRICTION FOR MONGODB: When referencing fields inside $sum, $avg, or $group, you MUST prefix the field name with a dollar sign (e.g. "$revenue"). Failing to do so will result in 0!
    """
    connector = get_current_connector()
    if not connector:
        return json.dumps({
            "status": "error",
            "message": "No active dataset connected! Query execution aborted."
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
