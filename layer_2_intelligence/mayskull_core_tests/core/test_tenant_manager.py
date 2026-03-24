"""
Tests for Multi-Tenancy Management System
==========================================

Comprehensive test coverage for tenant manager, quotas, and isolation.
"""

import pytest
from datetime import datetime, timedelta
from time import sleep

from mayskull.core.enterprise import (
    TenantManager,
    TenantStatus,
    TenantTier,
    TenantResourceType,
    QuotaEnforcementMode,
    ResourceQuota,
    TenantMetadata,
    Tenant,
)


# ═══════════════════════════════════════════════════════════════════════════
# TENANT CRUD TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestTenantCRUD:
    """Test tenant create, read, update, delete operations."""
    
    def test_create_tenant_basic(self):
        """Test basic tenant creation."""
        manager = TenantManager()
        
        tenant = manager.create_tenant(
            name="acme_corp",
            display_name="ACME Corporation",
            tier=TenantTier.PROFESSIONAL,
            admin_email="admin@acme.com"
        )
        
        assert tenant.metadata.name == "acme_corp"
        assert tenant.metadata.display_name == "ACME Corporation"
        assert tenant.metadata.tier == TenantTier.PROFESSIONAL
        assert tenant.metadata.admin_email == "admin@acme.com"
        assert tenant.metadata.status == TenantStatus.TRIAL
        assert tenant.metadata.namespace == "ns_acme_corp"
    
    def test_create_tenant_duplicate_name(self):
        """Test duplicate tenant name is rejected."""
        manager = TenantManager()
        
        manager.create_tenant(name="test", display_name="Test")
        
        with pytest.raises(ValueError, match="already exists"):
            manager.create_tenant(name="test", display_name="Test 2")
    
    def test_create_tenant_empty_name(self):
        """Test empty tenant name is rejected."""
        manager = TenantManager()
        
        with pytest.raises(ValueError, match="cannot be empty"):
            manager.create_tenant(name="", display_name="Test")
    
    def test_get_tenant_by_id(self):
        """Test retrieving tenant by ID."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        
        retrieved = manager.get_tenant(tenant.metadata.tenant_id)
        assert retrieved is not None
        assert retrieved.metadata.tenant_id == tenant.metadata.tenant_id
    
    def test_get_tenant_by_name(self):
        """Test retrieving tenant by name."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        
        retrieved = manager.get_tenant_by_name("test")
        assert retrieved is not None
        assert retrieved.metadata.name == "test"
    
    def test_get_tenant_by_namespace(self):
        """Test retrieving tenant by namespace."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        
        retrieved = manager.get_tenant_by_namespace("ns_test")
        assert retrieved is not None
        assert retrieved.metadata.namespace == "ns_test"
    
    def test_update_tenant_status(self):
        """Test updating tenant status."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        
        success = manager.update_tenant_status(
            tenant.metadata.tenant_id,
            TenantStatus.ACTIVE
        )
        
        assert success is True
        updated = manager.get_tenant(tenant.metadata.tenant_id)
        assert updated.metadata.status == TenantStatus.ACTIVE
    
    def test_update_tenant_tier(self):
        """Test updating tenant tier."""
        manager = TenantManager()
        tenant = manager.create_tenant(
            name="test",
            display_name="Test",
            tier=TenantTier.FREE
        )
        
        success = manager.update_tenant_tier(
            tenant.metadata.tenant_id,
            TenantTier.ENTERPRISE
        )
        
        assert success is True
        updated = manager.get_tenant(tenant.metadata.tenant_id)
        assert updated.metadata.tier == TenantTier.ENTERPRISE
    
    def test_delete_tenant(self):
        """Test tenant deletion (soft delete)."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        
        success = manager.delete_tenant(tenant.metadata.tenant_id)
        assert success is True
        
        # Tenant still exists but marked deleted
        deleted = manager.get_tenant(tenant.metadata.tenant_id)
        assert deleted.metadata.status == TenantStatus.DELETED
    
    def test_list_tenants(self):
        """Test listing all tenants."""
        manager = TenantManager()
        
        manager.create_tenant(name="tenant1", display_name="Tenant 1")
        manager.create_tenant(name="tenant2", display_name="Tenant 2")
        manager.create_tenant(name="tenant3", display_name="Tenant 3")
        
        tenants = manager.list_tenants()
        assert len(tenants) == 3
    
    def test_list_tenants_filtered_by_status(self):
        """Test listing tenants filtered by status."""
        manager = TenantManager()
        
        t1 = manager.create_tenant(name="tenant1", display_name="T1")
        t2 = manager.create_tenant(name="tenant2", display_name="T2")
        
        manager.update_tenant_status(t1.metadata.tenant_id, TenantStatus.ACTIVE)
        
        active_tenants = manager.list_tenants(status=TenantStatus.ACTIVE)
        assert len(active_tenants) == 1
        assert active_tenants[0].metadata.status == TenantStatus.ACTIVE


# ═══════════════════════════════════════════════════════════════════════════
# QUOTA MANAGEMENT TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestQuotaManagement:
    """Test resource quota management."""
    
    def test_resource_quota_basic(self):
        """Test basic resource quota."""
        quota = ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=100,
            enforcement_mode=QuotaEnforcementMode.HARD,
        )
        
        assert quota.limit == 100
        assert quota.current_usage == 0
        assert quota.remaining() == 100
        assert quota.is_exceeded() is False
    
    def test_quota_consumption(self):
        """Test quota consumption."""
        quota = ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=10,
        )
        
        # Consume 5
        success = quota.consume(5)
        assert success is True
        assert quota.current_usage == 5
        assert quota.remaining() == 5
        
        # Consume 5 more (total 10)
        success = quota.consume(5)
        assert success is True
        assert quota.current_usage == 10
        assert quota.remaining() == 0
        
        # Try to consume 1 more (should fail)
        success = quota.consume(1)
        assert success is False
        assert quota.current_usage == 10
    
    def test_quota_soft_enforcement(self):
        """Test soft enforcement allows over-quota."""
        quota = ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=10,
            enforcement_mode=QuotaEnforcementMode.SOFT,
        )
        
        # Consume over limit
        quota.consume(15)
        assert quota.current_usage == 15
        assert quota.is_exceeded() is True
    
    def test_quota_reset(self):
        """Test quota reset."""
        quota = ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=10,
        )
        
        quota.consume(8)
        assert quota.current_usage == 8
        
        quota.reset()
        assert quota.current_usage == 0
    
    def test_quota_auto_reset(self):
        """Test automatic quota reset."""
        quota = ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=10,
            reset_interval=timedelta(seconds=0.1),  # Reset after 0.1 seconds
        )
        
        quota.consume(5)
        assert quota.current_usage == 5
        
        # Wait for auto-reset
        sleep(0.15)
        
        # Next consume should trigger reset
        success = quota.consume(1)
        assert success is True
        assert quota.current_usage == 1  # Reset happened
    
    def test_set_tenant_quota(self):
        """Test setting quota for tenant."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        
        quota = ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=500,
        )
        
        success = manager.set_quota(tenant.metadata.tenant_id, quota)
        assert success is True
        
        retrieved_quota = manager.get_quota(
            tenant.metadata.tenant_id,
            TenantResourceType.REQUESTS_PER_MINUTE
        )
        assert retrieved_quota is not None
        assert retrieved_quota.limit == 500
    
    def test_check_quota(self):
        """Test checking quota without consuming."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        
        quota = ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=10,
        )
        manager.set_quota(tenant.metadata.tenant_id, quota)
        
        # Check should succeed
        available = manager.check_quota(
            tenant.metadata.tenant_id,
            TenantResourceType.REQUESTS_PER_MINUTE,
            5
        )
        assert available is True
        
        # Consume shouldn't have happened
        retrieved_quota = manager.get_quota(
            tenant.metadata.tenant_id,
            TenantResourceType.REQUESTS_PER_MINUTE
        )
        assert retrieved_quota.current_usage == 0
    
    def test_consume_quota(self):
        """Test consuming tenant quota."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        
        quota = ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=10,
        )
        manager.set_quota(tenant.metadata.tenant_id, quota)
        
        # Consume 3
        success = manager.consume_quota(
            tenant.metadata.tenant_id,
            TenantResourceType.REQUESTS_PER_MINUTE,
            3
        )
        assert success is True
        
        # Check usage
        retrieved_quota = manager.get_quota(
            tenant.metadata.tenant_id,
            TenantResourceType.REQUESTS_PER_MINUTE
        )
        assert retrieved_quota.current_usage == 3
    
    def test_quota_exceeded(self):
        """Test quota exceeded behavior."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        
        quota = ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=5,
        )
        manager.set_quota(tenant.metadata.tenant_id, quota)
        
        # Consume up to limit
        for _ in range(5):
            success = manager.consume_quota(
                tenant.metadata.tenant_id,
                TenantResourceType.REQUESTS_PER_MINUTE
            )
            assert success is True
        
        # Next should fail
        success = manager.consume_quota(
            tenant.metadata.tenant_id,
            TenantResourceType.REQUESTS_PER_MINUTE
        )
        assert success is False
    
    def test_reset_specific_quota(self):
        """Test resetting specific quota."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        
        # Set two quotas
        manager.set_quota(tenant.metadata.tenant_id, ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=10
        ))
        manager.set_quota(tenant.metadata.tenant_id, ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_HOUR,
            limit=100
        ))
        
        # Consume both
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        manager.consume_quota(tenant.metadata.tenant_id, TenantResourceType.REQUESTS_PER_MINUTE, 5)
        manager.consume_quota(tenant.metadata.tenant_id, TenantResourceType.REQUESTS_PER_HOUR, 50)
        
        # Reset only per-minute
        manager.reset_quota(tenant.metadata.tenant_id, TenantResourceType.REQUESTS_PER_MINUTE)
        
        q1 = manager.get_quota(tenant.metadata.tenant_id, TenantResourceType.REQUESTS_PER_MINUTE)
        q2 = manager.get_quota(tenant.metadata.tenant_id, TenantResourceType.REQUESTS_PER_HOUR)
        
        assert q1.current_usage == 0
        assert q2.current_usage == 50


# ═══════════════════════════════════════════════════════════════════════════
# TIER-BASED QUOTAS TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestTierBasedQuotas:
    """Test tier-based quota application."""
    
    def test_free_tier_quotas(self):
        """Test FREE tier gets appropriate quotas."""
        manager = TenantManager()
        tenant = manager.create_tenant(
            name="free_user",
            display_name="Free User",
            tier=TenantTier.FREE
        )
        
        rpm_quota = tenant.get_quota(TenantResourceType.REQUESTS_PER_MINUTE)
        assert rpm_quota is not None
        assert rpm_quota.limit == 10
    
    def test_enterprise_tier_quotas(self):
        """Test ENTERPRISE tier gets higher quotas."""
        manager = TenantManager()
        tenant = manager.create_tenant(
            name="enterprise",
            display_name="Enterprise",
            tier=TenantTier.ENTERPRISE
        )
        
        rpm_quota = tenant.get_quota(TenantResourceType.REQUESTS_PER_MINUTE)
        assert rpm_quota is not None
        assert rpm_quota.limit == 1000
    
    def test_tier_upgrade_updates_quotas(self):
        """Test upgrading tier updates quotas."""
        manager = TenantManager()
        tenant = manager.create_tenant(
            name="test",
            display_name="Test",
            tier=TenantTier.FREE
        )
        
        # Check initial quota
        initial_quota = tenant.get_quota(TenantResourceType.REQUESTS_PER_MINUTE)
        assert initial_quota.limit == 10
        
        # Upgrade to professional
        manager.update_tenant_tier(tenant.metadata.tenant_id, TenantTier.PROFESSIONAL)
        
        # Check updated quota
        updated_tenant = manager.get_tenant(tenant.metadata.tenant_id)
        updated_quota = updated_tenant.get_quota(TenantResourceType.REQUESTS_PER_MINUTE)
        assert updated_quota.limit == 300


# ═══════════════════════════════════════════════════════════════════════════
# TENANT ISOLATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestTenantIsolation:
    """Test tenant isolation and namespace validation."""
    
    def test_tenant_namespace_unique(self):
        """Test each tenant gets unique namespace."""
        manager = TenantManager()
        
        t1 = manager.create_tenant(name="tenant1", display_name="T1")
        t2 = manager.create_tenant(name="tenant2", display_name="T2")
        
        assert t1.metadata.namespace != t2.metadata.namespace
        assert t1.metadata.namespace == "ns_tenant1"
        assert t2.metadata.namespace == "ns_tenant2"
    
    def test_get_tenant_namespace(self):
        """Test retrieving tenant namespace."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        
        namespace = manager.get_tenant_namespace(tenant.metadata.tenant_id)
        assert namespace == "ns_test"
    
    def test_validate_tenant_access_success(self):
        """Test tenant access validation succeeds for own namespace."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        
        has_access = manager.validate_tenant_access(
            tenant.metadata.tenant_id,
            "ns_test"
        )
        assert has_access is True
    
    def test_validate_tenant_access_fails_wrong_namespace(self):
        """Test tenant access validation fails for wrong namespace."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        
        has_access = manager.validate_tenant_access(
            tenant.metadata.tenant_id,
            "ns_other_tenant"
        )
        assert has_access is False
    
    def test_validate_tenant_access_fails_inactive(self):
        """Test tenant access validation fails for inactive tenant."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.SUSPENDED)
        
        has_access = manager.validate_tenant_access(
            tenant.metadata.tenant_id,
            "ns_test"
        )
        assert has_access is False


# ═══════════════════════════════════════════════════════════════════════════
# TENANT STATUS TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestTenantStatus:
    """Test tenant status and activity checks."""
    
    def test_trial_tenant_is_active(self):
        """Test trial tenant is active before expiration."""
        manager = TenantManager()
        tenant = manager.create_tenant(
            name="test",
            display_name="Test",
            status=TenantStatus.TRIAL,
            trial_days=30
        )
        
        assert tenant.metadata.is_active() is True
    
    def test_suspended_tenant_not_active(self):
        """Test suspended tenant is not active."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.SUSPENDED)
        
        updated = manager.get_tenant(tenant.metadata.tenant_id)
        assert updated.metadata.is_active() is False
    
    def test_suspended_tenant_cannot_consume_quota(self):
        """Test suspended tenant cannot consume quota."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.SUSPENDED)
        
        success = manager.consume_quota(
            tenant.metadata.tenant_id,
            TenantResourceType.REQUESTS_PER_MINUTE
        )
        assert success is False


# ═══════════════════════════════════════════════════════════════════════════
# STATISTICS TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestStatistics:
    """Test tenant statistics tracking."""
    
    def test_tenant_statistics(self):
        """Test tenant statistics."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        
        # Consume some quota
        manager.consume_quota(tenant.metadata.tenant_id, TenantResourceType.REQUESTS_PER_MINUTE, 5)
        
        stats = manager.get_tenant_statistics(tenant.metadata.tenant_id)
        assert stats is not None
        assert stats["total_requests"] == 5
        assert stats["last_activity"] is not None
    
    def test_global_statistics(self):
        """Test global tenant manager statistics."""
        manager = TenantManager()
        
        manager.create_tenant(name="t1", display_name="T1", tier=TenantTier.FREE)
        manager.create_tenant(name="t2", display_name="T2", tier=TenantTier.ENTERPRISE)
        manager.create_tenant(name="t3", display_name="T3", tier=TenantTier.FREE)
        
        stats = manager.get_global_statistics()
        assert stats["total_tenants"] == 3
        assert stats["tenants_by_tier"]["free"] == 2
        assert stats["tenants_by_tier"]["enterprise"] == 1
    
    def test_quota_violation_tracking(self):
        """Test quota violations are tracked."""
        manager = TenantManager()
        tenant = manager.create_tenant(name="test", display_name="Test")
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        
        # Set low quota
        manager.set_quota(tenant.metadata.tenant_id, ResourceQuota(
            resource_type=TenantResourceType.REQUESTS_PER_MINUTE,
            limit=2
        ))
        
        # Exceed quota
        manager.consume_quota(tenant.metadata.tenant_id, TenantResourceType.REQUESTS_PER_MINUTE)
        manager.consume_quota(tenant.metadata.tenant_id, TenantResourceType.REQUESTS_PER_MINUTE)
        manager.consume_quota(tenant.metadata.tenant_id, TenantResourceType.REQUESTS_PER_MINUTE)  # Should fail
        
        stats = manager.get_tenant_statistics(tenant.metadata.tenant_id)
        assert stats["quota_violations"] == 1


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION SCENARIOS
# ═══════════════════════════════════════════════════════════════════════════

class TestIntegrationScenarios:
    """Test real-world integration scenarios."""
    
    def test_tenant_onboarding_workflow(self):
        """Test complete tenant onboarding."""
        manager = TenantManager()
        
        # 1. Create trial tenant
        tenant = manager.create_tenant(
            name="new_customer",
            display_name="New Customer",
            tier=TenantTier.STARTER,
            status=TenantStatus.TRIAL,
            admin_email="admin@newcustomer.com",
            trial_days=14
        )
        
        assert tenant.metadata.status == TenantStatus.TRIAL
        assert tenant.metadata.trial_ends_at is not None
        
        # 2. Tenant uses service
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        
        for _ in range(10):
            success = manager.consume_quota(
                tenant.metadata.tenant_id,
                TenantResourceType.REQUESTS_PER_MINUTE
            )
            assert success is True
        
        # 3. Upgrade to professional
        manager.update_tenant_tier(tenant.metadata.tenant_id, TenantTier.PROFESSIONAL)
        
        updated = manager.get_tenant(tenant.metadata.tenant_id)
        assert updated.metadata.tier == TenantTier.PROFESSIONAL
        
        # Higher quota should be available
        rpm_quota = updated.get_quota(TenantResourceType.REQUESTS_PER_MINUTE)
        assert rpm_quota.limit == 300
    
    def test_multi_tenant_isolation(self):
        """Test multiple tenants are isolated."""
        manager = TenantManager()
        
        # Create two tenants
        t1 = manager.create_tenant(name="tenant1", display_name="Tenant 1")
        t2 = manager.create_tenant(name="tenant2", display_name="Tenant 2")
        
        manager.update_tenant_status(t1.metadata.tenant_id, TenantStatus.ACTIVE)
        manager.update_tenant_status(t2.metadata.tenant_id, TenantStatus.ACTIVE)
        
        # Consume quota for tenant1
        for _ in range(5):
            manager.consume_quota(t1.metadata.tenant_id, TenantResourceType.REQUESTS_PER_MINUTE)
        
        # Tenant2 quota should be unaffected
        t2_quota = manager.get_quota(t2.metadata.tenant_id, TenantResourceType.REQUESTS_PER_MINUTE)
        assert t2_quota.current_usage == 0
        
        # Validate namespace isolation
        assert not manager.validate_tenant_access(t1.metadata.tenant_id, t2.metadata.namespace)
        assert not manager.validate_tenant_access(t2.metadata.tenant_id, t1.metadata.namespace)
    
    def test_quota_exhaustion_scenario(self):
        """Test quota exhaustion handling."""
        manager = TenantManager()
        tenant = manager.create_tenant(
            name="test",
            display_name="Test",
            tier=TenantTier.FREE
        )
        manager.update_tenant_status(tenant.metadata.tenant_id, TenantStatus.ACTIVE)
        
        # FREE tier: 10 requests per minute
        rpm_quota = tenant.get_quota(TenantResourceType.REQUESTS_PER_MINUTE)
        assert rpm_quota.limit == 10
        
        # Consume all quota
        for i in range(10):
            success = manager.consume_quota(
                tenant.metadata.tenant_id,
                TenantResourceType.REQUESTS_PER_MINUTE
            )
            assert success is True, f"Request {i+1} should succeed"
        
        # 11th request should fail
        success = manager.consume_quota(
            tenant.metadata.tenant_id,
            TenantResourceType.REQUESTS_PER_MINUTE
        )
        assert success is False
        
        # Check quota before request
        can_proceed = manager.check_quota(
            tenant.metadata.tenant_id,
            TenantResourceType.REQUESTS_PER_MINUTE
        )
        assert can_proceed is False


# ═══════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
