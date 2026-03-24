"""
Learning Loop Integrations
===========================

Integration adapters for different systems.
"""

from .llm_integration import LLMIntegration
from .recommender_integration import RecommenderIntegration
from .content_integration import ContentIntegration

__all__ = [
    "LLMIntegration",
    "RecommenderIntegration",
    "ContentIntegration",
]
