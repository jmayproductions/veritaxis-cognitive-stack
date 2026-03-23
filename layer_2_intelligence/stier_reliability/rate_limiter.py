"""
Rate Limiter Implementations
=============================

Multiple rate limiting algorithms for request throttling:

1. Token Bucket: Smooth rate limiting with burst capacity
2. Sliding Window: Precise rate limiting over time window
3. Fixed Window: Simple time-based rate limiting

Features:
- Multiple algorithms for different use cases
- Thread-safe implementations
- Configurable limits and windows
- Burst support (token bucket)
- Per-key rate limiting
- Statistics tracking

Example:
```python
from S_TIER_LLM_CORE.reliability import TokenBucketLimiter

# Allow 100 requests per minute with burst of 20
limiter = TokenBucketLimiter(
    rate=100,
    capacity=120,
    window_seconds=60
)

if limiter.allow("user_123"):
    process_request()
else:
    return "Rate limit exceeded"
```
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from collections import deque
import threading
import time
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# EXCEPTIONS
# ============================================================================

class RateLimitExceeded(Exception):
    """Raised when rate limit is exceeded."""
    
    def __init__(self, key: str, limit: int, window: float, retry_after: float = None):
        self.key = key
        self.limit = limit
        self.window = window
        self.retry_after = retry_after
        
        message = f"Rate limit exceeded for '{key}': {limit} requests per {window}s"
        if retry_after:
            message += f". Retry after {retry_after:.1f}s"
        
        super().__init__(message)


# ============================================================================
# BASE CLASSES
# ============================================================================

class RateLimiter(ABC):
    """
    Abstract base class for rate limiters.
    
    Implementations must provide thread-safe rate limiting
    with configurable limits and statistics tracking.
    """
    
    def __init__(self, name: str = "default"):
        """
        Initialize rate limiter.
        
        Args:
            name: Identifier for this limiter
        """
        self.name = name
        self._lock = threading.RLock()
        
        # Statistics
        self.stats = {
            "total_requests": 0,
            "allowed_requests": 0,
            "rejected_requests": 0,
        }
    
    @abstractmethod
    def allow(self, key: str = "default") -> bool:
        """
        Check if request should be allowed.
        
        Args:
            key: Identifier for this request (e.g., user ID, API key)
        
        Returns:
            True if request allowed, False if rate limited
        """
        pass
    
    @abstractmethod
    def reset(self, key: Optional[str] = None):
        """
        Reset rate limiter state.
        
        Args:
            key: Reset specific key, or all if None
        """
        pass
    
    def check_or_raise(self, key: str = "default"):
        """
        Check rate limit and raise exception if exceeded.
        
        Args:
            key: Identifier for this request
        
        Raises:
            RateLimitExceeded: If rate limit exceeded
        """
        with self._lock:
            self.stats["total_requests"] += 1
            
            if self.allow(key):
                self.stats["allowed_requests"] += 1
            else:
                self.stats["rejected_requests"] += 1
                retry_after = self.get_retry_after(key)
                raise RateLimitExceeded(
                    key=key,
                    limit=self.get_limit(),
                    window=self.get_window(),
                    retry_after=retry_after,
                )
    
    @abstractmethod
    def get_limit(self) -> int:
        """Get requests per window limit."""
        pass
    
    @abstractmethod
    def get_window(self) -> float:
        """Get time window in seconds."""
        pass
    
    def get_retry_after(self, key: str = "default") -> Optional[float]:
        """
        Get seconds until next request allowed.
        
        Args:
            key: Identifier for this request
        
        Returns:
            Seconds to wait, or None if allowed now
        """
        return None  # Override in subclasses
    
    def get_stats(self) -> dict:
        """Get rate limiter statistics."""
        with self._lock:
            return {
                **self.stats,
                "rejection_rate": (
                    self.stats["rejected_requests"] / self.stats["total_requests"]
                    if self.stats["total_requests"] > 0 else 0
                ),
            }


# ============================================================================
# TOKEN BUCKET ALGORITHM
# ============================================================================

class TokenBucketLimiter(RateLimiter):
    """
    Token bucket rate limiter.
    
    Allows bursts up to capacity, then refills at constant rate.
    Best for APIs that tolerate short bursts but need sustained limits.
    
    Algorithm:
    - Bucket holds tokens (max = capacity)
    - Tokens refill at constant rate
    - Each request consumes 1 token
    - If no tokens available, request rejected
    
    Thread Safety:
        Thread-safe for concurrent use.
    """
    
    def __init__(
        self,
        rate: int,
        capacity: Optional[int] = None,
        window_seconds: float = 60.0,
        name: str = "token_bucket",
    ):
        """
        Initialize token bucket limiter.
        
        Args:
            rate: Number of tokens to add per window
            capacity: Maximum tokens in bucket (defaults to rate)
            window_seconds: Time window for rate calculation
            name: Identifier for this limiter
            
        Raises:
            ValueError: If parameters are invalid
        """
        super().__init__(name)
        
        # Validate parameters
        if rate <= 0:
            logger.error(f"❌ TokenBucketLimiter validation failed: rate must be > 0 (got: {rate})")
            raise ValueError("rate must be > 0 tokens/window")
        if window_seconds <= 0:
            logger.error(f"❌ TokenBucketLimiter validation failed: window_seconds must be > 0 (got: {window_seconds})")
            raise ValueError("window_seconds must be > 0")
        if capacity is not None and capacity <= 0:
            logger.error(f"❌ TokenBucketLimiter validation failed: capacity must be > 0 (got: {capacity})")
            raise ValueError("capacity must be > 0 tokens")
        
        capacity_val = capacity or rate
        if capacity_val < rate:
            logger.warning(
                f"⚠️  Capacity {capacity_val} < rate {rate}: may not refill in one window"
            )
        
        self.rate = rate
        self.capacity = capacity_val
        self.window_seconds = window_seconds
        self.refill_rate = rate / window_seconds  # tokens per second
        
        # Per-key state
        self._buckets: Dict[str, dict] = {}
    
    def allow(self, key: str = "default") -> bool:
        """
        Check if request should be allowed.
        
        Args:
            key: Identifier for this request stream (sanitized for security)
            
        Returns:
            True if request allowed, False if rate limited
        """
        # Security: Sanitize key to prevent key explosion attacks
        if not isinstance(key, str):
            key = str(key)
        key = key[:256]  # Limit key length to prevent memory exhaustion
        
        with self._lock:
            # Security: Limit total number of keys to prevent memory exhaustion
            if len(self._buckets) >= 10000 and key not in self._buckets:
                logger.warning(f"⚠️ TokenBucketLimiter: Max keys (10000) reached, rejecting new key")
                return False
            
            now = time.time()
            
            # Get or create bucket
            if key not in self._buckets:
                self._buckets[key] = {
                    "tokens": self.capacity,
                    "last_refill": now,
                }
            
            bucket = self._buckets[key]
            
            # Refill tokens
            elapsed = now - bucket["last_refill"]
            new_tokens = elapsed * self.refill_rate
            bucket["tokens"] = min(self.capacity, bucket["tokens"] + new_tokens)
            bucket["last_refill"] = now
            
            # Check if tokens available
            if bucket["tokens"] >= 1:
                bucket["tokens"] -= 1
                return True
            
            logger.debug(f"🚫 TokenBucketLimiter '{self.name}': Rate limit exceeded for key '{key}'")
            return False
    
    def reset(self, key: Optional[str] = None):
        """Reset rate limiter state."""
        with self._lock:
            if key:
                self._buckets.pop(key, None)
            else:
                self._buckets.clear()
    
    def get_limit(self) -> int:
        return self.rate
    
    def get_window(self) -> float:
        return self.window_seconds
    
    def get_retry_after(self, key: str = "default") -> Optional[float]:
        """Get seconds until next token available."""
        with self._lock:
            if key not in self._buckets:
                return None
            
            bucket = self._buckets[key]
            if bucket["tokens"] >= 1:
                return None
            
            # Time until 1 token available
            tokens_needed = 1 - bucket["tokens"]
            return tokens_needed / self.refill_rate


# ============================================================================
# SLIDING WINDOW ALGORITHM
# ============================================================================

class SlidingWindowLimiter(RateLimiter):
    """
    Sliding window rate limiter.
    
    Precisely tracks requests over sliding time window.
    Best for strict rate limits with no burst tolerance.
    
    Algorithm:
    - Track timestamp of each request
    - Remove requests outside window
    - Count requests in current window
    - Allow if under limit
    
    Thread Safety:
        Thread-safe for concurrent use.
    """
    
    def __init__(
        self,
        limit: int,
        window_seconds: float = 60.0,
        name: str = "sliding_window",
    ):
        """
        Initialize sliding window limiter.
        
        Args:
            limit: Maximum requests per window
            window_seconds: Time window in seconds
            name: Identifier for this limiter
            
        Raises:
            ValueError: If parameters are invalid
        """
        super().__init__(name)
        
        # Validate parameters
        if limit <= 0:
            raise ValueError("limit must be > 0 requests")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        
        self.limit = limit
        self.window_seconds = window_seconds
        
        # Per-key state
        self._windows: Dict[str, deque] = {}
    
    def allow(self, key: str = "default") -> bool:
        """Check if request should be allowed."""
        with self._lock:
            now = time.time()
            cutoff = now - self.window_seconds
            
            # Get or create window
            if key not in self._windows:
                self._windows[key] = deque()
            
            window = self._windows[key]
            
            # Remove old requests
            while window and window[0] < cutoff:
                window.popleft()
            
            # Check if under limit
            if len(window) < self.limit:
                window.append(now)
                return True
            
            return False
    
    def reset(self, key: Optional[str] = None):
        """Reset rate limiter state."""
        with self._lock:
            if key:
                self._windows.pop(key, None)
            else:
                self._windows.clear()
    
    def get_limit(self) -> int:
        return self.limit
    
    def get_window(self) -> float:
        return self.window_seconds
    
    def get_retry_after(self, key: str = "default") -> Optional[float]:
        """Get seconds until oldest request expires."""
        with self._lock:
            if key not in self._windows:
                return None
            
            window = self._windows[key]
            if len(window) < self.limit:
                return None
            
            # Time until oldest request expires
            now = time.time()
            oldest = window[0]
            return max(0, oldest + self.window_seconds - now)


# ============================================================================
# FIXED WINDOW ALGORITHM
# ============================================================================

class FixedWindowLimiter(RateLimiter):
    """
    Fixed window rate limiter.
    
    Simple counter that resets at fixed intervals.
    Best for simple use cases where precision not critical.
    
    Algorithm:
    - Divide time into fixed windows
    - Count requests in current window
    - Reset counter when window changes
    - Allow if under limit
    
    Limitation:
    - Burst at window boundaries (2x rate possible)
    
    Thread Safety:
        Thread-safe for concurrent use.
    """
    
    def __init__(
        self,
        limit: int,
        window_seconds: float = 60.0,
        name: str = "fixed_window",
    ):
        """
        Initialize fixed window limiter.
        
        Args:
            limit: Maximum requests per window
            window_seconds: Time window in seconds
            name: Identifier for this limiter
            
        Raises:
            ValueError: If parameters are invalid
        """
        super().__init__(name)
        
        # Validate parameters
        if limit <= 0:
            raise ValueError("limit must be > 0 requests")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        
        self.limit = limit
        self.window_seconds = window_seconds
        
        # Per-key state
        self._windows: Dict[str, dict] = {}
    
    def allow(self, key: str = "default") -> bool:
        """Check if request should be allowed."""
        with self._lock:
            now = time.time()
            window_start = int(now // self.window_seconds) * self.window_seconds
            
            # Get or create window
            if key not in self._windows:
                self._windows[key] = {
                    "count": 0,
                    "window_start": window_start,
                }
            
            window = self._windows[key]
            
            # Reset if new window
            if window["window_start"] < window_start:
                window["count"] = 0
                window["window_start"] = window_start
            
            # Check if under limit
            if window["count"] < self.limit:
                window["count"] += 1
                return True
            
            return False
    
    def reset(self, key: Optional[str] = None):
        """Reset rate limiter state."""
        with self._lock:
            if key:
                self._windows.pop(key, None)
            else:
                self._windows.clear()
    
    def get_limit(self) -> int:
        return self.limit
    
    def get_window(self) -> float:
        return self.window_seconds
    
    def get_retry_after(self, key: str = "default") -> Optional[float]:
        """Get seconds until window resets."""
        with self._lock:
            if key not in self._windows:
                return None
            
            window = self._windows[key]
            if window["count"] < self.limit:
                return None
            
            # Time until window resets
            now = time.time()
            window_end = window["window_start"] + self.window_seconds
            return max(0, window_end - now)


__all__ = [
    "RateLimiter",
    "RateLimitExceeded",
    "TokenBucketLimiter",
    "SlidingWindowLimiter",
    "FixedWindowLimiter",
]
