#!/usr/bin/env python3
"""
MemoryCore - Memory Permissions
===============================

Access control system for memory operations.
"""

from datetime import datetime
from typing import Dict, List, Optional, Set
from collections import defaultdict

from .schemas import (
    MemoryPermission,
    PermissionLevel,
    MemoryType,
    MemoryScope,
)


class MemoryPermissions:
    """
    Memory access control system.
    
    Features:
    - Role-based access control (RBAC)
    - Agent-based permissions
    - Scope-based isolation
    - Temporal permissions
    - IP whitelisting
    - Audit trail
    """
    
    def __init__(self):
        """Initialize permissions system."""
        # Permission storage
        self._permissions: Dict[str, MemoryPermission] = {}
        
        # Index by subject
        self._subject_permissions: Dict[str, List[str]] = defaultdict(list)
        
        # Index by memory
        self._memory_permissions: Dict[str, List[str]] = defaultdict(list)
        
        # Role definitions
        self._roles: Dict[str, Set[PermissionLevel]] = {
            "admin": {
                PermissionLevel.ADMIN,
                PermissionLevel.READ_WRITE,
                PermissionLevel.READ,
                PermissionLevel.WRITE,
            },
            "user": {
                PermissionLevel.READ_WRITE,
                PermissionLevel.READ,
                PermissionLevel.WRITE,
            },
            "guest": {
                PermissionLevel.READ,
            },
        }
        
        # Audit log
        self._audit_log: List[Dict] = []
    
    async def grant_permission(
        self,
        subject_type: str,
        subject_id: str,
        permission_level: PermissionLevel,
        memory_id: Optional[str] = None,
        memory_type: Optional[MemoryType] = None,
        scope: Optional[MemoryScope] = None,
        granted_by: Optional[str] = None,
        expires_at: Optional[datetime] = None,
        **kwargs
    ) -> MemoryPermission:
        """
        Grant memory permission.
        
        Args:
            subject_type: Subject type (user, agent, role, system)
            subject_id: Subject identifier
            permission_level: Permission level
            memory_id: Specific memory ID (or None for type/scope)
            memory_type: Memory type
            scope: Memory scope
            granted_by: Who granted permission
            expires_at: Optional expiration
            
        Returns:
            Created permission
        """
        permission = MemoryPermission(
            subject_type=subject_type,
            subject_id=subject_id,
            permission_level=permission_level,
            memory_id=memory_id,
            memory_type=memory_type,
            scope=scope,
            granted_by=granted_by,
            expires_at=expires_at,
            **kwargs
        )
        
        # Store
        self._permissions[permission.permission_id] = permission
        
        # Index
        subject_key = f"{subject_type}:{subject_id}"
        self._subject_permissions[subject_key].append(permission.permission_id)
        
        if memory_id:
            self._memory_permissions[memory_id].append(permission.permission_id)
        
        # Audit
        self._audit_log.append({
            "action": "grant",
            "permission_id": permission.permission_id,
            "subject": subject_key,
            "level": permission_level.value,
            "timestamp": datetime.utcnow().isoformat(),
            "granted_by": granted_by,
        })
        
        return permission
    
    async def revoke_permission(
        self,
        permission_id: str,
        revoked_by: Optional[str] = None,
    ) -> bool:
        """
        Revoke permission.
        
        Args:
            permission_id: Permission identifier
            revoked_by: Who revoked
            
        Returns:
            True if revoked
        """
        if permission_id not in self._permissions:
            return False
        
        permission = self._permissions[permission_id]
        permission.revoked = True
        permission.revoked_at = datetime.utcnow()
        
        # Audit
        self._audit_log.append({
            "action": "revoke",
            "permission_id": permission_id,
            "timestamp": datetime.utcnow().isoformat(),
            "revoked_by": revoked_by,
        })
        
        return True
    
    async def check_permission(
        self,
        subject_type: str,
        subject_id: str,
        operation: str,  # read, write, delete, admin
        memory_id: Optional[str] = None,
        memory_type: Optional[MemoryType] = None,
        scope: Optional[MemoryScope] = None,
        context: Optional[Dict] = None,
    ) -> bool:
        """
        Check if subject has permission for operation.
        
        Args:
            subject_type: Subject type
            subject_id: Subject identifier
            operation: Operation (read, write, delete, admin)
            memory_id: Target memory ID
            memory_type: Target memory type
            scope: Target scope
            context: Optional context (IP, time, etc.)
            
        Returns:
            True if permitted
        """
        # Map operation to permission level
        required_level = self._operation_to_level(operation)
        
        # Get subject permissions
        subject_key = f"{subject_type}:{subject_id}"
        permission_ids = self._subject_permissions.get(subject_key, [])
        
        for perm_id in permission_ids:
            permission = self._permissions[perm_id]
            
            # Skip revoked
            if permission.revoked:
                continue
            
            # Check expiration
            if permission.expires_at and datetime.utcnow() > permission.expires_at:
                continue
            
            # Check level
            if not self._has_level(permission.permission_level, required_level):
                continue
            
            # Check target match
            if memory_id and permission.memory_id:
                if permission.memory_id != memory_id:
                    continue
            
            if memory_type and permission.memory_type:
                if permission.memory_type != memory_type:
                    continue
            
            if scope and permission.scope:
                if permission.scope != scope:
                    continue
            
            # Check context constraints
            if not self._check_constraints(permission, context):
                continue
            
            # Permission granted
            self._audit_log.append({
                "action": "check_granted",
                "subject": subject_key,
                "operation": operation,
                "memory_id": memory_id,
                "timestamp": datetime.utcnow().isoformat(),
            })
            
            return True
        
        # Check if subject has role-based permission
        if subject_type == "role":
            if self._check_role_permission(subject_id, required_level):
                return True
        
        # Permission denied
        self._audit_log.append({
            "action": "check_denied",
            "subject": subject_key,
            "operation": operation,
            "memory_id": memory_id,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        return False
    
    async def get_subject_permissions(
        self,
        subject_type: str,
        subject_id: str,
    ) -> List[MemoryPermission]:
        """Get all permissions for a subject."""
        subject_key = f"{subject_type}:{subject_id}"
        permission_ids = self._subject_permissions.get(subject_key, [])
        
        return [
            self._permissions[pid]
            for pid in permission_ids
            if pid in self._permissions and not self._permissions[pid].revoked
        ]
    
    async def get_memory_permissions(
        self,
        memory_id: str,
    ) -> List[MemoryPermission]:
        """Get all permissions for a memory."""
        permission_ids = self._memory_permissions.get(memory_id, [])
        
        return [
            self._permissions[pid]
            for pid in permission_ids
            if pid in self._permissions and not self._permissions[pid].revoked
        ]
    
    def get_audit_log(
        self,
        subject: Optional[str] = None,
        action: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict]:
        """
        Get audit log.
        
        Args:
            subject: Filter by subject
            action: Filter by action
            limit: Maximum entries
            
        Returns:
            Audit log entries
        """
        filtered = self._audit_log
        
        if subject:
            filtered = [e for e in filtered if e.get("subject") == subject]
        
        if action:
            filtered = [e for e in filtered if e.get("action") == action]
        
        return filtered[-limit:]
    
    def get_statistics(self) -> Dict:
        """Get permissions statistics."""
        active_perms = sum(
            1 for p in self._permissions.values() if not p.revoked
        )
        
        return {
            "total_permissions": len(self._permissions),
            "active_permissions": active_perms,
            "revoked_permissions": len(self._permissions) - active_perms,
            "audit_log_entries": len(self._audit_log),
        }
    
    # Internal methods
    
    def _operation_to_level(self, operation: str) -> PermissionLevel:
        """Map operation to permission level."""
        if operation == "admin":
            return PermissionLevel.ADMIN
        elif operation in ("write", "delete", "update"):
            return PermissionLevel.WRITE
        elif operation == "read":
            return PermissionLevel.READ
        else:
            return PermissionLevel.NONE
    
    def _has_level(
        self,
        granted: PermissionLevel,
        required: PermissionLevel,
    ) -> bool:
        """Check if granted level satisfies required level."""
        level_hierarchy = {
            PermissionLevel.NONE: 0,
            PermissionLevel.READ: 1,
            PermissionLevel.WRITE: 2,
            PermissionLevel.READ_WRITE: 3,
            PermissionLevel.ADMIN: 4,
        }
        
        return level_hierarchy.get(granted, 0) >= level_hierarchy.get(required, 0)
    
    def _check_constraints(
        self,
        permission: MemoryPermission,
        context: Optional[Dict],
    ) -> bool:
        """Check permission constraints."""
        if not context:
            return True
        
        # IP whitelist
        if permission.ip_whitelist:
            client_ip = context.get("ip")
            if client_ip and client_ip not in permission.ip_whitelist:
                return False
        
        # Time restrictions
        if permission.time_restrictions:
            # Check time-based constraints (e.g., business hours)
            pass
        
        return True
    
    def _check_role_permission(
        self,
        role: str,
        required_level: PermissionLevel,
    ) -> bool:
        """Check if role has required permission level."""
        if role not in self._roles:
            return False
        
        return required_level in self._roles[role]
