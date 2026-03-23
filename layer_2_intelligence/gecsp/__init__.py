"""
GECSP v1.0 — Global Event Cascade & Shock Propagation System
==============================================================
Models how macro-level events propagate through the global power network
using TPINS (network graph) + UNPS (country state) + six propagation algorithms.

Version: 1.0.0
"""

from .models import (
    # Enumerations
    EventType,
    DomainType,
    NodeStatus,
    # Helpers
    classify_status,
    # Core data types
    Event,
    ImpactState,
    CascadeEdge,
    CascadeResult,
)

from .engine import PropagationEngine

from .agents import (
    Scenario,
    EventIngestAgent,
    ExposureAgent,
    DependencyAgent,
    PropagationAgent,
    ImpactAgent,
    FragilityAgent,
    ScenarioAgent,
    InsightAgent,
)

__version__ = "1.0.0"

__all__ = [
    # Models
    "EventType",
    "DomainType",
    "NodeStatus",
    "classify_status",
    "Event",
    "ImpactState",
    "CascadeEdge",
    "CascadeResult",
    # Engine
    "PropagationEngine",
    # Agents + helpers
    "Scenario",
    "EventIngestAgent",
    "ExposureAgent",
    "DependencyAgent",
    "PropagationAgent",
    "ImpactAgent",
    "FragilityAgent",
    "ScenarioAgent",
    "InsightAgent",
]
