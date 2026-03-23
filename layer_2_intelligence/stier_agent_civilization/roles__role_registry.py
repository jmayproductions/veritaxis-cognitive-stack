# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Role Registry
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
import uuid

from .role_schema import RoleDefinition, RoleSchema


@dataclass
class RegistryEntry:
    """Entry in the role registry."""
    entry_id: str
    role: RoleDefinition
    registered_at: datetime
    registered_by: str
    active: bool = True
    version: int = 1


class RoleRegistry:
    """
    Central registry for role definitions.
    
    Provides:
    - Role registration
    - Role lookup
    - Role versioning
    """
    
    def __init__(self):
        self._entries: Dict[str, RegistryEntry] = {}
        self._by_name: Dict[str, str] = {}  # name -> entry_id
        self._by_category: Dict[str, List[str]] = {}  # category -> entry_ids
        self._validators: List[Callable[[RoleDefinition], List[str]]] = []
    
    def register(
        self,
        role: RoleDefinition,
        registered_by: str = "system",
    ) -> RegistryEntry:
        """Register a role."""
        # Validate
        errors = RoleSchema.validate(RoleSchema.to_dict(role))
        for validator in self._validators:
            errors.extend(validator(role))
        
        if errors:
            raise ValueError(f"Role validation failed: {errors}")
        
        # Check for existing
        if role.name in self._by_name:
            return self.update(role.name, role)
        
        entry = RegistryEntry(
            entry_id=str(uuid.uuid4()),
            role=role,
            registered_at=datetime.now(),
            registered_by=registered_by,
        )
        
        self._entries[entry.entry_id] = entry
        self._by_name[role.name] = entry.entry_id
        
        if role.category not in self._by_category:
            self._by_category[role.category] = []
        self._by_category[role.category].append(entry.entry_id)
        
        return entry
    
    def update(
        self,
        name: str,
        role: RoleDefinition,
    ) -> RegistryEntry:
        """Update an existing role."""
        if name not in self._by_name:
            return self.register(role)
        
        entry_id = self._by_name[name]
        entry = self._entries[entry_id]
        
        # Update with new version
        entry.role = role
        entry.version += 1
        
        return entry
    
    def get(self, name: str) -> Optional[RoleDefinition]:
        """Get a role by name."""
        if name not in self._by_name:
            return None
        
        entry_id = self._by_name[name]
        entry = self._entries.get(entry_id)
        
        if entry and entry.active:
            return entry.role
        return None
    
    def get_by_id(self, entry_id: str) -> Optional[RoleDefinition]:
        """Get a role by entry ID."""
        entry = self._entries.get(entry_id)
        return entry.role if entry and entry.active else None
    
    def get_by_category(self, category: str) -> List[RoleDefinition]:
        """Get all roles in a category."""
        entry_ids = self._by_category.get(category, [])
        roles = []
        
        for eid in entry_ids:
            entry = self._entries.get(eid)
            if entry and entry.active:
                roles.append(entry.role)
        
        return roles
    
    def deactivate(self, name: str) -> bool:
        """Deactivate a role."""
        if name not in self._by_name:
            return False
        
        entry_id = self._by_name[name]
        self._entries[entry_id].active = False
        return True
    
    def activate(self, name: str) -> bool:
        """Activate a role."""
        if name not in self._by_name:
            return False
        
        entry_id = self._by_name[name]
        self._entries[entry_id].active = True
        return True
    
    def list_all(self, include_inactive: bool = False) -> List[RoleDefinition]:
        """List all roles."""
        roles = []
        for entry in self._entries.values():
            if entry.active or include_inactive:
                roles.append(entry.role)
        return roles
    
    def list_names(self) -> List[str]:
        """List all role names."""
        return list(self._by_name.keys())
    
    def add_validator(
        self,
        validator: Callable[[RoleDefinition], List[str]],
    ) -> None:
        """Add a custom validator."""
        self._validators.append(validator)
    
    def export_all(self) -> List[Dict[str, Any]]:
        """Export all roles as dictionaries."""
        return [
            RoleSchema.to_dict(entry.role)
            for entry in self._entries.values()
            if entry.active
        ]
    
    def import_all(
        self,
        roles: List[Dict[str, Any]],
        registered_by: str = "import",
    ) -> int:
        """Import roles from dictionaries."""
        count = 0
        for role_dict in roles:
            try:
                role = RoleSchema.from_dict(role_dict)
                self.register(role, registered_by)
                count += 1
            except Exception:
                pass
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get registry statistics."""
        active = sum(1 for e in self._entries.values() if e.active)
        
        return {
            "total_entries": len(self._entries),
            "active_roles": active,
            "categories": list(self._by_category.keys()),
            "validators": len(self._validators),
        }
