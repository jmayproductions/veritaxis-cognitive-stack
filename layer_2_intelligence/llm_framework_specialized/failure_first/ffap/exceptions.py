"""
FFAP Exception Hierarchy
All exceptions include context for audit logging and escalation.
"""

from typing import Dict, Any, Optional
from datetime import datetime
import traceback


class FFAPException(Exception):
    """
    Base exception for all FFAP-related errors.
    Enforces axiom: All exceptions must include diagnostic context.
    """

    def __init__(
        self,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None,
    ):
        super().__init__(message)
        self.message = message
        self.context = context or {}
        self.cause = cause
        self.timestamp = datetime.utcnow().isoformat()
        self.stack_trace = traceback.format_exc()

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to structured format for logging/escalation."""
        return {
            "exception_type": self.__class__.__name__,
            "message": self.message,
            "context": self.context,
            "timestamp": self.timestamp,
            "stack_trace": self.stack_trace,
            "cause": str(self.cause) if self.cause else None,
        }


class AxiomViolation(FFAPException):
    """
    Raised when a core FFAP axiom is violated.
    This is a design error, not a runtime bug.
    """

    def __init__(self, axiom_name: str, violation_details: str, context: Optional[Dict[str, Any]] = None):
        message = f"Axiom '{axiom_name}' violated: {violation_details}"
        super().__init__(message, context)
        self.axiom_name = axiom_name
        self.violation_details = violation_details


class ForbiddenPatternError(FFAPException):
    """
    Raised when code attempts to use a forbidden anti-pattern.
    Examples: catch_and_ignore, retry_without_backoff, etc.
    """

    def __init__(self, pattern_name: str, location: str, context: Optional[Dict[str, Any]] = None):
        message = f"Forbidden pattern '{pattern_name}' detected at {location}"
        super().__init__(message, context)
        self.pattern_name = pattern_name
        self.location = location


class InvalidStateTransition(FFAPException):
    """
    Raised when component attempts invalid state transition.
    """

    def __init__(
        self,
        current_state: str,
        requested_state: str,
        reason: str,
        context: Optional[Dict[str, Any]] = None,
    ):
        message = f"Invalid transition from {current_state} to {requested_state}: {reason}"
        super().__init__(message, context)
        self.current_state = current_state
        self.requested_state = requested_state
        self.reason = reason


class ContractValidationError(FFAPException):
    """
    Raised when a component's failure contract is incomplete or invalid.
    Blocks integration until contract is fixed.
    """

    def __init__(self, component_name: str, missing_fields: list, context: Optional[Dict[str, Any]] = None):
        message = f"Component '{component_name}' has incomplete failure contract. Missing: {', '.join(missing_fields)}"
        super().__init__(message, context)
        self.component_name = component_name
        self.missing_fields = missing_fields


class RecoveryExhaustedException(FFAPException):
    """
    Raised when all recovery strategies have been attempted and failed.
    Triggers escalation to human intervention.
    """

    def __init__(
        self,
        failure_mode: str,
        attempts: int,
        context: Optional[Dict[str, Any]] = None,
    ):
        message = f"Recovery exhausted for {failure_mode} after {attempts} attempts"
        super().__init__(message, context)
        self.failure_mode = failure_mode
        self.attempts = attempts


class SilenceDetectedException(FFAPException):
    """
    Raised when a component fails to emit expected health signals.
    Enforces axiom: silence_is_failure
    """

    def __init__(
        self,
        component_name: str,
        expected_interval: str,
        time_since_last_signal: str,
        context: Optional[Dict[str, Any]] = None,
    ):
        message = f"Component '{component_name}' silent for {time_since_last_signal} (expected: {expected_interval})"
        super().__init__(message, context)
        self.component_name = component_name
        self.expected_interval = expected_interval
        self.time_since_last_signal = time_since_last_signal
