"""Pydantic models for format stabilization."""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any

class QueryRequest(BaseModel):
    query: str = Field(..., description="The user's analytical query.")
    history: Optional[List[Dict[str, str]]] = Field(default=[], description="Historical conversation parameters looping natively")
    thread_id: Optional[str] = Field(default="default", description="The thread ID for the conversation.")
    derived_metrics: Optional[List[Dict[str, str]]] = Field(default=[], description="User defined dynamic derived metric logic maps")
    mode: str = Field(default="normal", description="Execution mode: 'normal' for fast answer, 'extended' for deep hierarchical analysis")

class QueryResponse(BaseModel):
    result: str = Field(..., description="The finalized markdown text returned from the multi-agent system.")
    chartType: Optional[str] = Field(default=None, description="The graph type mapped naturally")
    chartData: Optional[List[Dict[str, Any]]] = Field(default=None, description="The dataset matrix plotting values")
    thread_id: Optional[str] = Field(default="default", description="The thread ID for the conversation.")
