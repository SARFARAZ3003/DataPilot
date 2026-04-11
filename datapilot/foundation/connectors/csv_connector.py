"""CSV/Excel via DuckDB connector."""

import os
import re
from pathlib import Path
from typing import Optional, List, Dict
import pandas as pd
import duckdb
import logging

from foundation.connectors.base_connector import DataConnector
from exceptions import ConnectionError, QueryError, DataPilotError, ValidationError

logger = logging.getLogger(__name__)

class CSVConnector(DataConnector):
    """
    DataConnector implementation for CSV, TSV, and Excel files
    using DuckDB as the in-memory execution engine.
    """
    
    def __init__(self, file_path: str, table_name: Optional[str] = None):
        self.db = duckdb.connect(database=':memory:')
        self._is_connected = True
        self.tables_loaded = []
        
        self.add_file(file_path, table_name)

    @property
    def is_connected(self) -> bool:
        return self._is_connected
        
    @property
    def connector_type(self) -> str:
        return "csv"
        
    def _sanitize_table_name(self, name: str) -> str:
        """Sanitize a string to be a valid SQL table name."""
        name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        name = name.lower()
        if not name or (not name[0].isalpha() and name[0] != '_'):
            name = '_' + name
        return name

    def add_file(self, file_path: str, table_name: Optional[str] = None):
        """Loads a file into the DuckDB instance."""
        path = Path(file_path)
        if not path.exists():
            raise ConnectionError(f"File not found: {file_path}")
            
        file_size_mb = path.stat().st_size / (1024 * 1024)
        if file_size_mb > 1024:
            logger.warning("Very large file (>1GB) detected. Consider sampling.")
            
        if not table_name:
            table_name = self._sanitize_table_name(path.stem)
            
        if table_name in self.tables_loaded:
            raise DataPilotError(f"Table '{table_name}' already exists in this connection.")
            
        # Detect type and load
        ext = path.suffix.lower()
        try:
            if ext in ['.csv', '.tsv', '.txt']:
                # Pandas smart detection
                df = pd.read_csv(
                    path, 
                    engine='python',
                    sep=None, # auto-detect delimiter
                    encoding_errors='replace',
                    on_bad_lines='warn',
                    na_values=["N/A", "null", "NULL", "", "None", "-", "NA"]
                )
            elif ext in ['.xlsx', '.xls']:
                df = pd.read_excel(
                    path,
                    na_values=["N/A", "null", "NULL", "", "None", "-", "NA"]
                )
            elif ext == '.parquet':
                df = pd.read_parquet(path)
            else:
                raise DataPilotError(f"Unsupported file format: {ext}")
                
            if df.empty:
                raise DataPilotError(f"File {file_path} is empty.")
                
            # Smart type inference for object columns
            for col in df.columns:
                if df[col].dtype == 'object' or pd.api.types.is_string_dtype(df[col]):
                    # Extract non-nulls to check patterns
                    sample_series = df[col].dropna().astype(str)
                    if sample_series.empty:
                        continue
                        
                    # Try to parse numeric with currency/commas
                    if sample_series.str.contains(r'^\s*[\$€£]?\s*[\d,]+\.?\d*\s*$', na=False, regex=True).all():
                        try:
                            cleaned = df[col].astype(str).str.replace(r'[\$€£,]', '', regex=True)
                            df[col] = pd.to_numeric(cleaned, errors='coerce')
                            continue
                        except Exception:
                            pass
                            
                    # Try to parse dates loosely
                    try:
                        # only convert if it looks like there's enough datetime info
                        # pandas to_datetime can be overly aggressive.
                        parsed = pd.to_datetime(df[col], errors='coerce', format='mixed')
                        # If a large percentage parsed successfully, keep it
                        if parsed.notna().sum() > len(sample_series) * 0.8:
                            df[col] = parsed
                    except Exception:
                        pass
                        
            # Register in DuckDB
            self.db.register(table_name, df)
            self.tables_loaded.append(table_name)
            
        except Exception as e:
            if isinstance(e, DataPilotError):
                raise
            raise ConnectionError(f"Failed to load file {file_path}: {str(e)}")

    def execute_query(self, query: str) -> pd.DataFrame:
        if not self._is_connected:
            raise ConnectionError("Disconnected from DuckDB")
            
        try:
            return self.db.execute(query).df()
        except duckdb.Error as e:
            raise QueryError(f"DuckDB query failed: {str(e)}")

    def get_schema(self) -> Dict[str, Dict[str, List[Dict[str, str]]]]:
        schema = {}
        for table in self.tables_loaded:
            info_df = self.execute_query(f"PRAGMA table_info('{table}')")
            columns = []
            for _, row in info_df.iterrows():
                columns.append({
                    "name": row['name'],
                    "type": row['type']
                })
            schema[table] = {"columns": columns}
        return schema

    def get_tables(self) -> List[str]:
        return list(self.tables_loaded)

    def get_row_count(self, table: str) -> int:
        if table not in self.tables_loaded:
            raise ValidationError(f"Table {table} not loaded.")
        df = self.execute_query(f"SELECT COUNT(*) as count FROM {table}")
        return int(df.iloc[0]['count'])

    def get_sample(self, table: str, n: int = 10) -> pd.DataFrame:
        if table not in self.tables_loaded:
            raise ValidationError(f"Table {table} not loaded.")
        return self.execute_query(f"SELECT * FROM {table} LIMIT {n}")

    def test_connection(self) -> bool:
        try:
            self.execute_query("SELECT 1")
            return self._is_connected
        except Exception:
            return False
