"""
Blender Agent REST API
======================

FastAPI-based REST API for Blender Agent orchestration.
"""

from .server import app, create_app

__all__ = ["app", "create_app"]
