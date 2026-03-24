"""
mayskull.core - Core Types
============================

Algebraic data types and foundational type definitions.

Provides:
- Result type for error handling without exceptions
- Maybe type for optional values
- Common type aliases
- Enumerations for framework states

Design Philosophy:
- Explicit error handling over exceptions
- Type safety at compile time
- Immutable by default
- Functional patterns
"""

from __future__ import annotations

from typing import (
    TypeVar,
    Generic,
    Union,
    Callable,
    Optional,
    Any,
    Dict,
    List,
    Tuple,
)
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
import json


T = TypeVar("T")
E = TypeVar("E")
U = TypeVar("U")


# ═══════════════════════════════════════════════════════════════════════════════
# RESULT TYPE - Railway-Oriented Programming
# ═══════════════════════════════════════════════════════════════════════════════


@dataclass(frozen=True)
class Ok(Generic[T]):
    """
    Represents a successful result.
    
    Part of the Result[T, E] algebraic data type.
    Immutable by design.
    
    Example:
        result = Ok(42)
        if result.is_ok:
            print(result.value)  # 42
    """
    value: T
    
    @property
    def is_ok(self) -> bool:
        return True
    
    @property
    def is_err(self) -> bool:
        return False
    
    def unwrap(self) -> T:
        """Get the value. Safe because this is Ok."""
        return self.value
    
    def unwrap_or(self, default: T) -> T:
        """Get the value or a default."""
        return self.value
    
    def map(self, fn: Callable[[T], U]) -> "Result[U, Any]":
        """Map over the value."""
        return Ok(fn(self.value))
    
    def flat_map(self, fn: Callable[[T], "Result[U, E]"]) -> "Result[U, E]":
        """Flat map over the value."""
        return fn(self.value)
    
    def __repr__(self) -> str:
        return f"Ok({self.value!r})"


@dataclass(frozen=True)
class Err(Generic[E]):
    """
    Represents an error result.
    
    Part of the Result[T, E] algebraic data type.
    Immutable by design.
    
    Example:
        result = Err("Something went wrong")
        if result.is_err:
            print(result.error)  # "Something went wrong"
    """
    error: E
    
    @property
    def is_ok(self) -> bool:
        return False
    
    @property
    def is_err(self) -> bool:
        return True
    
    def unwrap(self) -> Any:
        """Raises the error since this is Err."""
        raise ValueError(f"Called unwrap on Err: {self.error}")
    
    def unwrap_or(self, default: T) -> T:
        """Return the default since this is Err."""
        return default
    
    def map(self, fn: Callable[[Any], U]) -> "Result[U, E]":
        """Map does nothing on Err."""
        return self  # type: ignore
    
    def flat_map(self, fn: Callable[[Any], "Result[U, E]"]) -> "Result[U, E]":
        """Flat map does nothing on Err."""
        return self  # type: ignore
    
    def __repr__(self) -> str:
        return f"Err({self.error!r})"


# Result is a union of Ok and Err
Result = Union[Ok[T], Err[E]]


def result_from_exception(fn: Callable[[], T]) -> Result[T, Exception]:
    """
    Execute a function and wrap the result or exception.
    
    Example:
        result = result_from_exception(lambda: int("not a number"))
        # Returns Err(ValueError(...))
    """
    try:
        return Ok(fn())
    except Exception as e:
        return Err(e)


# ═══════════════════════════════════════════════════════════════════════════════
# MAYBE TYPE - Optional with Methods
# ═══════════════════════════════════════════════════════════════════════════════


@dataclass(frozen=True)
class Some(Generic[T]):
    """
    Represents a present value.
    
    Part of the Maybe[T] algebraic data type.
    
    Example:
        maybe = Some(42)
        print(maybe.get_or_else(0))  # 42
    """
    value: T
    
    @property
    def is_some(self) -> bool:
        return True
    
    @property
    def is_nothing(self) -> bool:
        return False
    
    def get(self) -> T:
        """Get the value. Safe because this is Some."""
        return self.value
    
    def get_or_else(self, default: T) -> T:
        """Get the value or a default."""
        return self.value
    
    def map(self, fn: Callable[[T], U]) -> "Maybe[U]":
        """Map over the value."""
        return Some(fn(self.value))
    
    def flat_map(self, fn: Callable[[T], "Maybe[U]"]) -> "Maybe[U]":
        """Flat map over the value."""
        return fn(self.value)
    
    def filter(self, predicate: Callable[[T], bool]) -> "Maybe[T]":
        """Filter the value by predicate."""
        if predicate(self.value):
            return self
        return Nothing()
    
    def __repr__(self) -> str:
        return f"Some({self.value!r})"


@dataclass(frozen=True)
class Nothing:
    """
    Represents an absent value.
    
    Part of the Maybe[T] algebraic data type.
    
    Example:
        maybe = Nothing()
        print(maybe.get_or_else(0))  # 0
    """
    
    @property
    def is_some(self) -> bool:
        return False
    
    @property
    def is_nothing(self) -> bool:
        return True
    
    def get(self) -> Any:
        """Raises since this is Nothing."""
        raise ValueError("Called get on Nothing")
    
    def get_or_else(self, default: T) -> T:
        """Return the default since this is Nothing."""
        return default
    
    def map(self, fn: Callable[[Any], U]) -> "Maybe[U]":
        """Map does nothing on Nothing."""
        return self  # type: ignore
    
    def flat_map(self, fn: Callable[[Any], "Maybe[U]"]) -> "Maybe[U]":
        """Flat map does nothing on Nothing."""
        return self  # type: ignore
    
    def filter(self, predicate: Callable[[Any], bool]) -> "Maybe[Any]":
        """Filter does nothing on Nothing."""
        return self
    
    def __repr__(self) -> str:
        return "Nothing()"


# Maybe is a union of Some and Nothing
Maybe = Union[Some[T], Nothing]


def maybe_from_optional(value: Optional[T]) -> Maybe[T]:
    """Convert Optional to Maybe."""
    if value is None:
        return Nothing()
    return Some(value)


# ═══════════════════════════════════════════════════════════════════════════════
# EXECUTION STATES
# ═══════════════════════════════════════════════════════════════════════════════


class ExecutionStatus(Enum):
    """Status of an execution."""
    PENDING = auto()
    RUNNING = auto()
    COMPLETED = auto()
    FAILED = auto()
    CANCELLED = auto()
    TIMEOUT = auto()
    PAUSED = auto()


class Priority(Enum):
    """Execution priority levels."""
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3
    BACKGROUND = 4


class Severity(Enum):
    """Severity levels for events and errors."""
    DEBUG = auto()
    INFO = auto()
    WARNING = auto()
    ERROR = auto()
    CRITICAL = auto()


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIDENCE ENVELOPE
# ═══════════════════════════════════════════════════════════════════════════════


@dataclass
class ConfidenceEnvelope:
    """
    Wraps any value with confidence metadata.
    
    Every cognitive output should be wrapped in a confidence envelope
    for auditability and decision support.
    
    Attributes:
        value: The wrapped value
        confidence: Confidence score (0.0 to 1.0)
        uncertainty: Uncertainty estimate
        evidence: Supporting evidence
        source: Origin of the value
        timestamp: When the value was produced
    """
    value: Any
    confidence: float = 1.0
    uncertainty: float = 0.0
    evidence: List[str] = field(default_factory=list)
    source: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate confidence bounds."""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be in [0, 1], got {self.confidence}")
        if not 0.0 <= self.uncertainty <= 1.0:
            raise ValueError(f"Uncertainty must be in [0, 1], got {self.uncertainty}")
    
    def with_confidence(self, confidence: float) -> "ConfidenceEnvelope":
        """Return a copy with updated confidence."""
        return ConfidenceEnvelope(
            value=self.value,
            confidence=confidence,
            uncertainty=self.uncertainty,
            evidence=self.evidence.copy(),
            source=self.source,
            metadata=self.metadata.copy(),
        )
    
    def add_evidence(self, evidence: str) -> "ConfidenceEnvelope":
        """Return a copy with added evidence."""
        new_evidence = self.evidence.copy()
        new_evidence.append(evidence)
        return ConfidenceEnvelope(
            value=self.value,
            confidence=self.confidence,
            uncertainty=self.uncertainty,
            evidence=new_evidence,
            source=self.source,
            metadata=self.metadata.copy(),
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "value": self.value,
            "confidence": self.confidence,
            "uncertainty": self.uncertainty,
            "evidence": self.evidence,
            "source": self.source,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConfidenceEnvelope":
        """Deserialize from dictionary."""
        return cls(
            value=data["value"],
            confidence=data.get("confidence", 1.0),
            uncertainty=data.get("uncertainty", 0.0),
            evidence=data.get("evidence", []),
            source=data.get("source", ""),
            timestamp=datetime.fromisoformat(data["timestamp"]) if "timestamp" in data else datetime.now(),
            metadata=data.get("metadata", {}),
        )


# ═══════════════════════════════════════════════════════════════════════════════
# EXECUTION CONTEXT
# ═══════════════════════════════════════════════════════════════════════════════


@dataclass
class ExecutionContext:
    """
    Context for execution flow.
    
    Carries metadata through the execution pipeline
    for tracing, auditing, and decision making.
    """
    request_id: str
    trace_id: str
    span_id: str
    
    # Timing
    started_at: datetime = field(default_factory=datetime.now)
    deadline: Optional[datetime] = None
    
    # User context
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    tenant_id: Optional[str] = None
    
    # Execution state
    depth: int = 0
    parent_span_id: Optional[str] = None
    
    # Metadata
    tags: Dict[str, str] = field(default_factory=dict)
    baggage: Dict[str, Any] = field(default_factory=dict)
    
    def child(self, span_id: str) -> "ExecutionContext":
        """Create a child context for nested execution."""
        return ExecutionContext(
            request_id=self.request_id,
            trace_id=self.trace_id,
            span_id=span_id,
            started_at=datetime.now(),
            deadline=self.deadline,
            user_id=self.user_id,
            session_id=self.session_id,
            tenant_id=self.tenant_id,
            depth=self.depth + 1,
            parent_span_id=self.span_id,
            tags=self.tags.copy(),
            baggage=self.baggage.copy(),
        )
    
    def is_expired(self) -> bool:
        """Check if the deadline has passed."""
        if self.deadline is None:
            return False
        return datetime.now() > self.deadline
    
    def remaining_time(self) -> Optional[float]:
        """Get remaining time in seconds until deadline."""
        if self.deadline is None:
            return None
        delta = self.deadline - datetime.now()
        return max(0.0, delta.total_seconds())


# ═══════════════════════════════════════════════════════════════════════════════
# TYPE ALIASES
# ═══════════════════════════════════════════════════════════════════════════════

# Common type aliases for clarity
JsonDict = Dict[str, Any]
JsonList = List[Any]
JsonValue = Union[str, int, float, bool, None, JsonDict, JsonList]

# Message types
Message = Dict[str, str]  # {"role": "user", "content": "..."}
MessageList = List[Message]

# Callback types
Callback = Callable[[Dict[str, Any]], None]
AsyncCallback = Callable[[Dict[str, Any]], Any]  # Awaitable

# Schema types
Schema = Dict[str, Any]  # JSON Schema

# ID types
RequestId = str
TraceId = str
SpanId = str
UserId = str
TenantId = str
