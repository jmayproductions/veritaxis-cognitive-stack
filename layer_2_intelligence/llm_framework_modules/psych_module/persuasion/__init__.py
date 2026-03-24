"""
Persuasion module for PSYCH_MODULE.

Dark psychology tactics, manipulation detection, resistance training, and
Cialdini's 7 Principles of Influence.
"""

from .tactics import (
    TacticCategory,
    ManipulationSeverity,
    PersuasionTactic,
    ManipulationDetection,
    PERSUASION_TACTICS,
    FearAppeal,
    GuiltAppeal,
    ConfidenceMultiplier,
    FramingEffect,
    ManipulationDetector,
    PersuasionResistanceTrainer,
)

from .conditioning import (
    ReinforcementSchedule,
    ReinforcementType,
    ReinforcementEvent,
    IntermittentReinforcement,
    VariableRatioSchedule,
    ConditioningModel,
    TraumaticConditioning,
)

from .cialdini_influence import (
    InfluencePrinciple,
    InfluenceEvent,
    ReciprocityEngine,
    ScarcityEngine,
    AuthorityEngine,
    CommitmentConsistencyEngine,
    LikingEngine,
    SocialProofEngine,
    UnityEngine,
    CialdiniInfluenceOrchestrator,
)

__all__ = [
    # Tactics
    "TacticCategory",
    "ManipulationSeverity",
    "PersuasionTactic",
    "ManipulationDetection",
    "PERSUASION_TACTICS",
    "FearAppeal",
    "GuiltAppeal",
    "ConfidenceMultiplier",
    "FramingEffect",
    "ManipulationDetector",
    "PersuasionResistanceTrainer",
    
    # Conditioning
    "ReinforcementSchedule",
    "ReinforcementType",
    "ReinforcementEvent",
    "IntermittentReinforcement",
    "VariableRatioSchedule",
    "ConditioningModel",
    "TraumaticConditioning",
    
    # Cialdini Influence Principles
    "InfluencePrinciple",
    "InfluenceEvent",
    "ReciprocityEngine",
    "ScarcityEngine",
    "AuthorityEngine",
    "CommitmentConsistencyEngine",
    "LikingEngine",
    "SocialProofEngine",
    "UnityEngine",
    "CialdiniInfluenceOrchestrator",
]
