"""SQL-based connectors (PostgreSQL/MySQL/SQLite/DuckDB remote)."""

from typing import Optional, List, Dict
import pandas as pd
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError
import logging

from foundation.connectors.base_connector import DataConnector
from exceptions import ConnectionError, QueryError, ValidationError

logger = logging.getLogger(__name__)

class SQLConnector(DataConnector):
    """
    DataConnector implementation for SQL databases using SQLAlchemy.
    Supports PostgreSQL, MySQL, SQLite, etc.
    """
    
    def __init__(self, connection_string: str, pool_size: int = 5, timeout_seconds: int = 30):
        self._connection_string = connection_string
        self._pool_size = pool_size
        self._timeout_seconds = timeout_seconds
        self._is_connected = False
        self._engine = None
        
        self.connect()

    def connect(self):
        """Initializes the SQLAlchemy engine."""
        try:
            connect_args = {}
            if self._connection_string.startswith("sqlite"):
                # SQLite doesn't support pool_size in the same way
                connect_args = {'timeout': self._timeout_seconds}
                self._engine = create_engine(
                    self._connection_string,
                    connect_args=connect_args
                )
            else:
                connect_args = {}
                if "postgresql" in self._connection_string:
                    connect_args["connect_timeout"] = self._timeout_seconds
                    
                self._engine = create_engine(
                    self._connection_string,
                    pool_size=self._pool_size,
                    pool_pre_ping=True,
                    connect_args=connect_args
                )
            
            # Test connection
            with self._engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            self._is_connected = True
        except Exception as e:
            self._is_connected = False
            raise ConnectionError(f"Failed to connect to database: {str(e)}")

    @property
    def is_connected(self) -> bool:
        return self._is_connected
        
    @property
    def connector_type(self) -> str:
        return "sql"

    def execute_query(self, query: str) -> pd.DataFrame:
        if not self._is_connected:
            raise ConnectionError("Disconnected from database")
            
        try:
            with self._engine.connect() as conn:
                # Basic read-only enforcement at session level where supported
                if self._engine.dialect.name in ['postgresql', 'mysql']:
                    try:
                        conn.execution_options(isolation_level="AUTOCOMMIT")
                        if self._engine.dialect.name == 'postgresql':
                            conn.execute(text("SET default_transaction_read_only = 'on';"))
                    except Exception as e:
                        logger.debug(f"Could not set read-only transaction: {e}")

                df = pd.read_sql(text(query), conn)
                return df
                
        except Exception as e: # SQLAlchemyError or DBAPIError
            raise QueryError(f"SQL execution failed: {str(e)}")

    def get_schema(self) -> Dict[str, Dict[str, List[Dict[str, str]]]]:
        if not self._is_connected:
            raise ConnectionError("Disconnected from database")
            
        schema = {}
        inspector = inspect(self._engine)
        
        for table_name in inspector.get_table_names():
            columns = []
            for col in inspector.get_columns(table_name):
                columns.append({
                    "name": col["name"],
                    "type": str(col["type"])
                })
            schema[table_name] = {"columns": columns}
            
        return schema

    def get_tables(self) -> List[str]:
        if not self._is_connected:
            raise ConnectionError("Disconnected from database")
        inspector = inspect(self._engine)
        return inspector.get_table_names()

    def get_row_count(self, table: str) -> int:
        if table not in self.get_tables():
            raise ValidationError(f"Table {table} does not exist.")
            
        df = self.execute_query(f"SELECT COUNT(*) as count FROM {table}")
        if df.empty:
            return 0
        return int(df.iloc[0]['count'])

    def get_sample(self, table: str, n: int = 10) -> pd.DataFrame:
        if table not in self.get_tables():
            raise ValidationError(f"Table {table} does not exist.")
        return self.execute_query(f"SELECT * FROM {table} LIMIT {n}")

    def test_connection(self) -> bool:
        try:
            with self._engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception:
            return False
