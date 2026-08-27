"""Application settings using Pydantic BaseSettings."""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized configuration for DataPilot."""
    
    # LLM provider keys - set the one matching your chosen models
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    
    # Optional Data Connection
    DATABASE_URL: Optional[str] = None
    
    # Models
    REASONING_MODEL: str = "gpt-4o"
    FAST_MODEL: str = "gpt-4o-mini"
    CREATIVE_MODEL: str = "gpt-4o"
    
    # Embedding Configuration
    MEMORY_EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    OLLAMA_EMBEDDING_MODEL: str = "mxbai-embed-large"
    OLLAMA_API_BASE: str = "http://localhost:11434"
    
    # Temperatures
    REASONING_TEMPERATURE: float = 0.0
    FAST_TEMPERATURE: float = 0.0
    CREATIVE_TEMPERATURE: float = 0.3
    
    # Defaults
    CACHE_TTL_SECONDS: int = 3600
    SEMANTIC_SIMILARITY_THRESHOLD: float = 0.92
    MAX_QUERY_ROWS: int = 1000
    MAX_RETRIES: int = 2
    ENABLE_PRIVACY_GUARD: bool = True
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
