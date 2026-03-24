"""
Forensic Validation & Verification Module

Runtime validation, self-correction, and forensic-grade verification.
"""

from .core import (
    ForensicValidationModule,
    ValidationRule,
    ValidationResult,
    ValidationType,
    ValidationSeverity,
    VerificationReport
)

from .document_grading import (
    DocumentGrader,
    GradingCriteria,
    RelevanceScore,
    QualityMetrics,
    GradingResult,
    DocumentValidator
)

from .hallucination_detection import (
    HallucinationDetector,
    HallucinationType,
    DetectionMethod,
    GroundingCheck,
    FactualityVerifier,
    ClaimValidator
)

from .self_correction import (
    SelfCorrectionEngine,
    CorrectionStrategy,
    FeedbackLoop,
    ErrorHandler,
    RetryPolicy,
    CorrectionResult
)

__all__ = [
    # Core
    'ForensicValidationModule',
    'ValidationRule',
    'ValidationResult',
    'ValidationType',
    'ValidationSeverity',
    'VerificationReport',
    # Document Grading
    'DocumentGrader',
    'GradingCriteria',
    'RelevanceScore',
    'QualityMetrics',
    'GradingResult',
    'DocumentValidator',
    # Hallucination Detection
    'HallucinationDetector',
    'HallucinationType',
    'DetectionMethod',
    'GroundingCheck',
    'FactualityVerifier',
    'ClaimValidator',
    # Self-Correction
    'SelfCorrectionEngine',
    'CorrectionStrategy',
    'FeedbackLoop',
    'ErrorHandler',
    'RetryPolicy',
    'CorrectionResult'
]
