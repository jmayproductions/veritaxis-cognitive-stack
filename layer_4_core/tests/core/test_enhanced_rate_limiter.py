"""
Comprehensive test suite for enhanced rate limiting.

Test Categories:
- Per-user limits
- Per-tenant limits
- Priority-based rate limiting
- Adaptive throttling
- Quota management
- Statistics tracking
- Integration scenarios
"""

import pytest
import time
from datetime import datetime, timedelta
from mayskull.core.reliability.enhanced_rate_limiter import (
    EnhancedRateLimiter,
    RateLimit,
    UserQuota,
    PriorityLevel,
    ThrottleMode,
    AdaptiveConfig,
    RateLimitExceeded
)


# ═══════════════════════════════════════════════════════════════════════════════
# TEST PER-USER LIMITS
# ═══════════════════════════════════════════════════════════════════════════════

class TestPerUserLimits:
    """Test per-user rate limiting."""
    
    def test_user_minute_limit(self):
        """Test per-minute user limit."""
        limit = RateLimit(
            requests_per_minute=5,
            requests_per_hour=100,
            requests_per_day=1000
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # Allow 5 requests
        for i in range(5):
            assert limiter.allow("user1")
        
        # 6th request should be blocked
        assert not limiter.allow("user1")
    
    def test_user_hour_limit(self):
        """Test per-hour user limit."""
        limit = RateLimit(
            requests_per_minute=100,
            requests_per_hour=10,
            requests_per_day=1000
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # Allow 10 requests
        for i in range(10):
            assert limiter.allow("user1")
        
        # 11th request should be blocked (hour limit)
        assert not limiter.allow("user1")
    
    def test_user_day_limit(self):
        """Test per-day user limit."""
        limit = RateLimit(
            requests_per_minute=100,
            requests_per_hour=1000,
            requests_per_day=5
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # Allow 5 requests
        for i in range(5):
            assert limiter.allow("user1")
        
        # 6th request should be blocked (day limit)
        assert not limiter.allow("user1")
    
    def test_multiple_users_isolated(self):
        """Test that users have isolated limits."""
        limit = RateLimit(
            requests_per_minute=2,
            requests_per_hour=10,
            requests_per_day=100
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # User1: 2 requests
        assert limiter.allow("user1")
        assert limiter.allow("user1")
        assert not limiter.allow("user1")  # Blocked
        
        # User2: Should still have quota
        assert limiter.allow("user2")
        assert limiter.allow("user2")
        assert not limiter.allow("user2")  # Also blocked now


# ═══════════════════════════════════════════════════════════════════════════════
# TEST CUSTOM USER LIMITS
# ═══════════════════════════════════════════════════════════════════════════════

class TestCustomUserLimits:
    """Test custom per-user limits."""
    
    def test_set_custom_user_limit(self):
        """Test setting custom limit for specific user."""
        default_limit = RateLimit(
            requests_per_minute=5,
            requests_per_hour=100,
            requests_per_day=1000
        )
        limiter = EnhancedRateLimiter(default_limit=default_limit)
        
        # Set premium user with higher limit
        premium_limit = RateLimit(
            requests_per_minute=20,
            requests_per_hour=500,
            requests_per_day=5000
        )
        limiter.set_user_limit("premium_user", premium_limit)
        
        # Premium user should get 20/min
        for i in range(20):
            assert limiter.allow("premium_user")
        
        assert not limiter.allow("premium_user")  # 21st blocked
        
        # Regular user still gets 5/min
        for i in range(5):
            assert limiter.allow("regular_user")
        
        assert not limiter.allow("regular_user")  # 6th blocked


# ═══════════════════════════════════════════════════════════════════════════════
# TEST TENANT LIMITS
# ═══════════════════════════════════════════════════════════════════════════════

class TestTenantLimits:
    """Test per-tenant rate limiting."""
    
    def test_tenant_limit_applies_to_users(self):
        """Test that tenant limit applies to all tenant users."""
        default_limit = RateLimit(
            requests_per_minute=100,
            requests_per_hour=1000,
            requests_per_day=10000
        )
        limiter = EnhancedRateLimiter(default_limit=default_limit)
        
        # Set tenant limit
        tenant_limit = RateLimit(
            requests_per_minute=5,
            requests_per_hour=50,
            requests_per_day=500
        )
        limiter.set_tenant_limit("tenant_a", tenant_limit)
        
        # New user in tenant gets tenant limit
        for i in range(5):
            assert limiter.allow("user_tenant_a", tenant_id="tenant_a")
        
        assert not limiter.allow("user_tenant_a", tenant_id="tenant_a")


# ═══════════════════════════════════════════════════════════════════════════════
# TEST PRIORITY-BASED RATE LIMITING
# ═══════════════════════════════════════════════════════════════════════════════

class TestPriorityLimits:
    """Test priority-based rate limiting."""
    
    def test_critical_priority_gets_headroom(self):
        """Test that CRITICAL priority gets 2x headroom."""
        limit = RateLimit(
            requests_per_minute=5,
            requests_per_hour=100,
            requests_per_day=1000
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # Use up normal quota (5 requests)
        for i in range(5):
            assert limiter.allow("user1", priority=PriorityLevel.NORMAL)
        
        # Normal requests blocked
        assert not limiter.allow("user1", priority=PriorityLevel.NORMAL)
        
        # But CRITICAL priority still has headroom (2x = 10 total)
        for i in range(5):
            assert limiter.allow("user1", priority=PriorityLevel.CRITICAL)
        
        # Now even CRITICAL is blocked
        assert not limiter.allow("user1", priority=PriorityLevel.CRITICAL)
    
    def test_priority_statistics(self):
        """Test that priorities are tracked in statistics."""
        limit = RateLimit(
            requests_per_minute=100,
            requests_per_hour=1000,
            requests_per_day=10000
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        limiter.allow("user1", priority=PriorityLevel.LOW)
        limiter.allow("user2", priority=PriorityLevel.NORMAL)
        limiter.allow("user3", priority=PriorityLevel.HIGH)
        limiter.allow("user4", priority=PriorityLevel.CRITICAL)
        
        stats = limiter.get_statistics()
        
        assert stats["by_priority"]["LOW"] == 1
        assert stats["by_priority"]["NORMAL"] == 1
        assert stats["by_priority"]["HIGH"] == 1
        assert stats["by_priority"]["CRITICAL"] == 1


# ═══════════════════════════════════════════════════════════════════════════════
# TEST ADAPTIVE THROTTLING
# ═══════════════════════════════════════════════════════════════════════════════

class TestAdaptiveThrottling:
    """Test adaptive throttling based on system metrics."""
    
    def test_high_latency_reduces_rate(self):
        """Test that high latency triggers throttling."""
        limit = RateLimit(
            requests_per_minute=100,
            requests_per_hour=1000,
            requests_per_day=10000
        )
        config = AdaptiveConfig(
            enabled=True,
            target_latency_ms=100.0,
            latency_threshold_ms=200.0,
            adjustment_interval=0.1  # Quick adjustment for testing
        )
        limiter = EnhancedRateLimiter(default_limit=limit, adaptive_config=config)
        
        # Record high latencies
        for _ in range(50):
            limiter.record_latency(300.0)  # Above threshold
        
        # Wait for adjustment
        time.sleep(0.2)
        
        # Trigger adjustment by recording one more
        limiter.record_latency(300.0)
        
        stats = limiter.get_statistics()
        
        # Should have throttled down
        assert stats["throttle_mode"] in [ThrottleMode.CAUTIOUS.value, ThrottleMode.AGGRESSIVE.value]
        assert stats["rate_multiplier"] < 1.0
    
    def test_high_error_rate_emergency_throttle(self):
        """Test that high error rate triggers emergency throttling."""
        limit = RateLimit(
            requests_per_minute=100,
            requests_per_hour=1000,
            requests_per_day=10000
        )
        config = AdaptiveConfig(
            enabled=True,
            error_rate_threshold=0.05,
            adjustment_interval=0.1
        )
        limiter = EnhancedRateLimiter(default_limit=limit, adaptive_config=config)
        
        # Record high error rate (>10% = 2x threshold)
        for _ in range(20):
            limiter.record_error(True)  # 20 errors
        for _ in range(30):
            limiter.record_error(False)  # 30 successes
        # Error rate = 20/50 = 40% >> 10%
        
        time.sleep(0.2)
        limiter.record_error(True)  # Trigger adjustment
        
        stats = limiter.get_statistics()
        
        # Should be in emergency mode
        assert stats["throttle_mode"] in [ThrottleMode.EMERGENCY.value, ThrottleMode.AGGRESSIVE.value]
    
    def test_low_latency_increases_rate(self):
        """Test that low latency allows rate increase."""
        limit = RateLimit(
            requests_per_minute=100,
            requests_per_hour=1000,
            requests_per_day=10000
        )
        config = AdaptiveConfig(
            enabled=True,
            target_latency_ms=100.0,
            adjustment_interval=0.1
        )
        limiter = EnhancedRateLimiter(default_limit=limit, adaptive_config=config)
        
        # Record low latencies
        for _ in range(50):
            limiter.record_latency(50.0)  # Below target
            limiter.record_error(False)  # No errors
        
        time.sleep(0.2)
        limiter.record_latency(50.0)  # Trigger adjustment
        
        stats = limiter.get_statistics()
        
        # Should remain normal or increase
        assert stats["throttle_mode"] == ThrottleMode.NORMAL.value
        assert stats["rate_multiplier"] >= 1.0


# ═══════════════════════════════════════════════════════════════════════════════
# TEST QUOTA MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════

class TestQuotaManagement:
    """Test quota tracking and management."""
    
    def test_get_user_quota(self):
        """Test retrieving user quota."""
        limit = RateLimit(
            requests_per_minute=10,
            requests_per_hour=100,
            requests_per_day=1000
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # Make some requests
        limiter.allow("user1")
        limiter.allow("user1")
        
        quota = limiter.get_user_quota("user1")
        
        assert quota is not None
        assert quota.user_id == "user1"
        assert quota.current_minute == 2
        assert quota.current_hour == 2
        assert quota.current_day == 2
    
    def test_reset_user_quota(self):
        """Test resetting user quota."""
        limit = RateLimit(
            requests_per_minute=2,
            requests_per_hour=10,
            requests_per_day=100
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # Exhaust quota
        limiter.allow("user1")
        limiter.allow("user1")
        assert not limiter.allow("user1")  # Blocked
        
        # Reset quota
        limiter.reset_user_quota("user1")
        
        # Should work again
        assert limiter.allow("user1")
    
    def test_check_or_raise(self):
        """Test check_or_raise exception."""
        limit = RateLimit(
            requests_per_minute=2,
            requests_per_hour=10,
            requests_per_day=100
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # First 2 should pass
        limiter.check_or_raise("user1")
        limiter.check_or_raise("user1")
        
        # 3rd should raise
        with pytest.raises(RateLimitExceeded) as exc_info:
            limiter.check_or_raise("user1")
        
        assert exc_info.value.key == "user1"
        assert exc_info.value.retry_after is not None


# ═══════════════════════════════════════════════════════════════════════════════
# TEST STATISTICS
# ═══════════════════════════════════════════════════════════════════════════════

class TestStatistics:
    """Test statistics tracking."""
    
    def test_statistics_tracking(self):
        """Test that statistics are tracked correctly."""
        limit = RateLimit(
            requests_per_minute=5,
            requests_per_hour=100,
            requests_per_day=1000
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # Make requests (user1 gets 5 allowed, user2 gets 1)
        limiter.allow("user1")  # Allowed (1)
        limiter.allow("user1")  # Allowed (2)
        limiter.allow("user2")  # Allowed (user2's 1st)
        limiter.allow("user1")  # Allowed (3)
        limiter.allow("user1")  # Allowed (4)
        limiter.allow("user1")  # Allowed (5)
        limiter.allow("user1")  # Blocked (6th request)
        
        stats = limiter.get_statistics()
        
        assert stats["total_requests"] == 7
        assert stats["allowed_requests"] == 6
        assert stats["rejected_requests"] == 1
        assert stats["active_users"] == 2
    
    def test_quota_type_breakdown(self):
        """Test quota type breakdown in statistics."""
        minute_limit = RateLimit(
            requests_per_minute=2,
            requests_per_hour=100,
            requests_per_day=1000
        )
        limiter = EnhancedRateLimiter(default_limit=minute_limit)
        
        # Trigger minute limit
        limiter.allow("user1")
        limiter.allow("user1")
        limiter.allow("user1")  # Blocked by minute
        
        stats = limiter.get_statistics()
        
        assert stats["by_quota_type"]["minute"] >= 1
    
    def test_reset_statistics(self):
        """Test statistics reset."""
        limit = RateLimit(
            requests_per_minute=10,
            requests_per_hour=100,
            requests_per_day=1000
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        limiter.allow("user1")
        limiter.allow("user2")
        
        limiter.reset_statistics()
        
        stats = limiter.get_statistics()
        assert stats["total_requests"] == 0
        assert stats["allowed_requests"] == 0


# ═══════════════════════════════════════════════════════════════════════════════
# TEST INTEGRATION SCENARIOS
# ═══════════════════════════════════════════════════════════════════════════════

class TestIntegrationScenarios:
    """Test real-world integration scenarios."""
    
    def test_api_rate_limiting(self):
        """Test typical API rate limiting scenario."""
        limit = RateLimit(
            requests_per_minute=60,  # 1 req/sec
            requests_per_hour=3600,
            requests_per_day=86400
        )
        limiter = EnhancedRateLimiter(default_limit=limit)
        
        # Simulate API requests
        for i in range(60):
            assert limiter.allow(f"api_key_{i % 10}")  # 10 different users
        
        # All users should have some quota left
        assert limiter.allow("api_key_0")
    
    def test_freemium_model(self):
        """Test freemium pricing model."""
        free_limit = RateLimit(
            requests_per_minute=10,
            requests_per_hour=100,
            requests_per_day=500
        )
        limiter = EnhancedRateLimiter(default_limit=free_limit)
        
        # Premium user gets higher limit
        premium_limit = RateLimit(
            requests_per_minute=100,
            requests_per_hour=5000,
            requests_per_day=50000
        )
        limiter.set_user_limit("premium_user", premium_limit, priority=PriorityLevel.HIGH)
        
        # Free user hits limit quickly
        for i in range(10):
            assert limiter.allow("free_user")
        assert not limiter.allow("free_user")
        
        # Premium user has much higher quota
        for i in range(50):
            assert limiter.allow("premium_user")
    
    def test_emergency_throttling(self):
        """Test emergency throttling under system stress."""
        limit = RateLimit(
            requests_per_minute=100,
            requests_per_hour=6000,
            requests_per_day=100000
        )
        config = AdaptiveConfig(
            enabled=True,
            error_rate_threshold=0.05,
            adjustment_interval=0.1
        )
        limiter = EnhancedRateLimiter(default_limit=limit, adaptive_config=config)
        
        # Simulate system stress (high errors)
        for _ in range(80):
            limiter.record_error(True)
        for _ in range(20):
            limiter.record_error(False)
        
        time.sleep(0.2)
        limiter.record_error(True)  # Trigger
        
        stats = limiter.get_statistics()
        
        # Should be in emergency mode
        assert stats["throttle_mode"] in [ThrottleMode.EMERGENCY.value, ThrottleMode.AGGRESSIVE.value]
        assert stats["rate_multiplier"] < 0.5


# ═══════════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
