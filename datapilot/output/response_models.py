"""Pydantic models for format stabilization."""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class QueryRequest(BaseModel):
    query: str = Field(..., description="The user's analytical query.")
    history: Optional[List[Dict[str, str]]] = Field(default=[], description="Historical conversation parameters looping natively")
    thread_id: Optional[str] = Field(default="default", description="The thread ID for the conversation.")
    derived_metrics: Optional[List[Dict[str, str]]] = Field(default=[], description="User defined dynamic derived metric logic maps")

class QueryResponse(BaseModel):
    result: str = Field(..., description="The finalized markdown text returned from the multi-agent system.")
    thread_id: Optional[str] = Field(default="default", description="The thread ID for the conversation.")
