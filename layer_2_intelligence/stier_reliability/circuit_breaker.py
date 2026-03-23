"""
Circuit Breaker Pattern
========================

Prevents cascading failures by stopping requests to failing services.

States:
- CLOSED: Normal operation, requests flow through
- OPEN: Circuit is open, requests fail fast
- HALF_OPEN: Testing if service recovered

Features:
- Automatic state transitions
- Configurable failure thresholds
- Timeout and recovery logic
- Success rate tracking
- Thread-safe implementation

Example:
```python
from S_TIER_LLM_CORE.reliability import CircuitBreaker, CircuitConfig

config = CircuitConfig(
    failure_threshold=5,
    timeout_seconds=60,
    half_open_max_calls=3,
)

breaker = CircuitBreaker("api_service", config)

@breaker.protected
def call_api():
    return requests.get("https://api.example.com")

try:
    result = call_api()
except CircuitBreakerError:
    # Circuit is open, fail fast
    return cached_response
```
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Callable, Optional, Any, TypeVar, ParamSpec
from enum import Enum
import threading
import time
import logging
import hmac
from functools import wraps

logger = logging.getLogger(__name__)

P = ParamSpec('P')
T = TypeVar('T')


# ============================================================================
# ENUMS
# ============================================================================

class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"        # Normal operation
    OPEN = "open"            # Failing, block requests
    HALF_OPEN = "half_open"  # Testing recovery


# ============================================================================
# EXCEPTIONS
# ============================================================================

class CircuitBreakerError(Exception):
    """Raised when circuit breaker is open."""
    
    def __init__(self, name: str, state: CircuitState, message: str = None):
        self.name = name
        self.state = state
        self.message = message or f"Circuit breaker '{name}' is {state.value}"
        super().__init__(self.message)


# ============================================================================
# CONFIGURATION
# ============================================================================

@dataclass
class CircuitConfig:
    """Circuit breaker configuration."""
    
    # Failure threshold to open circuit
    failure_threshold: int = 5
    
    # Success threshold to close from half-open
    success_threshold: int = 2
    
    # Time to wait before trying half-open (seconds)
    timeout_seconds: float = 60.0
    
    # Maximum calls allowed in half-open state
    half_open_max_calls: int = 3
    
    # Window size for failure rate calculation (seconds)
    window_seconds: float = 60.0
    
    # Expected exceptions that count as failures
    expected_exceptions: tuple = (Exception,)


# ============================================================================
# CIRCUIT BREAKER
# ============================================================================

class CircuitBreaker:
    """
    Production-grade circuit breaker implementation.
    
    Protects against cascading failures by stopping requests
    to failing services and allowing time for recovery.
    
    Thread Safety:
        Thread-safe for concurrent use.
    """
    
    def __init__(
        self,
        name: str,
        config: Optional[CircuitConfig] = None,
    ):
        """
        Initialize circuit breaker.
        
        Args:
            name: Unique identifier for this breaker
            config: Circuit breaker configuration
            
        Raises:
            ValueError: If name is empty or config is invalid
        """
        # Validate inputs
        if not isinstance(name, str) or not name.strip():
            logger.error(f"❌ CircuitBreaker validation failed: name must be non-empty string (got: {type(name).__name__})")
            raise ValueError("Circuit breaker name must be non-empty string")
        
        # Security: Sanitize name - only alphanumeric, underscore, hyphen, space
        original_name = name
        sanitized_name = ''.join(c for c in name if c.isalnum() or c in ('_', '-', ' '))
        if sanitized_name != name:
            logger.warning(f"⚠️ CircuitBreaker name sanitized: '{name}' → '{sanitized_name.strip()}'")
            name = sanitized_name.strip()
            if not name:
                raise ValueError("Circuit breaker name contains only invalid characters")
        
        if config is not None and not isinstance(config, CircuitConfig):
            logger.error(f"❌ CircuitBreaker validation failed: config must be CircuitConfig or None (got: {type(config).__name__})")
            raise ValueError("Config must be CircuitConfig instance or None")
        
        # Validate config values
        if config:
            if config.failure_threshold <= 0:
                logger.error(f"❌ CircuitBreaker validation failed: failure_threshold must be > 0 (got: {config.failure_threshold})")
                raise ValueError("failure_threshold must be > 0")
            if config.success_threshold <= 0:
                logger.error(f"❌ CircuitBreaker validation failed: success_threshold must be > 0 (got: {config.success_threshold})")
                raise ValueError("success_threshold must be > 0")
            if config.timeout_seconds < 0:
                logger.error(f"❌ CircuitBreaker validation failed: timeout_seconds must be >= 0 (got: {config.timeout_seconds})")
                raise ValueError("timeout_seconds must be >= 0")
            if config.half_open_max_calls <= 0:
                logger.error(f"❌ CircuitBreaker validation failed: half_open_max_calls must be > 0 (got: {config.half_open_max_calls})")
                raise ValueError("half_open_max_calls must be > 0")
        
        self.name = name.strip()
        self.config = config or CircuitConfig()
        
        # State management
        self.state = CircuitState.CLOSED
        self._lock = threading.RLock()
        
        # Counters
        self.failure_count = 0
        self.success_count = 0
        self.half_open_calls = 0
        
        # Timing
        self.last_failure_time: Optional[datetime] = None
        self.opened_at: Optional[datetime] = None
        
        # Statistics
        self.stats = {
            "total_calls": 0,
            "successful_calls": 0,
            "failed_calls": 0,
            "rejected_calls": 0,
            "state_changes": 0,
        }
        
        logger.info(f"⚡ CircuitBreaker '{name}' initialized")
    
    # ========================================================================
    # DECORATOR
    # ========================================================================
    
    def protected(self, func: Callable[P, T]) -> Callable[P, T]:
        """
        Decorator to protect a function with circuit breaker.
        
        Args:
            func: Function to protect
        
        Returns:
            Wrapped function
        """
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            return self.call(func, *args, **kwargs)
        return wrapper
    
    # ========================================================================
    # CALL EXECUTION
    # ========================================================================
    
    def call(self, func: Callable[P, T], *args: P.args, **kwargs: P.kwargs) -> T:
        """
        Execute function through circuit breaker.
        
        Args:
            func: Function to execute (must be callable)
            *args: Positional arguments
            **kwargs: Keyword arguments
        
        Returns:
            Function result
        
        Raises:
            CircuitBreakerError: If circuit is open
            ValueError: If func is not callable
        """
        # Validate callable
        if not callable(func):
            logger.error(f"❌ CircuitBreaker '{self.name}' call() validation failed: Function must be callable (got: {type(func).__name__})")
            raise ValueError("Function must be callable")
        
        with self._lock:
            self.stats["total_calls"] += 1
            
            # Check if we should allow the call
            if not self._should_allow_call():
                self.stats["rejected_calls"] += 1
                raise CircuitBreakerError(self.name, self.state)
            
            # Track half-open calls
            if self.state == CircuitState.HALF_OPEN:
                self.half_open_calls += 1
        
        # Execute function with error handling
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        
        except self.config.expected_exceptions as e:
            self._on_failure()
            logger.debug(f"⚡ Circuit breaker '{self.name}' recorded failure: {e}")
            raise
        except Exception as e:
            # Unexpected exception - log but don't treat as circuit failure
            logger.error(f"⚡ Circuit breaker '{self.name}' unexpected error: {e}")
            raise
    
    def _should_allow_call(self) -> bool:
        """Check if call should be allowed based on current state."""
        
        # CLOSED: Always allow
        if self.state == CircuitState.CLOSED:
            return True
        
        # OPEN: Check if timeout expired
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self._transition_to_half_open()
                return True
            return False
        
        # HALF_OPEN: Allow limited calls
        if self.state == CircuitState.HALF_OPEN:
            return self.half_open_calls < self.config.half_open_max_calls
        
        return False
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset."""
        if not self.opened_at:
            return False
        
        elapsed = (datetime.now() - self.opened_at).total_seconds()
        return elapsed >= self.config.timeout_seconds
    
    # ========================================================================
    # STATE TRANSITIONS
    # ========================================================================
    
    def _on_success(self):
        """Handle successful call."""
        with self._lock:
            self.stats["successful_calls"] += 1
            
            if self.state == CircuitState.HALF_OPEN:
                self.success_count += 1
                
                if self.success_count >= self.config.success_threshold:
                    self._transition_to_closed()
            
            elif self.state == CircuitState.CLOSED:
                # Reset failure count on success
                self.failure_count = 0
    
    def _on_failure(self):
        """Handle failed call."""
        with self._lock:
            self.stats["failed_calls"] += 1
            self.failure_count += 1
            self.last_failure_time = datetime.now()
            
            if self.state == CircuitState.HALF_OPEN:
                # Any failure in half-open reopens circuit
                self._transition_to_open()
            
            elif self.state == CircuitState.CLOSED:
                if self.failure_count >= self.config.failure_threshold:
                    self._transition_to_open()
    
    def _transition_to_open(self):
        """Transition to OPEN state."""
        self.state = CircuitState.OPEN
        self.opened_at = datetime.now()
        self.stats["state_changes"] += 1
        logger.warning(f"⚡ Circuit breaker '{self.name}' OPENED")
    
    def _transition_to_half_open(self):
        """Transition to HALF_OPEN state."""
        self.state = CircuitState.HALF_OPEN
        self.half_open_calls = 0
        self.success_count = 0
        self.failure_count = 0
        self.stats["state_changes"] += 1
        logger.info(f"⚡ Circuit breaker '{self.name}' HALF_OPEN (testing recovery)")
    
    def _transition_to_closed(self):
        """Transition to CLOSED state."""
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.half_open_calls = 0
        self.opened_at = None
        self.stats["state_changes"] += 1
        logger.info(f"⚡ Circuit breaker '{self.name}' CLOSED (recovered)")
    
    # ========================================================================
    # MANUAL CONTROL
    # ========================================================================
    
    def reset(self):
        """Manually reset circuit breaker to CLOSED state."""
        with self._lock:
            self._transition_to_closed()
            logger.info(f"⚡ Circuit breaker '{self.name}' manually reset")
    
    def trip(self):
        """Manually trip circuit breaker to OPEN state."""
        with self._lock:
            self._transition_to_open()
            logger.warning(f"⚡ Circuit breaker '{self.name}' manually tripped")
    
    # ========================================================================
    # QUERIES
    # ========================================================================
    
    def get_state(self) -> CircuitState:
        """Get current circuit state."""
        return self.state
    
    def is_closed(self) -> bool:
        """Check if circuit is closed."""
        return self.state == CircuitState.CLOSED
    
    def is_open(self) -> bool:
        """Check if circuit is open."""
        return self.state == CircuitState.OPEN
    
    def is_half_open(self) -> bool:
        """Check if circuit is half-open."""
        return self.state == CircuitState.HALF_OPEN
    
    def get_stats(self) -> dict:
        """Get circuit breaker statistics."""
        with self._lock:
            return {
                **self.stats,
                "current_state": self.state.value,
                "failure_count": self.failure_count,
                "success_count": self.success_count,
                "success_rate": (
                    self.stats["successful_calls"] / self.stats["total_calls"]
                    if self.stats["total_calls"] > 0 else 0
                ),
            }


__all__ = [
    "CircuitBreaker",
    "CircuitBreakerManager",
    "CircuitState",
    "CircuitBreakerError",
    "CircuitConfig",
    "get_circuit_breaker_manager",
    "set_circuit_breaker_manager",
]


# ============================================================================
# CIRCUIT BREAKER MANAGER (from llm_framework)
# ============================================================================

class CircuitBreakerManager:
    """
    Manages multiple circuit breakers for different services (from llm_framework).
    
    Provides centralized management and monitoring of circuit breakers.
    
    Example:
        manager = CircuitBreakerManager()
        
        # Register services
        manager.register("openai", CircuitConfig(failure_threshold=3))
        manager.register("anthropic", CircuitConfig(failure_threshold=5))
        
        # Use circuit breakers
        result = manager.call("openai", lambda: openai_api_call())
        
        # Get all stats
        stats = manager.get_all_stats()
    """
    
    def __init__(self):
        """Initialize circuit breaker manager."""
        self._breakers: dict[str, CircuitBreaker] = {}
        self._lock = threading.Lock()
    
    def register(
        self,
        name: str,
        config: Optional[CircuitConfig] = None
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
                logger.info(f"⚡ Registered circuit breaker for '{name}'")
            return self._breakers[name]
    
    def get(self, name: str) -> Optional[CircuitBreaker]:
        """Get circuit breaker by name."""
        return self._breakers.get(name)
    
    def call(
        self,
        name: str,
        func: Callable[P, T],
        *args: P.args,
        **kwargs: P.kwargs
    ) -> T:
        """
        Execute function with circuit breaker protection.
        
        Auto-registers breaker if not found.
        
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
    
    def get_all_stats(self) -> dict[str, dict]:
        """Get statistics for all circuit breakers."""
        return {
            name: breaker.get_stats()
            for name, breaker in self._breakers.items()
        }
    
    def reset_all(self):
        """Reset all circuit breakers to CLOSED state."""
        with self._lock:
            for breaker in self._breakers.values():
                breaker.reset()
            logger.info("⚡ All circuit breakers reset")
    
    def list_breakers(self) -> list[str]:
        """List all registered circuit breaker names."""
        return list(self._breakers.keys())


# ============================================================================
# GLOBAL MANAGER (from llm_framework)
# ============================================================================

_global_manager: Optional[CircuitBreakerManager] = None


def get_circuit_breaker_manager() -> CircuitBreakerManager:
    """
    Get global circuit breaker manager singleton.
    
    Returns:
        Global CircuitBreakerManager instance
    """
    global _global_manager
    if _global_manager is None:
        _global_manager = CircuitBreakerManager()
    return _global_manager


def set_circuit_breaker_manager(manager: CircuitBreakerManager):
    """
    Set global circuit breaker manager.
    
    Args:
        manager: CircuitBreakerManager instance to use globally
    """
    global _global_manager
    _global_manager = manager
