"""
Narrative Truth Scoring System (NTS) v1.0
Layer 2 Intelligence — Stack AB
Spec: MODULE_REGISTRY.md M-180, veritlogicaddon1.md
"""
__version__ = "1.0.0"; __module__ = "narrative_truth"; __layer__ = 2

from .narrative_truth_engine import (
    NarrativeTruthSystem, create_narrative_truth_system,
    NPRSSystem, GaslightIndex, PolitigonDriftTracker,
    TruthAxisAugmentationEngine, MultiSourceValidator,
    AlgorithmicBiasMitigator, AdversarialResilienceEngine,
    NPRSInput, NPRSResult,
    GaslightIndicator, GaslightIndexResult,
    DriftPoint, DriftTrack,
    ClaimEvaluation, TruthConfidence,
    PlatformBiasReport, ResilienceReport,
    NarrativeRiskComposite,
    NarrativeRisk, SourceTier, DriftDirection,
    CombinedReportRenderer,
)

__all__ = [
    "NarrativeTruthSystem", "create_narrative_truth_system",
    "NPRSSystem", "GaslightIndex", "PolitigonDriftTracker",
    "TruthAxisAugmentationEngine", "MultiSourceValidator",
    "AlgorithmicBiasMitigator", "AdversarialResilienceEngine",
    "NPRSInput", "NPRSResult",
    "GaslightIndicator", "GaslightIndexResult",
    "DriftPoint", "DriftTrack",
    "ClaimEvaluation", "TruthConfidence",
    "PlatformBiasReport", "ResilienceReport",
    "NarrativeRiskComposite",
    "NarrativeRisk", "SourceTier", "DriftDirection",
    "CombinedReportRenderer",
]
