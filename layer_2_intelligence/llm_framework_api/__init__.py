"""
API Module for LLM Framework
============================

Provides REST API endpoints for health checks and system monitoring.
"""

from .health_endpoints import (
    health_check,
    readiness_check,
    liveness_check,
    get_system_status,
    get_api_router,
)

__all__ = [
    'health_check',
    'readiness_check',
    'liveness_check',
    'get_system_status',
    'get_api_router',
]

__version__ = "1.0.0"
