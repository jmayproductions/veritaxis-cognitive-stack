"""
Circuit Breaker Pattern - Resource Exhaustion Protection
========================================================

Implements circuit breaker + backpressure for resource-intensive operations.
Prevents cascading failures from overload.

HARDENING (Phase 3):
- Circuit breaker pattern for external service calls (CROSS-007)
- Backpressure detection and handling
- Automatic recovery with exponential backoff
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Callable, TypeVar, Generic, Optional, Any
from datetime import datetime, timedelta
import time
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')


class CircuitState(Enum):
    """Circuit breaker state."""
    CLOSED = "closed"          # Normal operation
    OPEN = "open"              # Failing, reject all
    HALF_OPEN = "half_open"    # Testing recovery


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker."""
    failure_threshold: int = 5          # Failures before opening
    success_threshold: int = 2          # Successes to close from half-open
    timeout_seconds: int = 60           # Time before trying half-open
    backoff_multiplier: float = 2.0     # Exponential backoff factor
    max_timeout: int = 3600             # Max timeout (1 hour)


@dataclass
class CircuitBreakerMetrics:
    """Metrics for circuit breaker."""
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0
    rejected_calls: int = 0
    last_failure_time: Optional[datetime] = None
    last_success_time: Optional[datetime] = None
    state_changes: int = 0


class CircuitBreaker(Generic[T]):
    """
    Circuit breaker for protecting against cascading failures.
    
    States:
    - CLOSED: Normal operation, calls pass through
    - OPEN: Failures detected, calls rejected immediately
    - HALF_OPEN: Testing recovery, limited calls allowed
    """
    
    def __init__(
        self,
        name: str,
        config: Optional[CircuitBreakerConfig] = None
    ):
        """Initialize circuit breaker.
        
        Args:
            name: Name for logging
            config: CircuitBreakerConfig (uses defaults if None)
        """
        self.name = name
        self.config = config or CircuitBreakerConfig()
        self.state = CircuitState.CLOSED
        self.metrics = CircuitBreakerMetrics()
        self.failure_count = 0
        self.success_count = 0
        self.last_state_change = datetime.now()
        self.current_timeout = self.config.timeout_seconds
    
    def call(
        self,
        func: Callable[..., T],
        *args,
        **kwargs
    ) -> T:
        """Execute function through circuit breaker.
        
        Args:
            func: Function to call
            *args: Positional arguments
            **kwargs: Keyword arguments
        
        Returns:
            Function result
        
        Raises:
            CircuitBreakerOpenError: If circuit is open
        """
        self.metrics.total_calls += 1
        
        # CLOSED: Normal operation
        if self.state == CircuitState.CLOSED:
            return self._call_closed(func, args, kwargs)
        
        # OPEN: Reject calls or test recovery
        elif self.state == CircuitState.OPEN:
            return self._call_open(func, args, kwargs)
        
        # HALF_OPEN: Limited calls allowed
        elif self.state == CircuitState.HALF_OPEN:
            return self._call_half_open(func, args, kwargs)
    
    def _call_closed(self, func: Callable, args: tuple, kwargs: dict) -> Any:
        """Call in CLOSED state (normal operation)."""
        try:
            result = func(*args, **kwargs)
            self.metrics.successful_calls += 1
            self.metrics.last_success_time = datetime.now()
            self.failure_count = 0  # Reset failures
            return result
        except Exception as e:
            self.failure_count += 1
            self.metrics.failed_calls += 1
            self.metrics.last_failure_time = datetime.now()
            
            # Open circuit if threshold exceeded
            if self.failure_count >= self.config.failure_threshold:
                self._change_state(CircuitState.OPEN)
                logger.warning(
                    f"Circuit breaker '{self.name}' opened after "
                    f"{self.failure_count} failures"
                )
            
            raise
    
    def _call_open(self, func: Callable, args: tuple, kwargs: dict) -> Any:
        """Call in OPEN state (reject or test recovery)."""
        # Check if timeout expired to try recovery
        time_since_change = (datetime.now() - self.last_state_change).total_seconds()
        
        if time_since_change >= self.current_timeout:
            # Try recovery with HALF_OPEN
            self._change_state(CircuitState.HALF_OPEN)
            self.success_count = 0
            return self._call_half_open(func, args, kwargs)
        else:
            # Still in OPEN, reject call
            self.metrics.rejected_calls += 1
            raise CircuitBreakerOpenError(
                f"Circuit breaker '{self.name}' is open. "
                f"Retry in {self.current_timeout - time_since_change:.0f}s"
            )
    
    def _call_half_open(self, func: Callable, args: tuple, kwargs: dict) -> Any:
        """Call in HALF_OPEN state (test recovery)."""
        try:
            result = func(*args, **kwargs)
            self.metrics.successful_calls += 1
            self.metrics.last_success_time = datetime.now()
            self.success_count += 1
            
            # Close circuit if enough successes
            if self.success_count >= self.config.success_threshold:
                self._change_state(CircuitState.CLOSED)
                self.failure_count = 0
                self.current_timeout = self.config.timeout_seconds
                logger.info(f"Circuit breaker '{self.name}' closed (recovered)")
            
            return result
        except Exception as e:
            self.metrics.failed_calls += 1
            self.metrics.last_failure_time = datetime.now()
            
            # Reopen circuit on failure
            self._change_state(CircuitState.OPEN)
            self._increase_timeout()
            logger.warning(
                f"Circuit breaker '{self.name}' reopened. "
                f"Next retry in {self.current_timeout}s"
            )
            raise
    
    def _change_state(self, new_state: CircuitState):
        """Change circuit state."""
        if new_state != self.state:
            old_state = self.state
            self.state = new_state
            self.last_state_change = datetime.now()
            self.metrics.state_changes += 1
            logger.info(f"Circuit '{self.name}': {old_state.value} → {new_state.value}")
    
    def _increase_timeout(self):
        """Increase timeout with exponential backoff."""
        self.current_timeout = min(
            int(self.current_timeout * self.config.backoff_multiplier),
            self.config.max_timeout
        )
    
    def reset(self):
        """Manually reset circuit to CLOSED."""
        self._change_state(CircuitState.CLOSED)
        self.failure_count = 0
        self.success_count = 0
        self.current_timeout = self.config.timeout_seconds
        logger.info(f"Circuit breaker '{self.name}' manually reset")
    
    def get_metrics(self) -> CircuitBreakerMetrics:
        """Get current metrics."""
        return self.metrics


class CircuitBreakerOpenError(Exception):
    """Raised when circuit breaker is open."""
    pass


class BackpressureHandler:
    """Detects and handles resource exhaustion backpressure."""
    
    def __init__(self, threshold: float = 0.8):
        """Initialize backpressure handler.
        
        Args:
            threshold: Ratio of resource usage that triggers backpressure (0.0-1.0)
        """
        self.threshold = threshold
        self.is_backpressure_active = False
    
    def check_backpressure(self, current_usage: float, max_capacity: float) -> bool:
        """Check if backpressure should be activated.
        
        Args:
            current_usage: Current resource usage
            max_capacity: Maximum capacity
        
        Returns:
            True if backpressure should be activated
        """
        usage_ratio = current_usage / max_capacity if max_capacity > 0 else 0.0
        
        if usage_ratio >= self.threshold:
            self.is_backpressure_active = True
            logger.warning(
                f"Backpressure activated: {usage_ratio*100:.1f}% capacity used"
            )
            return True
        else:
            if self.is_backpressure_active:
                self.is_backpressure_active = False
                logger.info(f"Backpressure deactivated: {usage_ratio*100:.1f}% capacity")
            return False
    
    def should_reject(self) -> bool:
        """Check if requests should be rejected due to backpressure."""
        return self.is_backpressure_active
