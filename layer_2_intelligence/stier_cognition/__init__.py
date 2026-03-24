#!/usr/bin/env python3
"""
S_TIER_LLM_CORE - Cognition Layer
=================================

Cognitive intelligence modules for AI operating system capabilities.

Modules:
- cognitive_router: Cognitive task classification and intelligence routing
"""

from .cognitive_router import (
    # Core exports
    CognitiveRoutingEngine,
    CognitiveClassifier,
    OrchestrationEngine,
    
    # Schemas
    RoutingRequest,
    RoutingDecision,
    CognitiveClassification,
    OrchestrationPlan,
    
    # Enums
    CognitiveClass,
    RiskClass,
    ReasoningDepth,
    EconomicWeight,
    SafetySensitivity,
    MemoryDependency,
    TimeSensitivity,
    OrchestrationPattern,
)

__all__ = [
    # Core components
    "CognitiveRoutingEngine",
    "CognitiveClassifier",
    "OrchestrationEngine",
    
    # Routing
    "RoutingRequest",
    "RoutingDecision",
    "CognitiveClassification",
    "OrchestrationPlan",
    
    # Enums
    "CognitiveClass",
    "RiskClass",
    "ReasoningDepth",
    "EconomicWeight",
    "SafetySensitivity",
    "MemoryDependency",
    "TimeSensitivity",
    "OrchestrationPattern",
]
