from crewai.tools import tool
import json

@tool("Chart Specification Generator")
def chart_spec_generator(analysis_result: str, user_query: str) -> str:
    """
    Analyzes the results of a data query and generates a chart specification.
    The specification includes chart type, axes, and data mappings.
    """
    # This is a placeholder for a complex LLM call that would analyze the data
    # and decide the best way to visualize it.
    
    # For now, we'll use a simple heuristic based on the query.
    
    chart_spec = {
        "chart_type": "bar",
        "x_axis": "category",
        "y_axis": "value",
        "title": "Analysis Results",
        "description": "Generated chart specification based on analysis"
    }
    
    # Simple logic to improve chart type suggestion
    if "over time" in user_query.lower() or "trend" in user_query.lower():
        chart_spec["chart_type"] = "line"
        chart_spec["x_axis"] = "date"
    elif "distribution" in user_query.lower() or "histogram" in user_query.lower():
        chart_spec["chart_type"] = "histogram"
    elif "comparison" in user_query.lower() or "compare" in user_query.lower():
        chart_spec["chart_type"] = "grouped_bar"
    
    return json.dumps(chart_spec, indent=2)
