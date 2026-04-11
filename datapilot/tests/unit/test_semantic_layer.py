"""Tests for MetricRegistry and SynonymEngine integration."""

import pytest
from foundation.semantic_layer.models import MetricDefinition, DatasetProfile, ColumnDefinition
from foundation.semantic_layer.metric_registry import MetricRegistry
from foundation.semantic_layer.synonym_engine import SynonymEngine

@pytest.fixture
def mock_metric():
    return MetricDefinition(
        id="profit_margin",
        name="Profit Margin",
        description="Calculates gross profit margin percentage.",
        formula="SUM(revenue - cost) / SUM(revenue)",
        time_grain_default="monthly"
    )

@pytest.fixture
def mock_dataset_profile(mock_metric):
    col1 = ColumnDefinition(
        name="revenue", business_name="Revenue", type_class="numeric",
        is_measure=True, description="Total revenue amounts", synonyms=["sales", "income"]
    )
    col2 = ColumnDefinition(
        name="cost", business_name="Cost", type_class="numeric",
        is_measure=True, description="Total costs", synonyms=["expenses"]
    )
    
    return DatasetProfile(
        table_name="finances",
        row_count=1000,
        columns=[col1, col2],
        metrics=[mock_metric]
    )

def test_register_and_lookup_metric(mock_metric):
    registry = MetricRegistry()
    registry.register_metric(mock_metric)
    
    m_by_id = registry.get_metric("profit_margin")
    m_by_name = registry.get_metric("Profit Margin")
    
    assert m_by_id == mock_metric
    assert m_by_name == mock_metric
    
    metrics = registry.list_metrics()
    assert len(metrics) == 1

def test_metric_sql_formula_generation(mock_metric):
    registry = MetricRegistry([mock_metric])
    
    formula = registry.get_sql_formula("profit_margin")
    assert formula == "SUM(revenue - cost) / SUM(revenue)"
    
    filters = {"region": "North", "year": 2023}
    formula_filtered = registry.get_sql_formula("profit_margin", filters=filters)
    assert "FILTER" in formula_filtered
    assert "region = 'North'" in formula_filtered
    assert "year = 2023" in formula_filtered

def test_bulk_term_resolution(mock_dataset_profile):
    engine = SynonymEngine(mock_dataset_profile)
    
    terms = ["revenue", "expenses", "profit"]
    results = engine.bulk_resolve(terms)
    
    assert "revenue" in results
    assert results["revenue"][0].match_type == "exact"
    assert results["revenue"][0].column.name == "revenue"
    
    assert "expenses" in results
    assert results["expenses"][0].match_type == "synonym"
    assert results["expenses"][0].column.name == "cost"

def test_ambiguous_term_resolution(mock_dataset_profile):
    engine = SynonymEngine(mock_dataset_profile)
    terms = ["money"]
    results = engine.bulk_resolve(terms)
    
    assert "money" in results
    if len(results["money"]) > 0:
        assert results["money"][0].match_type == "semantic"
