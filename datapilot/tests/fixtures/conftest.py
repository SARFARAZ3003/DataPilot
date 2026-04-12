"""Pytest fixtures and configuration."""

import pytest
import pandas as pd
from unittest.mock import MagicMock

# We assume BaseConnector is imported here directly for MagicMock specting in normal flow.
# from foundation.connectors.base_connector import BaseConnector

@pytest.fixture
def sample_sales_dataframe() -> pd.DataFrame:
    """
    A 1000-row DataFrame with columns: 
    date, region, product, channel, revenue, units, cost, ad_spend, returns
    """
    import numpy as np
    
    np.random.seed(42)
    rows = 1000
    
    dates = pd.date_range(start="2023-01-01", periods=rows, freq="h")
    regions = np.random.choice(["North", "South", "East", "West"], size=rows)
    products = np.random.choice(["Widget A", "Widget B", "Gadget C"], size=rows)
    channels = np.random.choice(["Online", "Retail", "Wholesale"], size=rows)
    
    revenue = np.random.uniform(10.0, 500.0, size=rows)
    units = np.random.randint(1, 50, size=rows)
    cost = revenue * np.random.uniform(0.3, 0.7, size=rows)
    ad_spend = np.random.uniform(0.0, 50.0, size=rows)
    returns = np.random.randint(0, 5, size=rows)
    
    df = pd.DataFrame({
        "date": dates,
        "region": regions,
        "product": products,
        "channel": channels,
        "revenue": revenue,
        "units": units,
        "cost": cost,
        "ad_spend": ad_spend,
        "returns": returns
    })
    
    return df

@pytest.fixture
def sample_dataset_profile():
    """Mock DatasetProfile Pydantic model for the sample data."""
    # Assuming from foundation.semantic_layer.models import DatasetProfile
    # We supply a dict that maps to its likely standard schema
    return {
        "name": "sales_data",
        "description": "Historical sales and revenue metrics.",
        "row_count": 1000,
        "columns": [
            {"name": "date", "type": "datetime"},
            {"name": "region", "type": "string"},
            {"name": "product", "type": "string"},
            {"name": "channel", "type": "string"},
            {"name": "revenue", "type": "float"},
            {"name": "units", "type": "int"},
            {"name": "cost", "type": "float"},
            {"name": "ad_spend", "type": "float"},
            {"name": "returns", "type": "int"}
        ]
    }

@pytest.fixture
def mock_connector():
    """A mock DataConnector that returns predefined results."""
    mock_conn = MagicMock()
    
    mock_conn.execute_query.return_value = pd.DataFrame([{"result": 42}])
    mock_conn.get_schema.return_value = {
        "table_name": "sales_data",
        "columns": ["date", "region", "revenue"]
    }
    
    return mock_conn
