"""
MaySkull Routing Module
=======================

Advanced routing strategies including cost optimization, A/B testing,
canary deployments, and quality-based routing.

Usage:
    from mayskull.routing import get_router, AdvancedRouter, RoutingStrategy
"""

from .advanced_strategies import (
    AdvancedRouter,
    ModelEndpoint,
    RoutingStrategy,
    ABTestConfig,
    CanaryConfig,
    get_router,
)

__all__ = [
    "AdvancedRouter",
    "ModelEndpoint",
    "RoutingStrategy",
    "ABTestConfig",
    "CanaryConfig",
    "get_router",
]
