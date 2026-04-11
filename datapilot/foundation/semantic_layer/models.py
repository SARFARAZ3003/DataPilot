"""Pydantic models for semantic definitions."""

from pydantic import BaseModel, Field
from typing import List, Optional, Literal, NamedTuple

class ColumnDefinition(BaseModel):
    """Definition of a single column inside a dataset."""
    name: str = Field(..., description="Technical physical column name")
    business_name: str = Field(..., description="Human-readable business name")
    type_class: Literal["numeric", "categorical", "datetime", "text", "boolean", "unknown"] = Field(...)
    is_dimension: bool = Field(False)
    is_measure: bool = Field(False)
    description: str = Field("", description="Contextual inferred description")
    unit: Optional[str] = Field(None, description="Inferred unit like USD, percentage, etc.")
    aggregation_default: str = Field("COUNT", description="Default SQL aggregation (e.g. SUM, AVG)")
    synonyms: List[str] = Field(default_factory=list, description="List of generated synonym identifiers.")
    is_pii: bool = Field(False, description="Flag indicating strict PII exposure.")
    completeness: float = Field(0.0, description="1 - (total_nulls / total_cells)")

class MetricDefinition(BaseModel):
    """Definition summarizing a computed metric."""
    id: str = Field(..., description="Unique technical metric identifier (e.g., 'total_revenue')")
    name: str = Field(..., description="Human readable canonical metric name")
    description: str = Field("", description="What the metric indicates")
    formula: str = Field(..., description="The SQL formula backing the metric (e.g., SUM(revenue))")
    time_grain_default: Optional[str] = Field(None, description="Default chronological grain grouping.")

class TermMatch(NamedTuple):
    """Result of term resolution."""
    column: ColumnDefinition
    confidence: float
    match_type: Literal["exact", "synonym", "semantic"]
    matched_on: str

class MetricMatch(NamedTuple):
    """Result of metric resolution."""
    metric: MetricDefinition
    confidence: float
    match_type: Literal["exact", "synonym", "semantic"]
    matched_on: str

class DatasetProfile(BaseModel):
    """Aggregated semantic map of an entire dataset context."""
    table_name: str = Field(...)
    row_count: int = Field(...)
    primary_date_column: Optional[str] = Field(None)
    data_quality_score: float = Field(0.0, description="Overall blended DQ summary rating.")
    completeness: float = Field(1.0)
    consistency: float = Field(1.0)
    freshness: float = Field(1.0)
    uniqueness: float = Field(1.0)
    
    columns: List[ColumnDefinition] = Field(default_factory=list)
    metrics: List[MetricDefinition] = Field(default_factory=list)
