"""
mayskull.core - Reliability Layer
====================================

Production-grade reliability patterns for distributed AI systems.

This package provides:
- Circuit breakers for fault tolerance
- Rate limiters for request throttling
- Backpressure handlers for system overload
- Bulkhead patterns for resource isolation
"""

from .circuit_breaker import (
    CircuitBreaker,
    CircuitBreakerManager,
    CircuitState,
    CircuitBreakerError,
    CircuitConfig,
    get_circuit_breaker_manager,
    set_circuit_breaker_manager,
)

from .rate_limiter import (
    RateLimiter,
    RateLimitExceeded,
    TokenBucketLimiter,
    SlidingWindowLimiter,
    FixedWindowLimiter,
)

from .enhanced_rate_limiter import (
    EnhancedRateLimiter,
    RateLimit,
    UserQuota,
    PriorityLevel,
    ThrottleMode,
    AdaptiveConfig,
)

from .backpressure import (
    BackpressureHandler,
    BackpressureStrategy,
    LoadShedder,
    AdaptiveThrottler,
)

from .fallback import (
    FallbackHandler,
    RetryConfig,
)

__all__ = [
    # Circuit Breaker
    "CircuitBreaker",
    "CircuitBreakerManager",
    "CircuitState",
    "CircuitBreakerError",
    "CircuitConfig",
    "get_circuit_breaker_manager",
    "set_circuit_breaker_manager",
    # Rate Limiter
    "RateLimiter",
    "RateLimitExceeded",
    "TokenBucketLimiter",
    "SlidingWindowLimiter",
    "FixedWindowLimiter",
    # Enhanced Rate Limiter
    "EnhancedRateLimiter",
    "RateLimit",
    "UserQuota",
    "PriorityLevel",
    "ThrottleMode",
    "AdaptiveConfig",
    # Backpressure
    "BackpressureHandler",
    "BackpressureStrategy",
    "LoadShedder",
    "AdaptiveThrottler",
    # Fallback
    "FallbackHandler",
    "RetryConfig",
]
