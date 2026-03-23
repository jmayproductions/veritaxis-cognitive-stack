# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Circuit Breaker
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, Generic, Optional, TypeVar
from enum import Enum
import asyncio
import uuid

T = TypeVar('T')


class CircuitState(str, Enum):
    """Circuit breaker states."""
    CLOSED = "closed"       # Normal operation
    OPEN = "open"           # Blocking calls
    HALF_OPEN = "half_open" # Testing if service recovered


@dataclass
class CircuitConfig:
    """Circuit breaker configuration."""
    failure_threshold: int = 5
    success_threshold: int = 2
    timeout_seconds: float = 30.0
    half_open_limit: int = 3


@dataclass
class CircuitStats:
    """Circuit breaker statistics."""
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0
    rejected_calls: int = 0
    state_transitions: int = 0
    last_failure: Optional[datetime] = None
    last_success: Optional[datetime] = None


class CircuitBreaker(Generic[T]):
    """
    Implements circuit breaker pattern for fault tolerance.
    
    States:
    - CLOSED: Normal operation, calls pass through
    - OPEN: Failures exceeded threshold, calls rejected
    - HALF_OPEN: Testing if service recovered
    """
    
    def __init__(
        self,
        name: str,
        config: Optional[CircuitConfig] = None,
    ):
        self.name = name
        self.config = config or CircuitConfig()
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._last_failure_time: Optional[datetime] = None
        self._half_open_calls = 0
        self._stats = CircuitStats()
        self._lock = asyncio.Lock()
    
    @property
    def state(self) -> CircuitState:
        self._check_state_timeout()
        return self._state
    
    def _check_state_timeout(self) -> None:
        """Check if timeout has passed to transition from OPEN to HALF_OPEN."""
        if self._state == CircuitState.OPEN and self._last_failure_time:
            elapsed = datetime.now() - self._last_failure_time
            if elapsed.total_seconds() >= self.config.timeout_seconds:
                self._transition_to(CircuitState.HALF_OPEN)
    
    def _transition_to(self, state: CircuitState) -> None:
        """Transition to a new state."""
        old_state = self._state
        self._state = state
        self._stats.state_transitions += 1
        
        if state == CircuitState.CLOSED:
            self._failure_count = 0
            self._success_count = 0
        elif state == CircuitState.HALF_OPEN:
            self._half_open_calls = 0
    
    async def call(
        self,
        func: Callable[..., T],
        *args,
        fallback: Optional[Callable[..., T]] = None,
        **kwargs,
    ) -> T:
        """
        Execute a function through the circuit breaker.
        
        Args:
            func: Function to execute
            fallback: Fallback function if circuit is open
            
        Returns:
            Result from func or fallback
            
        Raises:
            CircuitOpenError if circuit is open and no fallback
        """
        async with self._lock:
            self._check_state_timeout()
            self._stats.total_calls += 1
            
            if self._state == CircuitState.OPEN:
                self._stats.rejected_calls += 1
                if fallback:
                    return await self._execute(fallback, *args, **kwargs)
                raise CircuitOpenError(f"Circuit '{self.name}' is open")
            
            if self._state == CircuitState.HALF_OPEN:
                if self._half_open_calls >= self.config.half_open_limit:
                    self._stats.rejected_calls += 1
                    if fallback:
                        return await self._execute(fallback, *args, **kwargs)
                    raise CircuitOpenError(f"Circuit '{self.name}' half-open limit reached")
                self._half_open_calls += 1
        
        try:
            result = await self._execute(func, *args, **kwargs)
            await self._record_success()
            return result
        except Exception as e:
            await self._record_failure(e)
            if fallback:
                return await self._execute(fallback, *args, **kwargs)
            raise
    
    async def _execute(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> T:
        """Execute function (sync or async)."""
        if asyncio.iscoroutinefunction(func):
            return await func(*args, **kwargs)
        return func(*args, **kwargs)
    
    async def _record_success(self) -> None:
        """Record a successful call."""
        async with self._lock:
            self._stats.successful_calls += 1
            self._stats.last_success = datetime.now()
            
            if self._state == CircuitState.HALF_OPEN:
                self._success_count += 1
                if self._success_count >= self.config.success_threshold:
                    self._transition_to(CircuitState.CLOSED)
    
    async def _record_failure(self, error: Exception) -> None:
        """Record a failed call."""
        async with self._lock:
            self._stats.failed_calls += 1
            self._stats.last_failure = datetime.now()
            self._last_failure_time = datetime.now()
            self._failure_count += 1
            
            if self._state == CircuitState.HALF_OPEN:
                self._transition_to(CircuitState.OPEN)
            elif self._failure_count >= self.config.failure_threshold:
                self._transition_to(CircuitState.OPEN)
    
    def reset(self) -> None:
        """Reset the circuit breaker."""
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._half_open_calls = 0
        self._last_failure_time = None
    
    def force_open(self) -> None:
        """Force circuit to open state."""
        self._transition_to(CircuitState.OPEN)
        self._last_failure_time = datetime.now()
    
    def force_close(self) -> None:
        """Force circuit to closed state."""
        self._transition_to(CircuitState.CLOSED)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get circuit breaker statistics."""
        return {
            "name": self.name,
            "state": self._state.value,
            "failure_count": self._failure_count,
            "success_count": self._success_count,
            **{
                "total_calls": self._stats.total_calls,
                "successful_calls": self._stats.successful_calls,
                "failed_calls": self._stats.failed_calls,
                "rejected_calls": self._stats.rejected_calls,
                "state_transitions": self._stats.state_transitions,
            },
        }


class CircuitOpenError(Exception):
    """Raised when circuit breaker is open."""
    pass
