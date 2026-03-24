"""
Tests for Role-Based Access Control (RBAC) System
==================================================

Comprehensive test coverage for RBAC roles, permissions, and policies.
"""

import pytest
from datetime import datetime, timedelta

from mayskull.core.enterprise.rbac import (
    RBACManager,
    Role,
    Permission,
    Policy,
    RoleAssignment,
    ResourceType,
    Action,
    Effect,
    StandardRole,
)


# ═══════════════════════════════════════════════════════════════════════════
# ROLE MANAGEMENT TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestRoleManagement:
    """Test role creation and management."""
    
    def test_create_role(self):
        """Test basic role creation."""
        rbac = RBACManager()
        
        role = rbac.create_role(
            name="custom_admin",
            description="Custom administrator role"
        )
        
        assert role.name == "custom_admin"
        assert role.description == "Custom administrator role"
        assert role.tenant_id is None
        assert not role.is_system_role
    
    def test_create_tenant_specific_role(self):
        """Test creating tenant-specific role."""
        rbac = RBACManager()
        
        role = rbac.create_role(
            name="data_analyst",
            tenant_id="tenant_123"
        )
        
        assert role.tenant_id == "tenant_123"
    
    def test_create_duplicate_role_name(self):
        """Test duplicate role name is rejected."""
        rbac = RBACManager()
        
        rbac.create_role(name="analyst", tenant_id="tenant_1")
        
        with pytest.raises(ValueError, match="already exists"):
            rbac.create_role(name="analyst", tenant_id="tenant_1")
    
    def test_get_role_by_id(self):
        """Test retrieving role by ID."""
        rbac = RBACManager()
        role = rbac.create_role(name="test")
        
        retrieved = rbac.get_role(role.role_id)
        assert retrieved is not None
        assert retrieved.role_id == role.role_id
    
    def test_get_role_by_name(self):
        """Test retrieving role by name."""
        rbac = RBACManager()
        role = rbac.create_role(name="analyst")
        
        retrieved = rbac.get_role_by_name("analyst")
        assert retrieved is not None
        assert retrieved.name == "analyst"
    
    def test_delete_role(self):
        """Test role deletion."""
        rbac = RBACManager()
        role = rbac.create_role(name="temp_role")
        
        success = rbac.delete_role(role.role_id)
        assert success is True
        
        # Role should not exist
        assert rbac.get_role(role.role_id) is None
    
    def test_cannot_delete_system_role(self):
        """Test system roles cannot be deleted."""
        rbac = RBACManager()
        
        # Try to delete super_admin system role
        with pytest.raises(ValueError, match="Cannot delete system role"):
            rbac.delete_role("role_super_admin")
    
    def test_list_roles(self):
        """Test listing all roles."""
        rbac = RBACManager()
        
        rbac.create_role(name="role1")
        rbac.create_role(name="role2")
        
        roles = rbac.list_roles()
        # Should include custom roles + 4 standard roles
        assert len(roles) >= 2
    
    def test_list_roles_filtered_by_tenant(self):
        """Test listing roles filtered by tenant."""
        rbac = RBACManager()
        
        rbac.create_role(name="global_role")
        rbac.create_role(name="tenant_role", tenant_id="tenant_1")
        
        tenant_roles = rbac.list_roles(tenant_id="tenant_1")
        
        # Should include global roles and tenant-specific
        role_names = [r.name for r in tenant_roles]
        assert "tenant_role" in role_names
        assert "global_role" in role_names


# ═══════════════════════════════════════════════════════════════════════════
# PERMISSION MANAGEMENT TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestPermissionManagement:
    """Test permission management."""
    
    def test_permission_creation(self):
        """Test creating permission."""
        perm = Permission(ResourceType.MODEL, Action.EXECUTE)
        
        assert perm.resource_type == ResourceType.MODEL
        assert perm.action == Action.EXECUTE
        assert str(perm) == "model:execute"
    
    def test_permission_from_string(self):
        """Test parsing permission from string."""
        perm = Permission.from_string("workflow:create")
        
        assert perm.resource_type == ResourceType.WORKFLOW
        assert perm.action == Action.CREATE
    
    def test_permission_wildcard(self):
        """Test wildcard permissions."""
        perms = Permission.wildcard(ResourceType.USER)
        
        # Should have permission for each action
        assert len(perms) == len(Action)
    
    def test_add_permission_to_role(self):
        """Test adding permission to role."""
        rbac = RBACManager()
        role = rbac.create_role(name="operator")
        
        perm = Permission(ResourceType.MODEL, Action.EXECUTE)
        success = rbac.add_permission_to_role(role.role_id, perm)
        
        assert success is True
        assert role.has_permission(perm)
    
    def test_remove_permission_from_role(self):
        """Test removing permission from role."""
        rbac = RBACManager()
        role = rbac.create_role(name="operator")
        
        perm = Permission(ResourceType.MODEL, Action.EXECUTE)
        rbac.add_permission_to_role(role.role_id, perm)
        
        success = rbac.remove_permission_from_role(role.role_id, perm)
        assert success is True
        assert not role.has_permission(perm)
    
    def test_get_role_permissions(self):
        """Test getting all role permissions."""
        rbac = RBACManager()
        role = rbac.create_role(name="analyst")
        
        perm1 = Permission(ResourceType.DATASET, Action.READ)
        perm2 = Permission(ResourceType.MODEL, Action.READ)
        
        rbac.add_permission_to_role(role.role_id, perm1)
        rbac.add_permission_to_role(role.role_id, perm2)
        
        perms = rbac.get_role_permissions(role.role_id)
        assert len(perms) == 2
        assert perm1 in perms
        assert perm2 in perms


# ═══════════════════════════════════════════════════════════════════════════
# ROLE HIERARCHY TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestRoleHierarchy:
    """Test role inheritance and hierarchy."""
    
    def test_role_with_parent(self):
        """Test role inherits from parent."""
        rbac = RBACManager()
        
        # Create parent role
        parent = rbac.create_role(name="base_viewer")
        parent_perm = Permission(ResourceType.MODEL, Action.READ)
        rbac.add_permission_to_role(parent.role_id, parent_perm)
        
        # Create child role
        child = rbac.create_role(
            name="advanced_viewer",
            parent_role_ids={parent.role_id}
        )
        child_perm = Permission(ResourceType.WORKFLOW, Action.READ)
        rbac.add_permission_to_role(child.role_id, child_perm)
        
        # Child should have both permissions
        perms = rbac.get_role_permissions(child.role_id, include_inherited=True)
        assert parent_perm in perms
        assert child_perm in perms
    
    def test_role_without_inheritance(self):
        """Test getting role permissions without inheritance."""
        rbac = RBACManager()
        
        parent = rbac.create_role(name="parent")
        parent_perm = Permission(ResourceType.MODEL, Action.READ)
        rbac.add_permission_to_role(parent.role_id, parent_perm)
        
        child = rbac.create_role(name="child", parent_role_ids={parent.role_id})
        child_perm = Permission(ResourceType.WORKFLOW, Action.READ)
        rbac.add_permission_to_role(child.role_id, child_perm)
        
        # Without inheritance, should only have child permissions
        perms = rbac.get_role_permissions(child.role_id, include_inherited=False)
        assert parent_perm not in perms
        assert child_perm in perms


# ═══════════════════════════════════════════════════════════════════════════
# POLICY TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestPolicies:
    """Test policy-based access control."""
    
    def test_policy_creation(self):
        """Test creating policy."""
        policy = Policy(
            policy_id="policy_1",
            name="Allow Model Execution",
            effect=Effect.ALLOW,
            permissions={Permission(ResourceType.MODEL, Action.EXECUTE)}
        )
        
        assert policy.effect == Effect.ALLOW
        assert len(policy.permissions) == 1
    
    def test_policy_matches_permission(self):
        """Test policy matching."""
        perm = Permission(ResourceType.MODEL, Action.EXECUTE)
        policy = Policy(
            policy_id="policy_1",
            name="Test",
            effect=Effect.ALLOW,
            permissions={perm}
        )
        
        assert policy.matches(perm)
    
    def test_policy_with_resource_ids(self):
        """Test policy restricted to specific resources."""
        perm = Permission(ResourceType.MODEL, Action.EXECUTE)
        policy = Policy(
            policy_id="policy_1",
            name="Test",
            effect=Effect.ALLOW,
            permissions={perm},
            resource_ids={"model_123", "model_456"}
        )
        
        # Should match for allowed resource
        assert policy.matches(perm, resource_id="model_123")
        
        # Should not match for other resource
        assert not policy.matches(perm, resource_id="model_999")
    
    def test_policy_with_conditions(self):
        """Test policy with custom conditions."""
        perm = Permission(ResourceType.WORKFLOW, Action.EXECUTE)
        policy = Policy(
            policy_id="policy_1",
            name="Test",
            effect=Effect.ALLOW,
            permissions={perm},
            conditions={"environment": "production"}
        )
        
        # Should match with correct context
        assert policy.matches(perm, context={"environment": "production"})
        
        # Should not match with different context
        assert not policy.matches(perm, context={"environment": "development"})
    
    def test_add_policy_to_role(self):
        """Test adding policy to role."""
        rbac = RBACManager()
        role = rbac.create_role(name="operator")
        
        policy = Policy(
            policy_id="policy_1",
            name="Allow Execution",
            effect=Effect.ALLOW,
            permissions={Permission(ResourceType.MODEL, Action.EXECUTE)}
        )
        
        success = rbac.add_policy_to_role(role.role_id, policy)
        assert success is True
        assert len(role.policies) == 1


# ═══════════════════════════════════════════════════════════════════════════
# ROLE ASSIGNMENT TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestRoleAssignment:
    """Test assigning roles to users."""
    
    def test_assign_role_to_user(self):
        """Test basic role assignment."""
        rbac = RBACManager()
        role = rbac.create_role(name="analyst")
        
        assignment = rbac.assign_role("user_123", role.role_id)
        
        assert assignment.user_id == "user_123"
        assert assignment.role_id == role.role_id
        assert not assignment.is_expired()
    
    def test_assign_role_with_tenant(self):
        """Test tenant-scoped role assignment."""
        rbac = RBACManager()
        role = rbac.create_role(name="analyst")
        
        assignment = rbac.assign_role(
            "user_123",
            role.role_id,
            tenant_id="tenant_abc"
        )
        
        assert assignment.tenant_id == "tenant_abc"
    
    def test_assign_role_with_expiration(self):
        """Test role assignment with expiration."""
        rbac = RBACManager()
        role = rbac.create_role(name="temp_role")
        
        expires = datetime.now() + timedelta(days=30)
        assignment = rbac.assign_role(
            "user_123",
            role.role_id,
            expires_at=expires
        )
        
        assert not assignment.is_expired()
        assert assignment.expires_at == expires
    
    def test_revoke_role_from_user(self):
        """Test revoking role."""
        rbac = RBACManager()
        role = rbac.create_role(name="analyst")
        
        rbac.assign_role("user_123", role.role_id)
        success = rbac.revoke_role("user_123", role.role_id)
        
        assert success is True
        
        # User should have no roles
        roles = rbac.get_user_roles("user_123")
        assert len(roles) == 0
    
    def test_get_user_roles(self):
        """Test getting user roles."""
        rbac = RBACManager()
        
        role1 = rbac.create_role(name="analyst")
        role2 = rbac.create_role(name="data_scientist")
        
        rbac.assign_role("user_123", role1.role_id)
        rbac.assign_role("user_123", role2.role_id)
        
        roles = rbac.get_user_roles("user_123")
        assert len(roles) == 2
    
    def test_get_user_roles_by_tenant(self):
        """Test filtering user roles by tenant."""
        rbac = RBACManager()
        
        role = rbac.create_role(name="analyst")
        
        rbac.assign_role("user_123", role.role_id, tenant_id="tenant_1")
        rbac.assign_role("user_123", role.role_id, tenant_id="tenant_2")
        
        tenant1_roles = rbac.get_user_roles("user_123", tenant_id="tenant_1")
        assert len(tenant1_roles) == 1


# ═══════════════════════════════════════════════════════════════════════════
# PERMISSION CHECKING TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestPermissionChecking:
    """Test permission checking."""
    
    def test_check_permission_allowed(self):
        """Test permission check succeeds."""
        rbac = RBACManager()
        
        # Create role with permission
        role = rbac.create_role(name="operator")
        perm = Permission(ResourceType.MODEL, Action.EXECUTE)
        rbac.add_permission_to_role(role.role_id, perm)
        
        # Assign to user
        rbac.assign_role("user_123", role.role_id)
        
        # Check permission
        allowed = rbac.check_permission("user_123", perm)
        assert allowed is True
    
    def test_check_permission_denied(self):
        """Test permission check fails."""
        rbac = RBACManager()
        
        # Create role without permission
        role = rbac.create_role(name="custom_viewer")
        rbac.add_permission_to_role(
            role.role_id,
            Permission(ResourceType.MODEL, Action.READ)
        )
        
        # Assign to user
        rbac.assign_role("user_123", role.role_id)
        
        # Check different permission
        allowed = rbac.check_permission(
            "user_123",
            Permission(ResourceType.MODEL, Action.DELETE)
        )
        assert allowed is False
    
    def test_check_permission_with_policy_deny(self):
        """Test policy DENY overrides permission."""
        rbac = RBACManager()
        
        # Create role with permission
        role = rbac.create_role(name="operator")
        perm = Permission(ResourceType.MODEL, Action.EXECUTE)
        rbac.add_permission_to_role(role.role_id, perm)
        
        # Add DENY policy
        deny_policy = Policy(
            policy_id="deny_1",
            name="Deny Specific Model",
            effect=Effect.DENY,
            permissions={perm},
            resource_ids={"model_restricted"}
        )
        rbac.add_policy_to_role(role.role_id, deny_policy)
        
        # Assign to user
        rbac.assign_role("user_123", role.role_id)
        
        # Check permission on restricted resource
        allowed = rbac.check_permission(
            "user_123",
            perm,
            resource_id="model_restricted"
        )
        assert allowed is False
        
        # Check permission on other resource
        allowed = rbac.check_permission(
            "user_123",
            perm,
            resource_id="model_other"
        )
        assert allowed is True
    
    def test_get_user_permissions(self):
        """Test getting all user permissions."""
        rbac = RBACManager()
        
        role = rbac.create_role(name="analyst")
        perm1 = Permission(ResourceType.MODEL, Action.READ)
        perm2 = Permission(ResourceType.DATASET, Action.READ)
        
        rbac.add_permission_to_role(role.role_id, perm1)
        rbac.add_permission_to_role(role.role_id, perm2)
        rbac.assign_role("user_123", role.role_id)
        
        perms = rbac.get_user_permissions("user_123")
        assert len(perms) >= 2
        assert perm1 in perms
        assert perm2 in perms


# ═══════════════════════════════════════════════════════════════════════════
# STANDARD ROLES TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestStandardRoles:
    """Test standard system roles."""
    
    def test_super_admin_has_all_permissions(self):
        """Test super_admin has all permissions."""
        rbac = RBACManager()
        
        super_admin = rbac.get_role_by_name(StandardRole.SUPER_ADMIN.value)
        assert super_admin is not None
        assert super_admin.is_system_role
        
        # Should have all permissions
        perms = rbac.get_role_permissions(super_admin.role_id)
        assert len(perms) > 0
    
    def test_viewer_has_read_permissions(self):
        """Test viewer has read-only permissions."""
        rbac = RBACManager()
        
        viewer = rbac.get_role_by_name(StandardRole.VIEWER.value)
        perms = rbac.get_role_permissions(viewer.role_id)
        
        # Should have read permissions
        read_perm = Permission(ResourceType.MODEL, Action.READ)
        assert read_perm in perms
        
        # Should not have delete permissions
        delete_perm = Permission(ResourceType.MODEL, Action.DELETE)
        assert delete_perm not in perms
    
    def test_assign_standard_role(self):
        """Test assigning standard role to user."""
        rbac = RBACManager()
        
        viewer = rbac.get_role_by_name(StandardRole.VIEWER.value)
        rbac.assign_role("user_123", viewer.role_id)
        
        # User should have viewer permissions
        allowed = rbac.check_permission(
            "user_123",
            Permission(ResourceType.MODEL, Action.READ)
        )
        assert allowed is True


# ═══════════════════════════════════════════════════════════════════════════
# STATISTICS TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestStatistics:
    """Test RBAC statistics."""
    
    def test_statistics_tracking(self):
        """Test statistics are tracked."""
        rbac = RBACManager()
        
        role = rbac.create_role(name="analyst")
        rbac.add_permission_to_role(
            role.role_id,
            Permission(ResourceType.MODEL, Action.READ)
        )
        rbac.assign_role("user_123", role.role_id)
        
        # Perform some checks
        rbac.check_permission("user_123", Permission(ResourceType.MODEL, Action.READ))
        rbac.check_permission("user_123", Permission(ResourceType.MODEL, Action.DELETE))
        
        stats = rbac.get_statistics()
        assert stats["total_permission_checks"] >= 2
        assert stats["total_permission_denials"] >= 1


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION SCENARIOS
# ═══════════════════════════════════════════════════════════════════════════

class TestIntegrationScenarios:
    """Test real-world RBAC scenarios."""
    
    def test_multi_tenant_access_control(self):
        """Test multi-tenant access control."""
        rbac = RBACManager()
        
        # Create tenant-specific roles
        tenant1_role = rbac.create_role(name="analyst", tenant_id="tenant_1")
        tenant2_role = rbac.create_role(name="analyst", tenant_id="tenant_2")
        
        perm = Permission(ResourceType.DATASET, Action.READ)
        rbac.add_permission_to_role(tenant1_role.role_id, perm)
        rbac.add_permission_to_role(tenant2_role.role_id, perm)
        
        # Assign roles
        rbac.assign_role("user_123", tenant1_role.role_id, tenant_id="tenant_1")
        
        # Check tenant1 access
        allowed = rbac.check_permission("user_123", perm, tenant_id="tenant_1")
        assert allowed is True
        
        # Check tenant2 access (should fail - different tenant)
        allowed = rbac.check_permission("user_123", perm, tenant_id="tenant_2")
        assert allowed is False
    
    def test_role_based_workflow(self):
        """Test complete role-based workflow."""
        rbac = RBACManager()
        
        # 1. Create custom role
        ml_engineer = rbac.create_role(
            name="ml_engineer",
            description="Machine Learning Engineer"
        )
        
        # 2. Add permissions
        rbac.add_permission_to_role(
            ml_engineer.role_id,
            Permission(ResourceType.MODEL, Action.CREATE)
        )
        rbac.add_permission_to_role(
            ml_engineer.role_id,
            Permission(ResourceType.MODEL, Action.EXECUTE)
        )
        rbac.add_permission_to_role(
            ml_engineer.role_id,
            Permission(ResourceType.DATASET, Action.READ)
        )
        
        # 3. Assign to user
        rbac.assign_role("user_ml_123", ml_engineer.role_id)
        
        # 4. Verify permissions
        assert rbac.check_permission(
            "user_ml_123",
            Permission(ResourceType.MODEL, Action.CREATE)
        )
        assert rbac.check_permission(
            "user_ml_123",
            Permission(ResourceType.MODEL, Action.EXECUTE)
        )
        assert rbac.check_permission(
            "user_ml_123",
            Permission(ResourceType.DATASET, Action.READ)
        )
        
        # Should not have delete permission
        assert not rbac.check_permission(
            "user_ml_123",
            Permission(ResourceType.MODEL, Action.DELETE)
        )
    
    def test_hierarchical_roles(self):
        """Test hierarchical role inheritance."""
        rbac = RBACManager()
        
        # Create base role
        base_user = rbac.create_role(name="base_user")
        rbac.add_permission_to_role(
            base_user.role_id,
            Permission(ResourceType.MODEL, Action.READ)
        )
        
        # Create advanced role inheriting from base
        power_user = rbac.create_role(
            name="power_user",
            parent_role_ids={base_user.role_id}
        )
        rbac.add_permission_to_role(
            power_user.role_id,
            Permission(ResourceType.MODEL, Action.EXECUTE)
        )
        
        # Assign advanced role
        rbac.assign_role("user_123", power_user.role_id)
        
        # Should have both base and advanced permissions
        assert rbac.check_permission(
            "user_123",
            Permission(ResourceType.MODEL, Action.READ)
        )
        assert rbac.check_permission(
            "user_123",
            Permission(ResourceType.MODEL, Action.EXECUTE)
        )


# ═══════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
