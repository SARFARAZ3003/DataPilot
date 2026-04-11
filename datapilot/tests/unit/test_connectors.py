"""Tests for connector logic."""

import pytest
import pandas as pd
from exceptions import ConnectionError, QueryError, ValidationError, DataPilotError
from foundation.connectors.csv_connector import CSVConnector
from foundation.connectors.sql_connector import SQLConnector
from foundation.connectors.connector_factory import ConnectorFactory

def test_load_csv_basic(tmp_path, sample_sales_dataframe):
    csv_path = tmp_path / "sales.csv"
    sample_sales_dataframe.to_csv(csv_path, index=False)
    
    connector = CSVConnector(str(csv_path), table_name="sales")
    assert connector.is_connected
    assert "sales" in connector.get_tables()
    assert connector.get_row_count("sales") == 1000

def test_load_csv_type_detection(tmp_path, sample_sales_dataframe):
    df = sample_sales_dataframe.copy()
    df['revenue'] = df['revenue'].apply(lambda x: f"${x:,.2f}")
    csv_path = tmp_path / "mock_currency.csv"
    df.to_csv(csv_path, index=False)
    
    conn = CSVConnector(str(csv_path), table_name="mock_curr")
    sample = conn.get_sample("mock_curr", 5)
    
    assert not sample['revenue'].dtype == 'object'
    schema = conn.get_schema()
    types = {c["name"]: c["type"] for c in schema["mock_curr"]["columns"]}
    assert "DOUBLE" in types["revenue"].upper() or "FLOAT" in types["revenue"].upper()

def test_execute_simple_query(tmp_path, sample_sales_dataframe):
    csv_path = tmp_path / "test.csv"
    sample_sales_dataframe.to_csv(csv_path, index=False)
    conn = CSVConnector(str(csv_path), table_name="sales")
    
    res = conn.execute_safe("SELECT * FROM sales LIMIT 10")
    assert not res.error
    assert res.row_count == 10
    assert not res.truncated
    
def test_execute_aggregate_query(tmp_path, sample_sales_dataframe):
    csv_path = tmp_path / "test.csv"
    sample_sales_dataframe.to_csv(csv_path, index=False)
    conn = CSVConnector(str(csv_path), table_name="sales")
    
    res = conn.execute_safe("SELECT region, SUM(revenue) as sum_rev FROM sales GROUP BY region")
    assert not res.error
    assert len(res.data) == 4

def test_execute_filtered_query(tmp_path, sample_sales_dataframe):
    csv_path = tmp_path / "test.csv"
    sample_sales_dataframe.to_csv(csv_path, index=False)
    conn = CSVConnector(str(csv_path), table_name="sales")
    
    res = conn.execute_safe("SELECT * FROM sales WHERE region = 'North'")
    assert not res.error
    assert (res.data['region'] == 'North').all()

def test_read_only_enforcement(tmp_path, sample_sales_dataframe):
    csv_path = tmp_path / "test.csv"
    sample_sales_dataframe.to_csv(csv_path, index=False)
    conn = CSVConnector(str(csv_path), table_name="sales")
    
    res = conn.execute_safe("DELETE FROM sales WHERE region = 'North'")
    assert res.error
    assert "read-only" in res.error.lower()

def test_row_limit(tmp_path, sample_sales_dataframe, monkeypatch):
    from config.settings import settings
    monkeypatch.setattr(settings, "MAX_QUERY_ROWS", 5)
    
    csv_path = tmp_path / "test.csv"
    sample_sales_dataframe.to_csv(csv_path, index=False)
    conn = CSVConnector(str(csv_path), table_name="sales")
    
    res = conn.execute_safe("SELECT * FROM sales")
    assert res.row_count == 5
    assert res.truncated is True

def test_schema_introspection(tmp_path, sample_sales_dataframe):
    csv_path = tmp_path / "test.csv"
    sample_sales_dataframe.to_csv(csv_path, index=False)
    conn = CSVConnector(str(csv_path), table_name="sales")
    
    schema = conn.get_schema()
    assert "sales" in schema
    col_names = [c["name"] for c in schema["sales"]["columns"]]
    assert "date" in col_names
    assert "revenue" in col_names

def test_null_handling(tmp_path):
    csv_content = "id,name,value\n1,Test,N/A\n2,NULL,5.0\n3,Hello,-\n4,,10.0"
    csv_path = tmp_path / "nulls.csv"
    csv_path.write_text(csv_content)
    
    conn = CSVConnector(str(csv_path), table_name="null_test")
    res = conn.execute_safe("SELECT * FROM null_test")
    
    assert pd.isna(res.data.loc[0, 'value']) # N/A
    assert pd.isna(res.data.loc[1, 'name']) # NULL
    assert pd.isna(res.data.loc[2, 'value']) # -
    assert pd.isna(res.data.loc[3, 'name']) # empty string

def test_file_not_found():
    with pytest.raises(ConnectionError, match="File not found"):
        CSVConnector("non_existent_file.csv")

def test_empty_file(tmp_path):
    csv_path = tmp_path / "empty.csv"
    csv_path.write_text("")
    with pytest.raises(ConnectionError):
        CSVConnector(str(csv_path))

def test_add_multiple_files(tmp_path, sample_sales_dataframe):
    csv1 = tmp_path / "f1.csv"
    sample_sales_dataframe.to_csv(csv1, index=False)
    
    df2 = pd.DataFrame({"region": ["North", "South"], "manager": ["Alice", "Bob"]})
    csv2 = tmp_path / "f2.csv"
    df2.to_csv(csv2, index=False)
    
    conn = CSVConnector(str(csv1), table_name="sales")
    conn.add_file(str(csv2), table_name="managers")
    
    assert "managers" in conn.get_tables()
    res = conn.execute_safe("SELECT sales.*, managers.manager FROM sales LEFT JOIN managers ON sales.region = managers.region")
    assert not res.error
    assert "manager" in res.columns

def test_sqlite_connection():
    conn = SQLConnector("sqlite:///:memory:")
    assert conn.is_connected
    assert conn.test_connection()

def test_sqlite_execute_query():
    conn = SQLConnector("sqlite:///:memory:")
    with conn._engine.connect() as db:
        from sqlalchemy import text
        db.execute(text("CREATE TABLE test (id INT, name TEXT)"))
        db.execute(text("INSERT INTO test VALUES (1, 'Alice'), (2, 'Bob')"))
        db.commit()
    
    res = conn.execute_safe("SELECT * FROM test")
    assert not res.error
    assert res.row_count == 2
    
def test_read_only_sqlite_sqlconnector():
    conn = SQLConnector("sqlite:///:memory:")
    with conn._engine.connect() as db:
        from sqlalchemy import text
        db.execute(text("CREATE TABLE test (id INT, name TEXT)"))
        db.commit()
        
    res = conn.execute_safe("DROP TABLE test")
    assert res.error
    assert "read-only" in res.error.lower()

def test_schema_detection_sqlconnector():
    conn = SQLConnector("sqlite:///:memory:")
    with conn._engine.connect() as db:
        from sqlalchemy import text
        db.execute(text("CREATE TABLE test (id INT, name TEXT)"))
        db.commit()
        
    schema = conn.get_schema()
    assert "test" in schema
    assert schema["test"]["columns"][0]['name'] == "id"

def test_create_from_csv_file(tmp_path, sample_sales_dataframe):
    csv = tmp_path / "test.csv"
    sample_sales_dataframe.to_csv(csv, index=False)
    factory = ConnectorFactory()
    conn = factory.create_from_file(str(csv), "testable")
    assert conn.connector_type == "csv"

def test_create_from_sqlite():
    factory = ConnectorFactory()
    conn = factory.create_from_database("sqlite:///:memory:")
    assert conn.connector_type == "sql"

