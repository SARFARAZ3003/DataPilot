"""POST /query, GET /query/{id}"""

from fastapi import APIRouter, HTTPException
from output.response_models import QueryRequest, QueryResponse
from crews.financial_crew import create_financial_crew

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
            
        crew = create_financial_crew(request.query, history_context, request.thread_id, request.derived_metrics)
        
        # CrewAI execution is blocking.
        result = crew.kickoff()
        
        # Result from kickoff can be a string, or CrewOutput object depending on version.
        result_text = str(result)
        
        return QueryResponse(result=result_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
