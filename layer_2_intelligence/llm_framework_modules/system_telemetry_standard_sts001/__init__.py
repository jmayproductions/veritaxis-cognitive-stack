"""
System Telemetry Standard (STS-001)
Python Implementation v1.0.0

Universal telemetry schema for distributed systems, APIs, LLM agents, and AI workflows.

Key Features:
- Backend-agnostic JSON schema
- AI-native with LLM/agent support
- Workflow-aware decision path tracking
- Human-centric explainability
- Reliability quantification

Quick Start:
    from sts001 import EventBuilder, EventType, Latency, UserImpact, ImpactSeverity
    from sts001 import QuickPath, create_console_emitter
    
    # Create emitter
    emitter = create_console_emitter()
    
    # Build decision path
    path = QuickPath.simple_classification(
        input_data="user query",
        classification="data_retrieval",
        confidence=0.92
    )
    
    # Build and emit event
    event = EventBuilder(EventType.API_REQUEST) \\
        .with_confidence(0.92) \\
        .with_decision_path(path.to_dict()) \\
        .with_latency(Latency(total_ms=125.5)) \\
        .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \\
        .build()
    
    emitter.emit(event)
"""

__version__ = "1.0.0"
__author__ = "STS-001 Contributors"
__license__ = "MIT"

# Core event building
from .event_builder import (
    EventType,
    ErrorClass,
    ImpactSeverity,
    BusinessImpact,
    Latency,
    UserImpact,
    Context,
    Metadata,
    Payload,
    TelemetryEvent,
    EventBuilder,
)

# Decision path tracking
from .decision_path import (
    ExecutionMode,
    StepType,
    UncertaintyType,
    BranchType,
    SelectionMethod,
    ConfidenceFactorType,
    ConfidenceFactor,
    DataReference,
    Uncertainty,
    Branch,
    Branching,
    ModelInfo,
    DecisionStep,
    DecisionPath,
    DecisionPathBuilder,
    QuickPath,
)

# Validation
from .validator import (
    ValidationError,
    ValidationResult,
    STSValidator,
    validate_event_json,
)

# Event emission
from .emitter import (
    EventBackend,
    ConsoleBackend,
    FileBackend,
    CallbackBackend,
    HTTPBackend,
    EventEmitter,
    AsyncEventEmitter,
    BatchCollector,
    MultiBackendEmitter,
    create_console_emitter,
    create_file_emitter,
    create_http_emitter,
    create_multi_emitter,
)

# Integration utilities
from .integrations import (
    TelemetryContext,
    TelemetryHelper,
    telemetry,
    track_api_request,
    track_workflow,
)

__all__ = [
    # Version
    "__version__",
    
    # Event Types & Enums
    "EventType",
    "ErrorClass",
    "ImpactSeverity",
    "BusinessImpact",
    "ExecutionMode",
    "StepType",
    "UncertaintyType",
    "BranchType",
    "SelectionMethod",
    "ConfidenceFactorType",
    
    # Core Data Classes
    "Latency",
    "UserImpact",
    "Context",
    "Metadata",
    "Payload",
    "ConfidenceFactor",
    "DataReference",
    "Uncertainty",
    "Branch",
    "Branching",
    "ModelInfo",
    "DecisionStep",
    
    # Event Building
    "TelemetryEvent",
    "EventBuilder",
    "DecisionPath",
    "DecisionPathBuilder",
    "QuickPath",
    
    # Validation
    "ValidationError",
    "ValidationResult",
    "STSValidator",
    "validate_event_json",
    
    # Emission
    "EventBackend",
    "ConsoleBackend",
    "FileBackend",
    "CallbackBackend",
    "HTTPBackend",
    "EventEmitter",
    "AsyncEventEmitter",
    "BatchCollector",
    "MultiBackendEmitter",
    "create_console_emitter",
    "create_file_emitter",
    "create_http_emitter",
    "create_multi_emitter",
    
    # Integration Utilities
    "TelemetryContext",
    "TelemetryHelper",
    "telemetry",
    "track_api_request",
    "track_workflow",
]
