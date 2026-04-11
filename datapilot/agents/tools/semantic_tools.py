from crewai.tools import tool
import json
from foundation.semantic_layer.context import get_semantic_context

@tool("Semantic Lookup Tool")
def semantic_lookup_tool(business_term: str) -> str:
    """
    Looks up a business term in the active semantic layer to find the corresponding data layer definitions using NLP bindings.
    Useful for mapping terms like 'Revenue' or 'Active Users' to the actual database schema automatically!
    """
    context = get_semantic_context()
    engine = context.get_synonym_engine()
    
    if not engine:
        return json.dumps({
            "status": "error",
            "message": "No active dataset profiled! Please upload a dataset first."
        })
        
    matches = engine.resolve_term(business_term)
    if matches and matches[0].confidence > 0.4:
        best = matches[0].column
        return json.dumps({
            "status": "success",
            "term": business_term,
            "data_layer_mapping": {
                "column_name": best.name,
                "type": best.type_class,
                "inferred_logic": best.description,
                "is_pii": best.is_pii
            }
        }, indent=2)
            
    return json.dumps({
        "status": "not_found",
        "term": business_term,
        "message": f"No definitive semantic mapping found for '{business_term}'."
    })
