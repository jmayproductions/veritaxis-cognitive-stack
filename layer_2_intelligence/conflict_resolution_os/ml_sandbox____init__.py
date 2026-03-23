"""
DecisionOS ML Sandbox Package
=============================

Sandboxed ML observation layer with strict containment.

This package provides a one-way membrane where ML can observe
decision artifacts but NEVER influence decisions.

Core Components:
    - ml_observer_models: Data models for ML outputs (all hypotheses)
    - sandbox_interface: Read-only boundary enforcement
    - ml_report_store: Immutable storage for ML outputs
    - hypothesis_registry: Lifecycle tracking for hypotheses

Design Principle:
    ML is a forensic analyst, not a decision-maker.
    All outputs are hypotheses requiring human review.

Author: DecisionOS ML Containment Team
Version: 1.0.0
"""

from .ml_observer_models import (
    # Enums
    AnalysisType,
    MLTrustLevel,
    OutputStatus,
    # Warnings
    MLWarnings,
    ML_WARNINGS,
    # Core models
    DataScope,
    ConfidenceBounds,
    KnownBlindspots,
    MLReport,
    Hypothesis,
    # Observations
    PatternObservation,
    AnomalyObservation,
    DriftObservation,
    CorrelationObservation,
    # Violations
    ContainmentViolationAttempt,
)

from .sandbox_interface import (
    # Enums
    ForbiddenOperation,
    DataAccessLevel,
    # Policy
    DataAccessPolicy,
    DEFAULT_ACCESS_POLICY,
    # Views
    AuditRecordView,
    OutcomeView,
    ConflictGraphView,
    PolicyVersionView,
    # Interfaces
    ReadOnlyDataProvider,
    ContainmentBoundary,
    DataScopeBuilder,
    # Mock
    MockReadOnlyDataProvider,
)

from .ml_report_store import (
    # Events
    StorageEventType,
    StorageEvent,
    # Results
    StorageResult,
    RetrievalResult,
    TrustElevationResult,
    # Query
    ReportQuery,
    # Store
    MLReportStore,
    InMemoryMLReportStore,
    ObservationStore,
)

from .hypothesis_registry import (
    # Status
    HypothesisStatus,
    ReviewOutcome,
    # Records
    HypothesisRecord,
    HypothesisConflict,
    # Events
    RegistryEventType,
    RegistryEvent,
    # Registry
    HypothesisRegistry,
    ReviewQueueManager,
)

__all__ = [
    # =========================================================================
    # ml_observer_models
    # =========================================================================
    "AnalysisType",
    "MLTrustLevel",
    "OutputStatus",
    "MLWarnings",
    "ML_WARNINGS",
    "DataScope",
    "ConfidenceBounds",
    "KnownBlindspots",
    "MLReport",
    "Hypothesis",
    "PatternObservation",
    "AnomalyObservation",
    "DriftObservation",
    "CorrelationObservation",
    "ContainmentViolationAttempt",
    # =========================================================================
    # sandbox_interface
    # =========================================================================
    "ForbiddenOperation",
    "DataAccessLevel",
    "DataAccessPolicy",
    "DEFAULT_ACCESS_POLICY",
    "AuditRecordView",
    "OutcomeView",
    "ConflictGraphView",
    "PolicyVersionView",
    "ReadOnlyDataProvider",
    "ContainmentBoundary",
    "DataScopeBuilder",
    "MockReadOnlyDataProvider",
    # =========================================================================
    # ml_report_store
    # =========================================================================
    "StorageEventType",
    "StorageEvent",
    "StorageResult",
    "RetrievalResult",
    "TrustElevationResult",
    "ReportQuery",
    "MLReportStore",
    "InMemoryMLReportStore",
    "ObservationStore",
    # =========================================================================
    # hypothesis_registry
    # =========================================================================
    "HypothesisStatus",
    "ReviewOutcome",
    "HypothesisRecord",
    "HypothesisConflict",
    "RegistryEventType",
    "RegistryEvent",
    "HypothesisRegistry",
    "ReviewQueueManager",
]
