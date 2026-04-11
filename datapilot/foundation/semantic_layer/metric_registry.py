"""Metric Registry for tracking datasets metrics."""

from typing import List, Dict, Optional
from foundation.semantic_layer.models import MetricDefinition
from exceptions import ValidationError

class MetricRegistry:
    """Stores and resolves explicit SQL logic parameters cleanly into specific mappings."""
    
    def __init__(self, metrics: List[MetricDefinition] = None):
        self._metrics_map: Dict[str, MetricDefinition] = {}
        if metrics:
            for m in metrics:
                self.register_metric(m)

    def register_metric(self, metric: MetricDefinition):
        m_id = metric.id.lower()
        if m_id in self._metrics_map:
            raise ValidationError(f"Metric with id {m_id} already registered.")
        self._metrics_map[m_id] = metric
        
        m_name = metric.name.lower()
        # Allows fetching via friendly name if not overlapped logically.
        if m_name not in self._metrics_map and m_name != m_id:
            self._metrics_map[m_name] = metric

    def get_metric(self, name_or_id: str) -> Optional[MetricDefinition]:
        k = name_or_id.lower()
        return self._metrics_map.get(k)

    def get_sql_formula(self, metric_name: str, time_grain: str = None, filters: dict = None) -> str:
        """
        Produce a robust SQL expression grouping metrics accordingly.
        Because full CTE parsers are handled in SQL logic builder modules, 
        this returns the direct inline formula combined with explicit constraints safely.
        """
        metric = self.get_metric(metric_name)
        if not metric:
            raise ValidationError(f"Metric '{metric_name}' not found.")
            
        base_formula = metric.formula
        
        clauses = []
        if filters:
            for k, v in filters.items():
                if isinstance(v, str):
                    clauses.append(f"{k} = '{v}'")
                else:
                    clauses.append(f"{k} = {v}")
                    
        f_string = base_formula
        if clauses:
            f_string += " FILTER (WHERE " + " AND ".join(clauses) + ")"
            
        return f_string

    def list_metrics(self) -> List[MetricDefinition]:
        seen = set()
        res = []
        for m in self._metrics_map.values():
            if m.id not in seen:
                seen.add(m.id)
                res.append(m)
        return res

    def suggest_metrics_for_question(self, question: str) -> List[MetricDefinition]:
        """Simple lexical inference suggesting metrics relevant to the query structure."""
        q = question.lower()
        suggestions = []
        for m in self.list_metrics():
            name_parts = m.name.lower().split()
            desc_parts = m.description.lower().split()
            
            matched = False
            for w in name_parts:
                if len(w) > 3 and w in q:
                    matched = True
            for w in desc_parts:
                if len(w) > 3 and w in q:
                    matched = True
                    
            if m.name.lower() in q:
                matched = True
                
            if matched:
                suggestions.append(m)
                
        return suggestions
