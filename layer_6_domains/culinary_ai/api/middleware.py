"""
YES_CHEF API Middleware
Authentication, logging, and error handling.
"""

from fastapi import Request, HTTPException
from typing import Optional
import uuid
import time

# Simple token validation (replace with real auth in production)
VALID_TOKENS = {
    "dev_token_123": {"user_id": "dev_user", "role": "developer"},
    "chef_token_456": {"user_id": "chef_user", "role": "chef"},
}

async def auth_middleware(request: Request, authorization: Optional[str] = None):
    """
    Authenticate API requests.
    For development: simple token check.
    For production: replace with JWT/OAuth.
    """
    # Skip auth for health/docs endpoints
    if request.url.path in ["/health", "/", "/docs", "/redoc", "/openapi.json"]:
        return None
    
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    # Extract token from "Bearer <token>"
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format")
    
    token = authorization.replace("Bearer ", "")
    
    if token not in VALID_TOKENS:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    return VALID_TOKENS[token]


async def error_handler(request: Request, exc: Exception):
    """
    Global error handler for consistent error responses.
    """
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    
    if isinstance(exc, HTTPException):
        return {
            "error": exc.detail,
            "status_code": exc.status_code,
            "request_id": request_id
        }
    
    # Log error (in production, use proper logging)
    print(f"[ERROR] Request {request_id}: {str(exc)}")
    
    return {
        "error": "INTERNAL_SERVER_ERROR",
        "message": "An unexpected error occurred",
        "request_id": request_id
    }
