"""
Role-Based Access Control (RBAC) System
========================================

Enterprise-grade RBAC with fine-grained permissions, role hierarchies,
and policy-based access control.

Features:
- Hierarchical roles with inheritance
- Fine-grained permission system
- Resource-based access control
- Policy evaluation engine
- Audit logging integration
- Multi-tenant support
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Callable
from uuid import uuid4
import threading


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS & CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════

class ResourceType(Enum):
    """Types of resources that can be protected."""
    TENANT = "tenant"
    USER = "user"
    API_KEY = "api_key"
    MODEL = "model"
    WORKFLOW = "workflow"
    DATASET = "dataset"
    AGENT = "agent"
    PLUGIN = "plugin"
    CONFIGURATION = "configuration"
    AUDIT_LOG = "audit_log"
    BILLING = "billing"
    SYSTEM = "system"


class Action(Enum):
    """Actions that can be performed on resources."""
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    EXECUTE = "execute"
    CONFIGURE = "configure"
    ADMIN = "admin"
    LIST = "list"
    EXPORT = "export"
    IMPORT = "import"


class Effect(Enum):
    """Policy effect."""
    ALLOW = "allow"
    DENY = "deny"


# Predefined standard roles
class StandardRole(Enum):
    """Standard system roles."""
    SUPER_ADMIN = "super_admin"
    TENANT_ADMIN = "tenant_admin"
    TENANT_OWNER = "tenant_owner"
    DEVELOPER = "developer"
    OPERATOR = "operator"
    ANALYST = "analyst"
    VIEWER = "viewer"
    GUEST = "guest"


# ═══════════════════════════════════════════════════════════════════════════
# PERMISSION & POLICY
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Permission:
    """
    Fine-grained permission.
    
    Format: <resource_type>:<action>
    Examples: tenant:read, model:execute, workflow:configure
    """
    resource_type: ResourceType
    action: Action
    
    def __str__(self) -> str:
        """String representation."""
        return f"{self.resource_type.value}:{self.action.value}"
    
    def __hash__(self) -> int:
        """Make hashable for set operations."""
        return hash((self.resource_type, self.action))
    
    @staticmethod
    def from_string(perm_str: str) -> "Permission":
        """Parse permission from string."""
        parts = perm_str.split(":")
        if len(parts) != 2:
            raise ValueError(f"Invalid permission format: {perm_str}")
        
        resource_type = ResourceType(parts[0])
        action = Action(parts[1])
        return Permission(resource_type, action)
    
    @staticmethod
    def wildcard(resource_type: ResourceType) -> List["Permission"]:
        """Get all permissions for a resource type."""
        return [Permission(resource_type, action) for action in Action]


@dataclass
class Policy:
    """
    Access control policy.
    
    A policy grants or denies specific permissions with optional conditions.
    """
    policy_id: str
    name: str
    effect: Effect
    permissions: Set[Permission]
    
    # Optional conditions
    resource_ids: Optional[Set[str]] = None  # Specific resource IDs
    tenant_ids: Optional[Set[str]] = None  # Specific tenants
    conditions: Optional[Dict[str, Any]] = None  # Custom conditions
    
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    
    def matches(
        self,
        permission: Permission,
        resource_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Check if policy matches the request.
        
        Args:
            permission: Permission being checked
            resource_id: Specific resource ID
            tenant_id: Tenant ID
            context: Additional context for condition evaluation
        
        Returns:
            True if policy matches
        """
        # Check permission
        if permission not in self.permissions:
            return False
        
        # Check resource IDs
        if self.resource_ids is not None:
            if resource_id is None or resource_id not in self.resource_ids:
                return False
        
        # Check tenant IDs
        if self.tenant_ids is not None:
            if tenant_id is None or tenant_id not in self.tenant_ids:
                return False
        
        # Check custom conditions
        if self.conditions and context:
            for key, expected_value in self.conditions.items():
                actual_value = context.get(key)
                if actual_value != expected_value:
                    return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "policy_id": self.policy_id,
            "name": self.name,
            "effect": self.effect.value,
            "permissions": [str(p) for p in self.permissions],
            "resource_ids": list(self.resource_ids) if self.resource_ids else None,
            "tenant_ids": list(self.tenant_ids) if self.tenant_ids else None,
            "conditions": self.conditions,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
        }


# ═══════════════════════════════════════════════════════════════════════════
# ROLE
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Role:
    """
    Role with permissions and policies.
    
    Roles can inherit from parent roles, forming a hierarchy.
    """
    role_id: str
    name: str
    description: str = ""
    
    # Permissions
    permissions: Set[Permission] = field(default_factory=set)
    policies: List[Policy] = field(default_factory=list)
    
    # Hierarchy
    parent_role_ids: Set[str] = field(default_factory=set)
    
    # Metadata
    is_system_role: bool = False
    tenant_id: Optional[str] = None  # None = global role
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def add_permission(self, permission: Permission) -> None:
        """Add permission to role."""
        self.permissions.add(permission)
        self.updated_at = datetime.now()
    
    def remove_permission(self, permission: Permission) -> None:
        """Remove permission from role."""
        self.permissions.discard(permission)
        self.updated_at = datetime.now()
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if role has permission (direct only, not inherited)."""
        return permission in self.permissions
    
    def add_policy(self, policy: Policy) -> None:
        """Add policy to role."""
        self.policies.append(policy)
        self.updated_at = datetime.now()
    
    def add_parent(self, parent_role_id: str) -> None:
        """Add parent role."""
        self.parent_role_ids.add(parent_role_id)
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "role_id": self.role_id,
            "name": self.name,
            "description": self.description,
            "permissions": [str(p) for p in self.permissions],
            "policies": [p.to_dict() for p in self.policies],
            "parent_role_ids": list(self.parent_role_ids),
            "is_system_role": self.is_system_role,
            "tenant_id": self.tenant_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


# ═══════════════════════════════════════════════════════════════════════════
# USER ROLE ASSIGNMENT
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class RoleAssignment:
    """Assignment of role to user."""
    assignment_id: str
    user_id: str
    role_id: str
    tenant_id: Optional[str] = None  # Tenant-scoped assignment
    granted_by: Optional[str] = None  # User ID who granted
    granted_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    
    def is_expired(self) -> bool:
        """Check if assignment has expired."""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "assignment_id": self.assignment_id,
            "user_id": self.user_id,
            "role_id": self.role_id,
            "tenant_id": self.tenant_id,
            "granted_by": self.granted_by,
            "granted_at": self.granted_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "is_expired": self.is_expired(),
        }


# ═══════════════════════════════════════════════════════════════════════════
# RBAC MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class RBACManager:
    """
    Role-Based Access Control Manager.
    
    Features:
    - Role management with hierarchy
    - Permission checking with inheritance
    - Policy-based access control
    - User role assignments
    - Multi-tenant support
    
    Example:
        ```python
        rbac = RBACManager()
        
        # Create role
        admin_role = rbac.create_role("tenant_admin", "Tenant Administrator")
        rbac.add_permission_to_role(
            admin_role.role_id,
            Permission(ResourceType.USER, Action.CREATE)
        )
        
        # Assign role to user
        rbac.assign_role("user123", admin_role.role_id, tenant_id="tenant_abc")
        
        # Check permission
        if rbac.check_permission(
            "user123",
            Permission(ResourceType.USER, Action.CREATE),
            tenant_id="tenant_abc"
        ):
            # Allow action
            pass
        ```
    """
    
    def __init__(self):
        """Initialize RBAC manager."""
        self._roles: Dict[str, Role] = {}
        self._assignments: Dict[str, List[RoleAssignment]] = {}  # user_id -> assignments
        self._lock = threading.RLock()
        
        # Cache for computed permissions
        self._permission_cache: Dict[str, Set[Permission]] = {}  # role_id -> all permissions
        self._cache_dirty: Set[str] = set()  # role_ids needing cache refresh
        
        # Statistics
        self._total_permission_checks = 0
        self._total_permission_denials = 0
        
        # Initialize standard roles
        self._initialize_standard_roles()
    
    # ═══════════════════════════════════════════════════════════════════════
    # ROLE MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def create_role(
        self,
        name: str,
        description: str = "",
        tenant_id: Optional[str] = None,
        parent_role_ids: Optional[Set[str]] = None
    ) -> Role:
        """
        Create a new role.
        
        Args:
            name: Role name
            description: Role description
            tenant_id: Tenant ID for tenant-specific role
            parent_role_ids: Parent roles for inheritance
        
        Returns:
            Created role
        
        Raises:
            ValueError: If role name already exists in tenant
        """
        with self._lock:
            # Check for duplicate name
            for role in self._roles.values():
                if role.name == name and role.tenant_id == tenant_id:
                    raise ValueError(f"Role '{name}' already exists in tenant {tenant_id}")
            
            role_id = f"role_{uuid4().hex[:16]}"
            role = Role(
                role_id=role_id,
                name=name,
                description=description,
                tenant_id=tenant_id,
                parent_role_ids=parent_role_ids or set(),
            )
            
            self._roles[role_id] = role
            self._cache_dirty.add(role_id)
            
            return role
    
    def get_role(self, role_id: str) -> Optional[Role]:
        """Get role by ID."""
        with self._lock:
            return self._roles.get(role_id)
    
    def get_role_by_name(
        self,
        name: str,
        tenant_id: Optional[str] = None
    ) -> Optional[Role]:
        """Get role by name."""
        with self._lock:
            for role in self._roles.values():
                if role.name == name and role.tenant_id == tenant_id:
                    return role
            return None
    
    def delete_role(self, role_id: str) -> bool:
        """Delete role."""
        with self._lock:
            role = self.get_role(role_id)
            if not role:
                return False
            
            # Prevent deletion of system roles
            if role.is_system_role:
                raise ValueError("Cannot delete system role")
            
            # Remove role
            del self._roles[role_id]
            
            # Clear cache
            self._cache_dirty.discard(role_id)
            self._permission_cache.pop(role_id, None)
            
            return True
    
    def list_roles(self, tenant_id: Optional[str] = None) -> List[Role]:
        """List roles, optionally filtered by tenant."""
        with self._lock:
            roles = list(self._roles.values())
            
            if tenant_id is not None:
                # Include global roles and tenant-specific roles
                roles = [r for r in roles if r.tenant_id is None or r.tenant_id == tenant_id]
            
            return roles
    
    # ═══════════════════════════════════════════════════════════════════════
    # PERMISSION MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def add_permission_to_role(self, role_id: str, permission: Permission) -> bool:
        """Add permission to role."""
        with self._lock:
            role = self.get_role(role_id)
            if not role:
                return False
            
            role.add_permission(permission)
            self._cache_dirty.add(role_id)
            
            return True
    
    def remove_permission_from_role(self, role_id: str, permission: Permission) -> bool:
        """Remove permission from role."""
        with self._lock:
            role = self.get_role(role_id)
            if not role:
                return False
            
            role.remove_permission(permission)
            self._cache_dirty.add(role_id)
            
            return True
    
    def add_policy_to_role(self, role_id: str, policy: Policy) -> bool:
        """Add policy to role."""
        with self._lock:
            role = self.get_role(role_id)
            if not role:
                return False
            
            role.add_policy(policy)
            return True
    
    def get_role_permissions(self, role_id: str, include_inherited: bool = True) -> Set[Permission]:
        """
        Get all permissions for role.
        
        Args:
            role_id: Role ID
            include_inherited: Include permissions from parent roles
        
        Returns:
            Set of permissions
        """
        with self._lock:
            role = self.get_role(role_id)
            if not role:
                return set()
            
            if not include_inherited:
                return role.permissions.copy()
            
            # Check cache
            if role_id not in self._cache_dirty and role_id in self._permission_cache:
                return self._permission_cache[role_id].copy()
            
            # Compute with inheritance
            permissions = role.permissions.copy()
            
            # Add permissions from parent roles
            for parent_id in role.parent_role_ids:
                parent_perms = self.get_role_permissions(parent_id, include_inherited=True)
                permissions.update(parent_perms)
            
            # Cache result
            self._permission_cache[role_id] = permissions.copy()
            self._cache_dirty.discard(role_id)
            
            return permissions
    
    # ═══════════════════════════════════════════════════════════════════════
    # ROLE ASSIGNMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def assign_role(
        self,
        user_id: str,
        role_id: str,
        tenant_id: Optional[str] = None,
        granted_by: Optional[str] = None,
        expires_at: Optional[datetime] = None
    ) -> RoleAssignment:
        """
        Assign role to user.
        
        Args:
            user_id: User ID
            role_id: Role ID
            tenant_id: Tenant ID for tenant-scoped assignment
            granted_by: User ID who granted the role
            expires_at: Optional expiration time
        
        Returns:
            Role assignment
        
        Raises:
            ValueError: If role doesn't exist
        """
        with self._lock:
            # Validate role exists
            role = self.get_role(role_id)
            if not role:
                raise ValueError(f"Role {role_id} does not exist")
            
            # Create assignment
            assignment = RoleAssignment(
                assignment_id=f"assign_{uuid4().hex[:16]}",
                user_id=user_id,
                role_id=role_id,
                tenant_id=tenant_id,
                granted_by=granted_by,
                expires_at=expires_at,
            )
            
            # Store assignment
            if user_id not in self._assignments:
                self._assignments[user_id] = []
            self._assignments[user_id].append(assignment)
            
            return assignment
    
    def revoke_role(self, user_id: str, role_id: str, tenant_id: Optional[str] = None) -> bool:
        """
        Revoke role from user.
        
        Args:
            user_id: User ID
            role_id: Role ID
            tenant_id: Tenant ID for tenant-scoped revocation
        
        Returns:
            True if revoked
        """
        with self._lock:
            if user_id not in self._assignments:
                return False
            
            # Find and remove matching assignment
            original_count = len(self._assignments[user_id])
            self._assignments[user_id] = [
                a for a in self._assignments[user_id]
                if not (a.role_id == role_id and a.tenant_id == tenant_id)
            ]
            
            return len(self._assignments[user_id]) < original_count
    
    def get_user_roles(
        self,
        user_id: str,
        tenant_id: Optional[str] = None,
        include_expired: bool = False
    ) -> List[Role]:
        """
        Get all roles assigned to user.
        
        Args:
            user_id: User ID
            tenant_id: Filter by tenant
            include_expired: Include expired assignments
        
        Returns:
            List of roles
        """
        with self._lock:
            assignments = self._assignments.get(user_id, [])
            
            # Filter assignments
            filtered = []
            for assignment in assignments:
                if not include_expired and assignment.is_expired():
                    continue
                
                if tenant_id is not None and assignment.tenant_id != tenant_id:
                    continue
                
                filtered.append(assignment)
            
            # Get roles
            roles = []
            for assignment in filtered:
                role = self.get_role(assignment.role_id)
                if role:
                    roles.append(role)
            
            return roles
    
    def get_user_assignments(self, user_id: str) -> List[RoleAssignment]:
        """Get all role assignments for user."""
        with self._lock:
            return self._assignments.get(user_id, []).copy()
    
    # ═══════════════════════════════════════════════════════════════════════
    # PERMISSION CHECKING
    # ═══════════════════════════════════════════════════════════════════════
    
    def check_permission(
        self,
        user_id: str,
        permission: Permission,
        resource_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Check if user has permission.
        
        Args:
            user_id: User ID
            permission: Permission to check
            resource_id: Specific resource ID
            tenant_id: Tenant ID
            context: Additional context for policy evaluation
        
        Returns:
            True if user has permission
        """
        with self._lock:
            self._total_permission_checks += 1
            
            # Get user roles
            roles = self.get_user_roles(user_id, tenant_id=tenant_id)
            
            if not roles:
                self._total_permission_denials += 1
                return False
            
            # Check each role
            explicit_deny = False
            explicit_allow = False
            
            for role in roles:
                # Check direct permissions
                role_perms = self.get_role_permissions(role.role_id, include_inherited=True)
                if permission in role_perms:
                    explicit_allow = True
                
                # Check policies
                for policy in role.policies:
                    if policy.matches(permission, resource_id, tenant_id, context):
                        if policy.effect == Effect.DENY:
                            explicit_deny = True
                        elif policy.effect == Effect.ALLOW:
                            explicit_allow = True
            
            # Deny takes precedence
            if explicit_deny:
                self._total_permission_denials += 1
                return False
            
            if not explicit_allow:
                self._total_permission_denials += 1
            
            return explicit_allow
    
    def get_user_permissions(
        self,
        user_id: str,
        tenant_id: Optional[str] = None
    ) -> Set[Permission]:
        """
        Get all permissions for user.
        
        Args:
            user_id: User ID
            tenant_id: Tenant ID
        
        Returns:
            Set of all permissions
        """
        with self._lock:
            roles = self.get_user_roles(user_id, tenant_id=tenant_id)
            
            all_permissions = set()
            for role in roles:
                role_perms = self.get_role_permissions(role.role_id, include_inherited=True)
                all_permissions.update(role_perms)
            
            return all_permissions
    
    # ═══════════════════════════════════════════════════════════════════════
    # STATISTICS
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get RBAC statistics."""
        with self._lock:
            total_users = len(self._assignments)
            total_assignments = sum(len(assigns) for assigns in self._assignments.values())
            
            return {
                "total_roles": len(self._roles),
                "total_users": total_users,
                "total_assignments": total_assignments,
                "total_permission_checks": self._total_permission_checks,
                "total_permission_denials": self._total_permission_denials,
                "denial_rate": (
                    self._total_permission_denials / self._total_permission_checks
                    if self._total_permission_checks > 0 else 0.0
                ),
            }
    
    # ═══════════════════════════════════════════════════════════════════════
    # STANDARD ROLES
    # ═══════════════════════════════════════════════════════════════════════
    
    def _initialize_standard_roles(self) -> None:
        """Initialize standard system roles."""
        # Super Admin - full system access
        super_admin = Role(
            role_id="role_super_admin",
            name=StandardRole.SUPER_ADMIN.value,
            description="Full system access",
            is_system_role=True,
        )
        for resource_type in ResourceType:
            for action in Action:
                super_admin.add_permission(Permission(resource_type, action))
        self._roles[super_admin.role_id] = super_admin
        
        # Tenant Admin - full tenant access
        tenant_admin = Role(
            role_id="role_tenant_admin",
            name=StandardRole.TENANT_ADMIN.value,
            description="Full tenant access",
            is_system_role=True,
        )
        for resource_type in [ResourceType.USER, ResourceType.API_KEY, ResourceType.MODEL, 
                               ResourceType.WORKFLOW, ResourceType.DATASET, ResourceType.AGENT]:
            for action in Action:
                tenant_admin.add_permission(Permission(resource_type, action))
        self._roles[tenant_admin.role_id] = tenant_admin
        
        # Developer - create and execute
        developer = Role(
            role_id="role_developer",
            name=StandardRole.DEVELOPER.value,
            description="Development access",
            is_system_role=True,
        )
        for resource_type in [ResourceType.MODEL, ResourceType.WORKFLOW, ResourceType.AGENT]:
            for action in [Action.CREATE, Action.READ, Action.UPDATE, Action.EXECUTE]:
                developer.add_permission(Permission(resource_type, action))
        self._roles[developer.role_id] = developer
        
        # Viewer - read-only
        viewer = Role(
            role_id="role_viewer",
            name=StandardRole.VIEWER.value,
            description="Read-only access",
            is_system_role=True,
        )
        for resource_type in ResourceType:
            viewer.add_permission(Permission(resource_type, Action.READ))
        self._roles[viewer.role_id] = viewer


# ═══════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════

__all__ = [
    # Enums
    "ResourceType",
    "Action",
    "Effect",
    "StandardRole",
    
    # Core classes
    "Permission",
    "Policy",
    "Role",
    "RoleAssignment",
    
    # Manager
    "RBACManager",
]
