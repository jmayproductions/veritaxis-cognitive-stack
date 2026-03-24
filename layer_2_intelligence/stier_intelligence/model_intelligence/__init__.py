# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Package Exports
# ═══════════════════════════════════════════════════════════════════════════════
# Unified exports for model intelligence system.
# ═══════════════════════════════════════════════════════════════════════════════

"""
ModelIntelligenceCore - Model Cognition and Intelligence Modeling

This module transforms LLM routing from simple API selection into
cognitive model intelligence. It treats models as cognitive entities
with multi-dimensional characteristics, not just API endpoints.

Core Philosophy:
    Models are not interchangeable APIs. Each model has:
    - Cognitive capabilities (reasoning, creativity, determinism)
    - Operational characteristics (latency, reliability, throughput)
    - Economic profile (cost structure, scalability)
    - Risk profile (hallucination, safety, compliance)
    - Task affinities (what they excel at)
    
    Selection should be intelligence-driven, not rule-based.

Key Components:
    - ModelRegistry: Central repository of model intelligence profiles
    - StaticProfiler: Builds profiles from known data
    - DynamicProfiler: Updates profiles from runtime observations
    - TaxonomyClassifier: Classifies models into cognitive/operational/economic tiers
    - ScoringEngine: Multi-dimensional scoring across quality/speed/cost/safety
    - TaskAffinityEngine: Semantic task-to-model mapping
    - IntelligentSelector: Semantic model selection (not rule-based routing)
    - CapabilityGraph: Relationship graph (upgrades, alternatives, complements)
    - CostModel: Economic modeling and forecasting
    - LatencyModel: Performance prediction
    - RiskModel: Risk assessment and mitigation

Usage:
    >>> from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ...     ModelRegistry,
    ...     StaticProfiler,
    ...     IntelligentSelector,
    ...     SelectionRequest,
    ...     TaskType,
    ... )
    >>> 
    >>> # Initialize registry
    >>> registry = ModelRegistry()
    >>> 
    >>> # Build profiles
    >>> profiler = StaticProfiler()
    >>> profile = profiler.build_profile("gpt-4o", "openai")
    >>> registry.register(profile)
    >>> 
    >>> # Select model intelligently
    >>> selector = IntelligentSelector(registry)
    >>> request = SelectionRequest(
    ...     task_type=TaskType.CODE_GENERATION,
    ...     weight_quality=0.4,
    ...     weight_speed=0.3,
    ...     weight_cost=0.2,
    ...     weight_safety=0.1,
    ... )
    >>> result = await selector.select(request)
    >>> print(f"Selected: {result.selected_model_id}")
    >>> print(f"Reasoning: {result.reasoning}")
"""

from .schemas import (
    # Enums
    CognitiveClass,
    OperationalClass,
    EconomicClass,
    TrustClass,
    LatencyClass,
    CostClass,
    RiskLevel,
    SpecializationDomain,
    TaskType,
    
    # Core structures
    ModelDimensions,
    ModelTaxonomy,
    ModelCapabilities,
    ModelRiskProfile,
    ModelEconomics,
    ModelLatencyProfile,
    TaskAffinityScore,
    ModelProfile,
    ObservedMetrics,
    
    # Selection structures
    SelectionRequest,
    SelectionResult,
    
    # Graph structures
    CapabilityEdge,
    CapabilityNode,
)

from .registry import ModelRegistry
from .profiler import StaticProfiler, DynamicProfiler
from .taxonomy import TaxonomyClassifier, TaxonomyQuery
from .scoring import ScoringEngine, ScoreNormalizer
from .task_affinity import TaskAffinityEngine
from .capability_graph import CapabilityGraph
from .cost_model import CostModel
from .latency_model import LatencyModel
from .risk_model import RiskModel
from .selector import IntelligentSelector

__version__ = "1.0.0"

__all__ = [
    # Enums
    "CognitiveClass",
    "OperationalClass",
    "EconomicClass",
    "TrustClass",
    "LatencyClass",
    "CostClass",
    "RiskLevel",
    "SpecializationDomain",
    "TaskType",
    
    # Core structures
    "ModelDimensions",
    "ModelTaxonomy",
    "ModelCapabilities",
    "ModelRiskProfile",
    "ModelEconomics",
    "ModelLatencyProfile",
    "TaskAffinityScore",
    "ModelProfile",
    "ObservedMetrics",
    
    # Selection structures
    "SelectionRequest",
    "SelectionResult",
    
    # Graph structures
    "CapabilityEdge",
    "CapabilityNode",
    
    # Core components
    "ModelRegistry",
    "StaticProfiler",
    "DynamicProfiler",
    "TaxonomyClassifier",
    "TaxonomyQuery",
    "ScoringEngine",
    "ScoreNormalizer",
    "TaskAffinityEngine",
    "CapabilityGraph",
    "CostModel",
    "LatencyModel",
    "RiskModel",
    "IntelligentSelector",
]
