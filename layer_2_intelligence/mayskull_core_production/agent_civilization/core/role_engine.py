# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Role Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
from enum import Enum
import uuid


class RoleCategory(str, Enum):
    """Role categories."""
    EXECUTIVE = "executive"
    OPERATIONAL = "operational"
    COGNITIVE = "cognitive"
    SAFETY = "safety"
    INFRASTRUCTURE = "infrastructure"
    GOVERNANCE = "governance"


@dataclass
class Permission:
    """A permission definition."""
    permission_id: str
    name: str
    description: str
    scope: str = "*"


@dataclass
class Role:
    """A role definition."""
    role_id: str
    name: str
    category: RoleCategory
    description: str
    permissions: Set[str] = field(default_factory=set)
    authority_level: int = 0
    can_escalate: bool = False
    can_override: bool = False
    escalation_roles: List[str] = field(default_factory=list)
    responsibilities: List[str] = field(default_factory=list)


@dataclass
class RoleAssignment:
    """Assignment of a role to an agent."""
    assignment_id: str
    agent_id: str
    role_id: str
    assigned_at: datetime
    assigned_by: str
    expires_at: Optional[datetime] = None
    active: bool = True


class RoleEngine:
    """
    Manages roles and role assignments.
    
    Provides:
    - Role definitions
    - Role assignments
    - Permission inheritance
    - Role hierarchies
    """
    
    def __init__(self):
        self._roles: Dict[str, Role] = {}
        self._permissions: Dict[str, Permission] = {}
        self._assignments: Dict[str, List[RoleAssignment]] = {}  # agent_id -> assignments
        self._role_hierarchy: Dict[str, List[str]] = {}  # role_id -> parent_role_ids
        
        # Initialize default roles
        self._initialize_default_roles()
    
    def _initialize_default_roles(self) -> None:
        """Initialize default system roles."""
        # Executive roles
        self.create_role(
            name="ExecutiveAgent",
            category=RoleCategory.EXECUTIVE,
            description="Top-level decision making and strategy",
            authority_level=100,
            can_escalate=True,
            can_override=True,
        )
        
        # Governance roles
        self.create_role(
            name="GovernanceAgent",
            category=RoleCategory.GOVERNANCE,
            description="Policy enforcement and compliance",
            authority_level=90,
            can_escalate=True,
            can_override=True,
        )
        
        # Safety roles
        self.create_role(
            name="SafetyAgent",
            category=RoleCategory.SAFETY,
            description="Safety monitoring and intervention",
            authority_level=95,
            can_escalate=True,
            can_override=True,
        )
        
        # Operational roles
        self.create_role(
            name="OperationalAgent",
            category=RoleCategory.OPERATIONAL,
            description="Task execution and coordination",
            authority_level=50,
            can_escalate=True,
        )
        
        # Cognitive roles
        self.create_role(
            name="CognitiveAgent",
            category=RoleCategory.COGNITIVE,
            description="Reasoning and analysis",
            authority_level=60,
            can_escalate=True,
        )
        
        # Infrastructure roles
        self.create_role(
            name="InfrastructureAgent",
            category=RoleCategory.INFRASTRUCTURE,
            description="System maintenance and tooling",
            authority_level=40,
            can_escalate=True,
        )
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Role Management
    # ═══════════════════════════════════════════════════════════════════════════
    
    def create_role(
        self,
        name: str,
        category: RoleCategory,
        description: str = "",
        permissions: Optional[Set[str]] = None,
        authority_level: int = 0,
        can_escalate: bool = False,
        can_override: bool = False,
        escalation_roles: Optional[List[str]] = None,
        responsibilities: Optional[List[str]] = None,
    ) -> Role:
        """Create a new role."""
        role = Role(
            role_id=str(uuid.uuid4()),
            name=name,
            category=category,
            description=description,
            permissions=permissions or set(),
            authority_level=authority_level,
            can_escalate=can_escalate,
            can_override=can_override,
            escalation_roles=escalation_roles or [],
            responsibilities=responsibilities or [],
        )
        
        self._roles[role.role_id] = role
        return role
    
    def get_role(self, role_id: str) -> Optional[Role]:
        """Get a role by ID."""
        return self._roles.get(role_id)
    
    def get_role_by_name(self, name: str) -> Optional[Role]:
        """Get a role by name."""
        for role in self._roles.values():
            if role.name == name:
                return role
        return None
    
    def delete_role(self, role_id: str) -> bool:
        """Delete a role."""
        if role_id in self._roles:
            del self._roles[role_id]
            return True
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Permission Management
    # ═══════════════════════════════════════════════════════════════════════════
    
    def create_permission(
        self,
        name: str,
        description: str = "",
        scope: str = "*",
    ) -> Permission:
        """Create a permission."""
        permission = Permission(
            permission_id=str(uuid.uuid4()),
            name=name,
            description=description,
            scope=scope,
        )
        
        self._permissions[permission.permission_id] = permission
        return permission
    
    def grant_permission(self, role_id: str, permission: str) -> bool:
        """Grant a permission to a role."""
        if role_id in self._roles:
            self._roles[role_id].permissions.add(permission)
            return True
        return False
    
    def revoke_permission(self, role_id: str, permission: str) -> bool:
        """Revoke a permission from a role."""
        if role_id in self._roles:
            self._roles[role_id].permissions.discard(permission)
            return True
        return False
    
    def has_permission(self, role_id: str, permission: str) -> bool:
        """Check if a role has a permission."""
        role = self._roles.get(role_id)
        if not role:
            return False
        
        # Direct permission
        if permission in role.permissions or "*" in role.permissions:
            return True
        
        # Check inherited permissions
        for parent_id in self._role_hierarchy.get(role_id, []):
            if self.has_permission(parent_id, permission):
                return True
        
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Role Assignment
    # ═══════════════════════════════════════════════════════════════════════════
    
    def assign_role(
        self,
        agent_id: str,
        role_id: str,
        assigned_by: str = "system",
        expires_at: Optional[datetime] = None,
    ) -> Optional[RoleAssignment]:
        """Assign a role to an agent."""
        if role_id not in self._roles:
            return None
        
        assignment = RoleAssignment(
            assignment_id=str(uuid.uuid4()),
            agent_id=agent_id,
            role_id=role_id,
            assigned_at=datetime.now(),
            assigned_by=assigned_by,
            expires_at=expires_at,
        )
        
        if agent_id not in self._assignments:
            self._assignments[agent_id] = []
        
        self._assignments[agent_id].append(assignment)
        return assignment
    
    def revoke_role(
        self,
        agent_id: str,
        role_id: str,
    ) -> bool:
        """Revoke a role from an agent."""
        if agent_id not in self._assignments:
            return False
        
        for assignment in self._assignments[agent_id]:
            if assignment.role_id == role_id and assignment.active:
                assignment.active = False
                return True
        
        return False
    
    def get_agent_roles(self, agent_id: str) -> List[Role]:
        """Get all active roles for an agent."""
        if agent_id not in self._assignments:
            return []
        
        now = datetime.now()
        roles = []
        
        for assignment in self._assignments[agent_id]:
            if not assignment.active:
                continue
            if assignment.expires_at and assignment.expires_at < now:
                assignment.active = False
                continue
            
            role = self._roles.get(assignment.role_id)
            if role:
                roles.append(role)
        
        return roles
    
    def get_agent_permissions(self, agent_id: str) -> Set[str]:
        """Get all permissions for an agent (from all roles)."""
        permissions = set()
        
        for role in self.get_agent_roles(agent_id):
            permissions.update(role.permissions)
            
            # Add inherited permissions
            for parent_id in self._role_hierarchy.get(role.role_id, []):
                parent_role = self._roles.get(parent_id)
                if parent_role:
                    permissions.update(parent_role.permissions)
        
        return permissions
    
    def can_agent_perform(self, agent_id: str, action: str) -> bool:
        """Check if an agent can perform an action."""
        permissions = self.get_agent_permissions(agent_id)
        return action in permissions or "*" in permissions
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Role Hierarchy
    # ═══════════════════════════════════════════════════════════════════════════
    
    def set_role_parent(self, role_id: str, parent_role_id: str) -> bool:
        """Set a parent role (for permission inheritance)."""
        if role_id not in self._roles or parent_role_id not in self._roles:
            return False
        
        if role_id not in self._role_hierarchy:
            self._role_hierarchy[role_id] = []
        
        if parent_role_id not in self._role_hierarchy[role_id]:
            self._role_hierarchy[role_id].append(parent_role_id)
        
        return True
    
    def get_role_parents(self, role_id: str) -> List[str]:
        """Get parent roles."""
        return self._role_hierarchy.get(role_id, []).copy()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Escalation
    # ═══════════════════════════════════════════════════════════════════════════
    
    def can_escalate_to(self, role_id: str, target_role_id: str) -> bool:
        """Check if a role can escalate to another role."""
        role = self._roles.get(role_id)
        if not role or not role.can_escalate:
            return False
        
        return target_role_id in role.escalation_roles
    
    def add_escalation_target(self, role_id: str, target_role_id: str) -> bool:
        """Add an escalation target for a role."""
        if role_id in self._roles and target_role_id in self._roles:
            if target_role_id not in self._roles[role_id].escalation_roles:
                self._roles[role_id].escalation_roles.append(target_role_id)
            return True
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Queries
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_roles_by_category(self, category: RoleCategory) -> List[Role]:
        """Get all roles in a category."""
        return [r for r in self._roles.values() if r.category == category]
    
    def get_agents_with_role(self, role_id: str) -> List[str]:
        """Get all agents with a specific role."""
        agents = []
        now = datetime.now()
        
        for agent_id, assignments in self._assignments.items():
            for assignment in assignments:
                if not assignment.active:
                    continue
                if assignment.role_id != role_id:
                    continue
                if assignment.expires_at and assignment.expires_at < now:
                    continue
                agents.append(agent_id)
                break
        
        return agents
    
    def get_stats(self) -> Dict[str, Any]:
        """Get role engine statistics."""
        category_counts = {}
        for role in self._roles.values():
            c = role.category.value
            category_counts[c] = category_counts.get(c, 0) + 1
        
        active_assignments = sum(
            sum(1 for a in assigns if a.active)
            for assigns in self._assignments.values()
        )
        
        return {
            "total_roles": len(self._roles),
            "total_permissions": len(self._permissions),
            "category_distribution": category_counts,
            "agents_with_roles": len(self._assignments),
            "active_assignments": active_assignments,
        }
