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
        # Create and initialize the crew structure synchronously
        crew = create_financial_crew(request.query)
        
        # CrewAI execution is blocking.
        result = crew.kickoff()
        
        # Result from kickoff can be a string, or CrewOutput object depending on version.
        result_text = str(result)
        
        return QueryResponse(result=result_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
