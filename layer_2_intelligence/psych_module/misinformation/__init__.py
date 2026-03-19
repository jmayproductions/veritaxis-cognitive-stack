"""
Misinformation module for PSYCH_MODULE.

Tools for analyzing, tracking, and countering misinformation.
"""

from .indices import (
    MisinformationType,
    ViralityStage,
    MisinformationClaim,
    DebunkingEffort,
    FactCheckingEffectivenessIndex,
    DebunkingReachRatio,
    MisinformationSpreadIndex,
    CorrectionAcceptanceRate,
    AudienceTrustIndex,
    BehavioralConsistencyIndex,
)

from .debunking import (
    DebunkingStrategy,
    CorrectionTiming,
    DebunkingTemplate,
    TruthSandwich,
    InoculationTheory,
    NarrativeReplacement,
    EmpathyFirstCorrection,
    DebunkingStrategySelector,
)

from .viral_dynamics import (
    ContentType,
    EmotionalValence,
    ViralContent,
    ViralityPredictor,
    CascadeSimulator,
    EchoChamberDynamics,
    SocialProofCascade,
)

__all__ = [
    # Indices
    "MisinformationType",
    "ViralityStage",
    "MisinformationClaim",
    "DebunkingEffort",
    "FactCheckingEffectivenessIndex",
    "DebunkingReachRatio",
    "MisinformationSpreadIndex",
    "CorrectionAcceptanceRate",
    "AudienceTrustIndex",
    "BehavioralConsistencyIndex",
    
    # Debunking
    "DebunkingStrategy",
    "CorrectionTiming",
    "DebunkingTemplate",
    "TruthSandwich",
    "InoculationTheory",
    "NarrativeReplacement",
    "EmpathyFirstCorrection",
    "DebunkingStrategySelector",
    
    # Viral Dynamics
    "ContentType",
    "EmotionalValence",
    "ViralContent",
    "ViralityPredictor",
    "CascadeSimulator",
    "EchoChamberDynamics",
    "SocialProofCascade",
]
