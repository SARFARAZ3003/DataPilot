"""Tests for auto profiling."""

import pytest
import pandas as pd
import numpy as np

from foundation.connectors.csv_connector import CSVConnector
from foundation.semantic_layer.auto_profiler import AutoProfiler
from foundation.semantic_layer.synonym_engine import SynonymEngine

@pytest.fixture
def sample_sales_connector(tmp_path, sample_sales_dataframe):
    df = sample_sales_dataframe.copy()
    emails = []
    for i in range(len(df)):
        if i % 10 == 0:
            emails.append(f"testuser_{i}@example.com")
        else:
            emails.append(np.nan)
    df['contact_email'] = emails
    
    csv_path = tmp_path / "sales_full.csv"
    df.to_csv(csv_path, index=False)
    conn = CSVConnector(str(csv_path), table_name="sales")
    return conn

def test_column_type_detection(sample_sales_connector):
    profiler = AutoProfiler()
    df = sample_sales_connector.get_sample("sales", 100)
    
    assert profiler.classify_column_type(df['date']) == 'datetime'
    assert profiler.classify_column_type(df['region']) == 'categorical'
    assert profiler.classify_column_type(df['revenue']) == 'numeric'

def test_humanize_column_names():
    profiler = AutoProfiler()
    assert profiler.humanize_column_name('rev_net') == 'Net Revenue'
    assert profiler.humanize_column_name('cust_id') == 'Customer ID'
    assert profiler.humanize_column_name('avg_order_val') == 'Average Order Val'
    assert profiler.humanize_column_name('is_active') == 'Is Active'
    assert profiler.humanize_column_name('dt_created') == 'Date Created'

def test_dimension_vs_measure(sample_sales_connector):
    profiler = AutoProfiler()
    df = sample_sales_connector.get_sample("sales", 100)
    
    dim, meas = profiler.classify_role("categorical", df['region'])
    assert dim is True
    assert meas is False
    
    dim, meas = profiler.classify_role("numeric", df['revenue'])
    assert dim is False
    assert meas is True

def test_pii_detection(sample_sales_connector):
    profiler = AutoProfiler()
    df = sample_sales_connector.get_sample("sales", 100)
    
    assert profiler.detect_pii("contact_email", df["contact_email"]) is True
    assert profiler.detect_pii("revenue", df["revenue"]) is False
    
def test_synonym_generation():
    profiler = AutoProfiler()
    syns = profiler.generate_synonyms("revenue", "Revenue")
    assert "sales" in syns
    assert "income" in syns
    
def test_unit_inference(sample_sales_connector):
    profiler = AutoProfiler()
    df = sample_sales_connector.get_sample("sales", 100)
    
    assert profiler.infer_unit("revenue", df["revenue"]) == "USD"
    assert profiler.infer_unit("units", df["units"]) == "units"

def test_aggregation_inference():
    profiler = AutoProfiler()
    assert profiler.infer_aggregation("numeric", "revenue") == "SUM"
    assert profiler.infer_aggregation("numeric", "avg_order_value") == "AVG"
    assert profiler.infer_aggregation("categorical", "region") == "COUNT"

def test_auto_metric_detection(sample_sales_connector):
    profiler = AutoProfiler()
    profile = profiler.profile(sample_sales_connector, "sales")
    
    assert len(profile.metrics) >= 3
    metric_ids = [m.id for m in profile.metrics]
    assert "total_revenue" in metric_ids
    assert "profit" in metric_ids

def test_data_quality_scoring(sample_sales_connector):
    profiler = AutoProfiler()
    profile = profiler.profile(sample_sales_connector, "sales")
    assert 0.0 <= profile.data_quality_score <= 1.0

def test_full_profile(sample_sales_connector):
    profiler = AutoProfiler()
    profile = profiler.profile(sample_sales_connector, "sales")
    assert profile.primary_date_column is not None

def test_synonym_engine_exact_match(sample_sales_connector):
    profiler = AutoProfiler()
    profile = profiler.profile(sample_sales_connector, "sales")
    engine = SynonymEngine(profile)
    
    res = engine.resolve_term("revenue")
    assert res[0].match_type == "exact"
    assert res[0].column.name == "revenue"

def test_synonym_engine_synonym_match(sample_sales_connector):
    profiler = AutoProfiler()
    profile = profiler.profile(sample_sales_connector, "sales")
    engine = SynonymEngine(profile)
    
    res = engine.resolve_term("sales")
    assert res[0].column.name == "revenue"

def test_synonym_engine_semantic_match(sample_sales_connector):
    profiler = AutoProfiler()
    profile = profiler.profile(sample_sales_connector, "sales")
    engine = SynonymEngine(profile)
    
    # Should resolve purely semantically against "earnings" or similar if text matches loosely
    # Using 'finance' or something completely absent from aliases
    res = engine.resolve_term("finance")
    assert len(res) > 0
