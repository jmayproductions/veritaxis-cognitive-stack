"""
Rate Limiting - Prevent abuse and ensure fair resource usage.

Features:
- Per-tenant rate limits
- Per-endpoint rate limits
- Sliding window algorithm
- Redis-backed for distributed systems
- Graceful degradation
"""

import time
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from collections import defaultdict
import threading

from security.tenant_context import TenantContext


@dataclass
class RateLimitConfig:
    """Rate limit configuration."""
    requests_per_minute: int = 60
    requests_per_hour: int = 1000
    requests_per_day: int = 10000
    burst_size: int = 10  # Allow bursts up to this many requests


@dataclass
class RateLimitViolation(Exception):
    """Rate limit exceeded."""
    tenant_id: str
    limit_type: str
    limit: int
    retry_after_seconds: int
    
    def __str__(self):
        return (
            f"Rate limit exceeded for tenant {self.tenant_id}: "
            f"{self.limit_type} limit of {self.limit} requests. "
            f"Retry after {self.retry_after_seconds} seconds."
        )


class RateLimiter:
    """
    Token bucket rate limiter with sliding window.
    
    Thread-safe, in-memory implementation with optional Redis backend.
    
    Example:
        limiter = RateLimiter()
        limiter.check_rate_limit("tenant-123", "api_call")
    """
    
    def __init__(
        self,
        config: Optional[RateLimitConfig] = None,
        redis_client: Optional[any] = None
    ):
        """
        Initialize rate limiter.
        
        Args:
            config: Rate limit configuration
            redis_client: Optional Redis client for distributed limiting
        """
        self.config = config or RateLimitConfig()
        self.redis = redis_client
        
        # In-memory storage (fallback when Redis unavailable)
        self._minute_buckets: Dict[str, list] = defaultdict(list)
        self._hour_buckets: Dict[str, list] = defaultdict(list)
        self._day_buckets: Dict[str, list] = defaultdict(list)
        self._lock = threading.Lock()
    
    def check_rate_limit(
        self,
        tenant_id: str,
        operation: str = "default"
    ) -> bool:
        """
        Check if request is within rate limits.
        
        Args:
            tenant_id: Tenant identifier
            operation: Operation type (for per-operation limits)
            
        Returns:
            True if within limits
            
        Raises:
            RateLimitViolation: If rate limit exceeded
        """
        key = f"{tenant_id}:{operation}"
        now = time.time()
        
        # Try Redis first
        if self.redis:
            try:
                return self._check_redis_rate_limit(key, now)
            except Exception:
                # Fallback to in-memory
                pass
        
        # In-memory rate limiting
        return self._check_memory_rate_limit(key, now)
    
    def _check_memory_rate_limit(self, key: str, now: float) -> bool:
        """Check rate limit using in-memory storage."""
        with self._lock:
            # Clean old entries
            self._minute_buckets[key] = [
                ts for ts in self._minute_buckets[key]
                if now - ts < 60
            ]
            self._hour_buckets[key] = [
                ts for ts in self._hour_buckets[key]
                if now - ts < 3600
            ]
            self._day_buckets[key] = [
                ts for ts in self._day_buckets[key]
                if now - ts < 86400
            ]
            
            # Check limits
            minute_count = len(self._minute_buckets[key])
            hour_count = len(self._hour_buckets[key])
            day_count = len(self._day_buckets[key])
            
            # Minute limit
            if minute_count >= self.config.requests_per_minute:
                oldest = min(self._minute_buckets[key])
                retry_after = int(60 - (now - oldest)) + 1
                raise RateLimitViolation(
                    tenant_id=key.split(':')[0],
                    limit_type="per_minute",
                    limit=self.config.requests_per_minute,
                    retry_after_seconds=retry_after
                )
            
            # Hour limit
            if hour_count >= self.config.requests_per_hour:
                oldest = min(self._hour_buckets[key])
                retry_after = int(3600 - (now - oldest)) + 1
                raise RateLimitViolation(
                    tenant_id=key.split(':')[0],
                    limit_type="per_hour",
                    limit=self.config.requests_per_hour,
                    retry_after_seconds=retry_after
                )
            
            # Day limit
            if day_count >= self.config.requests_per_day:
                oldest = min(self._day_buckets[key])
                retry_after = int(86400 - (now - oldest)) + 1
                raise RateLimitViolation(
                    tenant_id=key.split(':')[0],
                    limit_type="per_day",
                    limit=self.config.requests_per_day,
                    retry_after_seconds=retry_after
                )
            
            # Record request
            self._minute_buckets[key].append(now)
            self._hour_buckets[key].append(now)
            self._day_buckets[key].append(now)
            
            return True
    
    def _check_redis_rate_limit(self, key: str, now: float) -> bool:
        """Check rate limit using Redis."""
        # Redis implementation using sorted sets
        minute_key = f"ratelimit:{key}:minute"
        hour_key = f"ratelimit:{key}:hour"
        day_key = f"ratelimit:{key}:day"
        
        pipe = self.redis.pipeline()
        
        # Remove old entries
        pipe.zremrangebyscore(minute_key, 0, now - 60)
        pipe.zremrangebyscore(hour_key, 0, now - 3600)
        pipe.zremrangebyscore(day_key, 0, now - 86400)
        
        # Count current entries
        pipe.zcard(minute_key)
        pipe.zcard(hour_key)
        pipe.zcard(day_key)
        
        results = pipe.execute()
        minute_count = results[3]
        hour_count = results[4]
        day_count = results[5]
        
        # Check limits
        if minute_count >= self.config.requests_per_minute:
            oldest = self.redis.zrange(minute_key, 0, 0, withscores=True)[0][1]
            retry_after = int(60 - (now - oldest)) + 1
            raise RateLimitViolation(
                tenant_id=key.split(':')[0],
                limit_type="per_minute",
                limit=self.config.requests_per_minute,
                retry_after_seconds=retry_after
            )
        
        if hour_count >= self.config.requests_per_hour:
            oldest = self.redis.zrange(hour_key, 0, 0, withscores=True)[0][1]
            retry_after = int(3600 - (now - oldest)) + 1
            raise RateLimitViolation(
                tenant_id=key.split(':')[0],
                limit_type="per_hour",
                limit=self.config.requests_per_hour,
                retry_after_seconds=retry_after
            )
        
        if day_count >= self.config.requests_per_day:
            oldest = self.redis.zrange(day_key, 0, 0, withscores=True)[0][1]
            retry_after = int(86400 - (now - oldest)) + 1
            raise RateLimitViolation(
                tenant_id=key.split(':')[0],
                limit_type="per_day",
                limit=self.config.requests_per_day,
                retry_after_seconds=retry_after
            )
        
        # Add current request
        pipe = self.redis.pipeline()
        pipe.zadd(minute_key, {str(now): now})
        pipe.expire(minute_key, 60)
        pipe.zadd(hour_key, {str(now): now})
        pipe.expire(hour_key, 3600)
        pipe.zadd(day_key, {str(now): now})
        pipe.expire(day_key, 86400)
        pipe.execute()
        
        return True
    
    def get_remaining(
        self,
        tenant_id: str,
        operation: str = "default"
    ) -> Dict[str, int]:
        """
        Get remaining requests for each time window.
        
        Args:
            tenant_id: Tenant identifier
            operation: Operation type
            
        Returns:
            Dict with remaining requests per window
        """
        key = f"{tenant_id}:{operation}"
        now = time.time()
        
        with self._lock:
            # Clean old entries
            self._minute_buckets[key] = [
                ts for ts in self._minute_buckets[key]
                if now - ts < 60
            ]
            self._hour_buckets[key] = [
                ts for ts in self._hour_buckets[key]
                if now - ts < 3600
            ]
            self._day_buckets[key] = [
                ts for ts in self._day_buckets[key]
                if now - ts < 86400
            ]
            
            return {
                "per_minute": max(0, self.config.requests_per_minute - len(self._minute_buckets[key])),
                "per_hour": max(0, self.config.requests_per_hour - len(self._hour_buckets[key])),
                "per_day": max(0, self.config.requests_per_day - len(self._day_buckets[key])),
            }


class TenantRateLimiter:
    """
    Tenant-aware rate limiter with automatic tenant detection.
    
    Integrates with TenantContext for seamless rate limiting.
    """
    
    def __init__(
        self,
        default_config: Optional[RateLimitConfig] = None,
        tenant_configs: Optional[Dict[str, RateLimitConfig]] = None,
        redis_client: Optional[any] = None
    ):
        """
        Initialize tenant rate limiter.
        
        Args:
            default_config: Default rate limit config
            tenant_configs: Per-tenant rate limit overrides
            redis_client: Optional Redis client
        """
        self.default_config = default_config or RateLimitConfig()
        self.tenant_configs = tenant_configs or {}
        self.redis = redis_client
        
        # Create limiters per config
        self._limiters: Dict[str, RateLimiter] = {}
    
    def check_rate_limit(self, operation: str = "default") -> bool:
        """
        Check rate limit for current tenant.
        
        Automatically uses active tenant from TenantContext.
        
        Args:
            operation: Operation type
            
        Returns:
            True if within limits
            
        Raises:
            RateLimitViolation: If rate limit exceeded
            RuntimeError: If no tenant context active
        """
        tenant = TenantContext.require()
        
        # Get config for this tenant
        config = self.tenant_configs.get(
            tenant.tenant_id,
            self.default_config
        )
        
        # Get or create limiter for this config
        config_key = f"{config.requests_per_minute}:{config.requests_per_hour}:{config.requests_per_day}"
        if config_key not in self._limiters:
            self._limiters[config_key] = RateLimiter(config, self.redis)
        
        limiter = self._limiters[config_key]
        return limiter.check_rate_limit(tenant.tenant_id, operation)
    
    def get_remaining(self, operation: str = "default") -> Dict[str, int]:
        """Get remaining requests for current tenant."""
        tenant = TenantContext.require()
        
        config = self.tenant_configs.get(
            tenant.tenant_id,
            self.default_config
        )
        
        config_key = f"{config.requests_per_minute}:{config.requests_per_hour}:{config.requests_per_day}"
        if config_key not in self._limiters:
            self._limiters[config_key] = RateLimiter(config, self.redis)
        
        limiter = self._limiters[config_key]
        return limiter.get_remaining(tenant.tenant_id, operation)


# Global rate limiter instance
_global_rate_limiter: Optional[TenantRateLimiter] = None


def get_rate_limiter() -> TenantRateLimiter:
    """Get global rate limiter instance."""
    global _global_rate_limiter
    if _global_rate_limiter is None:
        _global_rate_limiter = TenantRateLimiter()
    return _global_rate_limiter


def set_rate_limiter(limiter: TenantRateLimiter):
    """Set global rate limiter instance."""
    global _global_rate_limiter
    _global_rate_limiter = limiter


__all__ = [
    'RateLimiter',
    'TenantRateLimiter',
    'RateLimitConfig',
    'RateLimitViolation',
    'get_rate_limiter',
    'set_rate_limiter',
]
