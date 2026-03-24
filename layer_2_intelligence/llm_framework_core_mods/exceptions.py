"""
LLM Framework Exception Hierarchy
==================================

Unified exception types for all framework modules.
Allows consistent error handling across the system.
"""

from typing import Optional, Dict, Any


class LLMFrameworkException(Exception):
    """
    Base exception for all LLM Framework errors.
    
    All framework-specific exceptions inherit from this.
    """
    
    def __init__(
        self,
        message: str,
        error_code: str = "",
        module: str = "",
        context: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.module = module
        self.context = context or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for logging/serialization."""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "error_code": self.error_code,
            "module": self.module,
            "context": self.context,
        }


# ============================================================================
# INPUT VALIDATION ERRORS
# ============================================================================

class InputValidationError(LLMFrameworkException):
    """Input validation failed."""
    pass


class InvalidParameterError(InputValidationError):
    """Parameter value is invalid."""
    pass


class MissingRequiredParameterError(InputValidationError):
    """Required parameter is missing."""
    pass


class TypeMismatchError(InputValidationError):
    """Parameter type does not match expected type."""
    pass


# ============================================================================
# BOUNDARY CONDITION ERRORS
# ============================================================================

class BoundaryViolationError(LLMFrameworkException):
    """Value violates boundary conditions."""
    pass


class RangeViolationError(BoundaryViolationError):
    """Value is outside allowed range."""
    pass


class NegativeValueError(BoundaryViolationError):
    """Value must be non-negative but is negative."""
    pass


class NormalizationError(BoundaryViolationError):
    """Value breaks normalization (e.g., confidence > 1.0)."""
    pass


# ============================================================================
# RESOURCE LIMIT ERRORS
# ============================================================================

class ResourceExhaustedError(LLMFrameworkException):
    """Resource limit reached."""
    pass


class MemoryLimitExceededError(ResourceExhaustedError):
    """Memory limit exceeded."""
    pass


class DepthLimitExceededError(ResourceExhaustedError):
    """Depth/recursion limit exceeded."""
    pass


class AttackLimitExceededError(ResourceExhaustedError):
    """Attack vector limit exceeded."""
    pass


class TimeBudgetExhaustedError(ResourceExhaustedError):
    """Time budget exhausted."""
    pass


class CostBudgetExhaustedError(ResourceExhaustedError):
    """Cost budget exhausted."""
    pass


# ============================================================================
# CONCURRENCY ERRORS
# ============================================================================

class ConcurrencyError(LLMFrameworkException):
    """Concurrency-related error."""
    pass


class RaceConditionError(ConcurrencyError):
    """Race condition detected."""
    pass


class LockAcquisitionError(ConcurrencyError):
    """Failed to acquire lock."""
    pass


class DeadlockDetectedError(ConcurrencyError):
    """Deadlock detected."""
    pass


# ============================================================================
# STATE MANAGEMENT ERRORS
# ============================================================================

class StateManagementError(LLMFrameworkException):
    """State management error."""
    pass


class InvalidStateError(StateManagementError):
    """Object is in invalid state."""
    pass


class StateTransitionError(StateManagementError):
    """Invalid state transition."""
    pass


class DuplicateEntryError(StateManagementError):
    """Duplicate entry when unique required."""
    pass


class ContradictoryStateError(StateManagementError):
    """State contains contradictory values."""
    pass


# ============================================================================
# EXECUTION ERRORS
# ============================================================================

class ExecutionError(LLMFrameworkException):
    """Execution-related error."""
    pass


class NodeExecutionError(ExecutionError):
    """Error executing node."""
    pass


class GraphExecutionError(ExecutionError):
    """Error executing graph."""
    pass


class HandlerError(ExecutionError):
    """Error in handler function."""
    pass


# ============================================================================
# CONFIDENCE ERRORS
# ============================================================================

class ConfidenceError(LLMFrameworkException):
    """Confidence-related error."""
    pass


class ConfidenceAggregationError(ConfidenceError):
    """Error aggregating confidence values."""
    pass


class WeightValidationError(ConfidenceError):
    """Confidence weights invalid."""
    pass


class ConfidenceRangeError(ConfidenceError):
    """Confidence value out of range."""
    pass


class PolicyConfigurationError(ConfidenceError):
    """Policy configuration invalid or contains contradictions."""
    pass


# ============================================================================
# ADVERSARIAL ERRORS
# ============================================================================

class AdversarialError(LLMFrameworkException):
    """Adversarial testing error."""
    pass


class AttackExecutionError(AdversarialError):
    """Error executing attack."""
    pass


class CounterfactualGenerationError(AdversarialError):
    """Error generating counterfactual."""
    pass


# ============================================================================
# MEMORY ERRORS
# ============================================================================

class MemoryError(LLMFrameworkException):
    """Memory/storage error."""
    pass


class MemoryQueryError(MemoryError):
    """Error querying memory."""
    pass


class MemoryCorruptionError(MemoryError):
    """Memory state corrupted."""
    pass


class EvictionError(MemoryError):
    """Error during eviction."""
    pass


# ============================================================================
# EXPLAINABILITY ERRORS
# ============================================================================

class ExplainabilityError(LLMFrameworkException):
    """Explainability/explanation error."""
    pass


class ExplanationGenerationError(ExplainabilityError):
    """Error generating explanation."""
    pass


class TraceError(ExplainabilityError):
    """Error in tracing."""
    pass


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def create_validation_error(
    parameter: str,
    expected: str,
    actual: Any,
    module: str = ""
) -> InvalidParameterError:
    """Create a validation error with standard message."""
    message = f"Invalid {parameter}: expected {expected}, got {actual}"
    return InvalidParameterError(
        message=message,
        error_code="INVALID_PARAMETER",
        module=module,
        context={"parameter": parameter, "expected": expected, "actual": actual},
    )


def create_range_error(
    parameter: str,
    min_value: float,
    max_value: float,
    actual: float,
    module: str = ""
) -> RangeViolationError:
    """Create a range violation error with standard message."""
    message = f"{parameter} must be between {min_value} and {max_value}, got {actual}"
    return RangeViolationError(
        message=message,
        error_code="RANGE_VIOLATION",
        module=module,
        context={
            "parameter": parameter,
            "min": min_value,
            "max": max_value,
            "actual": actual,
        },
    )


def create_limit_error(
    resource: str,
    limit: int,
    current: int,
    module: str = ""
) -> ResourceExhaustedError:
    """Create a resource limit error with standard message."""
    message = f"{resource} limit ({limit}) exceeded: currently {current}"
    return ResourceExhaustedError(
        message=message,
        error_code="LIMIT_EXCEEDED",
        module=module,
        context={"resource": resource, "limit": limit, "current": current},
    )
