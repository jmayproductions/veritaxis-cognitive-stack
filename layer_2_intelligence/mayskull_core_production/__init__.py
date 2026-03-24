"""
MaySkull AI OS
==============

The Unified AI Operating System (formerly mayskull).

This package consolidates the Core Logic, Integration Layer, and Distribution
Utilities into a single, production-ready namespace.

**Quick Import Examples:**
```python
# Security
from mayskull.security import SecretsManager, VaultBackend

# Caching
from mayskull.caching import get_cache, AdvancedCacheManager

# Routing
from mayskull.routing import get_router, RoutingStrategy

# Performance
from mayskull.performance import get_profiler, profile

# Deployment
from mayskull.deployment import RollbackManager, get_region_manager

# Observability
from mayskull.observability import get_tracer, SpanKind

# Compliance
from mayskull.compliance import ComplianceVerifier

# Governance
from mayskull.governance import DataRetentionEngine
```

Current Status: PRODUCTION READY v1.0.0
"""

__version__ = "1.0.0"
__author__ = "MaySkull Architecture Team"
__license__ = "MIT"

# Standard Library Exports
import sys
import os

# Lazy imports - sub-modules loaded on demand to avoid circular imports
# from . import core
# from . import integration
# from . import common

# Convenience exports for common use cases
from .common.config import config

# Module-level getters for lazy loading
def get_cache():
    """Get global cache manager."""
    from .caching import get_cache as _get_cache
    return _get_cache()

def get_router():
    """Get global router instance."""
    from .routing import get_router as _get_router
    return _get_router()

def get_tracer():
    """Get global tracer instance."""
    from .observability import get_tracer as _get_tracer
    return _get_tracer()

def get_profiler():
    """Get global profiler instance."""
    from .performance import get_profiler as _get_profiler
    return _get_profiler()

def get_region_manager():
    """Get global region manager."""
    from .deployment import get_region_manager as _get_region_manager
    return _get_region_manager()

def get_sdk():
    """Get the MaySkull SDK instance for plugin development."""
    from .sdk import get_sdk as _get_sdk
    return _get_sdk()

__all__ = [
    "__version__",
    "__author__",
    "__license__",
    "config",
    # Convenience getters
    "get_cache",
    "get_router",
    "get_tracer",
    "get_profiler",
    "get_region_manager",
    "get_sdk",
]
