"""Meta-Cognition Auditor (MCA) v1.0 — Layer 1, M-185. Post-cycle reasoning audit."""
__version__ = "1.0.0"; __module__ = "meta_cognition"; __layer__ = 1

from .meta_cognition_engine import (
    MetaCognitionAuditor, create_meta_cognition_auditor,
    BlindSpotDetector, ReasoningTraceAnalyzer,
    ConfidenceCalibrator, AssumptionAuditor, CognitiveBiasScanner,
    ReasoningTrace, ReasoningStep,
    MetaCognitionReport, TraceAnalysis, CalibrationResult,
    BlindSpot, AssumptionAudit, BiasDetection,
    ReasoningBias, BlindSpotType, ConfidenceDirection,
)
__all__ = [
    "MetaCognitionAuditor", "create_meta_cognition_auditor",
    "BlindSpotDetector", "ReasoningTraceAnalyzer",
    "ConfidenceCalibrator", "AssumptionAuditor", "CognitiveBiasScanner",
    "ReasoningTrace", "ReasoningStep",
    "MetaCognitionReport", "TraceAnalysis", "CalibrationResult",
    "BlindSpot", "AssumptionAudit", "BiasDetection",
    "ReasoningBias", "BlindSpotType", "ConfidenceDirection",
]
