# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - API Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
API Layer

This package provides:
- REST API endpoints
- Streaming responses
- Request/response models
- API middleware
"""

from .models import (
    ChatRequest as APIChatRequest,
    ChatResponse as APIChatResponse,
    StreamChunk as APIStreamChunk,
    ErrorResponse,
)
from .server import APIServer
from .handlers import ChatHandler, HealthHandler

__all__ = [
    # Models
    "APIChatRequest",
    "APIChatResponse",
    "APIStreamChunk",
    "ErrorResponse",
    # Server
    "APIServer",
    # Handlers
    "ChatHandler",
    "HealthHandler",
]
