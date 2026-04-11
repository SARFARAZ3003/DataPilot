"""Tests verifying financial crew natively injects limits properly."""

import pytest
from foundation.semantic_layer.models import DatasetProfile, ColumnDefinition, MetricDefinition
from foundation.semantic_layer.context import get_semantic_context
from crews.financial_crew import create_financial_crew

def test_financial_crew_context_injection():
    context = get_semantic_context()
    
    profile = DatasetProfile(
        table_name="test_transactions",
        row_count=5000,
        columns=[
            ColumnDefinition(name="id", business_name="Identifier", type_class="numeric", is_dimension=True),
            ColumnDefinition(name="amount", business_name="Charge", type_class="numeric", is_measure=True, is_pii=False),
            ColumnDefinition(name="ssn", business_name="Social Security", type_class="text", is_dimension=True, is_pii=True)
        ],
        metrics=[
            MetricDefinition(id="total_charge", name="Overall Total", formula="SUM(amount)", description="Summation")
        ]
    )
    
    context.profile = profile
    
    crew = create_financial_crew("Show me charge totals")
    
    task_desc = crew.tasks[0].description
    
    assert "test_transactions" in task_desc
    assert "5000" in task_desc
    assert "amount (numeric): Charge. Measure" in task_desc
    assert "ssn (text): Social Security. Dimension [WARNING: PII Exposed]" in task_desc
    assert "SUM(amount)" in task_desc
