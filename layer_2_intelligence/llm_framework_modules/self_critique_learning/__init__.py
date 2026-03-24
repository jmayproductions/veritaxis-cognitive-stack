"""
Self-Critique & Learning Loop (SCLL) Framework
Version 1.0.0

Production-grade self-critique and controlled learning for LLM agents.

Key Principles:
- Critique is separate from execution
- Confidence is an output, not a feeling
- "Wrong" must be categorized
- Learning proposals ≠ learning actions
- Everything is auditable

Modules:
- critique_engine: Critique triggers and evaluation
- error_classifier: Error detection and classification
- confidence_calibrator: Confidence score calibration
- learning_proposals: Learning candidate generation
- learning_gates: Approval and promotion pipeline
- drift_detector: Performance drift detection
- audit_logger: Comprehensive audit logging
"""

from .critique_engine import (
    CritiqueEngine,
    CritiqueResult,
    TriggerCondition,
    TriggerType,
    ExecutionMode,
    EvaluationAxis,
    EvaluationAxisSpec,
    ScoreType,
    create_automatic_trigger,
    create_low_confidence_trigger,
    create_disagreement_trigger,
    create_external_trigger,
)

from .error_classifier import (
    ErrorClassifier,
    ErrorInstance,
    ErrorType,
    Severity,
    ImmediateResponse,
    ErrorPattern,
)

from .confidence_calibrator import (
    ConfidenceCalibrator,
    ConfidenceAssessment,
    ConfidenceInput,
    ConfidenceSignal,
    CalibrationRule,
    CalibrationDirection,
)

from .learning_proposals import (
    LearningProposalGenerator,
    LearningProposal,
    LearningType,
    RiskLevel,
    BenefitCategory,
    RiskAssessment,
    BenefitEstimate,
    ProhibitedChange,
)

from .learning_gates import (
    LearningGates,
    LearningLifecycle,
    LearningStage,
    ApprovalAuthority,
    DeploymentStrategy,
    Approval,
    TestResult,
    DeploymentRecord,
    RollbackRecord,
    StageRequirement,
)

from .drift_detector import (
    DriftDetector,
    DriftDetection,
    DriftSignal,
    DriftSeverity,
    DriftAction,
    DriftThreshold,
    MetricSnapshot,
)

from .audit_logger import (
    AuditLogger,
    AuditLogEntry,
    LogLevel,
    EventCategory,
    RetentionPolicy,
)

__version__ = "1.0.0"
__author__ = "SCLL Framework Team"

__all__ = [
    # Critique Engine
    "CritiqueEngine",
    "CritiqueResult",
    "TriggerCondition",
    "TriggerType",
    "ExecutionMode",
    "EvaluationAxis",
    "EvaluationAxisSpec",
    "ScoreType",
    "create_automatic_trigger",
    "create_low_confidence_trigger",
    "create_disagreement_trigger",
    "create_external_trigger",
    
    # Error Classifier
    "ErrorClassifier",
    "ErrorInstance",
    "ErrorType",
    "Severity",
    "ImmediateResponse",
    "ErrorPattern",
    
    # Confidence Calibrator
    "ConfidenceCalibrator",
    "ConfidenceAssessment",
    "ConfidenceInput",
    "ConfidenceSignal",
    "CalibrationRule",
    "CalibrationDirection",
    
    # Learning Proposals
    "LearningProposalGenerator",
    "LearningProposal",
    "LearningType",
    "RiskLevel",
    "BenefitCategory",
    "RiskAssessment",
    "BenefitEstimate",
    "ProhibitedChange",
    
    # Learning Gates
    "LearningGates",
    "LearningLifecycle",
    "LearningStage",
    "ApprovalAuthority",
    "DeploymentStrategy",
    "Approval",
    "TestResult",
    "DeploymentRecord",
    "RollbackRecord",
    "StageRequirement",
    
    # Drift Detector
    "DriftDetector",
    "DriftDetection",
    "DriftSignal",
    "DriftSeverity",
    "DriftAction",
    "DriftThreshold",
    "MetricSnapshot",
    
    # Audit Logger
    "AuditLogger",
    "AuditLogEntry",
    "LogLevel",
    "EventCategory",
    "RetentionPolicy",
]
