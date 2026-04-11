"""Pydantic models for format stabilization."""

from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    query: str = Field(..., description="The user's analytical query.")

class QueryResponse(BaseModel):
    result: str = Field(..., description="The finalized markdown text returned from the multi-agent system.")
