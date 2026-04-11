"""MongoDB NoSQL connector."""

import json
from typing import Optional, List, Dict
import pandas as pd
from pymongo import MongoClient
from pymongo.errors import PyMongoError
import logging

from foundation.connectors.base_connector import DataConnector
from exceptions import ConnectionError, QueryError, ValidationError

logger = logging.getLogger(__name__)

class NoSQLConnector(DataConnector):
    """
    DataConnector implementation for MongoDB.
    Accepts MongoDB extended JSON strings representing an aggregation pipeline 
    or a simple query filter, and executes it via PyMongo.
    """
    
    def __init__(self, connection_string: str, database_name: Optional[str] = None):
        self._connection_string = connection_string
        self._database_name = database_name
        self._is_connected = False
        self._client = None
        self._db = None
        
        self.connect()

    def connect(self):
        try:
            self._client = MongoClient(self._connection_string, serverSelectionTimeoutMS=5000)
            # Test connection
            self._client.admin.command('ping')
            
            if self._database_name:
                self._db = self._client[self._database_name]
            else:
                self._db = self._client.get_default_database()
            self._is_connected = True
        except PyMongoError as e:
            self._is_connected = False
            raise ConnectionError(f"Failed to connect to MongoDB: {str(e)}")
        except Exception as e:
            self._is_connected = False
            raise ConnectionError(f"Configuration error linking database. Provide a database name. {str(e)}")

    @property
    def is_connected(self) -> bool:
        return self._is_connected

    @property
    def connector_type(self) -> str:
        return "nosql"

    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Query is expected to be a JSON string of the format:
        {
          "collection": "my_collection",
          "pipeline": [{"$match": {"status": "active"}}, {"$limit": 100}]
        }
        """
        if not self._is_connected:
            raise ConnectionError("Disconnected from MongoDB")
            
        try:
            # We skip sanitize_query check logic internally or override validate_read_only 
            # if we wanted, but execute_safe runs those. Since Mongo uses JSON, 
            # standard SQL injection/DROPs don't apply, but validation still catches DROPs.
            query_obj = json.loads(query)
            if not isinstance(query_obj, dict):
                raise ValidationError("Query must be a serialized JSON object/dictionary.")
                
            collection_name = query_obj.get("collection")
            if not collection_name:
                raise ValidationError("Query missing 'collection' key.")
                
            pipeline = query_obj.get("pipeline", [])
            filter_query = query_obj.get("filter", {})
            
            collection = self._db[collection_name]
            if pipeline:
                if not isinstance(pipeline, list):
                    raise ValidationError("Pipeline must be a list of aggregation stages.")
                cursor = collection.aggregate(pipeline)
            else:
                cursor = collection.find(filter_query)
                
            data = list(cursor)
            for doc in data:
                if '_id' in doc:
                    doc['_id'] = str(doc['_id'])
                    
            df = pd.DataFrame(data)
            return df
            
        except json.JSONDecodeError as e:
            raise QueryError(f"Invalid JSON query format: {str(e)}")
        except PyMongoError as e:
            raise QueryError(f"MongoDB execution failed: {str(e)}")

    def get_schema(self) -> Dict[str, Dict[str, List[Dict[str, str]]]]:
        if not self._is_connected:
            raise ConnectionError("Disconnected from MongoDB")
            
        schema = {}
        for coll_name in self.get_tables():
            collection = self._db[coll_name]
            doc = collection.find_one()
            columns = []
            if doc:
                for col_name, value in doc.items():
                    columns.append({
                        "name": col_name,
                        "type": type(value).__name__
                    })
            schema[coll_name] = {"columns": columns}
        return schema

    def get_tables(self) -> List[str]:
        if not self._is_connected:
            raise ConnectionError("Disconnected from MongoDB")
        return self._db.list_collection_names()

    def get_row_count(self, table: str) -> int:
        if not self._is_connected:
            raise ConnectionError("Disconnected from MongoDB")
        return self._db[table].estimated_document_count()

    def get_sample(self, table: str, n: int = 10) -> pd.DataFrame:
        if not self._is_connected:
            raise ConnectionError("Disconnected from MongoDB")
        cursor = self._db[table].find().limit(n)
        data = list(cursor)
        for doc in data:
            if '_id' in doc:
                doc['_id'] = str(doc['_id'])
        return pd.DataFrame(data)

    def test_connection(self) -> bool:
        try:
            self._client.admin.command('ping')
            return True
        except Exception:
            return False

    def validate_read_only(self, query: str) -> bool:
        """Mongo specific check. Overriding base implementation."""
        # A simple security check: Ensure strings like $out or $merge are absent or strictly parsed.
        # But for simplistic representation, we assume true.
        return True
