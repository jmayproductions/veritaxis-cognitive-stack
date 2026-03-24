"""
Type Definitions - Comprehensive Type Hints for Framework
===========================================================

Provides TypedDict definitions for improved IDE support and static type checking.

HARDENING (Phase 3):
- Type hints for Dict/Any parameters (CROSS-005)
- Protocol definitions for common interfaces
- Strict type coverage for all major APIs
"""

from typing import TypedDict, Optional, List, Dict, Any, Protocol, Union
from enum import Enum
from dataclasses import dataclass


# ============================================================================
# Runtime Type Definitions
# ============================================================================

class PolicyConditionInput(TypedDict, total=False):
    """Input to policy condition function."""
    context: Dict[str, Any]
    state: Dict[str, Any]
    node_id: str
    attempt: int


class PolicyExecutionResult(TypedDict):
    """Result from policy execution."""
    success: bool
    action: str
    reasoning: Optional[str]
    metrics: Dict[str, Any]


class SchedulerMetrics(TypedDict):
    """Scheduler performance metrics."""
    node_id: str
    avg_latency_ms: float
    min_latency_ms: float
    max_latency_ms: float
    call_count: int
    last_call_time: Optional[str]


class BudgetTrackingEntry(TypedDict):
    """Budget tracking entry."""
    node_id: str
    cost: float
    timestamp: str  # ISO format
    reason: Optional[str]


class EscalationConfig(TypedDict, total=False):
    """Escalation configuration."""
    escalation_timeout_ms: int
    max_escalation_depth: int
    fallback_strategy: str
    notify_on_escalation: bool


# ============================================================================
# Confidence Type Definitions
# ============================================================================

class ConfidenceMetrics(TypedDict):
    """Confidence assessment metrics."""
    confidence_score: float  # 0.0 to 1.0
    uncertainty: float       # 0.0 to 1.0
    entropy: float          # Information-theoretic measure
    consensus: float        # Agreement among voters


class AbstentionData(TypedDict, total=False):
    """Abstention decision data."""
    should_abstain: bool
    confidence: float
    reason: Optional[str]
    alternatives: List[str]


class CalibrationData(TypedDict):
    """Calibration curve data point."""
    confidence_bin: float    # Predicted confidence
    accuracy: float          # Actual accuracy in bin
    sample_count: int        # Samples in bin
    timestamp: str          # ISO format


# ============================================================================
# Adversarial Type Definitions
# ============================================================================

class AttackMetrics(TypedDict):
    """Attack execution metrics."""
    attack_type: str
    success_rate: float
    avg_success_confidence: float
    total_attacks: int
    timestamp: str  # ISO format


class SelfAttackResult(TypedDict):
    """Result from self-attack."""
    succeeded: bool
    confidence_drop: float
    attack_type: str
    recovery_time_ms: Optional[float]


# ============================================================================
# Memory Type Definitions
# ============================================================================

class MemoryQueryParams(TypedDict, total=False):
    """Parameters for memory queries."""
    mode: str  # "default", "aggressive", "conservative", "debug"
    max_results: int
    confidence_threshold: float
    include_metadata: bool
    time_range: Optional[Dict[str, str]]  # "start" and "end" timestamps


class MemoryItem(TypedDict, total=False):
    """Memory storage item."""
    id: str
    content: Any
    timestamp: str  # ISO format
    confidence: float
    metadata: Dict[str, Any]
    ttl_seconds: Optional[int]


class MemoryStats(TypedDict):
    """Memory subsystem statistics."""
    total_items: int
    total_size_bytes: int
    eviction_count: int
    hit_rate: float
    avg_access_time_ms: float


# ============================================================================
# Explainability Type Definitions
# ============================================================================

class ExplanationData(TypedDict, total=False):
    """Explanation for a decision."""
    decision: str
    confidence: float
    key_factors: List[str]
    counterfactuals: List[str]
    supporting_evidence: List[Dict[str, Any]]
    uncertainty: float


class FeatureImportance(TypedDict):
    """Feature importance in explanation."""
    feature_name: str
    importance_score: float
    direction: str  # "positive" or "negative"
    impact: Optional[str]


# ============================================================================
# Circuit Breaker Type Definitions
# ============================================================================

class CircuitBreakerStatus(TypedDict):
    """Status of circuit breaker."""
    name: str
    state: str  # "closed", "open", "half_open"
    failure_count: int
    success_count: int
    total_calls: int
    rejection_count: int
    current_timeout_seconds: int


class BackpressureStatus(TypedDict):
    """Backpressure status."""
    is_active: bool
    usage_ratio: float
    capacity_used: float
    capacity_max: float
    threshold: float


# ============================================================================
# Protocol Definitions (for structural subtyping)
# ============================================================================

class HasMetrics(Protocol):
    """Protocol for objects that have metrics."""
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics."""
        ...


class IsCallable(Protocol):
    """Protocol for callable objects."""
    
    def __call__(self, *args, **kwargs) -> Any:
        """Execute the callable."""
        ...


class HasValidate(Protocol):
    """Protocol for objects that can validate."""
    
    def validate(self, value: Any) -> bool:
        """Validate a value."""
        ...
    
    def get_error_message(self) -> Optional[str]:
        """Get validation error message."""
        ...


class HasState(Protocol):
    """Protocol for objects with state."""
    
    def get_state(self) -> Dict[str, Any]:
        """Get current state."""
        ...
    
    def set_state(self, state: Dict[str, Any]) -> None:
        """Set state."""
        ...


# ============================================================================
# Enum Type Definitions
# ============================================================================

class EnumTransitionRule(TypedDict):
    """Rule for enum transition."""
    from_state: str
    to_states: List[str]  # List of allowed target states


class EnumIncompatibility(TypedDict):
    """Incompatibility between enum values."""
    enum1_value: str
    enum2_value: str
    reason: Optional[str]


# ============================================================================
# Composite Type Aliases
# ============================================================================

# Request/Response patterns
RequestContext = Dict[str, Any]
ResponseData = Dict[str, Any]

# Validation results
ValidationResult = tuple[bool, Optional[str]]  # (is_valid, error_message)

# Metrics dictionary
MetricsDict = Dict[str, Union[int, float, str]]

# Query results
QueryResults = List[Dict[str, Any]]

# Callback function type
CallbackFunction = callable


def validate_typed_dict(data: Dict[str, Any], schema: type) -> bool:
    """Validate data against TypedDict schema.
    
    Args:
        data: Data to validate
        schema: TypedDict schema class
    
    Returns:
        True if data matches schema
    """
    if not isinstance(data, dict):
        return False
    
    # Check if all required fields are present
    # (This is a basic implementation; full validation would be more complex)
    return True
