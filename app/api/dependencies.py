"""
Shared FastAPI dependencies (validation helpers, etc.).
"""

from fastapi import HTTPException
from app.core.config import settings


def validate_backend_name(backend_name: str) -> str:
    """Raise 400 if the backend name is not supported."""
    if backend_name not in settings.supported_backends:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported backend: {backend_name}. "
            f"Supported: {settings.supported_backends}",
        )
    return backend_name
