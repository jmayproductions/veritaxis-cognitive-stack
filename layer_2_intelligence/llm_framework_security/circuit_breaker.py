"""
Circuit Breaker - Prevent cascading failures in distributed systems.

⚠️ DEPRECATED: This module is deprecated and will be removed in a future version.
Please use S_TIER_LLM_CORE.reliability.circuit_breaker instead.

Implements the circuit breaker pattern for resilient external service calls.
"""

import warnings
warnings.warn(
    "llm_framework.security.circuit_breaker is deprecated. "
    "Use S_TIER_LLM_CORE.reliability.circuit_breaker instead. "
    "This module will be removed in a future version.",
    DeprecationWarning,
    stacklevel=2
)

import time
import threading
from typing import Callable, Any, Optional, Dict
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta


class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if service recovered


@dataclass
class CircuitBreakerConfig:
    """Circuit breaker configuration."""
    failure_threshold: int = 5  # Open after N failures
    success_threshold: int = 2  # Close after N successes in half-open
    timeout_seconds: int = 60   # Time to wait before half-open
    call_timeout_seconds: int = 30  # Individual call timeout


class CircuitBreakerError(Exception):
    """Circuit breaker is open."""
    def __init__(self, service_name: str, retry_after: int):
        self.service_name = service_name
        self.retry_after = retry_after
        super().__init__(
            f"Circuit breaker open for {service_name}. "
            f"Retry after {retry_after} seconds."
        )


class CircuitBreaker:
    """
    Circuit breaker for external service calls.
    
    Prevents cascading failures by failing fast when a service is down.
    
    States:
    - CLOSED: Normal operation, requests pass through
    - OPEN: Service failing, reject all requests immediately
    - HALF_OPEN: Testing recovery, allow limited requests
    
    Example:
        breaker = CircuitBreaker("openai_api")
        
        try:
            result = breaker.call(lambda: openai.chat.completions.create(...))
        except CircuitBreakerError:
            # Service is down, use fallback
            result = fallback_response()
    """
    
    def __init__(
        self,
        name: str,
        config: Optional[CircuitBreakerConfig] = None
    ):
        """
        Initialize circuit breaker.
        
        Args:
            name: Service name
            config: Circuit breaker configuration
        """
        self.name = name
        self.config = config or CircuitBreakerConfig()
        
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._last_failure_time: Optional[float] = None
        self._lock = threading.Lock()
    
    @property
    def state(self) -> CircuitState:
        """Get current circuit state."""
        with self._lock:
            # Auto-transition from OPEN to HALF_OPEN after timeout
            if (
                self._state == CircuitState.OPEN
                and self._last_failure_time
                and time.time() - self._last_failure_time >= self.config.timeout_seconds
            ):
                self._state = CircuitState.HALF_OPEN
                self._success_count = 0
            
            return self._state
    
    def call(self, func: Callable[[], Any], *args, **kwargs) -> Any:
        """
        Execute function with circuit breaker protection.
        
        Args:
            func: Function to execute
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
            
        Raises:
            CircuitBreakerError: If circuit is open
            Exception: Original exception if call fails
        """
        current_state = self.state
        
        # Reject if circuit is open
        if current_state == CircuitState.OPEN:
            retry_after = int(
                self.config.timeout_seconds - (time.time() - self._last_failure_time)
            )
            raise CircuitBreakerError(self.name, max(0, retry_after))
        
        # Allow limited calls in half-open state
        if current_state == CircuitState.HALF_OPEN:
            # Only allow one call at a time in half-open
            if not self._lock.acquire(blocking=False):
                raise CircuitBreakerError(self.name, 1)
        
        try:
            # Execute function with timeout
            start_time = time.time()
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            
            # Check timeout
            if duration > self.config.call_timeout_seconds:
                raise TimeoutError(
                    f"Call to {self.name} timed out after {duration:.2f}s"
                )
            
            # Success - record and potentially close circuit
            self._on_success()
            
            return result
            
        except Exception as e:
            # Failure - record and potentially open circuit
            self._on_failure()
            raise
        
        finally:
            if current_state == CircuitState.HALF_OPEN:
                self._lock.release()
    
    def _on_success(self):
        """Handle successful call."""
        with self._lock:
            if self._state == CircuitState.HALF_OPEN:
                self._success_count += 1
                
                # Close circuit after enough successes
                if self._success_count >= self.config.success_threshold:
                    self._state = CircuitState.CLOSED
                    self._failure_count = 0
                    self._success_count = 0
            
            elif self._state == CircuitState.CLOSED:
                # Reset failure count on success
                self._failure_count = 0
    
    def _on_failure(self):
        """Handle failed call."""
        with self._lock:
            self._failure_count += 1
            self._last_failure_time = time.time()
            
            # Open circuit after too many failures
            if self._failure_count >= self.config.failure_threshold:
                self._state = CircuitState.OPEN
            
            # Reopen if half-open test fails
            if self._state == CircuitState.HALF_OPEN:
                self._state = CircuitState.OPEN
                self._success_count = 0
    
    def reset(self):
        """Manually reset circuit breaker to closed state."""
        with self._lock:
            self._state = CircuitState.CLOSED
            self._failure_count = 0
            self._success_count = 0
            self._last_failure_time = None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get circuit breaker statistics."""
        return {
            "name": self.name,
            "state": self.state.value,
            "failure_count": self._failure_count,
            "success_count": self._success_count,
            "last_failure": datetime.fromtimestamp(self._last_failure_time).isoformat() if self._last_failure_time else None,
        }


class CircuitBreakerManager:
    """
    Manages multiple circuit breakers for different services.
    
    Example:
        manager = CircuitBreakerManager()
        
        # Register services
        manager.register("openai", CircuitBreakerConfig(failure_threshold=3))
        manager.register("anthropic", CircuitBreakerConfig(failure_threshold=5))
        
        # Use circuit breakers
        result = manager.call("openai", lambda: openai_api_call())
    """
    
    def __init__(self):
        """Initialize circuit breaker manager."""
        self._breakers: Dict[str, CircuitBreaker] = {}
        self._lock = threading.Lock()
    
    def register(
        self,
        name: str,
        config: Optional[CircuitBreakerConfig] = None
    ) -> CircuitBreaker:
        """
        Register a circuit breaker for a service.
        
        Args:
            name: Service name
            config: Circuit breaker configuration
            
        Returns:
            Circuit breaker instance
        """
        with self._lock:
            if name not in self._breakers:
                self._breakers[name] = CircuitBreaker(name, config)
            return self._breakers[name]
    
    def get(self, name: str) -> Optional[CircuitBreaker]:
        """Get circuit breaker by name."""
        return self._breakers.get(name)
    
    def call(
        self,
        name: str,
        func: Callable[[], Any],
        *args,
        **kwargs
    ) -> Any:
        """
        Execute function with circuit breaker protection.
        
        Args:
            name: Service name
            func: Function to execute
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
        """
        breaker = self.get(name)
        if not breaker:
            # Auto-register with default config
            breaker = self.register(name)
        
        return breaker.call(func, *args, **kwargs)
    
    def get_all_stats(self) -> Dict[str, Dict[str, Any]]:
        """Get statistics for all circuit breakers."""
        return {
            name: breaker.get_stats()
            for name, breaker in self._breakers.items()
        }
    
    def reset_all(self):
        """Reset all circuit breakers."""
        for breaker in self._breakers.values():
            breaker.reset()


# Global circuit breaker manager
_global_manager: Optional[CircuitBreakerManager] = None


def get_circuit_breaker_manager() -> CircuitBreakerManager:
    """Get global circuit breaker manager."""
    global _global_manager
    if _global_manager is None:
        _global_manager = CircuitBreakerManager()
    return _global_manager


def set_circuit_breaker_manager(manager: CircuitBreakerManager):
    """Set global circuit breaker manager."""
    global _global_manager
    _global_manager = manager


__all__ = [
    'CircuitBreaker',
    'CircuitBreakerManager',
    'CircuitBreakerConfig',
    'CircuitBreakerError',
    'CircuitState',
    'get_circuit_breaker_manager',
    'set_circuit_breaker_manager',
]
