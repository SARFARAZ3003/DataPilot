"""FastAPI entry point."""
import os
import transformers
transformers.logging.set_verbosity_error()

from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(
    title="DataPilot API",
    description="Multi-AI Agent system allowing natural language queries over datasets",
    version="0.1.0"
)

@app.get("/health", summary="Health Check")
async def health_check():
    """
    Simple health check endpoint to verify the API is running.
    """
    return JSONResponse(content={"status": "healthy"})

from api.routes.query_routes import router as query_router
from api.routes.dataset_routes import router as dataset_router

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(query_router, prefix="/query", tags=["Query"])
app.include_router(dataset_router, prefix="/dataset", tags=["Dataset"])
if __name__ == "__main__":
    import uvicorn
    # Use the environment variable PORT if it exists, otherwise default to 10000
    port = int(os.environ.get("PORT", 10000))
    uvicorn.run("api.main:app", host="0.0.0.0", port=port, reload=True)