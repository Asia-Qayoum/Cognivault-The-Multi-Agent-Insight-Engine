"""
Utility functions for the application.
"""

import os
import logging
from typing import Optional
from pathlib import Path


def setup_logging(log_level: str = "INFO"):
    """
    Setup logging configuration.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('app.log'),
            logging.StreamHandler()
        ]
    )


def validate_api_keys() -> dict:
    """
    Validate that required API keys are set.
    
    Returns:
        Dictionary with validation results
    """
    from backend.config import settings
    
    results = {
        'openai': bool(settings.openai_api_key),
        'jina': bool(settings.jina_api_key),
        'all_valid': False
    }
    
    results['all_valid'] = results['openai'] and results['jina']
    
    return results


def ensure_directories():
    """Ensure all required directories exist."""
    from backend.config import settings
    
    directories = [
        settings.upload_dir,
        settings.vector_db_path,
        Path(settings.database_path).parent,
        Path("./database/memories")
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)


def format_error_message(error: Exception, context: Optional[str] = None) -> str:
    """
    Format error message for user display.
    
    Args:
        error: Exception object
        context: Additional context string
        
    Returns:
        Formatted error message
    """
    message = str(error)
    if context:
        message = f"{context}: {message}"
    return message

