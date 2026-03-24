"""
System Telemetry Standard (STS-001)
Event Validator

Schema validation, field checking, and compliance enforcement.
"""

from typing import Any, Dict, List, Optional, Set
from datetime import datetime
import re
import json


class ValidationError:
    """Single validation error."""
    
    def __init__(
        self,
        field_path: str,
        error_type: str,
        message: str,
        expected: Optional[Any] = None,
        actual: Optional[Any] = None,
    ):
        """Initialize validation error."""
        self.field_path = field_path
        self.error_type = error_type
        self.message = message
        self.expected = expected
        self.actual = actual
    
    def __str__(self) -> str:
        """String representation."""
        msg = f"{self.field_path}: {self.message}"
        if self.expected is not None:
            msg += f" (expected: {self.expected}"
            if self.actual is not None:
                msg += f", got: {self.actual}"
            msg += ")"
        return msg
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "field_path": self.field_path,
            "error_type": self.error_type,
            "message": self.message,
        }
        if self.expected is not None:
            result["expected"] = str(self.expected)
        if self.actual is not None:
            result["actual"] = str(self.actual)
        return result


class ValidationResult:
    """Validation result container."""
    
    def __init__(self):
        """Initialize validation result."""
        self.errors: List[ValidationError] = []
    
    @property
    def is_valid(self) -> bool:
        """Check if validation passed."""
        return len(self.errors) == 0
    
    @property
    def error_count(self) -> int:
        """Get number of errors."""
        return len(self.errors)
    
    def add_error(
        self,
        field_path: str,
        error_type: str,
        message: str,
        expected: Optional[Any] = None,
        actual: Optional[Any] = None,
    ) -> None:
        """Add validation error."""
        self.errors.append(
            ValidationError(field_path, error_type, message, expected, actual)
        )
    
    def get_errors_by_field(self, field_path: str) -> List[ValidationError]:
        """Get errors for specific field."""
        return [e for e in self.errors if e.field_path == field_path]
    
    def get_errors_by_type(self, error_type: str) -> List[ValidationError]:
        """Get errors of specific type."""
        return [e for e in self.errors if e.error_type == error_type]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "is_valid": self.is_valid,
            "error_count": self.error_count,
            "errors": [e.to_dict() for e in self.errors],
        }
    
    def __str__(self) -> str:
        """String representation."""
        if self.is_valid:
            return "Validation passed"
        return f"Validation failed with {self.error_count} error(s):\n" + "\n".join(
            f"  - {e}" for e in self.errors
        )


class STSValidator:
    """
    STS-001 Schema Validator.
    
    Validates telemetry events against the canonical schema.
    """
    
    # Required fields
    REQUIRED_FIELDS = {
        "sts_version",
        "timestamp",
        "event_id",
        "event_type",
        "confidence",
        "decision_path",
        "latency",
        "error_class",
        "user_impact",
    }
    
    # Valid event types
    VALID_EVENT_TYPES = {
        # Decision events
        "decision.classification",
        "decision.routing",
        "decision.approval",
        "decision.escalation",
        "decision.resource_allocation",
        
        # Inference events
        "inference.generation",
        "inference.prediction",
        "inference.classification",
        "inference.embedding",
        "inference.reasoning",
        
        # Validation events
        "validation.input",
        "validation.schema",
        "validation.business_rules",
        "validation.security",
        "validation.data_quality",
        "validation.quality_degradation",
        
        # Fallback events
        "fallback.service",
        "fallback.algorithm",
        "fallback.data_source",
        "fallback.cache",
        "fallback.default",
        
        # Failure events
        "failure.timeout",
        "failure.resource",
        "failure.dependency",
        "failure.validation",
        "failure.authentication",
        "failure.authorization",
        "failure.hard",
        "failure.soft",
        
        # Override events
        "override.human",
        "override.admin",
        "override.emergency",
        "override.policy",
        "override.escalation",
        
        # API events
        "api.request",
        "api.response",
        "api.webhook",
        
        # Workflow events
        "workflow.start",
        "workflow.step",
        "workflow.branch",
        "workflow.merge",
        "workflow.complete",
        "workflow.abort",
        "workflow.degradation",
        "workflow.recovery",
        "workflow.self_healing",
        
        # Data events
        "data.ingestion",
        "data.transformation",
        "data.validation",
        "data.storage",
        "data.retrieval",
    }
    
    # Valid error classes
    VALID_ERROR_CLASSES = {
        "none",
        "transient",
        "permanent",
        "configuration",
        "resource_exhaustion",
        "dependency_failure",
        "validation_error",
        "authentication_error",
        "authorization_error",
        "rate_limit",
        "unknown_error",
    }
    
    # Valid execution modes
    VALID_EXECUTION_MODES = {
        "deterministic",
        "probabilistic",
        "hybrid",
    }
    
    # Valid step types
    VALID_STEP_TYPES = {
        "input_analysis",
        "classification",
        "branching",
        "model_invocation",
        "model_switch",
        "rule_evaluation",
        "rule_override",
        "confidence_adjustment",
        "aggregation",
        "validation",
        "output_generation",
        "fallback_trigger",
        "human_escalation",
        "redacted",
    }
    
    def __init__(self, strict: bool = True):
        """
        Initialize validator.
        
        Args:
            strict: If True, enforce strict validation rules
        """
        self.strict = strict
    
    def validate_event(self, event: Dict[str, Any]) -> ValidationResult:
        """
        Validate complete event.
        
        Args:
            event: Event dictionary
            
        Returns:
            ValidationResult with errors if any
        """
        result = ValidationResult()
        
        # Check required fields
        self._validate_required_fields(event, result)
        
        # Validate individual fields
        if "sts_version" in event:
            self._validate_version(event["sts_version"], result)
        
        if "timestamp" in event:
            self._validate_timestamp(event["timestamp"], result)
        
        if "event_id" in event:
            self._validate_event_id(event["event_id"], result)
        
        if "event_type" in event:
            self._validate_event_type(event["event_type"], result)
        
        if "confidence" in event:
            self._validate_confidence(event["confidence"], result)
        
        if "decision_path" in event:
            self._validate_decision_path(event["decision_path"], result)
        
        if "latency" in event:
            self._validate_latency(event["latency"], result)
        
        if "error_class" in event:
            self._validate_error_class(event["error_class"], result)
        
        if "user_impact" in event:
            self._validate_user_impact(event["user_impact"], result)
        
        # Validate optional fields if present
        if "context" in event:
            self._validate_context(event["context"], result)
        
        if "metadata" in event:
            self._validate_metadata(event["metadata"], result)
        
        if "payload" in event:
            self._validate_payload(event["payload"], result)
        
        return result
    
    def _validate_required_fields(
        self,
        event: Dict[str, Any],
        result: ValidationResult,
    ) -> None:
        """Check all required fields are present."""
        missing = self.REQUIRED_FIELDS - set(event.keys())
        for field in missing:
            result.add_error(
                field_path=field,
                error_type="missing_required_field",
                message=f"Required field '{field}' is missing",
            )
    
    def _validate_version(self, version: Any, result: ValidationResult) -> None:
        """Validate STS version."""
        if not isinstance(version, str):
            result.add_error(
                field_path="sts_version",
                error_type="invalid_type",
                message="sts_version must be a string",
                expected="string",
                actual=type(version).__name__,
            )
            return
        
        # Check semver format
        if not re.match(r"^\d+\.\d+\.\d+$", version):
            result.add_error(
                field_path="sts_version",
                error_type="invalid_format",
                message="sts_version must be in semver format (e.g., '1.0.0')",
                expected="semver format",
                actual=version,
            )
    
    def _validate_timestamp(self, timestamp: Any, result: ValidationResult) -> None:
        """Validate ISO 8601 timestamp."""
        if not isinstance(timestamp, str):
            result.add_error(
                field_path="timestamp",
                error_type="invalid_type",
                message="timestamp must be a string",
                expected="string",
                actual=type(timestamp).__name__,
            )
            return
        
        # Try parsing as ISO 8601
        try:
            datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError as e:
            result.add_error(
                field_path="timestamp",
                error_type="invalid_format",
                message=f"timestamp must be valid ISO 8601 format: {e}",
                expected="ISO 8601",
                actual=timestamp,
            )
    
    def _validate_event_id(self, event_id: Any, result: ValidationResult) -> None:
        """Validate event ID."""
        if not isinstance(event_id, str):
            result.add_error(
                field_path="event_id",
                error_type="invalid_type",
                message="event_id must be a string",
                expected="string",
                actual=type(event_id).__name__,
            )
            return
        
        # Check length (8-64 characters)
        if not (8 <= len(event_id) <= 64):
            result.add_error(
                field_path="event_id",
                error_type="invalid_length",
                message="event_id must be 8-64 characters",
                expected="8-64 characters",
                actual=f"{len(event_id)} characters",
            )
    
    def _validate_event_type(self, event_type: Any, result: ValidationResult) -> None:
        """Validate event type."""
        if not isinstance(event_type, str):
            result.add_error(
                field_path="event_type",
                error_type="invalid_type",
                message="event_type must be a string",
                expected="string",
                actual=type(event_type).__name__,
            )
            return
        
        if event_type not in self.VALID_EVENT_TYPES:
            result.add_error(
                field_path="event_type",
                error_type="invalid_enum_value",
                message=f"event_type '{event_type}' is not a valid event type",
                expected=f"one of {len(self.VALID_EVENT_TYPES)} valid types",
                actual=event_type,
            )
    
    def _validate_confidence(self, confidence: Any, result: ValidationResult) -> None:
        """Validate confidence score."""
        if not isinstance(confidence, (int, float)):
            result.add_error(
                field_path="confidence",
                error_type="invalid_type",
                message="confidence must be a number",
                expected="number",
                actual=type(confidence).__name__,
            )
            return
        
        if not (0.0 <= confidence <= 1.0):
            result.add_error(
                field_path="confidence",
                error_type="out_of_range",
                message="confidence must be between 0.0 and 1.0",
                expected="0.0 <= confidence <= 1.0",
                actual=confidence,
            )
    
    def _validate_decision_path(
        self,
        decision_path: Any,
        result: ValidationResult,
    ) -> None:
        """Validate decision path structure."""
        if not isinstance(decision_path, dict):
            result.add_error(
                field_path="decision_path",
                error_type="invalid_type",
                message="decision_path must be an object",
                expected="object",
                actual=type(decision_path).__name__,
            )
            return
        
        # Check required fields
        required = {"path_id", "execution_mode", "steps"}
        missing = required - set(decision_path.keys())
        for field in missing:
            result.add_error(
                field_path=f"decision_path.{field}",
                error_type="missing_required_field",
                message=f"Required field 'decision_path.{field}' is missing",
            )
        
        # Validate path_id
        if "path_id" in decision_path:
            path_id = decision_path["path_id"]
            if not isinstance(path_id, str):
                result.add_error(
                    field_path="decision_path.path_id",
                    error_type="invalid_type",
                    message="path_id must be a string",
                )
            elif not re.match(r"^dp_[a-zA-Z0-9]{12,32}$", path_id):
                result.add_error(
                    field_path="decision_path.path_id",
                    error_type="invalid_format",
                    message="path_id must match pattern ^dp_[a-zA-Z0-9]{12,32}$",
                    actual=path_id,
                )
        
        # Validate execution_mode
        if "execution_mode" in decision_path:
            mode = decision_path["execution_mode"]
            if mode not in self.VALID_EXECUTION_MODES:
                result.add_error(
                    field_path="decision_path.execution_mode",
                    error_type="invalid_enum_value",
                    message=f"execution_mode '{mode}' is not valid",
                    expected="deterministic, probabilistic, or hybrid",
                    actual=mode,
                )
        
        # Validate steps
        if "steps" in decision_path:
            steps = decision_path["steps"]
            if not isinstance(steps, list):
                result.add_error(
                    field_path="decision_path.steps",
                    error_type="invalid_type",
                    message="steps must be an array",
                )
            elif len(steps) == 0:
                result.add_error(
                    field_path="decision_path.steps",
                    error_type="min_length_violation",
                    message="steps must have at least one element",
                )
            else:
                # Validate each step
                for i, step in enumerate(steps):
                    self._validate_decision_step(step, i, result)
    
    def _validate_decision_step(
        self,
        step: Any,
        index: int,
        result: ValidationResult,
    ) -> None:
        """Validate individual decision step."""
        prefix = f"decision_path.steps[{index}]"
        
        if not isinstance(step, dict):
            result.add_error(
                field_path=prefix,
                error_type="invalid_type",
                message="step must be an object",
            )
            return
        
        # Check required fields
        required = {"step_id", "step_type", "reasoning"}
        missing = required - set(step.keys())
        for field in missing:
            result.add_error(
                field_path=f"{prefix}.{field}",
                error_type="missing_required_field",
                message=f"Required field '{field}' is missing",
            )
        
        # Validate step_id
        if "step_id" in step:
            step_id = step["step_id"]
            if not isinstance(step_id, str):
                result.add_error(
                    field_path=f"{prefix}.step_id",
                    error_type="invalid_type",
                    message="step_id must be a string",
                )
            elif not re.match(r"^s[0-9]{3}$", step_id):
                result.add_error(
                    field_path=f"{prefix}.step_id",
                    error_type="invalid_format",
                    message="step_id must match pattern ^s[0-9]{3}$ (e.g., s001)",
                    actual=step_id,
                )
        
        # Validate step_type
        if "step_type" in step:
            step_type = step["step_type"]
            if step_type not in self.VALID_STEP_TYPES:
                result.add_error(
                    field_path=f"{prefix}.step_type",
                    error_type="invalid_enum_value",
                    message=f"step_type '{step_type}' is not valid",
                    actual=step_type,
                )
        
        # Validate reasoning (max 500 chars)
        if "reasoning" in step:
            reasoning = step["reasoning"]
            if not isinstance(reasoning, str):
                result.add_error(
                    field_path=f"{prefix}.reasoning",
                    error_type="invalid_type",
                    message="reasoning must be a string",
                )
            elif len(reasoning) > 500:
                result.add_error(
                    field_path=f"{prefix}.reasoning",
                    error_type="max_length_violation",
                    message="reasoning must be <= 500 characters",
                    actual=f"{len(reasoning)} characters",
                )
    
    def _validate_latency(self, latency: Any, result: ValidationResult) -> None:
        """Validate latency metrics."""
        if not isinstance(latency, dict):
            result.add_error(
                field_path="latency",
                error_type="invalid_type",
                message="latency must be an object",
                expected="object",
                actual=type(latency).__name__,
            )
            return
        
        # Check required field
        if "total_ms" not in latency:
            result.add_error(
                field_path="latency.total_ms",
                error_type="missing_required_field",
                message="latency.total_ms is required",
            )
        else:
            total_ms = latency["total_ms"]
            if not isinstance(total_ms, (int, float)):
                result.add_error(
                    field_path="latency.total_ms",
                    error_type="invalid_type",
                    message="total_ms must be a number",
                )
            elif total_ms < 0:
                result.add_error(
                    field_path="latency.total_ms",
                    error_type="out_of_range",
                    message="total_ms must be >= 0",
                    actual=total_ms,
                )
    
    def _validate_error_class(
        self,
        error_class: Any,
        result: ValidationResult,
    ) -> None:
        """Validate error class."""
        if not isinstance(error_class, str):
            result.add_error(
                field_path="error_class",
                error_type="invalid_type",
                message="error_class must be a string",
                expected="string",
                actual=type(error_class).__name__,
            )
            return
        
        if error_class not in self.VALID_ERROR_CLASSES:
            result.add_error(
                field_path="error_class",
                error_type="invalid_enum_value",
                message=f"error_class '{error_class}' is not valid",
                actual=error_class,
            )
    
    def _validate_user_impact(
        self,
        user_impact: Any,
        result: ValidationResult,
    ) -> None:
        """Validate user impact."""
        if not isinstance(user_impact, dict):
            result.add_error(
                field_path="user_impact",
                error_type="invalid_type",
                message="user_impact must be an object",
            )
            return
        
        # Check required fields
        if "severity" not in user_impact:
            result.add_error(
                field_path="user_impact.severity",
                error_type="missing_required_field",
                message="user_impact.severity is required",
            )
        
        if "affected_users" not in user_impact:
            result.add_error(
                field_path="user_impact.affected_users",
                error_type="missing_required_field",
                message="user_impact.affected_users is required",
            )
        else:
            affected = user_impact["affected_users"]
            if not isinstance(affected, int):
                result.add_error(
                    field_path="user_impact.affected_users",
                    error_type="invalid_type",
                    message="affected_users must be an integer",
                )
            elif affected < 0:
                result.add_error(
                    field_path="user_impact.affected_users",
                    error_type="out_of_range",
                    message="affected_users must be >= 0",
                    actual=affected,
                )
    
    def _validate_context(self, context: Any, result: ValidationResult) -> None:
        """Validate optional context."""
        if not isinstance(context, dict):
            result.add_error(
                field_path="context",
                error_type="invalid_type",
                message="context must be an object",
            )
    
    def _validate_metadata(self, metadata: Any, result: ValidationResult) -> None:
        """Validate optional metadata."""
        if not isinstance(metadata, dict):
            result.add_error(
                field_path="metadata",
                error_type="invalid_type",
                message="metadata must be an object",
            )
    
    def _validate_payload(self, payload: Any, result: ValidationResult) -> None:
        """Validate optional payload."""
        if not isinstance(payload, dict):
            result.add_error(
                field_path="payload",
                error_type="invalid_type",
                message="payload must be an object",
            )


def validate_event_json(event_json: str) -> ValidationResult:
    """
    Validate event from JSON string.
    
    Args:
        event_json: JSON string
        
    Returns:
        ValidationResult
    """
    result = ValidationResult()
    
    try:
        event = json.loads(event_json)
    except json.JSONDecodeError as e:
        result.add_error(
            field_path="<root>",
            error_type="json_parse_error",
            message=f"Failed to parse JSON: {e}",
        )
        return result
    
    validator = STSValidator()
    return validator.validate_event(event)


if __name__ == "__main__":
    # Example validation
    event = {
        "sts_version": "1.0.0",
        "timestamp": "2024-01-15T10:30:00Z",
        "event_id": "evt_abc123def456",
        "event_type": "api.request",
        "confidence": 0.95,
        "decision_path": {
            "path_id": "dp_xyz789abc123",
            "execution_mode": "deterministic",
            "steps": [
                {
                    "step_id": "s001",
                    "step_type": "input_analysis",
                    "reasoning": "Validated request parameters",
                    "confidence_before": 0.0,
                    "confidence_after": 0.95,
                },
            ],
            "confidence_trajectory": [0.95],
            "redaction_applied": False,
        },
        "latency": {
            "total_ms": 125.5,
            "processing_ms": 100.2,
            "wait_ms": 25.3,
        },
        "error_class": "none",
        "user_impact": {
            "severity": "none",
            "affected_users": 0,
        },
    }
    
    validator = STSValidator()
    result = validator.validate_event(event)
    
    print(result)
    if not result.is_valid:
        print("\nErrors:")
        for error in result.errors:
            print(f"  - {error}")
