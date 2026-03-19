"""
Model Capability Registry
==========================

Formal registry of model constraints, capabilities, and routing metadata.
"""

from .capability_registry import (
    ModelCapability,
    LatencyTier,
    CostTier,
    ModelSpec,
    CapabilityRegistry,
    get_registry,
)

__all__ = [
    "ModelCapability",
    "LatencyTier",
    "CostTier",
    "ModelSpec",
    "CapabilityRegistry",
    "get_registry",
]
