"""
Tests for API Key Management
=============================
"""

import pytest
from datetime import datetime, timedelta
from mayskull.core.enterprise.api_keys import (
    APIKeyManager,
    APIKeyStatus,
    APIKeyScope,
    RotationPolicy,
    RateLimitConfig,
    APIKeyMetadata,
    APIKey,
    UsageRecord,
)


# ═══════════════════════════════════════════════════════════════════════════
# KEY MANAGEMENT TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestKeyManagement:
    """Test API key management."""
    
    def test_create_key(self):
        """Test creating API key."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Test Key",
            user_id="user_123",
            scopes={APIKeyScope.MODEL_ACCESS}
        )
        
        assert key_value.startswith("sk_live_")
        assert metadata.name == "Test Key"
        assert metadata.user_id == "user_123"
        assert APIKeyScope.MODEL_ACCESS in metadata.scopes
        assert metadata.status == APIKeyStatus.ACTIVE
    
    def test_create_key_with_expiration(self):
        """Test creating key with expiration."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Expiring Key",
            expires_in_days=30
        )
        
        assert metadata.expires_at is not None
        assert metadata.expires_at > datetime.now()
        assert metadata.expires_at < datetime.now() + timedelta(days=31)
    
    def test_create_key_with_rate_limit(self):
        """Test creating key with rate limits."""
        manager = APIKeyManager()
        
        rate_limit = RateLimitConfig(
            requests_per_minute=60,
            requests_per_hour=1000
        )
        
        key_value, metadata = manager.create_key(
            name="Rate Limited Key",
            rate_limit=rate_limit
        )
        
        assert metadata.rate_limit is not None
        assert metadata.rate_limit.requests_per_minute == 60
        assert metadata.rate_limit.requests_per_hour == 1000
    
    def test_create_key_with_ip_restrictions(self):
        """Test creating key with IP restrictions."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="IP Restricted Key",
            allowed_ips={"192.168.1.1", "10.0.0.1"}
        )
        
        assert "192.168.1.1" in metadata.allowed_ips
        assert "10.0.0.1" in metadata.allowed_ips
    
    def test_get_key(self):
        """Test getting key by ID."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        retrieved = manager.get_key(metadata.key_id)
        assert retrieved is not None
        assert retrieved.metadata.key_id == metadata.key_id
    
    def test_list_keys(self):
        """Test listing keys."""
        manager = APIKeyManager()
        
        manager.create_key(name="Key 1", user_id="user_1")
        manager.create_key(name="Key 2", user_id="user_1")
        manager.create_key(name="Key 3", user_id="user_2")
        
        all_keys = manager.list_keys(active_only=False)
        assert len(all_keys) == 3
        
        user1_keys = manager.list_keys(user_id="user_1")
        assert len(user1_keys) == 2
    
    def test_list_keys_by_tenant(self):
        """Test listing keys by tenant."""
        manager = APIKeyManager()
        
        manager.create_key(name="Key 1", tenant_id="tenant_a")
        manager.create_key(name="Key 2", tenant_id="tenant_a")
        manager.create_key(name="Key 3", tenant_id="tenant_b")
        
        tenant_a_keys = manager.list_keys(tenant_id="tenant_a")
        assert len(tenant_a_keys) == 2
    
    def test_revoke_key(self):
        """Test revoking key."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        success = manager.revoke_key(metadata.key_id)
        assert success is True
        
        retrieved = manager.get_key(metadata.key_id)
        assert retrieved.metadata.status == APIKeyStatus.REVOKED
    
    def test_delete_key(self):
        """Test deleting key."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        success = manager.delete_key(metadata.key_id)
        assert success is True
        
        retrieved = manager.get_key(metadata.key_id)
        assert retrieved is None
    
    def test_key_prefix(self):
        """Test custom key prefix."""
        manager = APIKeyManager(key_prefix="pk_test_")
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        assert key_value.startswith("pk_test_")


# ═══════════════════════════════════════════════════════════════════════════
# KEY VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestKeyValidation:
    """Test API key validation."""
    
    def test_validate_key_success(self):
        """Test successful key validation."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        validated = manager.validate_key(key_value)
        assert validated is not None
        assert validated.key_id == metadata.key_id
    
    def test_validate_key_invalid(self):
        """Test validating invalid key."""
        manager = APIKeyManager()
        
        validated = manager.validate_key("invalid_key_xyz")
        assert validated is None
    
    def test_validate_key_with_scope(self):
        """Test validating key with required scope."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Test Key",
            scopes={APIKeyScope.MODEL_ACCESS}
        )
        
        # Should succeed with matching scope
        validated = manager.validate_key(key_value, required_scope=APIKeyScope.MODEL_ACCESS)
        assert validated is not None
        
        # Should fail with different scope
        validated = manager.validate_key(key_value, required_scope=APIKeyScope.ADMIN_ACCESS)
        assert validated is None
    
    def test_validate_key_full_access(self):
        """Test FULL_ACCESS scope grants all permissions."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Admin Key",
            scopes={APIKeyScope.FULL_ACCESS}
        )
        
        # Should succeed with any required scope
        validated = manager.validate_key(key_value, required_scope=APIKeyScope.MODEL_ACCESS)
        assert validated is not None
        
        validated = manager.validate_key(key_value, required_scope=APIKeyScope.ADMIN_ACCESS)
        assert validated is not None
    
    def test_validate_key_with_ip_restriction(self):
        """Test key validation with IP restrictions."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="IP Restricted Key",
            allowed_ips={"192.168.1.1"}
        )
        
        # Should succeed with allowed IP
        validated = manager.validate_key(key_value, ip_address="192.168.1.1")
        assert validated is not None
        
        # Should fail with different IP
        validated = manager.validate_key(key_value, ip_address="192.168.1.2")
        assert validated is None
    
    def test_validate_key_with_origin_restriction(self):
        """Test key validation with origin restrictions."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Origin Restricted Key",
            allowed_origins={"https://app.example.com"}
        )
        
        # Should succeed with allowed origin
        validated = manager.validate_key(key_value, origin="https://app.example.com")
        assert validated is not None
        
        # Should fail with different origin
        validated = manager.validate_key(key_value, origin="https://other.example.com")
        assert validated is None
    
    def test_validate_expired_key(self):
        """Test validating expired key."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Expiring Key",
            expires_in_days=1
        )
        
        # Manually expire the key
        key = manager.get_key(metadata.key_id)
        key.metadata.expires_at = datetime.now() - timedelta(days=1)
        
        validated = manager.validate_key(key_value)
        assert validated is None
    
    def test_validate_revoked_key(self):
        """Test validating revoked key."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        manager.revoke_key(metadata.key_id)
        
        validated = manager.validate_key(key_value)
        assert validated is None


# ═══════════════════════════════════════════════════════════════════════════
# KEY ROTATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestKeyRotation:
    """Test key rotation."""
    
    def test_rotate_key(self):
        """Test basic key rotation."""
        manager = APIKeyManager()
        
        old_key_value, old_metadata = manager.create_key(
            name="Test Key",
            scopes={APIKeyScope.MODEL_ACCESS}
        )
        
        new_key_value, new_metadata = manager.rotate_key(old_metadata.key_id)
        
        # New key should be different
        assert new_key_value != old_key_value
        assert new_metadata.key_id != old_metadata.key_id
        
        # New key should have same scopes
        assert new_metadata.scopes == old_metadata.scopes
        
        # Old key should be marked for expiration
        old_key = manager.get_key(old_metadata.key_id)
        assert old_key.metadata.expires_at is not None
    
    def test_rotate_key_with_grace_period(self):
        """Test key rotation with custom grace period."""
        manager = APIKeyManager()
        
        old_key_value, old_metadata = manager.create_key(name="Test Key")
        
        new_key_value, new_metadata = manager.rotate_key(
            old_metadata.key_id,
            grace_period_days=30
        )
        
        # Old key should expire in ~30 days
        old_key = manager.get_key(old_metadata.key_id)
        days_until_expiry = (old_key.metadata.expires_at - datetime.now()).days
        assert 29 <= days_until_expiry <= 30
    
    def test_rotate_key_automatic_policy(self):
        """Test key with automatic rotation policy."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Auto Rotate Key",
            rotation_policy=RotationPolicy.AUTOMATIC_90_DAYS
        )
        
        # Should have next rotation date
        assert metadata.next_rotation_at is not None
        
        # Manually set rotation time to past
        key = manager.get_key(metadata.key_id)
        key.metadata.next_rotation_at = datetime.now() - timedelta(days=1)
        
        # Should be flagged for rotation
        assert key.metadata.needs_rotation() is True
    
    def test_get_keys_needing_rotation(self):
        """Test getting keys that need rotation."""
        manager = APIKeyManager()
        
        # Create key with automatic rotation
        key_value, metadata = manager.create_key(
            name="Auto Rotate Key",
            rotation_policy=RotationPolicy.AUTOMATIC_30_DAYS
        )
        
        # No keys need rotation yet
        keys = manager.get_keys_needing_rotation()
        assert len(keys) == 0
        
        # Manually trigger rotation need
        key = manager.get_key(metadata.key_id)
        key.metadata.next_rotation_at = datetime.now() - timedelta(days=1)
        
        keys = manager.get_keys_needing_rotation()
        assert len(keys) == 1
    
    def test_rotate_key_not_found(self):
        """Test rotating non-existent key."""
        manager = APIKeyManager()
        
        with pytest.raises(ValueError, match="not found"):
            manager.rotate_key("nonexistent_key")


# ═══════════════════════════════════════════════════════════════════════════
# USAGE TRACKING TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestUsageTracking:
    """Test usage tracking."""
    
    def test_record_usage(self):
        """Test recording usage."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        record = manager.record_usage(
            key_id=metadata.key_id,
            endpoint="/api/v1/models",
            method="POST",
            status_code=200
        )
        
        assert record.key_id == metadata.key_id
        assert record.endpoint == "/api/v1/models"
        assert record.status_code == 200
    
    def test_record_usage_with_tokens(self):
        """Test recording usage with token count."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        manager.record_usage(
            key_id=metadata.key_id,
            tokens_used=1500
        )
        
        stats = manager.get_key_statistics(metadata.key_id)
        assert stats["total_tokens"] == 1500
    
    def test_get_key_usage(self):
        """Test getting key usage records."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        # Record multiple uses
        for i in range(5):
            manager.record_usage(
                key_id=metadata.key_id,
                endpoint=f"/api/v1/endpoint_{i}"
            )
        
        records = manager.get_key_usage(metadata.key_id)
        assert len(records) == 5
    
    def test_get_key_usage_with_time_filter(self):
        """Test getting usage records with time filters."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        # Record usage
        manager.record_usage(key_id=metadata.key_id)
        
        # Get recent usage
        since = datetime.now() - timedelta(hours=1)
        records = manager.get_key_usage(metadata.key_id, since=since)
        assert len(records) == 1
        
        # Get future usage (should be empty)
        since_future = datetime.now() + timedelta(hours=1)
        records = manager.get_key_usage(metadata.key_id, since=since_future)
        assert len(records) == 0
    
    def test_key_statistics(self):
        """Test key usage statistics."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        # Record successful requests
        for _ in range(5):
            manager.record_usage(key_id=metadata.key_id, status_code=200)
        
        # Record failed requests
        for _ in range(2):
            manager.record_usage(key_id=metadata.key_id, status_code=500)
        
        stats = manager.get_key_statistics(metadata.key_id)
        assert stats["total_requests"] == 7
        assert stats["successful_requests"] == 5
        assert stats["failed_requests"] == 2
    
    def test_last_used_at_updated(self):
        """Test last_used_at is updated on validation."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        # Initially no last_used_at
        assert metadata.last_used_at is None
        
        # Validate key
        manager.validate_key(key_value)
        
        # Should now have last_used_at
        key = manager.get_key(metadata.key_id)
        assert key.metadata.last_used_at is not None


# ═══════════════════════════════════════════════════════════════════════════
# RATE LIMITING TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestRateLimiting:
    """Test rate limiting."""
    
    def test_rate_limit_per_minute(self):
        """Test requests per minute rate limit."""
        manager = APIKeyManager()
        
        rate_limit = RateLimitConfig(requests_per_minute=5)
        key_value, metadata = manager.create_key(
            name="Rate Limited Key",
            rate_limit=rate_limit
        )
        
        # First 5 requests should succeed
        for _ in range(5):
            assert manager.check_rate_limit(metadata.key_id) is True
        
        # 6th request should fail
        assert manager.check_rate_limit(metadata.key_id) is False
    
    def test_rate_limit_per_hour(self):
        """Test requests per hour rate limit."""
        manager = APIKeyManager()
        
        rate_limit = RateLimitConfig(requests_per_hour=10)
        key_value, metadata = manager.create_key(
            name="Rate Limited Key",
            rate_limit=rate_limit
        )
        
        # First 10 requests should succeed
        for _ in range(10):
            assert manager.check_rate_limit(metadata.key_id) is True
        
        # 11th request should fail
        assert manager.check_rate_limit(metadata.key_id) is False
    
    def test_no_rate_limit(self):
        """Test key without rate limit."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Unlimited Key")
        
        # Should always succeed
        for _ in range(100):
            assert manager.check_rate_limit(metadata.key_id) is True
    
    def test_rate_limit_multiple_windows(self):
        """Test multiple rate limit windows."""
        manager = APIKeyManager()
        
        rate_limit = RateLimitConfig(
            requests_per_second=2,
            requests_per_minute=5
        )
        key_value, metadata = manager.create_key(
            name="Multi Window Key",
            rate_limit=rate_limit
        )
        
        # First 2 requests should succeed (per second limit)
        for _ in range(2):
            assert manager.check_rate_limit(metadata.key_id) is True
        
        # 3rd request should fail (exceeds per second)
        assert manager.check_rate_limit(metadata.key_id) is False


# ═══════════════════════════════════════════════════════════════════════════
# METADATA TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestMetadata:
    """Test API key metadata."""
    
    def test_is_active(self):
        """Test is_active check."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(name="Test Key")
        
        assert metadata.is_active() is True
        
        # Revoke key
        manager.revoke_key(metadata.key_id)
        assert metadata.is_active() is False
    
    def test_is_expired(self):
        """Test is_expired check."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Expiring Key",
            expires_in_days=1
        )
        
        assert metadata.is_expired() is False
        
        # Manually expire
        key = manager.get_key(metadata.key_id)
        key.metadata.expires_at = datetime.now() - timedelta(days=1)
        
        assert key.metadata.is_expired() is True
    
    def test_has_scope(self):
        """Test has_scope check."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Test Key",
            scopes={APIKeyScope.MODEL_ACCESS, APIKeyScope.WORKFLOW_ACCESS}
        )
        
        assert metadata.has_scope(APIKeyScope.MODEL_ACCESS) is True
        assert metadata.has_scope(APIKeyScope.WORKFLOW_ACCESS) is True
        assert metadata.has_scope(APIKeyScope.ADMIN_ACCESS) is False
    
    def test_needs_rotation(self):
        """Test needs_rotation check."""
        manager = APIKeyManager()
        
        key_value, metadata = manager.create_key(
            name="Test Key",
            rotation_policy=RotationPolicy.AUTOMATIC_30_DAYS
        )
        
        assert metadata.needs_rotation() is False
        
        # Manually trigger rotation
        key = manager.get_key(metadata.key_id)
        key.metadata.next_rotation_at = datetime.now() - timedelta(days=1)
        
        assert key.metadata.needs_rotation() is True


# ═══════════════════════════════════════════════════════════════════════════
# STATISTICS TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestStatistics:
    """Test global statistics."""
    
    def test_global_statistics(self):
        """Test global API key statistics."""
        manager = APIKeyManager()
        
        # Create keys
        for i in range(5):
            manager.create_key(name=f"Key {i}")
        
        # Revoke one
        keys = manager.list_keys(active_only=False)
        manager.revoke_key(keys[0].metadata.key_id)
        
        # Rotate one
        manager.rotate_key(keys[1].metadata.key_id)
        
        stats = manager.get_statistics()
        
        assert stats["total_keys_created"] == 6  # 5 original + 1 rotated
        assert stats["total_keys_rotated"] == 1
        assert stats["active_keys"] >= 4
        assert stats["revoked_keys"] == 1


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestIntegrationScenarios:
    """Test complete API key workflows."""
    
    def test_complete_key_lifecycle(self):
        """Test complete key lifecycle."""
        manager = APIKeyManager()
        
        # 1. Create key
        key_value, metadata = manager.create_key(
            name="Production API Key",
            user_id="user_123",
            scopes={APIKeyScope.MODEL_ACCESS, APIKeyScope.WORKFLOW_ACCESS},
            expires_in_days=90,
            rotation_policy=RotationPolicy.AUTOMATIC_90_DAYS
        )
        
        assert metadata.is_active() is True
        
        # 2. Validate key
        validated = manager.validate_key(key_value, required_scope=APIKeyScope.MODEL_ACCESS)
        assert validated is not None
        
        # 3. Record usage
        for _ in range(10):
            manager.record_usage(
                key_id=metadata.key_id,
                endpoint="/api/v1/models",
                status_code=200,
                tokens_used=100
            )
        
        # 4. Check statistics
        stats = manager.get_key_statistics(metadata.key_id)
        assert stats["total_requests"] == 10
        assert stats["total_tokens"] == 1000
        
        # 5. Rotate key
        new_key_value, new_metadata = manager.rotate_key(metadata.key_id)
        
        # 6. Old key still works during grace period
        validated = manager.validate_key(key_value)
        assert validated is not None
        
        # 7. New key works
        validated = manager.validate_key(new_key_value)
        assert validated is not None
    
    def test_multi_tenant_key_management(self):
        """Test key management across multiple tenants."""
        manager = APIKeyManager()
        
        # Create keys for different tenants
        tenant_a_key1, meta_a1 = manager.create_key(name="Tenant A Key 1", tenant_id="tenant_a")
        tenant_a_key2, meta_a2 = manager.create_key(name="Tenant A Key 2", tenant_id="tenant_a")
        tenant_b_key1, meta_b1 = manager.create_key(name="Tenant B Key 1", tenant_id="tenant_b")
        
        # List keys by tenant
        tenant_a_keys = manager.list_keys(tenant_id="tenant_a")
        assert len(tenant_a_keys) == 2
        
        tenant_b_keys = manager.list_keys(tenant_id="tenant_b")
        assert len(tenant_b_keys) == 1
        
        # Keys are isolated
        assert all(k.metadata.tenant_id == "tenant_a" for k in tenant_a_keys)
        assert all(k.metadata.tenant_id == "tenant_b" for k in tenant_b_keys)
    
    def test_rate_limited_workflow(self):
        """Test rate-limited API workflow."""
        manager = APIKeyManager()
        
        # Create key with rate limit
        rate_limit = RateLimitConfig(requests_per_minute=10)
        key_value, metadata = manager.create_key(
            name="Rate Limited Key",
            rate_limit=rate_limit
        )
        
        # Make requests up to limit
        successful = 0
        failed = 0
        
        for i in range(15):
            if manager.check_rate_limit(metadata.key_id):
                manager.record_usage(
                    key_id=metadata.key_id,
                    status_code=200
                )
                successful += 1
            else:
                manager.record_usage(
                    key_id=metadata.key_id,
                    status_code=429  # Too Many Requests
                )
                failed += 1
        
        assert successful == 10
        assert failed == 5
        
        # Check statistics
        stats = manager.get_key_statistics(metadata.key_id)
        assert stats["total_requests"] == 15
        assert stats["successful_requests"] == 10
        assert stats["failed_requests"] == 5
