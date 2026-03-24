# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Role Schema
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set
from enum import Enum


class PermissionScope(str, Enum):
    """Permission scopes."""
    GLOBAL = "global"
    DOMAIN = "domain"
    RESOURCE = "resource"
    ACTION = "action"


@dataclass
class PermissionSet:
    """A set of permissions with scope."""
    permissions: Set[str] = field(default_factory=set)
    scope: PermissionScope = PermissionScope.GLOBAL
    conditions: Dict[str, Any] = field(default_factory=dict)
    
    def allows(self, action: str) -> bool:
        """Check if action is allowed."""
        return action in self.permissions or "*" in self.permissions
    
    def grant(self, permission: str) -> None:
        """Grant a permission."""
        self.permissions.add(permission)
    
    def revoke(self, permission: str) -> None:
        """Revoke a permission."""
        self.permissions.discard(permission)


@dataclass
class RoleDefinition:
    """Complete role definition."""
    name: str
    category: str
    description: str
    permissions: PermissionSet
    authority_level: int = 0
    can_escalate: bool = False
    can_override: bool = False
    escalation_targets: List[str] = field(default_factory=list)
    override_targets: List[str] = field(default_factory=list)
    responsibilities: List[str] = field(default_factory=list)
    constraints: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class RoleSchema:
    """
    Schema for role definitions.
    
    Provides:
    - Role validation
    - Role serialization
    - Role composition
    """
    
    REQUIRED_FIELDS = {"name", "category", "description"}
    
    @classmethod
    def validate(cls, role_def: Dict[str, Any]) -> List[str]:
        """Validate a role definition."""
        errors = []
        
        # Check required fields
        for field in cls.REQUIRED_FIELDS:
            if field not in role_def:
                errors.append(f"Missing required field: {field}")
        
        # Validate authority level
        if "authority_level" in role_def:
            level = role_def["authority_level"]
            if not isinstance(level, int) or level < 0 or level > 100:
                errors.append("authority_level must be integer 0-100")
        
        # Validate permissions
        if "permissions" in role_def:
            perms = role_def["permissions"]
            if not isinstance(perms, (list, set)):
                errors.append("permissions must be a list or set")
        
        return errors
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> RoleDefinition:
        """Create RoleDefinition from dictionary."""
        permissions = PermissionSet(
            permissions=set(data.get("permissions", [])),
            scope=PermissionScope(data.get("permission_scope", "global")),
        )
        
        return RoleDefinition(
            name=data["name"],
            category=data["category"],
            description=data.get("description", ""),
            permissions=permissions,
            authority_level=data.get("authority_level", 0),
            can_escalate=data.get("can_escalate", False),
            can_override=data.get("can_override", False),
            escalation_targets=data.get("escalation_targets", []),
            override_targets=data.get("override_targets", []),
            responsibilities=data.get("responsibilities", []),
            constraints=data.get("constraints", {}),
            metadata=data.get("metadata", {}),
        )
    
    @classmethod
    def to_dict(cls, role: RoleDefinition) -> Dict[str, Any]:
        """Convert RoleDefinition to dictionary."""
        return {
            "name": role.name,
            "category": role.category,
            "description": role.description,
            "permissions": list(role.permissions.permissions),
            "permission_scope": role.permissions.scope.value,
            "authority_level": role.authority_level,
            "can_escalate": role.can_escalate,
            "can_override": role.can_override,
            "escalation_targets": role.escalation_targets,
            "override_targets": role.override_targets,
            "responsibilities": role.responsibilities,
            "constraints": role.constraints,
            "metadata": role.metadata,
        }
    
    @classmethod
    def compose(
        cls,
        base_role: RoleDefinition,
        extensions: List[RoleDefinition],
    ) -> RoleDefinition:
        """Compose a role from base and extensions."""
        # Start with base
        composed = RoleDefinition(
            name=base_role.name,
            category=base_role.category,
            description=base_role.description,
            permissions=PermissionSet(
                permissions=base_role.permissions.permissions.copy(),
                scope=base_role.permissions.scope,
            ),
            authority_level=base_role.authority_level,
            can_escalate=base_role.can_escalate,
            can_override=base_role.can_override,
            escalation_targets=base_role.escalation_targets.copy(),
            override_targets=base_role.override_targets.copy(),
            responsibilities=base_role.responsibilities.copy(),
        )
        
        # Apply extensions
        for ext in extensions:
            composed.permissions.permissions.update(ext.permissions.permissions)
            composed.authority_level = max(composed.authority_level, ext.authority_level)
            composed.can_escalate = composed.can_escalate or ext.can_escalate
            composed.can_override = composed.can_override or ext.can_override
            composed.escalation_targets.extend(ext.escalation_targets)
            composed.override_targets.extend(ext.override_targets)
            composed.responsibilities.extend(ext.responsibilities)
        
        # Deduplicate
        composed.escalation_targets = list(set(composed.escalation_targets))
        composed.override_targets = list(set(composed.override_targets))
        composed.responsibilities = list(set(composed.responsibilities))
        
        return composed
