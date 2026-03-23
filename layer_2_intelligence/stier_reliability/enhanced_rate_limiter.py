"""
Enhanced Rate Limiting for S_TIER_LLM_CORE

Enterprise-grade rate limiting with advanced features:
- Per-user and per-tenant limits
- Adaptive throttling based on load
- Priority-based rate limiting
- Quota management
- Advanced monitoring and alerting

Extends existing rate_limiter.py with enterprise features.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Callable
from enum import Enum
import threading
import time
import logging

from .rate_limiter import (
    RateLimiter,
    TokenBucketLimiter,
    SlidingWindowLimiter,
    RateLimitExceeded
)


logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════════

class PriorityLevel(Enum):
    """Request priority levels."""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3


class ThrottleMode(Enum):
    """Adaptive throttling modes."""
    NORMAL = "normal"
    CAUTIOUS = "cautious"
    AGGRESSIVE = "aggressive"
    EMERGENCY = "emergency"


# ═══════════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class RateLimit:
    """Rate limit configuration."""
    requests_per_minute: int
    requests_per_hour: int
    requests_per_day: int
    burst_size: Optional[int] = None


@dataclass
class UserQuota:
    """User quota and usage tracking."""
    user_id: str
    rate_limit: RateLimit
    current_minute: int = 0
    current_hour: int = 0
    current_day: int = 0
    reset_minute: datetime = field(default_factory=datetime.now)
    reset_hour: datetime = field(default_factory=datetime.now)
    reset_day: datetime = field(default_factory=datetime.now)
    priority: PriorityLevel = PriorityLevel.NORMAL
    
    def is_exceeded(self) -> bool:
        """Check if any quota is exceeded."""
        return (
            self.current_minute >= self.rate_limit.requests_per_minute or
            self.current_hour >= self.rate_limit.requests_per_hour or
            self.current_day >= self.rate_limit.requests_per_day
        )
    
    def get_retry_after(self) -> float:
        """Get seconds until quota resets."""
        now = datetime.now()
        next_reset = min(self.reset_minute, self.reset_hour, self.reset_day)
        return max(0, (next_reset - now).total_seconds())


@dataclass
class AdaptiveConfig:
    """Adaptive throttling configuration."""
    enabled: bool = True
    target_latency_ms: float = 100.0
    latency_threshold_ms: float = 200.0
    error_rate_threshold: float = 0.05
    adjustment_interval: float = 60.0  # seconds
    min_rate_multiplier: float = 0.1
    max_rate_multiplier: float = 2.0


# ═══════════════════════════════════════════════════════════════════════════════
# ENHANCED RATE LIMITER
# ═══════════════════════════════════════════════════════════════════════════════

class EnhancedRateLimiter:
    """
    Enterprise-grade rate limiter with advanced features.
    
    Features:
    - Per-user quota management
    - Per-tenant isolation
    - Priority-based rate limiting
    - Adaptive throttling based on system load
    - Advanced monitoring and alerting
    - Quota reset schedules
    
    Pattern: "Defense in Depth" - Multiple layers of rate limiting
    """
    
    def __init__(
        self,
        default_limit: RateLimit,
        adaptive_config: Optional[AdaptiveConfig] = None,
        enable_monitoring: bool = True
    ):
        """
        Initialize enhanced rate limiter.
        
        Args:
            default_limit: Default rate limit configuration
            adaptive_config: Adaptive throttling configuration
            enable_monitoring: Enable monitoring and metrics
        """
        self.default_limit = default_limit
        self.adaptive_config = adaptive_config or AdaptiveConfig()
        self.enable_monitoring = enable_monitoring
        
        # Per-user limiters
        self._minute_limiter = SlidingWindowLimiter(
            limit=default_limit.requests_per_minute,
            window_seconds=60.0,
            name="minute_limiter"
        )
        
        self._hour_limiter = SlidingWindowLimiter(
            limit=default_limit.requests_per_hour,
            window_seconds=3600.0,
            name="hour_limiter"
        )
        
        self._day_limiter = SlidingWindowLimiter(
            limit=default_limit.requests_per_day,
            window_seconds=86400.0,
            name="day_limiter"
        )
        
        # User quotas
        self._quotas: Dict[str, UserQuota] = {}
        self._tenant_limits: Dict[str, RateLimit] = {}
        
        # Adaptive throttling state
        self._throttle_mode = ThrottleMode.NORMAL
        self._rate_multiplier = 1.0
        self._recent_latencies: List[float] = []
        self._recent_errors: List[bool] = []
        self._last_adjustment = time.time()
        
        # Statistics
        self.stats = {
            "total_requests": 0,
            "allowed_requests": 0,
            "rejected_requests": 0,
            "by_priority": {level: 0 for level in PriorityLevel},
            "by_quota_type": {"minute": 0, "hour": 0, "day": 0},
            "adaptive_adjustments": 0,
        }
        
        self._lock = threading.RLock()
        
        logger.info("EnhancedRateLimiter initialized")
    
    def allow(
        self,
        user_id: str,
        tenant_id: Optional[str] = None,
        priority: PriorityLevel = PriorityLevel.NORMAL
    ) -> bool:
        """
        Check if request should be allowed.
        
        Args:
            user_id: User identifier
            tenant_id: Optional tenant identifier
            priority: Request priority level
            
        Returns:
            True if allowed, False if rate limited
        """
        with self._lock:
            self.stats["total_requests"] += 1
            self.stats["by_priority"][priority] += 1
            
            # Get or create quota
            quota = self._get_or_create_quota(user_id, tenant_id)
            
            # Check priority bypass (CRITICAL priority gets 2x headroom)
            if priority == PriorityLevel.CRITICAL:
                effective_limit = RateLimit(
                    requests_per_minute=quota.rate_limit.requests_per_minute * 2,
                    requests_per_hour=quota.rate_limit.requests_per_hour * 2,
                    requests_per_day=quota.rate_limit.requests_per_day * 2
                )
            else:
                effective_limit = quota.rate_limit
            
            # Apply adaptive throttling
            if self.adaptive_config.enabled:
                effective_limit = self._apply_adaptive_throttling(effective_limit)
            
            # Check quotas (minute, hour, day)
            now = datetime.now()
            
            # Reset counters if needed
            if now >= quota.reset_minute:
                quota.current_minute = 0
                quota.reset_minute = now + timedelta(minutes=1)
            
            if now >= quota.reset_hour:
                quota.current_hour = 0
                quota.reset_hour = now + timedelta(hours=1)
            
            if now >= quota.reset_day:
                quota.current_day = 0
                quota.reset_day = now + timedelta(days=1)
            
            # Check limits
            if quota.current_minute >= effective_limit.requests_per_minute:
                self.stats["rejected_requests"] += 1
                self.stats["by_quota_type"]["minute"] += 1
                logger.debug(f"Rate limit exceeded (minute): {user_id}")
                return False
            
            if quota.current_hour >= effective_limit.requests_per_hour:
                self.stats["rejected_requests"] += 1
                self.stats["by_quota_type"]["hour"] += 1
                logger.debug(f"Rate limit exceeded (hour): {user_id}")
                return False
            
            if quota.current_day >= effective_limit.requests_per_day:
                self.stats["rejected_requests"] += 1
                self.stats["by_quota_type"]["day"] += 1
                logger.debug(f"Rate limit exceeded (day): {user_id}")
                return False
            
            # Allow request
            quota.current_minute += 1
            quota.current_hour += 1
            quota.current_day += 1
            self.stats["allowed_requests"] += 1
            
            return True
    
    def check_or_raise(
        self,
        user_id: str,
        tenant_id: Optional[str] = None,
        priority: PriorityLevel = PriorityLevel.NORMAL
    ):
        """
        Check rate limit and raise exception if exceeded.
        
        Args:
            user_id: User identifier
            tenant_id: Optional tenant identifier
            priority: Request priority level
            
        Raises:
            RateLimitExceeded: If rate limit exceeded
        """
        if not self.allow(user_id, tenant_id, priority):
            quota = self._quotas.get(user_id)
            retry_after = quota.get_retry_after() if quota else 60.0
            
            raise RateLimitExceeded(
                key=user_id,
                limit=self.default_limit.requests_per_minute,
                window=60.0,
                retry_after=retry_after
            )
    
    def set_user_limit(self, user_id: str, limit: RateLimit, priority: PriorityLevel = PriorityLevel.NORMAL):
        """Set custom rate limit for specific user."""
        with self._lock:
            if user_id not in self._quotas:
                self._quotas[user_id] = UserQuota(
                    user_id=user_id,
                    rate_limit=limit,
                    priority=priority
                )
            else:
                self._quotas[user_id].rate_limit = limit
                self._quotas[user_id].priority = priority
    
    def set_tenant_limit(self, tenant_id: str, limit: RateLimit):
        """Set rate limit for all users in tenant."""
        with self._lock:
            self._tenant_limits[tenant_id] = limit
    
    def record_latency(self, latency_ms: float):
        """
        Record request latency for adaptive throttling.
        
        Args:
            latency_ms: Request latency in milliseconds
        """
        if not self.adaptive_config.enabled:
            return
        
        with self._lock:
            self._recent_latencies.append(latency_ms)
            
            # Keep last 100 latencies
            if len(self._recent_latencies) > 100:
                self._recent_latencies.pop(0)
            
            # Check if adjustment needed
            self._check_adaptive_adjustment()
    
    def record_error(self, is_error: bool = True):
        """
        Record request error for adaptive throttling.
        
        Args:
            is_error: Whether request resulted in error
        """
        if not self.adaptive_config.enabled:
            return
        
        with self._lock:
            self._recent_errors.append(is_error)
            
            # Keep last 100 error records
            if len(self._recent_errors) > 100:
                self._recent_errors.pop(0)
            
            # Check if adjustment needed
            self._check_adaptive_adjustment()
    
    def _get_or_create_quota(self, user_id: str, tenant_id: Optional[str]) -> UserQuota:
        """Get or create user quota."""
        if user_id not in self._quotas:
            # Check tenant limit
            if tenant_id and tenant_id in self._tenant_limits:
                limit = self._tenant_limits[tenant_id]
            else:
                limit = self.default_limit
            
            self._quotas[user_id] = UserQuota(
                user_id=user_id,
                rate_limit=limit
            )
        
        return self._quotas[user_id]
    
    def _apply_adaptive_throttling(self, limit: RateLimit) -> RateLimit:
        """Apply adaptive throttling multiplier to limits."""
        return RateLimit(
            requests_per_minute=int(limit.requests_per_minute * self._rate_multiplier),
            requests_per_hour=int(limit.requests_per_hour * self._rate_multiplier),
            requests_per_day=int(limit.requests_per_day * self._rate_multiplier),
            burst_size=limit.burst_size
        )
    
    def _check_adaptive_adjustment(self):
        """Check if adaptive throttling adjustment needed."""
        now = time.time()
        
        # Only adjust every interval
        if now - self._last_adjustment < self.adaptive_config.adjustment_interval:
            return
        
        # Calculate metrics
        avg_latency = (
            sum(self._recent_latencies) / len(self._recent_latencies)
            if self._recent_latencies else 0
        )
        
        error_rate = (
            sum(self._recent_errors) / len(self._recent_errors)
            if self._recent_errors else 0
        )
        
        # Determine new mode
        old_mode = self._throttle_mode
        old_multiplier = self._rate_multiplier
        
        if error_rate > self.adaptive_config.error_rate_threshold * 2:
            self._throttle_mode = ThrottleMode.EMERGENCY
            self._rate_multiplier = self.adaptive_config.min_rate_multiplier
        elif error_rate > self.adaptive_config.error_rate_threshold:
            self._throttle_mode = ThrottleMode.AGGRESSIVE
            self._rate_multiplier = max(
                self.adaptive_config.min_rate_multiplier,
                self._rate_multiplier * 0.5
            )
        elif avg_latency > self.adaptive_config.latency_threshold_ms:
            self._throttle_mode = ThrottleMode.CAUTIOUS
            self._rate_multiplier = max(
                self.adaptive_config.min_rate_multiplier,
                self._rate_multiplier * 0.8
            )
        elif avg_latency < self.adaptive_config.target_latency_ms and error_rate < 0.01:
            self._throttle_mode = ThrottleMode.NORMAL
            self._rate_multiplier = min(
                self.adaptive_config.max_rate_multiplier,
                self._rate_multiplier * 1.1
            )
        
        # Log changes
        if self._throttle_mode != old_mode or abs(self._rate_multiplier - old_multiplier) > 0.01:
            logger.info(
                f"Adaptive throttling adjusted: {old_mode.value} -> {self._throttle_mode.value}, "
                f"multiplier: {old_multiplier:.2f} -> {self._rate_multiplier:.2f} "
                f"(latency: {avg_latency:.1f}ms, error_rate: {error_rate:.2%})"
            )
            self.stats["adaptive_adjustments"] += 1
        
        self._last_adjustment = now
    
    def get_user_quota(self, user_id: str) -> Optional[UserQuota]:
        """Get current quota for user."""
        with self._lock:
            return self._quotas.get(user_id)
    
    def get_statistics(self) -> Dict:
        """Get rate limiter statistics."""
        with self._lock:
            total = max(self.stats["total_requests"], 1)
            
            return {
                **self.stats,
                "rejection_rate": self.stats["rejected_requests"] / total,
                "throttle_mode": self._throttle_mode.value,
                "rate_multiplier": self._rate_multiplier,
                "active_users": len(self._quotas),
                "by_priority": {
                    level.name: count 
                    for level, count in self.stats["by_priority"].items()
                },
            }
    
    def reset_statistics(self):
        """Reset all statistics."""
        with self._lock:
            self.stats = {
                "total_requests": 0,
                "allowed_requests": 0,
                "rejected_requests": 0,
                "by_priority": {level: 0 for level in PriorityLevel},
                "by_quota_type": {"minute": 0, "hour": 0, "day": 0},
                "adaptive_adjustments": 0,
            }
    
    def reset_user_quota(self, user_id: str):
        """Reset quota for specific user."""
        with self._lock:
            if user_id in self._quotas:
                quota = self._quotas[user_id]
                quota.current_minute = 0
                quota.current_hour = 0
                quota.current_day = 0
                quota.reset_minute = datetime.now() + timedelta(minutes=1)
                quota.reset_hour = datetime.now() + timedelta(hours=1)
                quota.reset_day = datetime.now() + timedelta(days=1)
