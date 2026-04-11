"""Factory pattern for connector creation."""

from typing import Dict, Union, Optional
from pathlib import Path

from foundation.connectors.base_connector import DataConnector
from foundation.connectors.csv_connector import CSVConnector
from foundation.connectors.sql_connector import SQLConnector
from foundation.connectors.nosql_connector import NoSQLConnector
from exceptions import DataPilotError

class ConnectorFactory:
    """Factory to instantiate and manage DataConnectors."""
    
    _instance: Optional['ConnectorFactory'] = None
    _current_connector: Optional[DataConnector] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConnectorFactory, cls).__new__(cls)
        return cls._instance
        
    @classmethod
    def get_instance(cls) -> 'ConnectorFactory':
        """Singleton instance getter."""
        if cls._instance is None:
            cls()
        return cls._instance
        
    @classmethod
    def get_current_connector(cls) -> Optional[DataConnector]:
        """Gets the globally active connector if set."""
        factory = cls.get_instance()
        return factory._current_connector

    def create_from_file(self, file_path: str, table_name: Optional[str] = None) -> CSVConnector:
        """Auto-detect file type from extension and create CSVConnector."""
        path = Path(file_path)
        ext = path.suffix.lower()
        if ext not in ['.csv', '.tsv', '.txt', '.xlsx', '.xls', '.parquet']:
            raise DataPilotError(f"Unsupported file extension for file connector: {ext}")
            
        connector = CSVConnector(file_path=file_path, table_name=table_name)
        self._current_connector = connector
        return connector

    def create_from_database(self, connection_string: str) -> Union[SQLConnector, NoSQLConnector]:
        """
        Auto-detect database type from connection string prefix.
        Supports mongodb:// alongside traditional sqlalchemy prefixes.
        """
        if connection_string.startswith("mongodb://") or connection_string.startswith("mongodb+srv://"):
            connector = NoSQLConnector(connection_string=connection_string)
            self._current_connector = connector
            return connector
        else:
            connector = SQLConnector(connection_string=connection_string)
            self._current_connector = connector
            return connector

    def create_from_config(self, config: Dict[str, str]) -> DataConnector:
        """
        Accept a config dict: {"type": "csv", "path": "..."} or 
        {"type": "sql", "connection_string": "..."}
        {"type": "nosql", "connection_string": "..."}
        """
        conn_type = config.get("type", "").lower()
        
        if conn_type == "csv":
            path = config.get("path")
            if not path:
                raise DataPilotError("Missing 'path' in config for csv connector")
            return self.create_from_file(path, config.get("table_name"))
            
        elif conn_type in ["sql", "nosql"]:
            conn_str = config.get("connection_string")
            if not conn_str:
                raise DataPilotError(f"Missing 'connection_string' in config for {conn_type} connector")
            return self.create_from_database(conn_str)
            
        else:
            raise DataPilotError(f"Unknown connector type: {conn_type}")

def get_current_connector() -> Optional[DataConnector]:
    return ConnectorFactory.get_current_connector()
