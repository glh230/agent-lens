"""
Simple API-key authentication middleware.
Set API_KEY in environment (or .env). In development, defaults to "dev-key".
For production, use a strong random key.
"""

import os
import logging
from fastapi import Header, HTTPException, status

logger = logging.getLogger(__name__)

_API_KEY = os.getenv("API_KEY", "dev-key")


def verify_api_key(x_api_key: str = Header(default=None)):
    """
    FastAPI dependency: validates the X-Api-Key header.
    Returns None on success; raises 401 on failure.
    """
    # Allow missing key in dev mode so browser dev tools work without headers
    if _API_KEY == "dev-key":
        return None  # open in dev mode
    if x_api_key != _API_KEY:
        logger.warning("Invalid API key attempt")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    return None
