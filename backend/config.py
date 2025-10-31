"""
Configuration management for the application.
Loads environment variables and provides centralized configuration.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4")
    
    # Jina Embeddings Configuration
    jina_api_key: str = os.getenv("JINA_API_KEY", "")
    
    # Application Configuration
    app_env: str = os.getenv("APP_ENV", "development")
    debug: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    # Vector Database Configuration
    vector_db_type: str = os.getenv("VECTOR_DB_TYPE", "faiss")
    vector_db_path: str = os.getenv("VECTOR_DB_PATH", os.path.join(".", "vector_db"))
    
    # Optional: Google Search API
    google_search_api_key: Optional[str] = os.getenv("GOOGLE_SEARCH_API_KEY")
    google_search_engine_id: Optional[str] = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
    
    # Optional: ElevenLabs for TTS
    elevenlabs_api_key: Optional[str] = os.getenv("ELEVENLABS_API_KEY")
    
    # Database Configuration
    database_path: str = os.getenv("DATABASE_PATH", os.path.join(".", "database", "sessions.db"))
    
    # Upload Configuration
    upload_dir: str = os.path.join(".", "uploads")
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

# Validate critical settings (warn only, don't raise on import)
_validation_warnings = []
if not settings.openai_api_key or settings.openai_api_key == "your_openai_api_key_here":
    _validation_warnings.append("⚠️  OPENAI_API_KEY is not set or using placeholder. Please set it in .env file.")
if not settings.jina_api_key or settings.jina_api_key == "your_jina_api_key_here":
    _validation_warnings.append("⚠️  JINA_API_KEY is not set or using placeholder. Please set it in .env file.")

def validate_settings():
    """Validate settings and raise if critical keys are missing (called on startup)."""
    if _validation_warnings:
        print("\n".join(_validation_warnings))
        # Only raise if actually missing (not just placeholder)
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required. Please set it in .env file.")
        if not settings.jina_api_key:
            raise ValueError("JINA_API_KEY is required. Please set it in .env file.")

