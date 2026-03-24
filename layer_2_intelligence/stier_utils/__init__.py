# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Utils Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
Utility Functions and Helpers

This package provides:
- Deprecation utilities for migration
"""

from .deprecation import (
    deprecated_module,
    deprecated_class,
    deprecated_function,
    deprecated_argument,
    warn_deprecated,
)

__all__ = [
    "deprecated_module",
    "deprecated_class",
    "deprecated_function",
    "deprecated_argument",
    "warn_deprecated",
]
