"""
DecisionOS ML Sandbox Module
============================

Sandboxed ML observation layer for analyzing decision artifacts.

CORE CONTAINMENT PRINCIPLES:
    1. ML has read-only access
    2. ML outputs are non-authoritative
    3. ML outputs are labeled as hypotheses
    4. ML outputs cannot be auto-applied
    5. ML outputs cannot modify weights, rules, or policies

ALLOWED ML FUNCTIONS:
    - Detect correlations in outcomes
    - Identify recurring conflict patterns
    - Flag anomalous resolutions
    - Surface statistical drift
    - Propose hypothetical strategies
    - Generate retrospective analyses

FORBIDDEN ML FUNCTIONS:
    - Recommend direct actions
    - Modify confidence scores
    - Influence escalation
    - Trigger learning hooks
    - Affect live resolution

Author: DecisionOS ML Sandbox Team
Schema Version: 1.0.0
"""

from .ml_observer_models import (
    # Schema version
    ML_SANDBOX_SCHEMA_VERSION,
    
    # Enums
    TrustLevel,
    AnalysisType,
    DataScope,
    
    # Warning constants
    CORRELATION_WARNING,
    UNCERTAINTY_WARNING,
    STANDARD_PROHIBITED_USES,
    
    # Core models
    ConfidenceBounds,
    BlindspotDeclaration,
    MLReportMetadata,
    MLReport,
    
    # Findings
    PatternFinding,
    AnomalyFinding,
    DriftFinding,
    Hypothesis,
    CorrelationFinding,
    RetrospectiveAnalysis,
    
    # Utilities
    create_report_id,
    create_hypothesis_id,
    create_default_blindspots,
)

from .sandbox_interface import (
    # Abstract interfaces
    ReadOnlyAuditSource,
    MLObserver,
    
    # Sandbox boundary
    ImmutableSnapshot,
    SandboxBoundary,
    
    # Observer implementations
    PatternDetector,
    AnomalyDetector,
    DriftDetector,
    HypothesisGenerator,
    
    # Testing
    MockAuditSource,
    
    # Factory
    create_sandbox_boundary,
)

from .ml_report_store import (
    # Index entry
    ReportIndexEntry,
    ReviewRecord,
    
    # Store
    MLReportStore,
    
    # Factory
    create_report_store,
)

from .hypothesis_registry import (
    # Status enum
    HypothesisStatus,
    
    # Records
    HypothesisRecord,
    HypothesisReviewEvent,
    
    # Registry
    HypothesisRegistry,
    
    # Factory
    create_hypothesis_registry,
)


__all__ = [
    # Schema version
    "ML_SANDBOX_SCHEMA_VERSION",
    
    # Enums
    "TrustLevel",
    "AnalysisType",
    "DataScope",
    "HypothesisStatus",
    
    # Warning constants
    "CORRELATION_WARNING",
    "UNCERTAINTY_WARNING",
    "STANDARD_PROHIBITED_USES",
    
    # Core models
    "ConfidenceBounds",
    "BlindspotDeclaration",
    "MLReportMetadata",
    "MLReport",
    
    # Findings
    "PatternFinding",
    "AnomalyFinding",
    "DriftFinding",
    "Hypothesis",
    "CorrelationFinding",
    "RetrospectiveAnalysis",
    
    # Abstract interfaces
    "ReadOnlyAuditSource",
    "MLObserver",
    
    # Sandbox boundary
    "ImmutableSnapshot",
    "SandboxBoundary",
    
    # Observer implementations
    "PatternDetector",
    "AnomalyDetector",
    "DriftDetector",
    "HypothesisGenerator",
    
    # Store types
    "ReportIndexEntry",
    "ReviewRecord",
    "MLReportStore",
    
    # Hypothesis types
    "HypothesisRecord",
    "HypothesisReviewEvent",
    "HypothesisRegistry",
    
    # Testing
    "MockAuditSource",
    
    # Factories
    "create_sandbox_boundary",
    "create_report_store",
    "create_hypothesis_registry",
    "create_report_id",
    "create_hypothesis_id",
    "create_default_blindspots",
]
