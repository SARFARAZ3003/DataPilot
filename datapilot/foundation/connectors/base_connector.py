"""Base datastore connector class."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, List, Dict
import pandas as pd
import time
import re
import json

from config.settings import settings
from exceptions import ValidationError

@dataclass
class QueryResult:
    """Structure for a unified query response."""
    data: pd.DataFrame
    columns: List[str]
    row_count: int
    execution_time_ms: float
    truncated: bool
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Serializable representation."""
        return {
            "columns": self.columns,
            "data": self.data.to_dict(orient="records") if not self.data.empty else [],
            "row_count": self.row_count,
            "execution_time_ms": self.execution_time_ms,
            "truncated": self.truncated,
            "error": self.error
        }
        
    def to_json(self) -> str:
        """JSON string."""
        return json.dumps(self.to_dict(), default=str)
        
    def is_empty(self) -> bool:
        """Returns True if there is no data."""
        return self.data.empty

class DataConnector(ABC):
    """Abstract base class for all data connectors."""
    
    @property
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if the connector is connected."""
        pass
        
    @property
    @abstractmethod
    def connector_type(self) -> str:
        """String representation of the connector type."""
        pass
        
    @abstractmethod
    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute a query and return a pandas DataFrame.
        Must enforce read-only and row limitations.
        """
        pass
        
    @abstractmethod
    def get_schema(self) -> Dict[str, Dict[str, List[Dict[str, str]]]]:
        """
        Returns {"table_name": {"columns": [{"name": str, "type": str}]}}
        """
        pass
        
    @abstractmethod
    def get_tables(self) -> List[str]:
        """Returns list of available table names."""
        pass
        
    @abstractmethod
    def get_row_count(self, table: str) -> int:
        """Returns the total number of rows in the table."""
        pass
        
    @abstractmethod
    def get_sample(self, table: str, n: int = 10) -> pd.DataFrame:
        """Returns n sample rows from the table."""
        pass
        
    @abstractmethod
    def test_connection(self) -> bool:
        """Validates the connection is alive."""
        pass

    def sanitize_query(self, query: str) -> str:
        """
        Strip comments, normalize whitespace, basic injection prevention.
        """
        if not query:
            return ""
        
        # Remove SQL block comments
        query = re.sub(r'/\*.*?\*/', ' ', query, flags=re.DOTALL)
        # Remove SQL line comments
        query = re.sub(r'--.*$', ' ', query, flags=re.MULTILINE)
        
        # Normalize whitespace
        query = re.sub(r'\s+', ' ', query).strip()
        
        return query

    def validate_read_only(self, query: str) -> bool:
        """
        Returns True if query is SELECT only. Parse first keyword.
        """
        if not query:
            return True
        
        forbidden_keywords = r'\b(DROP|DELETE|INSERT|UPDATE|ALTER|CREATE|TRUNCATE|REPLACE|MERGE|GRANT|REVOKE)\b'
        
        if re.search(forbidden_keywords, query, re.IGNORECASE):
            return False
        return True

    def execute_safe(self, query: str) -> QueryResult:
        """
        Wraps execute_query with timing, error handling, row limiting.
        """
        start_time = time.time()
        
        try:
            sanitized = self.sanitize_query(query)
            
            if not self.validate_read_only(sanitized):
                raise ValidationError("Only read-only (SELECT) queries are allowed.")
                
            df = self.execute_query(sanitized)
            
            truncated = False
            max_limit = settings.MAX_QUERY_ROWS
            if len(df) > max_limit:
                df = df.head(max_limit)
                truncated = True
                
            execution_time = (time.time() - start_time) * 1000
            
            return QueryResult(
                data=df,
                columns=list(df.columns),
                row_count=len(df),
                execution_time_ms=execution_time,
                truncated=truncated,
                error=None
            )
            
        except Exception as e:
            execution_time = (time.time() - start_time) * 1000
            return QueryResult(
                data=pd.DataFrame(),
                columns=[],
                row_count=0,
                execution_time_ms=execution_time,
                truncated=False,
                error=str(e)
            )
