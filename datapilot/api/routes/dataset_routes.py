"""POST /dataset/upload, POST /dataset/connect"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
import shutil
import os
import tempfile

from foundation.connectors.connector_factory import ConnectorFactory
from foundation.semantic_layer.auto_profiler import AutoProfiler
from foundation.semantic_layer.context import get_semantic_context

router = APIRouter()

class DBConnectionRequest(BaseModel):
    connection_string: str

@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...), table_name: str = Form("dataset")):
    """
    Receives a CSV file, stores it locally, mounts it into DuckDB natively,
    profiles the dataset, and binds the semantic context mapping globally.
    """
    try:
        _, ext = os.path.splitext(file.filename)
        fd, path = tempfile.mkstemp(suffix=ext or ".csv")
        with os.fdopen(fd, 'wb') as f:
            shutil.copyfileobj(file.file, f)
            
        factory = ConnectorFactory.get_instance()
        connector = factory.create_from_file(path, table_name)
        
        profiler = AutoProfiler()
        profile = profiler.profile(connector, table_name)
        
        get_semantic_context().set_context(profile)
        
        return {
            "status": "success",
            "message": "Dataset uploaded, linked and profiled successfully.",
            "profile_quality": profile.data_quality_score,
            "columns_detected": len(profile.columns),
            "metrics_detected": len(profile.metrics)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/connect")
async def connect_database(request: DBConnectionRequest):
    """
    Receives a direct SQL connection string, executes binding schemas,
    and maps the semantic context globally safely.
    """
    try:
        factory = ConnectorFactory.get_instance()
        connector = factory.create_from_database(request.connection_string)
        
        table_name = "default"
        if hasattr(connector, 'inspector'):
            tables = connector.inspector.get_table_names()
            if tables:
                table_name = tables[0]
                
        profiler = AutoProfiler()
        profile = profiler.profile(connector, table_name)
        get_semantic_context().set_context(profile)
        
        return {
            "status": "success",
            "message": "Database bonded natively.",
            "columns": len(profile.columns)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
