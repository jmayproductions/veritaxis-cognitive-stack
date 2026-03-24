"""
FFAP (Failure-First Architecture Pack) Integration Adapter

Wires FFAP's failure-first patterns into S_TIER_LLM_CORE agents
for production-grade failure handling and recovery.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Protocol, TypeVar
from functools import wraps
import asyncio
import logging

logger = logging.getLogger(__name__)

T = TypeVar("T")


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class FailureClass(str, Enum):
    """Classification of failures."""
    TRANSIENT = "transient"         # Retry-able
    PERSISTENT = "persistent"       # Needs intervention
    DEGRADED = "degraded"           # Partial failure
    CATASTROPHIC = "catastrophic"   # System-level
    UNKNOWN = "unknown"


class RecoveryType(str, Enum):
    """Recovery strategy types."""
    RETRY = "retry"
    FALLBACK = "fallback"
    ROLLBACK = "rollback"
    ISOLATION = "isolation"
    ESCALATE = "escalate"
    NONE = "none"


class EscalationLevel(str, Enum):
    """Escalation levels."""
    NONE = "none"
    LOG = "log"
    ALERT = "alert"
    PAGE = "page"
    HUMAN = "human"


@dataclass
class FailureEvent:
    """A recorded failure event."""
    event_id: str
    component: str
    failure_class: FailureClass
    error_type: str
    error_message: str
    stack_trace: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    recovered: bool = False
    recovery_type: Optional[RecoveryType] = None
    escalated: bool = False
    escalation_level: EscalationLevel = EscalationLevel.NONE


@dataclass
class RecoveryResult:
    """Result of a recovery attempt."""
    success: bool
    recovery_type: RecoveryType
    attempts: int
    duration_ms: float
    result: Optional[Any] = None
    fallback_used: bool = False
    error: Optional[str] = None


@dataclass
class FFAPConfig:
    """FFAP integration configuration."""
    # Retry settings
    max_retries: int = 3
    retry_delay_ms: int = 100
    retry_backoff_multiplier: float = 2.0
    
    # Fallback
    enable_fallback: bool = True
    fallback_on_timeout: bool = True
    
    # Timeout
    timeout_seconds: float = 30.0
    
    # Escalation
    escalate_after_retries: int = 3
    default_escalation_level: EscalationLevel = EscalationLevel.ALERT
    
    # Heartbeat
    heartbeat_interval_seconds: int = 30
    silence_threshold_seconds: int = 60
    
    # Circuit breaker
    circuit_breaker_enabled: bool = True
    failure_threshold: int = 5
    recovery_timeout_seconds: int = 60


# ═══════════════════════════════════════════════════════════════════════════════
# PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════

class HealthCheckable(Protocol):
    """Protocol for health-checkable components."""
    def health_check(self) -> Dict[str, Any]: ...


class Recoverable(Protocol):
    """Protocol for recoverable operations."""
    async def execute(self) -> Any: ...
    async def rollback(self) -> bool: ...


# ═══════════════════════════════════════════════════════════════════════════════
# CIRCUIT BREAKER
# ═══════════════════════════════════════════════════════════════════════════════

class CircuitState(str, Enum):
    """Circuit breaker states."""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Blocking calls
    HALF_OPEN = "half_open"  # Testing recovery


class CircuitBreaker:
    """
    Circuit breaker pattern implementation.
    
    Prevents cascading failures by blocking calls to
    failing services.
    """
    
    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        recovery_timeout: float = 60.0,
    ):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        
        self._state = CircuitState.CLOSED
        self._failures = 0
        self._last_failure_time: Optional[datetime] = None
        self._last_success_time: Optional[datetime] = None
    
    @property
    def state(self) -> CircuitState:
        """Get current circuit state."""
        if self._state == CircuitState.OPEN:
            # Check if we should try half-open
            if self._last_failure_time:
                elapsed = (datetime.utcnow() - self._last_failure_time).total_seconds()
                if elapsed >= self.recovery_timeout:
                    self._state = CircuitState.HALF_OPEN
        return self._state
    
    def record_success(self) -> None:
        """Record a successful call."""
        self._failures = 0
        self._state = CircuitState.CLOSED
        self._last_success_time = datetime.utcnow()
    
    def record_failure(self) -> None:
        """Record a failed call."""
        self._failures += 1
        self._last_failure_time = datetime.utcnow()
        
        if self._failures >= self.failure_threshold:
            self._state = CircuitState.OPEN
            logger.warning(f"Circuit breaker '{self.name}' opened after {self._failures} failures")
    
    def allow_request(self) -> bool:
        """Check if requests are allowed."""
        state = self.state  # This may transition OPEN -> HALF_OPEN
        
        if state == CircuitState.CLOSED:
            return True
        elif state == CircuitState.HALF_OPEN:
            return True  # Allow one test request
        else:  # OPEN
            return False
    
    def reset(self) -> None:
        """Reset the circuit breaker."""
        self._state = CircuitState.CLOSED
        self._failures = 0
        self._last_failure_time = None


# ═══════════════════════════════════════════════════════════════════════════════
# FFAP ADAPTER
# ═══════════════════════════════════════════════════════════════════════════════

class FFAPAdapter:
    """
    Adapts FFAP failure-first patterns for agent integration.
    
    Provides:
    - Retry with exponential backoff
    - Fallback strategies
    - Circuit breaker
    - Escalation
    - Health monitoring
    
    Example:
        adapter = FFAPAdapter()
        safe_agent = adapter.wrap(risky_agent)
        result = await safe_agent.process(input)  # Auto-retry, fallback
    """
    
    def __init__(
        self,
        config: Optional[FFAPConfig] = None,
    ):
        self._config = config or FFAPConfig()
        self._events: List[FailureEvent] = []
        self._circuit_breakers: Dict[str, CircuitBreaker] = {}
        self._fallbacks: Dict[str, Callable] = {}
        self._last_heartbeats: Dict[str, datetime] = {}
    
    def get_circuit_breaker(self, name: str) -> CircuitBreaker:
        """Get or create a circuit breaker."""
        if name not in self._circuit_breakers:
            self._circuit_breakers[name] = CircuitBreaker(
                name=name,
                failure_threshold=self._config.failure_threshold,
                recovery_timeout=self._config.recovery_timeout_seconds,
            )
        return self._circuit_breakers[name]
    
    def register_fallback(
        self,
        operation_name: str,
        fallback: Callable[..., Any],
    ) -> None:
        """Register a fallback for an operation."""
        self._fallbacks[operation_name] = fallback
    
    def _classify_failure(self, error: Exception) -> FailureClass:
        """Classify a failure based on error type."""
        error_name = type(error).__name__
        
        # Transient errors
        transient_patterns = [
            "Timeout", "ConnectionError", "TemporaryError",
            "RateLimitError", "RetryableError",
        ]
        if any(p in error_name for p in transient_patterns):
            return FailureClass.TRANSIENT
        
        # Persistent errors
        persistent_patterns = [
            "AuthenticationError", "PermissionError",
            "NotFoundError", "ValidationError",
        ]
        if any(p in error_name for p in persistent_patterns):
            return FailureClass.PERSISTENT
        
        # Catastrophic
        catastrophic_patterns = [
            "OutOfMemoryError", "SystemExit", "KeyboardInterrupt",
        ]
        if any(p in error_name for p in catastrophic_patterns):
            return FailureClass.CATASTROPHIC
        
        return FailureClass.UNKNOWN
    
    def _record_event(
        self,
        component: str,
        error: Exception,
        failure_class: FailureClass,
        recovery_type: Optional[RecoveryType] = None,
        recovered: bool = False,
        escalated: bool = False,
    ) -> FailureEvent:
        """Record a failure event."""
        import uuid
        import traceback
        
        event = FailureEvent(
            event_id=f"evt_{uuid.uuid4().hex[:12]}",
            component=component,
            failure_class=failure_class,
            error_type=type(error).__name__,
            error_message=str(error),
            stack_trace=traceback.format_exc(),
            recovered=recovered,
            recovery_type=recovery_type,
            escalated=escalated,
        )
        
        self._events.append(event)
        return event
    
    async def execute_with_retry(
        self,
        operation: Callable[..., Any],
        *args,
        operation_name: str = "operation",
        **kwargs,
    ) -> RecoveryResult:
        """
        Execute an operation with retry and fallback.
        
        Args:
            operation: Async callable to execute
            operation_name: Name for logging/circuit breaker
            *args, **kwargs: Passed to operation
            
        Returns:
            RecoveryResult with outcome
        """
        import time
        
        start = time.perf_counter()
        
        # Check circuit breaker
        if self._config.circuit_breaker_enabled:
            breaker = self.get_circuit_breaker(operation_name)
            if not breaker.allow_request():
                logger.warning(f"Circuit breaker open for {operation_name}")
                # Try fallback
                if operation_name in self._fallbacks:
                    try:
                        result = self._fallbacks[operation_name](*args, **kwargs)
                        return RecoveryResult(
                            success=True,
                            recovery_type=RecoveryType.FALLBACK,
                            attempts=0,
                            duration_ms=(time.perf_counter() - start) * 1000,
                            result=result,
                            fallback_used=True,
                        )
                    except Exception as e:
                        pass
                
                return RecoveryResult(
                    success=False,
                    recovery_type=RecoveryType.NONE,
                    attempts=0,
                    duration_ms=(time.perf_counter() - start) * 1000,
                    error="Circuit breaker open",
                )
        
        # Retry loop
        attempts = 0
        last_error: Optional[Exception] = None
        delay = self._config.retry_delay_ms / 1000.0
        
        while attempts < self._config.max_retries:
            attempts += 1
            
            try:
                # Execute with timeout
                result = await asyncio.wait_for(
                    operation(*args, **kwargs),
                    timeout=self._config.timeout_seconds,
                )
                
                # Success
                if self._config.circuit_breaker_enabled:
                    self.get_circuit_breaker(operation_name).record_success()
                
                return RecoveryResult(
                    success=True,
                    recovery_type=RecoveryType.RETRY if attempts > 1 else RecoveryType.NONE,
                    attempts=attempts,
                    duration_ms=(time.perf_counter() - start) * 1000,
                    result=result,
                )
                
            except asyncio.TimeoutError as e:
                last_error = e
                failure_class = FailureClass.TRANSIENT
                self._record_event(operation_name, e, failure_class)
                
            except Exception as e:
                last_error = e
                failure_class = self._classify_failure(e)
                self._record_event(operation_name, e, failure_class)
                
                # Don't retry persistent/catastrophic failures
                if failure_class in (FailureClass.PERSISTENT, FailureClass.CATASTROPHIC):
                    break
            
            # Backoff before retry
            if attempts < self._config.max_retries:
                await asyncio.sleep(delay)
                delay *= self._config.retry_backoff_multiplier
        
        # All retries exhausted
        if self._config.circuit_breaker_enabled:
            self.get_circuit_breaker(operation_name).record_failure()
        
        # Try fallback
        if self._config.enable_fallback and operation_name in self._fallbacks:
            try:
                result = self._fallbacks[operation_name](*args, **kwargs)
                self._record_event(
                    operation_name,
                    last_error or Exception("Unknown"),
                    FailureClass.DEGRADED,
                    recovery_type=RecoveryType.FALLBACK,
                    recovered=True,
                )
                
                return RecoveryResult(
                    success=True,
                    recovery_type=RecoveryType.FALLBACK,
                    attempts=attempts,
                    duration_ms=(time.perf_counter() - start) * 1000,
                    result=result,
                    fallback_used=True,
                )
            except Exception as fallback_error:
                logger.error(f"Fallback also failed: {fallback_error}")
        
        # Complete failure
        return RecoveryResult(
            success=False,
            recovery_type=RecoveryType.NONE,
            attempts=attempts,
            duration_ms=(time.perf_counter() - start) * 1000,
            error=str(last_error) if last_error else "Unknown error",
        )
    
    def wrap(
        self,
        component: Any,
        component_name: Optional[str] = None,
    ) -> "FFAPWrappedComponent":
        """
        Wrap a component with FFAP protection.
        
        Args:
            component: The component to wrap
            component_name: Name for logging
            
        Returns:
            FFAPWrappedComponent with failure protection
        """
        name = component_name or type(component).__name__
        return FFAPWrappedComponent(
            component=component,
            adapter=self,
            name=name,
        )
    
    def get_events(
        self,
        component: Optional[str] = None,
        failure_class: Optional[FailureClass] = None,
        limit: int = 100,
    ) -> List[FailureEvent]:
        """Get recorded failure events."""
        events = self._events
        
        if component:
            events = [e for e in events if e.component == component]
        if failure_class:
            events = [e for e in events if e.failure_class == failure_class]
        
        return events[-limit:]
    
    def get_health_report(self) -> Dict[str, Any]:
        """Get system health report."""
        total_events = len(self._events)
        recovered = sum(1 for e in self._events if e.recovered)
        
        breaker_states = {
            name: breaker.state.value
            for name, breaker in self._circuit_breakers.items()
        }
        
        return {
            "total_failure_events": total_events,
            "recovered_count": recovered,
            "recovery_rate": recovered / total_events if total_events > 0 else 1.0,
            "circuit_breakers": breaker_states,
            "last_event": self._events[-1].__dict__ if self._events else None,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# WRAPPED COMPONENT
# ═══════════════════════════════════════════════════════════════════════════════

class FFAPWrappedComponent:
    """
    Component wrapped with FFAP failure protection.
    
    All async method calls are automatically wrapped with
    retry, fallback, and circuit breaker protection.
    """
    
    def __init__(
        self,
        component: Any,
        adapter: FFAPAdapter,
        name: str,
    ):
        self._component = component
        self._adapter = adapter
        self._name = name
    
    def __getattr__(self, name: str) -> Any:
        """Proxy attribute access to wrapped component."""
        attr = getattr(self._component, name)
        
        # Wrap async methods
        if asyncio.iscoroutinefunction(attr):
            @wraps(attr)
            async def wrapped(*args, **kwargs):
                result = await self._adapter.execute_with_retry(
                    attr,
                    *args,
                    operation_name=f"{self._name}.{name}",
                    **kwargs,
                )
                if result.success:
                    return result.result
                else:
                    raise Exception(f"Operation failed: {result.error}")
            return wrapped
        
        return attr
    
    @property
    def health(self) -> Dict[str, Any]:
        """Get health status of wrapped component."""
        return self._adapter.get_health_report()


# ═══════════════════════════════════════════════════════════════════════════════
# DECORATORS
# ═══════════════════════════════════════════════════════════════════════════════

def failure_first(
    adapter: FFAPAdapter,
    operation_name: Optional[str] = None,
):
    """
    Decorator for failure-first protection.
    
    Example:
        @failure_first(ffap_adapter)
        async def risky_operation():
            ...
    """
    def decorator(func: Callable):
        op_name = operation_name or func.__name__
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            result = await adapter.execute_with_retry(
                func,
                *args,
                operation_name=op_name,
                **kwargs,
            )
            if result.success:
                return result.result
            raise Exception(f"Operation {op_name} failed: {result.error}")
        
        return wrapper
    return decorator


# ═══════════════════════════════════════════════════════════════════════════════
# FACTORY
# ═══════════════════════════════════════════════════════════════════════════════

def create_ffap_adapter(
    max_retries: int = 3,
    timeout_seconds: float = 30.0,
    circuit_breaker: bool = True,
) -> FFAPAdapter:
    """
    Factory for creating FFAP adapter.
    
    Args:
        max_retries: Maximum retry attempts
        timeout_seconds: Timeout per attempt
        circuit_breaker: Enable circuit breaker
        
    Returns:
        Configured FFAPAdapter
    """
    config = FFAPConfig(
        max_retries=max_retries,
        timeout_seconds=timeout_seconds,
        circuit_breaker_enabled=circuit_breaker,
    )
    return FFAPAdapter(config)


__all__ = [
    "FFAPAdapter",
    "FFAPConfig",
    "FFAPWrappedComponent",
    "FailureEvent",
    "FailureClass",
    "RecoveryType",
    "RecoveryResult",
    "CircuitBreaker",
    "CircuitState",
    "failure_first",
    "create_ffap_adapter",
]
