"""POST /query, GET /query/{id}"""

from fastapi import APIRouter, HTTPException
from output.response_models import QueryRequest, QueryResponse
from crews.financial_crew import create_crew

router = APIRouter()

@router.post("/", response_model=QueryResponse)
async def submit_query(request: QueryRequest):
    """
    Kicks off the Multi-Agent CrewAI pipeline based on the user's natural language question.
    """
    try:
        # Evaluate historical loops into string blocks natively to prepend
        history_context = ""
        if request.history:
            lines = []
            for msg in request.history[-6:]:  # Keep last 6 interactions to prevent context window bloat
                lines.append(f"{msg['role'].capitalize()}: {msg['content']}")
            history_context = "\n".join(lines)
            
        crew = create_crew(
            mode=request.mode,
            user_query=request.query, 
            history_context=history_context, 
            thread_id=request.thread_id, 
            derived_metrics=request.derived_metrics
        )
        
        # CrewAI kickoff blocks, so use the async variant from this async route.
        result = await crew.kickoff_async()
        
        # Result from kickoff can be a string, or CrewOutput object depending on version.
        result_text = str(result)
        
        # Determine if JSON graphical metadata is explicitly present bridging to frontend Native Chart parsers
        chart_type = None
        chart_data = None
        try:
            import json, re
            # Extract out the JSON block cleanly bypassing markdown tags
            json_match = re.search(r'```(?:json)?\s*(.*?)\s*```', result_text, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(1))
                if isinstance(parsed, list) and len(parsed) > 0:
                    result_text = "\n\n".join([p.get("narrative", str(p)) for p in parsed if isinstance(p, dict)])
                    chart_type = parsed[0].get("chartType")
                    chart_data = parsed[0].get("chartData")
                elif isinstance(parsed, dict):
                    result_text = parsed.get("narrative", result_text)
                    chart_type = parsed.get("chartType")
                    chart_data = parsed.get("chartData")
            else:
                # Agent may have returned raw JSON natively without the wrapper blocks
                text_clean = result_text.strip()
                if (text_clean.startswith('{') and text_clean.endswith('}')) or (text_clean.startswith('[') and text_clean.endswith(']')):
                    parsed = json.loads(text_clean)
                    if isinstance(parsed, list) and len(parsed) > 0:
                        result_text = "\n\n".join([p.get("narrative", str(p)) for p in parsed if isinstance(p, dict)])
                        chart_type = parsed[0].get("chartType")
                        chart_data = parsed[0].get("chartData")
                    elif isinstance(parsed, dict):
                        result_text = parsed.get("narrative", result_text)
                        chart_type = parsed.get("chartType")
                        chart_data = parsed.get("chartData")
        except Exception as parse_e:
            pass # Fails gracefully dropping into standard Markdown processing boundaries
            
        return QueryResponse(result=result_text, chartType=chart_type, chartData=chart_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
