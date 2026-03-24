"""
Agent Permissions System

Resource access control and permission management.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set, Any
from collections import defaultdict
import logging

from .schemas import (
    Permission,
    PermissionRequest,
    PermissionAction,
    PermissionScope,
)


class AgentPermissionsSystem:
    """
    Permission engine for resource access control.
    
    Features:
    - Permission grants and revocation
    - Permission verification
    - Time-bound permissions
    - Conditional permissions
    - Permission delegation
    - Audit logging
    - Resource-level access control
    
    Permission Model:
    - Resource-based (what resource)
    - Action-based (what action)
    - Scope-based (what scope)
    - Time-based (when)
    - Condition-based (under what conditions)
    
    Usage:
        permissions = AgentPermissionsSystem()
        
        # Grant permission
        await permissions.grant_permission(
            agent_id="agent_123",
            resource_type="model",
            resource_id="gpt-4",
            action=PermissionAction.EXECUTE,
            scope=PermissionScope.RESOURCE,
            granted_by="orchestrator",
        )
        
        # Check permission
        has_permission = await permissions.check_permission(
            agent_id="agent_123",
            resource_type="model",
            resource_id="gpt-4",
            action=PermissionAction.EXECUTE,
        )
    """
    
    def __init__(self):
        """Initialize permissions system."""
        # Permission storage
        self._permissions: Dict[str, Permission] = {}
        
        # Agent permission index
        self._agent_permissions: Dict[str, Set[str]] = defaultdict(set)
        
        # Resource permission index
        self._resource_permissions: Dict[str, Set[str]] = defaultdict(set)
        
        # Permission requests
        self._permission_requests: Dict[str, PermissionRequest] = {}
        
        # Audit log
        self._audit_log: List[Dict[str, Any]] = []
        
        # Statistics
        self._stats = {
            "total_permissions": 0,
            "active_permissions": 0,
            "expired_permissions": 0,
            "permission_checks": 0,
            "permission_grants": 0,
            "permission_denials": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def grant_permission(
        self,
        agent_id: str,
        resource_type: str,
        resource_id: str,
        action: PermissionAction,
        scope: PermissionScope,
        granted_by: str,
        expires_in_hours: Optional[int] = None,
        conditions: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Grant permission to agent.
        
        Args:
            agent_id: Agent identifier
            resource_type: Resource type (model, memory, agent, etc.)
            resource_id: Resource identifier
            action: Permission action
            scope: Permission scope
            granted_by: Granting agent ID
            expires_in_hours: Expiration time in hours
            conditions: Optional conditions
            
        Returns:
            Permission grant result
        """
        # Generate permission ID
        permission_id = f"perm_{len(self._permissions)}"
        
        # Calculate expiration
        expires_at = None
        if expires_in_hours:
            expires_at = datetime.utcnow() + timedelta(hours=expires_in_hours)
        
        # Create permission
        permission = Permission(
            permission_id=permission_id,
            agent_id=agent_id,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            scope=scope,
            granted_by=granted_by,
            granted_at=datetime.utcnow(),
            expires_at=expires_at,
            conditions=conditions or {},
        )
        
        async with self._lock:
            # Store permission
            self._permissions[permission_id] = permission
            self._agent_permissions[agent_id].add(permission_id)
            
            resource_key = f"{resource_type}:{resource_id}"
            self._resource_permissions[resource_key].add(permission_id)
            
            # Update statistics
            self._stats["total_permissions"] += 1
            self._stats["active_permissions"] += 1
            self._stats["permission_grants"] += 1
            
            # Audit log
            self._audit_log.append({
                "timestamp": datetime.utcnow().isoformat(),
                "action": "grant",
                "permission_id": permission_id,
                "agent_id": agent_id,
                "resource": f"{resource_type}:{resource_id}",
                "granted_by": granted_by,
            })
        
        self._logger.info(
            f"Granted permission to {agent_id}: {action.value} on "
            f"{resource_type}:{resource_id}"
        )
        
        return {
            "success": True,
            "permission_id": permission_id,
            "expires_at": expires_at.isoformat() if expires_at else None,
        }
    
    async def revoke_permission(
        self,
        permission_id: str,
        revoked_by: str,
    ) -> Dict[str, Any]:
        """
        Revoke permission.
        
        Args:
            permission_id: Permission identifier
            revoked_by: Revoking agent ID
            
        Returns:
            Revocation result
        """
        if permission_id not in self._permissions:
            return {
                "success": False,
                "reason": "Permission not found",
            }
        
        permission = self._permissions[permission_id]
        
        async with self._lock:
            # Remove from indexes
            self._agent_permissions[permission.agent_id].discard(permission_id)
            
            resource_key = f"{permission.resource_type}:{permission.resource_id}"
            self._resource_permissions[resource_key].discard(permission_id)
            
            # Remove permission
            del self._permissions[permission_id]
            
            # Update statistics
            self._stats["active_permissions"] -= 1
            
            # Audit log
            self._audit_log.append({
                "timestamp": datetime.utcnow().isoformat(),
                "action": "revoke",
                "permission_id": permission_id,
                "agent_id": permission.agent_id,
                "revoked_by": revoked_by,
            })
        
        self._logger.info(f"Revoked permission {permission_id}")
        
        return {
            "success": True,
            "permission_id": permission_id,
        }
    
    async def check_permission(
        self,
        agent_id: str,
        resource_type: str,
        resource_id: str,
        action: PermissionAction,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Check if agent has permission.
        
        Args:
            agent_id: Agent identifier
            resource_type: Resource type
            resource_id: Resource identifier
            action: Requested action
            context: Optional context for conditional permissions
            
        Returns:
            Permission check result
        """
        async with self._lock:
            self._stats["permission_checks"] += 1
        
        # Get agent permissions
        permission_ids = self._agent_permissions.get(agent_id, set())
        
        now = datetime.utcnow()
        
        # Check each permission
        for permission_id in permission_ids:
            permission = self._permissions.get(permission_id)
            if not permission:
                continue
            
            # Check if expired
            if permission.expires_at and now > permission.expires_at:
                continue
            
            # Check resource match
            if permission.resource_type != resource_type:
                continue
            
            # Check resource ID (support wildcards)
            if permission.resource_id != resource_id and permission.resource_id != "*":
                continue
            
            # Check action match
            if permission.action != action and permission.action != PermissionAction.ADMIN:
                continue
            
            # Check conditions
            if permission.conditions and context:
                if not self._evaluate_conditions(permission.conditions, context):
                    continue
            
            # Permission found
            return {
                "allowed": True,
                "permission_id": permission_id,
                "scope": permission.scope.value,
            }
        
        # No matching permission
        async with self._lock:
            self._stats["permission_denials"] += 1
        
        return {
            "allowed": False,
            "reason": "No matching permission found",
        }
    
    async def request_permission(
        self,
        agent_id: str,
        resource_type: str,
        resource_id: str,
        action: PermissionAction,
        scope: PermissionScope,
        justification: str,
    ) -> Dict[str, Any]:
        """
        Request permission (for approval workflow).
        
        Args:
            agent_id: Agent identifier
            resource_type: Resource type
            resource_id: Resource identifier
            action: Requested action
            scope: Requested scope
            justification: Justification for request
            
        Returns:
            Request result
        """
        request_id = f"req_{len(self._permission_requests)}"
        
        request = PermissionRequest(
            request_id=request_id,
            agent_id=agent_id,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            scope=scope,
            justification=justification,
            requested_at=datetime.utcnow(),
        )
        
        async with self._lock:
            self._permission_requests[request_id] = request
        
        self._logger.info(
            f"Permission request from {agent_id}: {action.value} on "
            f"{resource_type}:{resource_id}"
        )
        
        return {
            "success": True,
            "request_id": request_id,
            "status": "pending",
        }
    
    async def get_agent_permissions(
        self,
        agent_id: str,
    ) -> List[Permission]:
        """
        Get all permissions for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            List of permissions
        """
        permission_ids = self._agent_permissions.get(agent_id, set())
        
        permissions = []
        now = datetime.utcnow()
        
        for permission_id in permission_ids:
            permission = self._permissions.get(permission_id)
            if permission:
                # Check if expired
                if permission.expires_at and now > permission.expires_at:
                    continue
                permissions.append(permission)
        
        return permissions
    
    async def cleanup_expired(self) -> int:
        """
        Clean up expired permissions.
        
        Returns:
            Number of expired permissions removed
        """
        now = datetime.utcnow()
        expired_ids = []
        
        for permission_id, permission in self._permissions.items():
            if permission.expires_at and now > permission.expires_at:
                expired_ids.append(permission_id)
        
        for permission_id in expired_ids:
            await self.revoke_permission(permission_id, "system:cleanup")
        
        async with self._lock:
            self._stats["expired_permissions"] += len(expired_ids)
        
        return len(expired_ids)
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get permissions statistics."""
        async with self._lock:
            return dict(self._stats)
    
    def _evaluate_conditions(
        self,
        conditions: Dict[str, Any],
        context: Dict[str, Any],
    ) -> bool:
        """
        Evaluate permission conditions.
        
        Simplified condition evaluation.
        In production, use a proper policy engine.
        """
        for key, required_value in conditions.items():
            if key not in context:
                return False
            
            context_value = context[key]
            
            if isinstance(required_value, list):
                if context_value not in required_value:
                    return False
            else:
                if context_value != required_value:
                    return False
        
        return True
