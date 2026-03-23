"""
Access Control System

Role-Based Access Control (RBAC), Attribute-Based Access Control (ABAC),
and permission management for secure AI operations.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set, Callable
from enum import Enum
from dataclasses import dataclass, field
from collections import defaultdict
import logging


class AccessDecision(str, Enum):
    """Access control decisions."""
    ALLOW = "allow"  # Access granted
    DENY = "deny"  # Access denied
    CONDITIONAL = "conditional"  # Conditional access
    REVIEW = "review"  # Requires review


class PermissionAction(str, Enum):
    """Permission actions."""
    READ = "read"  # Read access
    WRITE = "write"  # Write access
    EXECUTE = "execute"  # Execute/invoke
    DELETE = "delete"  # Delete access
    ADMIN = "admin"  # Administrative access
    ALL = "all"  # All actions


class ResourceType(str, Enum):
    """Resource types."""
    MEMORY = "memory"  # Memory resources
    MODEL = "model"  # Model resources
    AGENT = "agent"  # Agent resources
    DATA = "data"  # Data resources
    SYSTEM = "system"  # System resources
    API = "api"  # API resources


@dataclass
class Permission:
    """Permission definition."""
    permission_id: str
    resource_type: ResourceType
    resource_id: str  # Specific resource or "*" for all
    actions: Set[PermissionAction]
    conditions: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Role:
    """Role definition with permissions."""
    role_id: str
    role_name: str
    description: str
    permissions: Set[str] = field(default_factory=set)  # Permission IDs
    parent_roles: Set[str] = field(default_factory=set)  # Inherited roles
    attributes: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AccessPolicy:
    """Access policy rule."""
    policy_id: str
    name: str
    priority: int
    conditions: Dict[str, Any]
    decision: AccessDecision
    attributes_required: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)


class AccessControl:
    """
    Complete access control system with RBAC and ABAC.
    
    Features:
    - Role-Based Access Control (RBAC)
    - Attribute-Based Access Control (ABAC)
    - Fine-grained permissions
    - Resource-level access
    - Action-based permissions
    - Conditional access
    - Role hierarchy
    - Permission inheritance
    - Policy evaluation
    - Access auditing
    
    Permission Model:
    - Resource: What is being accessed (memory, model, agent, data, etc.)
    - Action: What action is performed (read, write, execute, delete, admin)
    - Subject: Who is requesting access (identity with roles/attributes)
    - Context: Request context (time, location, etc.)
    
    Integration:
    - IdentityBinding: Identity-based access
    - PolicyEngine: Policy-based decisions
    - AuditTrail: Access logging
    - GovernanceRouter: Access enforcement
    
    Usage:
        ac = AccessControl()
        
        # Define role
        role = await ac.create_role(
            role_name="developer",
            description="Developer role",
            permissions=["read_memory", "write_memory"],
        )
        
        # Check access
        result = await ac.check_access(
            identity_id="user_123",
            resource_type=ResourceType.MEMORY,
            resource_id="mem_abc",
            action=PermissionAction.READ,
        )
        
        if result["decision"] == AccessDecision.ALLOW:
            # Grant access
            pass
    """
    
    def __init__(
        self,
        enable_rbac: bool = True,
        enable_abac: bool = True,
        default_deny: bool = True,
    ):
        """
        Initialize access control system.
        
        Args:
            enable_rbac: Enable role-based access control
            enable_abac: Enable attribute-based access control
            default_deny: Default to deny if no rules match
        """
        self._enable_rbac = enable_rbac
        self._enable_abac = enable_abac
        self._default_deny = default_deny
        
        # Storage
        self._permissions: Dict[str, Permission] = {}
        self._roles: Dict[str, Role] = {}
        self._policies: Dict[str, AccessPolicy] = {}
        
        # Assignments
        self._identity_roles: Dict[str, Set[str]] = defaultdict(set)  # identity_id -> role_ids
        self._identity_permissions: Dict[str, Set[str]] = defaultdict(set)  # identity_id -> permission_ids
        
        # Caching
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._cache_ttl = timedelta(minutes=5)
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Statistics
        self._stats = {
            "total_checks": 0,
            "allowed": 0,
            "denied": 0,
            "conditional": 0,
            "by_resource_type": defaultdict(int),
            "by_action": defaultdict(int),
        }
        
        self._logger = logging.getLogger(__name__)
        
        # Initialize default roles
        asyncio.create_task(self._initialize_defaults())
    
    async def _initialize_defaults(self) -> None:
        """Initialize default roles and permissions."""
        # Admin role
        await self.create_role(
            role_name="admin",
            description="Administrator with full access",
        )
        
        # User role
        await self.create_role(
            role_name="user",
            description="Standard user role",
        )
        
        # Guest role
        await self.create_role(
            role_name="guest",
            description="Guest with limited access",
        )
    
    async def create_permission(
        self,
        permission_id: str,
        resource_type: ResourceType,
        resource_id: str,
        actions: Set[PermissionAction],
        conditions: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Permission:
        """
        Create a permission.
        
        Args:
            permission_id: Unique permission ID
            resource_type: Type of resource
            resource_id: Resource ID or "*" for all
            actions: Allowed actions
            conditions: Optional conditions
            metadata: Additional metadata
            
        Returns:
            Permission object
        """
        if permission_id in self._permissions:
            raise ValueError(f"Permission already exists: {permission_id}")
        
        permission = Permission(
            permission_id=permission_id,
            resource_type=resource_type,
            resource_id=resource_id,
            actions=actions,
            conditions=conditions or {},
            metadata=metadata or {},
        )
        
        async with self._lock:
            self._permissions[permission_id] = permission
        
        self._logger.debug(f"Created permission: {permission_id}")
        
        return permission
    
    async def create_role(
        self,
        role_name: str,
        description: str,
        permissions: Optional[Set[str]] = None,
        parent_roles: Optional[Set[str]] = None,
        attributes: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Role:
        """
        Create a role.
        
        Args:
            role_name: Role name (unique)
            description: Role description
            permissions: Permission IDs
            parent_roles: Parent role IDs for inheritance
            attributes: Role attributes
            metadata: Additional metadata
            
        Returns:
            Role object
        """
        role_id = f"role_{role_name}"
        
        if role_id in self._roles:
            self._logger.warning(f"Role already exists: {role_id}")
            return self._roles[role_id]
        
        role = Role(
            role_id=role_id,
            role_name=role_name,
            description=description,
            permissions=permissions or set(),
            parent_roles=parent_roles or set(),
            attributes=attributes or {},
            metadata=metadata or {},
        )
        
        async with self._lock:
            self._roles[role_id] = role
        
        self._logger.info(f"Created role: {role_id}")
        
        return role
    
    async def create_policy(
        self,
        policy_id: str,
        name: str,
        priority: int,
        conditions: Dict[str, Any],
        decision: AccessDecision,
        attributes_required: Optional[Set[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AccessPolicy:
        """
        Create an access policy.
        
        Args:
            policy_id: Unique policy ID
            name: Policy name
            priority: Priority (higher = evaluated first)
            conditions: Conditions for policy match
            decision: Access decision if matched
            attributes_required: Required attributes
            metadata: Additional metadata
            
        Returns:
            Access policy
        """
        if policy_id in self._policies:
            raise ValueError(f"Policy already exists: {policy_id}")
        
        policy = AccessPolicy(
            policy_id=policy_id,
            name=name,
            priority=priority,
            conditions=conditions,
            decision=decision,
            attributes_required=attributes_required or set(),
            metadata=metadata or {},
        )
        
        async with self._lock:
            self._policies[policy_id] = policy
        
        self._logger.debug(f"Created policy: {policy_id}")
        
        return policy
    
    async def assign_role(
        self,
        identity_id: str,
        role_id: str,
    ) -> bool:
        """
        Assign role to identity.
        
        Args:
            identity_id: Identity ID
            role_id: Role ID
            
        Returns:
            True if assigned
        """
        if role_id not in self._roles:
            raise ValueError(f"Role not found: {role_id}")
        
        async with self._lock:
            self._identity_roles[identity_id].add(role_id)
            
            # Invalidate cache
            self._invalidate_cache(identity_id)
        
        self._logger.info(f"Assigned role {role_id} to identity {identity_id}")
        
        return True
    
    async def grant_permission(
        self,
        identity_id: str,
        permission_id: str,
    ) -> bool:
        """
        Grant permission to identity.
        
        Args:
            identity_id: Identity ID
            permission_id: Permission ID
            
        Returns:
            True if granted
        """
        if permission_id not in self._permissions:
            raise ValueError(f"Permission not found: {permission_id}")
        
        async with self._lock:
            self._identity_permissions[identity_id].add(permission_id)
            
            # Invalidate cache
            self._invalidate_cache(identity_id)
        
        self._logger.info(f"Granted permission {permission_id} to identity {identity_id}")
        
        return True
    
    async def check_access(
        self,
        identity_id: str,
        resource_type: ResourceType,
        resource_id: str,
        action: PermissionAction,
        context: Optional[Dict[str, Any]] = None,
        attributes: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Check access for identity.
        
        Args:
            identity_id: Identity ID
            resource_type: Resource type
            resource_id: Resource ID
            action: Action to perform
            context: Request context
            attributes: Identity attributes
            
        Returns:
            Access decision with details
        """
        async with self._lock:
            self._stats["total_checks"] += 1
            self._stats["by_resource_type"][resource_type.value] += 1
            self._stats["by_action"][action.value] += 1
        
        context = context or {}
        attributes = attributes or {}
        
        # Check cache
        cache_key = self._make_cache_key(identity_id, resource_type, resource_id, action)
        
        if cache_key in self._cache:
            cached = self._cache[cache_key]
            if datetime.utcnow() < cached["expires_at"]:
                return cached["result"]
        
        # RBAC check
        rbac_result = None
        if self._enable_rbac:
            rbac_result = await self._check_rbac(
                identity_id,
                resource_type,
                resource_id,
                action,
            )
        
        # ABAC check
        abac_result = None
        if self._enable_abac:
            abac_result = await self._check_abac(
                identity_id,
                resource_type,
                resource_id,
                action,
                attributes,
                context,
            )
        
        # Combine results
        final_decision = self._combine_decisions(rbac_result, abac_result)
        
        result = {
            "identity_id": identity_id,
            "resource_type": resource_type.value,
            "resource_id": resource_id,
            "action": action.value,
            "decision": final_decision,
            "rbac_result": rbac_result,
            "abac_result": abac_result,
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        # Update statistics
        async with self._lock:
            if final_decision == AccessDecision.ALLOW:
                self._stats["allowed"] += 1
            elif final_decision == AccessDecision.DENY:
                self._stats["denied"] += 1
            elif final_decision == AccessDecision.CONDITIONAL:
                self._stats["conditional"] += 1
        
        # Cache result
        self._cache[cache_key] = {
            "result": result,
            "expires_at": datetime.utcnow() + self._cache_ttl,
        }
        
        return result
    
    async def _check_rbac(
        self,
        identity_id: str,
        resource_type: ResourceType,
        resource_id: str,
        action: PermissionAction,
    ) -> Optional[AccessDecision]:
        """Check role-based access control."""
        # Get identity roles
        role_ids = self._identity_roles.get(identity_id, set())
        
        # Get all permissions (direct + inherited from roles)
        all_permissions = set(self._identity_permissions.get(identity_id, set()))
        
        for role_id in role_ids:
            if role_id in self._roles:
                role = self._roles[role_id]
                all_permissions.update(role.permissions)
                
                # Include parent roles
                for parent_id in role.parent_roles:
                    if parent_id in self._roles:
                        all_permissions.update(self._roles[parent_id].permissions)
        
        # Check permissions
        for perm_id in all_permissions:
            if perm_id in self._permissions:
                perm = self._permissions[perm_id]
                
                # Check resource type
                if perm.resource_type != resource_type:
                    continue
                
                # Check resource ID (wildcard or exact match)
                if perm.resource_id != "*" and perm.resource_id != resource_id:
                    continue
                
                # Check action (wildcard or exact match)
                if PermissionAction.ALL in perm.actions or action in perm.actions:
                    return AccessDecision.ALLOW
        
        return None
    
    async def _check_abac(
        self,
        identity_id: str,
        resource_type: ResourceType,
        resource_id: str,
        action: PermissionAction,
        attributes: Dict[str, Any],
        context: Dict[str, Any],
    ) -> Optional[AccessDecision]:
        """Check attribute-based access control."""
        # Get policies sorted by priority
        policies = sorted(
            self._policies.values(),
            key=lambda p: p.priority,
            reverse=True,
        )
        
        for policy in policies:
            # Check if policy matches
            if self._evaluate_policy_conditions(
                policy,
                resource_type,
                resource_id,
                action,
                attributes,
                context,
            ):
                return policy.decision
        
        return None
    
    def _evaluate_policy_conditions(
        self,
        policy: AccessPolicy,
        resource_type: ResourceType,
        resource_id: str,
        action: PermissionAction,
        attributes: Dict[str, Any],
        context: Dict[str, Any],
    ) -> bool:
        """Evaluate if policy conditions match."""
        conditions = policy.conditions
        
        # Check resource type
        if "resource_type" in conditions:
            if conditions["resource_type"] != resource_type.value:
                return False
        
        # Check action
        if "action" in conditions:
            if conditions["action"] != action.value:
                return False
        
        # Check required attributes
        for attr in policy.attributes_required:
            if attr not in attributes:
                return False
        
        # Check attribute conditions
        if "attributes" in conditions:
            for attr_key, attr_value in conditions["attributes"].items():
                if attributes.get(attr_key) != attr_value:
                    return False
        
        # Check context conditions
        if "context" in conditions:
            for ctx_key, ctx_value in conditions["context"].items():
                if context.get(ctx_key) != ctx_value:
                    return False
        
        return True
    
    def _combine_decisions(
        self,
        rbac_result: Optional[AccessDecision],
        abac_result: Optional[AccessDecision],
    ) -> AccessDecision:
        """Combine RBAC and ABAC results."""
        # If either explicitly allows, allow
        if rbac_result == AccessDecision.ALLOW or abac_result == AccessDecision.ALLOW:
            return AccessDecision.ALLOW
        
        # If either explicitly denies, deny
        if rbac_result == AccessDecision.DENY or abac_result == AccessDecision.DENY:
            return AccessDecision.DENY
        
        # If conditional, conditional
        if rbac_result == AccessDecision.CONDITIONAL or abac_result == AccessDecision.CONDITIONAL:
            return AccessDecision.CONDITIONAL
        
        # Default behavior
        if self._default_deny:
            return AccessDecision.DENY
        else:
            return AccessDecision.ALLOW
    
    def _make_cache_key(
        self,
        identity_id: str,
        resource_type: ResourceType,
        resource_id: str,
        action: PermissionAction,
    ) -> str:
        """Make cache key for access check."""
        return f"{identity_id}:{resource_type.value}:{resource_id}:{action.value}"
    
    def _invalidate_cache(self, identity_id: str) -> None:
        """Invalidate cache for identity."""
        keys_to_remove = [k for k in self._cache.keys() if k.startswith(f"{identity_id}:")]
        for key in keys_to_remove:
            del self._cache[key]
    
    async def revoke_role(
        self,
        identity_id: str,
        role_id: str,
    ) -> bool:
        """Revoke role from identity."""
        async with self._lock:
            if identity_id in self._identity_roles:
                self._identity_roles[identity_id].discard(role_id)
                self._invalidate_cache(identity_id)
                return True
        return False
    
    async def revoke_permission(
        self,
        identity_id: str,
        permission_id: str,
    ) -> bool:
        """Revoke permission from identity."""
        async with self._lock:
            if identity_id in self._identity_permissions:
                self._identity_permissions[identity_id].discard(permission_id)
                self._invalidate_cache(identity_id)
                return True
        return False
    
    async def get_identity_permissions(
        self,
        identity_id: str,
    ) -> Set[Permission]:
        """Get all permissions for identity."""
        all_permissions: Set[Permission] = set()
        
        # Direct permissions
        perm_ids = self._identity_permissions.get(identity_id, set())
        all_permissions.update([self._permissions[pid] for pid in perm_ids if pid in self._permissions])
        
        # Role permissions
        role_ids = self._identity_roles.get(identity_id, set())
        for role_id in role_ids:
            if role_id in self._roles:
                role = self._roles[role_id]
                all_permissions.update([self._permissions[pid] for pid in role.permissions if pid in self._permissions])
        
        return all_permissions
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get access control statistics."""
        async with self._lock:
            return {
                **self._stats,
                "permissions_count": len(self._permissions),
                "roles_count": len(self._roles),
                "policies_count": len(self._policies),
                "cache_size": len(self._cache),
            }
