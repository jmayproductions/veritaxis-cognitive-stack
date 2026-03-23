# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Circuit Breaker
# ═══════════════════════════════════════════════════════════════════════════════
# Prevents cascade failures by cutting off failing components.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from ...core import BaseModule, Result, Ok, Err, CoreException


T = TypeVar('T')


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = auto()      # Normal operation
    OPEN = auto()        # Blocking all calls
    HALF_OPEN = auto()   # Testing if service recovered


class CircuitOpenError(Exception):
    """Raised when circuit is open."""
    
    def __init__(
        self,
        circuit_name: str,
        message: str = "Circuit breaker is open",
        time_until_retry: Optional[timedelta] = None,
    ):
        super().__init__(message)
        self.circuit_name = circuit_name
        self.time_until_retry = time_until_retry


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker."""
    failure_threshold: int = 5           # Failures before opening
    success_threshold: int = 3           # Successes in half-open to close
    timeout: timedelta = field(default_factory=lambda: timedelta(seconds=30))
    half_open_max_calls: int = 3         # Max calls in half-open state
    
    # Failure detection
    failure_rate_threshold: float = 0.5  # 50% failure rate triggers open
    sample_window: timedelta = field(default_factory=lambda: timedelta(minutes=1))
    min_calls_in_window: int = 10
    
    # Timeout handling
    call_timeout: timedelta = field(default_factory=lambda: timedelta(seconds=10))
    slow_call_threshold: timedelta = field(default_factory=lambda: timedelta(seconds=5))
    slow_call_rate_threshold: float = 0.5


@dataclass
class CircuitMetrics:
    """Metrics for circuit breaker."""
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0
    rejected_calls: int = 0
    slow_calls: int = 0
    state_changes: List[Dict[str, Any]] = field(default_factory=list)
    last_failure_time: Optional[datetime] = None
    last_success_time: Optional[datetime] = None


# ═══════════════════════════════════════════════════════════════════════════════
# CIRCUIT BREAKER
# ═══════════════════════════════════════════════════════════════════════════════

class CircuitBreaker(BaseModule):
    """
    Circuit breaker for preventing cascade failures.
    
    States:
    - CLOSED: Normal operation, calls pass through
    - OPEN: Failures exceeded threshold, rejecting calls
    - HALF_OPEN: Testing if service recovered
    
    Example:
        breaker = CircuitBreaker(
            name="openai",
            config=CircuitBreakerConfig(failure_threshold=5),
        )
        
        result = await breaker.call(api_function, arg1, arg2)
    """
    
    MODULE_NAME: ClassVar[str] = "CircuitBreaker"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"circuit_breaker", "failure_containment"}
    
    def __init__(
        self,
        name: str,
        config: Optional[CircuitBreakerConfig] = None,
        **kwargs,
    ):
        """
        Initialize circuit breaker.
        
        Args:
            name: Circuit breaker name
            config: Configuration
            **kwargs: BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._name = name
        self._config = config or CircuitBreakerConfig()
        self._state = CircuitState.CLOSED
        self._metrics = CircuitMetrics()
        
        # Tracking
        self._consecutive_failures = 0
        self._consecutive_successes = 0
        self._half_open_calls = 0
        self._opened_at: Optional[datetime] = None
        
        # Recent calls for rate calculation
        self._recent_calls: List[Dict[str, Any]] = []
        
        # State change listeners
        self._listeners: List[Callable[[CircuitState, CircuitState], None]] = []
    
    @property
    def name(self) -> str:
        """Get circuit name."""
        return self._name
    
    @property
    def state(self) -> CircuitState:
        """Get current state."""
        return self._state
    
    @property
    def metrics(self) -> CircuitMetrics:
        """Get circuit metrics."""
        return self._metrics
    
    def add_state_listener(
        self,
        listener: Callable[[CircuitState, CircuitState], None],
    ) -> None:
        """Add a state change listener."""
        self._listeners.append(listener)
    
    def _change_state(self, new_state: CircuitState) -> None:
        """Change circuit state."""
        if new_state == self._state:
            return
        
        old_state = self._state
        self._state = new_state
        
        self._metrics.state_changes.append({
            "from": old_state.name,
            "to": new_state.name,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        self._logger.info(f"Circuit {self._name}: {old_state.name} -> {new_state.name}")
        
        # Notify listeners
        for listener in self._listeners:
            try:
                listener(old_state, new_state)
            except Exception:
                pass
    
    def _should_open(self) -> bool:
        """Check if circuit should open based on metrics."""
        # Check consecutive failures
        if self._consecutive_failures >= self._config.failure_threshold:
            return True
        
        # Check failure rate
        self._prune_old_calls()
        
        if len(self._recent_calls) >= self._config.min_calls_in_window:
            failures = sum(1 for c in self._recent_calls if not c["success"])
            rate = failures / len(self._recent_calls)
            if rate >= self._config.failure_rate_threshold:
                return True
        
        return False
    
    def _should_close(self) -> bool:
        """Check if circuit should close."""
        return self._consecutive_successes >= self._config.success_threshold
    
    def _should_try_half_open(self) -> bool:
        """Check if circuit should transition to half-open."""
        if self._opened_at is None:
            return False
        
        elapsed = datetime.utcnow() - self._opened_at
        return elapsed >= self._config.timeout
    
    def _prune_old_calls(self) -> None:
        """Remove calls outside the sample window."""
        cutoff = datetime.utcnow() - self._config.sample_window
        self._recent_calls = [
            c for c in self._recent_calls
            if datetime.fromisoformat(c["timestamp"]) > cutoff
        ]
    
    def _record_call(
        self,
        success: bool,
        duration: timedelta,
    ) -> None:
        """Record a call result."""
        now = datetime.utcnow()
        
        self._metrics.total_calls += 1
        
        if success:
            self._metrics.successful_calls += 1
            self._metrics.last_success_time = now
            self._consecutive_successes += 1
            self._consecutive_failures = 0
        else:
            self._metrics.failed_calls += 1
            self._metrics.last_failure_time = now
            self._consecutive_failures += 1
            self._consecutive_successes = 0
        
        # Track slow calls
        if duration >= self._config.slow_call_threshold:
            self._metrics.slow_calls += 1
        
        self._recent_calls.append({
            "success": success,
            "duration_ms": duration.total_seconds() * 1000,
            "timestamp": now.isoformat(),
        })
    
    def _can_execute(self) -> Result[bool, CircuitOpenError]:
        """Check if execution is allowed."""
        if self._state == CircuitState.CLOSED:
            return Ok(True)
        
        if self._state == CircuitState.OPEN:
            if self._should_try_half_open():
                self._change_state(CircuitState.HALF_OPEN)
                self._half_open_calls = 0
            else:
                time_until_retry = None
                if self._opened_at:
                    elapsed = datetime.utcnow() - self._opened_at
                    time_until_retry = self._config.timeout - elapsed
                
                self._metrics.rejected_calls += 1
                return Err(CircuitOpenError(
                    self._name,
                    f"Circuit {self._name} is open",
                    time_until_retry,
                ))
        
        if self._state == CircuitState.HALF_OPEN:
            if self._half_open_calls >= self._config.half_open_max_calls:
                self._metrics.rejected_calls += 1
                return Err(CircuitOpenError(
                    self._name,
                    f"Circuit {self._name} half-open limit reached",
                ))
            self._half_open_calls += 1
        
        return Ok(True)
    
    def _handle_success(self) -> None:
        """Handle successful call."""
        if self._state == CircuitState.HALF_OPEN:
            if self._should_close():
                self._change_state(CircuitState.CLOSED)
    
    def _handle_failure(self) -> None:
        """Handle failed call."""
        if self._state == CircuitState.HALF_OPEN:
            # Single failure in half-open reopens
            self._change_state(CircuitState.OPEN)
            self._opened_at = datetime.utcnow()
        
        elif self._state == CircuitState.CLOSED:
            if self._should_open():
                self._change_state(CircuitState.OPEN)
                self._opened_at = datetime.utcnow()
    
    async def call(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> Result[T, Exception]:
        """
        Execute a function through the circuit breaker.
        
        Args:
            func: Function to execute
            *args: Positional arguments
            **kwargs: Keyword arguments
            
        Returns:
            Result containing return value or error
        """
        # Check if we can execute
        can_execute = self._can_execute()
        if can_execute.is_err():
            return Err(can_execute.error)
        
        start_time = datetime.utcnow()
        
        try:
            # Execute with timeout
            result = await asyncio.wait_for(
                self._execute(func, *args, **kwargs),
                timeout=self._config.call_timeout.total_seconds(),
            )
            
            duration = datetime.utcnow() - start_time
            self._record_call(success=True, duration=duration)
            self._handle_success()
            
            return Ok(result)
            
        except asyncio.TimeoutError:
            duration = datetime.utcnow() - start_time
            self._record_call(success=False, duration=duration)
            self._handle_failure()
            return Err(TimeoutError(f"Call timed out after {self._config.call_timeout}"))
            
        except Exception as e:
            duration = datetime.utcnow() - start_time
            self._record_call(success=False, duration=duration)
            self._handle_failure()
            return Err(e)
    
    async def _execute(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> T:
        """Execute function."""
        result = func(*args, **kwargs)
        if hasattr(result, '__await__'):
            result = await result
        return result
    
    def reset(self) -> None:
        """Manually reset the circuit to closed state."""
        self._change_state(CircuitState.CLOSED)
        self._consecutive_failures = 0
        self._consecutive_successes = 0
        self._half_open_calls = 0
        self._opened_at = None
    
    def force_open(self) -> None:
        """Manually open the circuit."""
        self._change_state(CircuitState.OPEN)
        self._opened_at = datetime.utcnow()
