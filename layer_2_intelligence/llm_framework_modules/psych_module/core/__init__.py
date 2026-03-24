"""
Core module for PSYCH_MODULE.

Provides base classes, schemas, and metrics for psychological analysis.
"""

from .base import (
    AnalysisDomain,
    RiskLevel,
    AnalysisResult,
    PsychOutput,
    PsychModel,
    CompositeModel,
)

from .schemas import (
    EmotionCategory,
    BiasCategory,
    IdentityType,
    BehaviorCategory,
    EmotionState,
    BiasMatch,
    IdentityMarker,
    BehaviorPattern,
    RiskAssessment,
    NarrativeFrame,
    TraumaIndicator,
    InfluenceVector,
)

from .metrics import (
    PsychMetrics,
    calculate_risk_score,
    calculate_resilience_index,
    calculate_belief_adoption_score,
    calculate_polarization_index,
    calculate_belief_entrenchment,
    calculate_anchoring_resistance,
    calculate_disruption_potential,
    calculate_emotional_trigger_weight,
    calculate_compound_effect,
)

__all__ = [
    # Base classes
    "AnalysisDomain",
    "RiskLevel",
    "AnalysisResult",
    "PsychOutput",
    "PsychModel",
    "CompositeModel",
    # Schemas
    "EmotionCategory",
    "BiasCategory",
    "IdentityType",
    "BehaviorCategory",
    "EmotionState",
    "BiasMatch",
    "IdentityMarker",
    "BehaviorPattern",
    "RiskAssessment",
    "NarrativeFrame",
    "TraumaIndicator",
    "InfluenceVector",
    # Metrics
    "PsychMetrics",
    "calculate_risk_score",
    "calculate_resilience_index",
    "calculate_belief_adoption_score",
    "calculate_polarization_index",
    "calculate_belief_entrenchment",
    "calculate_anchoring_resistance",
    "calculate_disruption_potential",
    "calculate_emotional_trigger_weight",
    "calculate_compound_effect",
]
