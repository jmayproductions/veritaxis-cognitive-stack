"""
System Telemetry Standard (STS-001)
Event Builder

Core event construction with schema validation and defaults.
"""

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timezone
from enum import Enum
import json
import uuid


class EventType(Enum):
    """STS-001 Event Type Taxonomy."""
    # Decision Events
    DECISION_CLASSIFICATION = "decision.classification"
    DECISION_ROUTING = "decision.routing"
    DECISION_APPROVAL = "decision.approval"
    DECISION_ESCALATION = "decision.escalation"
    DECISION_RESOURCE_ALLOCATION = "decision.resource_allocation"
    
    # Inference Events
    INFERENCE_GENERATION = "inference.generation"
    INFERENCE_PREDICTION = "inference.prediction"
    INFERENCE_CLASSIFICATION = "inference.classification"
    INFERENCE_EMBEDDING = "inference.embedding"
    INFERENCE_REASONING = "inference.reasoning"
    
    # Validation Events
    VALIDATION_INPUT = "validation.input"
    VALIDATION_SCHEMA = "validation.schema"
    VALIDATION_BUSINESS_RULES = "validation.business_rules"
    VALIDATION_SECURITY = "validation.security"
    VALIDATION_DATA_QUALITY = "validation.data_quality"
    VALIDATION_QUALITY_DEGRADATION = "validation.quality_degradation"
    
    # Fallback Events
    FALLBACK_SERVICE = "fallback.service"
    FALLBACK_ALGORITHM = "fallback.algorithm"
    FALLBACK_DATA_SOURCE = "fallback.data_source"
    FALLBACK_CACHE = "fallback.cache"
    FALLBACK_DEFAULT = "fallback.default"
    
    # Failure Events
    FAILURE_TIMEOUT = "failure.timeout"
    FAILURE_RESOURCE = "failure.resource"
    FAILURE_DEPENDENCY = "failure.dependency"
    FAILURE_VALIDATION = "failure.validation"
    FAILURE_AUTHENTICATION = "failure.authentication"
    FAILURE_AUTHORIZATION = "failure.authorization"
    FAILURE_HARD = "failure.hard"
    FAILURE_SOFT = "failure.soft"
    
    # Override Events
    OVERRIDE_HUMAN = "override.human"
    OVERRIDE_ADMIN = "override.admin"
    OVERRIDE_EMERGENCY = "override.emergency"
    OVERRIDE_POLICY = "override.policy"
    OVERRIDE_ESCALATION = "override.escalation"
    
    # API Events
    API_REQUEST = "api.request"
    API_RESPONSE = "api.response"
    API_WEBHOOK = "api.webhook"
    
    # Workflow Events
    WORKFLOW_START = "workflow.start"
    WORKFLOW_STEP = "workflow.step"
    WORKFLOW_BRANCH = "workflow.branch"
    WORKFLOW_MERGE = "workflow.merge"
    WORKFLOW_COMPLETE = "workflow.complete"
    WORKFLOW_ABORT = "workflow.abort"
    WORKFLOW_DEGRADATION = "workflow.degradation"
    WORKFLOW_RECOVERY = "workflow.recovery"
    WORKFLOW_SELF_HEALING = "workflow.self_healing"
    
    # Data Events
    DATA_INGESTION = "data.ingestion"
    DATA_TRANSFORMATION = "data.transformation"
    DATA_VALIDATION = "data.validation"
    DATA_STORAGE = "data.storage"
    DATA_RETRIEVAL = "data.retrieval"


class ErrorClass(Enum):
    """Error classification taxonomy."""
    NONE = "none"
    TRANSIENT = "transient"
    PERMANENT = "permanent"
    CONFIGURATION = "configuration"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    DEPENDENCY_FAILURE = "dependency_failure"
    VALIDATION_ERROR = "validation_error"
    AUTHENTICATION_ERROR = "authentication_error"
    AUTHORIZATION_ERROR = "authorization_error"
    RATE_LIMIT = "rate_limit"
    UNKNOWN_ERROR = "unknown_error"


class ImpactSeverity(Enum):
    """User impact severity levels."""
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


class BusinessImpact(Enum):
    """Business impact categories."""
    NONE = "none"
    REVENUE_LOSS = "revenue_loss"
    DATA_LOSS = "data_loss"
    COMPLIANCE_VIOLATION = "compliance_violation"
    REPUTATION_DAMAGE = "reputation_damage"
    SERVICE_DEGRADATION = "service_degradation"


@dataclass
class Latency:
    """Performance latency metrics."""
    total_ms: float
    processing_ms: Optional[float] = None
    wait_ms: Optional[float] = None
    breakdown: Optional[Dict[str, float]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {"total_ms": self.total_ms}
        if self.processing_ms is not None:
            result["processing_ms"] = self.processing_ms
        if self.wait_ms is not None:
            result["wait_ms"] = self.wait_ms
        if self.breakdown:
            result["breakdown"] = self.breakdown
        return result


@dataclass
class UserImpact:
    """User impact assessment."""
    severity: ImpactSeverity
    affected_users: int
    business_impact: Optional[BusinessImpact] = None
    estimated_recovery_time_minutes: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "severity": self.severity.value,
            "affected_users": self.affected_users,
        }
        if self.business_impact:
            result["business_impact"] = self.business_impact.value
        if self.estimated_recovery_time_minutes is not None:
            result["estimated_recovery_time_minutes"] = self.estimated_recovery_time_minutes
        return result


@dataclass
class Context:
    """Event context for correlation."""
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    trace_id: Optional[str] = None
    span_id: Optional[str] = None
    parent_event_id: Optional[str] = None
    workflow_id: Optional[str] = None
    agent_id: Optional[str] = None
    environment: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary, omitting None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class Metadata:
    """System metadata."""
    source_system: Optional[str] = None
    source_version: Optional[str] = None
    tags: Optional[Dict[str, str]] = None
    custom_fields: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary, omitting None values."""
        result = {}
        if self.source_system:
            result["source_system"] = self.source_system
        if self.source_version:
            result["source_version"] = self.source_version
        if self.tags:
            result["tags"] = self.tags
        if self.custom_fields:
            result["custom_fields"] = self.custom_fields
        return result


@dataclass
class Payload:
    """Event-specific payload data."""
    input: Optional[Dict[str, Any]] = None
    output: Optional[Dict[str, Any]] = None
    error_details: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary, omitting None values."""
        result = {}
        if self.input is not None:
            result["input"] = self.input
        if self.output is not None:
            result["output"] = self.output
        if self.error_details is not None:
            result["error_details"] = self.error_details
        return result


class TelemetryEvent:
    """
    STS-001 Telemetry Event.
    
    Represents a complete, schema-compliant telemetry event.
    """
    
    def __init__(
        self,
        event_type: EventType,
        decision_path: Dict[str, Any],
        latency: Latency,
        confidence: float = 0.0,
        error_class: ErrorClass = ErrorClass.NONE,
        user_impact: Optional[UserImpact] = None,
        event_id: Optional[str] = None,
        timestamp: Optional[datetime] = None,
        context: Optional[Context] = None,
        metadata: Optional[Metadata] = None,
        payload: Optional[Payload] = None,
    ):
        """
        Initialize telemetry event.
        
        Args:
            event_type: Event classification
            decision_path: Decision chain (from DecisionPath)
            latency: Performance metrics
            confidence: System confidence (0.0-1.0)
            error_class: Error classification
            user_impact: Impact assessment
            event_id: Unique event ID (auto-generated if None)
            timestamp: Event timestamp (auto-generated if None)
            context: Contextual information
            metadata: System metadata
            payload: Event-specific data
        """
        self.sts_version = "1.0.0"
        self.timestamp = timestamp or datetime.now(timezone.utc)
        self.event_id = event_id or self._generate_event_id()
        self.event_type = event_type
        self.confidence = max(0.0, min(1.0, confidence))
        self.decision_path = decision_path
        self.latency = latency
        self.error_class = error_class
        self.user_impact = user_impact or UserImpact(
            severity=ImpactSeverity.NONE,
            affected_users=0
        )
        self.context = context
        self.metadata = metadata
        self.payload = payload
    
    def _generate_event_id(self) -> str:
        """Generate unique event ID."""
        return f"evt_{uuid.uuid4().hex[:16]}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        result = {
            "sts_version": self.sts_version,
            "timestamp": self.timestamp.isoformat(),
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "confidence": self.confidence,
            "decision_path": self.decision_path,
            "latency": self.latency.to_dict(),
            "error_class": self.error_class.value,
            "user_impact": self.user_impact.to_dict(),
        }
        
        # Add optional fields if present
        if self.context:
            ctx_dict = self.context.to_dict()
            if ctx_dict:
                result["context"] = ctx_dict
        
        if self.metadata:
            meta_dict = self.metadata.to_dict()
            if meta_dict:
                result["metadata"] = meta_dict
        
        if self.payload:
            payload_dict = self.payload.to_dict()
            if payload_dict:
                result["payload"] = payload_dict
        
        return result
    
    def to_json(self, indent: Optional[int] = None) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)
    
    def validate(self) -> List[str]:
        """
        Validate event against STS-001 schema.
        
        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        
        # Validate required fields
        if not self.event_id:
            errors.append("event_id is required")
        
        if not self.event_type:
            errors.append("event_type is required")
        
        if not (0.0 <= self.confidence <= 1.0):
            errors.append(f"confidence must be between 0.0 and 1.0, got {self.confidence}")
        
        if not self.decision_path:
            errors.append("decision_path is required")
        
        if not self.latency:
            errors.append("latency is required")
        elif not hasattr(self.latency, 'total_ms') or self.latency.total_ms < 0:
            errors.append("latency.total_ms must be >= 0")
        
        if not self.error_class:
            errors.append("error_class is required")
        
        if not self.user_impact:
            errors.append("user_impact is required")
        
        return errors


class EventBuilder:
    """
    Builder for constructing STS-001 compliant telemetry events.
    
    Provides a fluent interface for event construction.
    """
    
    def __init__(self, event_type: EventType):
        """Initialize builder with event type."""
        self._event_type = event_type
        self._confidence = 0.0
        self._decision_path: Optional[Dict[str, Any]] = None
        self._latency: Optional[Latency] = None
        self._error_class = ErrorClass.NONE
        self._user_impact: Optional[UserImpact] = None
        self._event_id: Optional[str] = None
        self._timestamp: Optional[datetime] = None
        self._context: Optional[Context] = None
        self._metadata: Optional[Metadata] = None
        self._payload: Optional[Payload] = None
    
    def with_confidence(self, confidence: float) -> 'EventBuilder':
        """Set confidence level."""
        self._confidence = confidence
        return self
    
    def with_decision_path(self, decision_path: Dict[str, Any]) -> 'EventBuilder':
        """Set decision path."""
        self._decision_path = decision_path
        return self
    
    def with_latency(self, latency: Latency) -> 'EventBuilder':
        """Set latency metrics."""
        self._latency = latency
        return self
    
    def with_error_class(self, error_class: ErrorClass) -> 'EventBuilder':
        """Set error classification."""
        self._error_class = error_class
        return self
    
    def with_user_impact(self, user_impact: UserImpact) -> 'EventBuilder':
        """Set user impact assessment."""
        self._user_impact = user_impact
        return self
    
    def with_event_id(self, event_id: str) -> 'EventBuilder':
        """Set custom event ID."""
        self._event_id = event_id
        return self
    
    def with_timestamp(self, timestamp: datetime) -> 'EventBuilder':
        """Set custom timestamp."""
        self._timestamp = timestamp
        return self
    
    def with_context(self, context: Context) -> 'EventBuilder':
        """Set context information."""
        self._context = context
        return self
    
    def with_metadata(self, metadata: Metadata) -> 'EventBuilder':
        """Set metadata."""
        self._metadata = metadata
        return self
    
    def with_payload(self, payload: Payload) -> 'EventBuilder':
        """Set payload data."""
        self._payload = payload
        return self
    
    def build(self) -> TelemetryEvent:
        """
        Build the telemetry event.
        
        Raises:
            ValueError: If required fields are missing
        """
        if not self._decision_path:
            raise ValueError("decision_path is required")
        
        if not self._latency:
            raise ValueError("latency is required")
        
        return TelemetryEvent(
            event_type=self._event_type,
            decision_path=self._decision_path,
            latency=self._latency,
            confidence=self._confidence,
            error_class=self._error_class,
            user_impact=self._user_impact,
            event_id=self._event_id,
            timestamp=self._timestamp,
            context=self._context,
            metadata=self._metadata,
            payload=self._payload,
        )


if __name__ == "__main__":
    # Example usage
    from decision_path import DecisionPathBuilder, ExecutionMode, StepType
    
    # Build decision path
    path_builder = DecisionPathBuilder(execution_mode=ExecutionMode.DETERMINISTIC)
    path_builder.add_step(
        step_type=StepType.INPUT_ANALYSIS,
        reasoning="Validated input parameters"
    )
    path_builder.add_step(
        step_type=StepType.CLASSIFICATION,
        reasoning="Classified request as data_retrieval",
        confidence_after=0.92
    )
    decision_path = path_builder.build()
    
    # Build event
    event = EventBuilder(EventType.API_REQUEST) \
        .with_confidence(0.92) \
        .with_decision_path(decision_path.to_dict()) \
        .with_latency(Latency(total_ms=145.3, processing_ms=120.1, wait_ms=25.2)) \
        .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
        .with_context(Context(
            session_id="sess_123",
            user_id="user_456",
            environment="production"
        )) \
        .with_metadata(Metadata(
            source_system="api-gateway",
            source_version="2.1.0"
        )) \
        .build()
    
    # Validate
    errors = event.validate()
    if errors:
        print(f"Validation errors: {errors}")
    else:
        print("Event is valid!")
        print(event.to_json(indent=2))
