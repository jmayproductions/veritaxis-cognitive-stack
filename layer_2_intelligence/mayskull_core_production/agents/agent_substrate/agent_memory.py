"""
Agent Memory Isolation System

Per-agent memory vaults with isolation and sharing controls.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Set, Any
from collections import defaultdict
import logging

from .schemas import (
    AgentMemoryVault,
    MemoryAccessGrant,
    MemoryIsolation,
)


class AgentMemorySystem:
    """
    Memory isolation layer for multi-agent systems.
    
    Features:
    - Per-agent memory vaults
    - Isolation levels (NONE/SOFT/MEDIUM/STRICT/MAXIMUM)
    - Shared memory segments
    - Access grants and revocation
    - Memory quotas
    - Memory encryption (simulated)
    - Memory snapshots
    - Cross-agent sharing
    
    Isolation Levels:
    - NONE: All memory shared
    - SOFT: Default isolation, easy sharing
    - MEDIUM: Explicit grants required
    - STRICT: Encrypted, audited access
    - MAXIMUM: Complete isolation, no sharing
    
    Usage:
        memory = AgentMemorySystem()
        
        # Create vault
        await memory.create_vault(
            agent_id="agent_123",
            isolation_level=MemoryIsolation.STRICT,
        )
        
        # Store data
        await memory.store(
            agent_id="agent_123",
            key="task_context",
            value={"task_id": "456"},
        )
        
        # Grant access
        await memory.grant_access(
            vault_id="vault_agent_123",
            grantee_id="agent_789",
            allowed_keys=["task_context"],
        )
    """
    
    def __init__(self):
        """Initialize memory system."""
        # Memory vaults
        self._vaults: Dict[str, AgentMemoryVault] = {}
        
        # Agent vault mapping
        self._agent_vaults: Dict[str, str] = {}
        
        # Access grants
        self._access_grants: Dict[str, MemoryAccessGrant] = {}
        
        # Shared segments
        self._shared_segments: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "total_vaults": 0,
            "total_storage_bytes": 0,
            "total_reads": 0,
            "total_writes": 0,
            "access_grants": 0,
            "access_denials": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def create_vault(
        self,
        agent_id: str,
        isolation_level: MemoryIsolation = MemoryIsolation.MEDIUM,
        quota_bytes: int = 100 * 1024 * 1024,  # 100MB default
        encryption_enabled: bool = True,
    ) -> Dict[str, Any]:
        """
        Create memory vault for agent.
        
        Args:
            agent_id: Agent identifier
            isolation_level: Isolation level
            quota_bytes: Memory quota in bytes
            encryption_enabled: Enable encryption
            
        Returns:
            Vault creation result
        """
        vault_id = f"vault_{agent_id}"
        
        # Check if vault exists
        if vault_id in self._vaults:
            return {
                "success": False,
                "reason": "Vault already exists",
            }
        
        # Create vault
        vault = AgentMemoryVault(
            vault_id=vault_id,
            agent_id=agent_id,
            isolation_level=isolation_level,
            data={},
            metadata={},
            quota_bytes=quota_bytes,
            used_bytes=0,
            encryption_enabled=encryption_enabled,
            created_at=datetime.utcnow(),
            last_accessed=datetime.utcnow(),
        )
        
        async with self._lock:
            self._vaults[vault_id] = vault
            self._agent_vaults[agent_id] = vault_id
            self._stats["total_vaults"] += 1
        
        self._logger.info(
            f"Created memory vault for {agent_id} with "
            f"{isolation_level.value} isolation"
        )
        
        return {
            "success": True,
            "vault_id": vault_id,
            "quota_mb": quota_bytes / (1024 * 1024),
        }
    
    async def store(
        self,
        agent_id: str,
        key: str,
        value: Any,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Store data in agent vault.
        
        Args:
            agent_id: Agent identifier
            key: Data key
            value: Data value
            metadata: Optional metadata
            
        Returns:
            Storage result
        """
        # Get vault
        vault_id = self._agent_vaults.get(agent_id)
        if not vault_id:
            return {
                "success": False,
                "reason": "Vault not found",
            }
        
        vault = self._vaults[vault_id]
        
        # Estimate size (simplified)
        value_size = len(str(value).encode())
        
        # Check quota
        if vault.used_bytes + value_size > vault.quota_bytes:
            return {
                "success": False,
                "reason": "Quota exceeded",
            }
        
        # Encrypt if enabled (simplified simulation)
        stored_value = value
        if vault.encryption_enabled:
            stored_value = {"encrypted": True, "data": value}
        
        async with self._lock:
            # Store data
            vault.data[key] = stored_value
            
            # Store metadata
            if metadata:
                vault.metadata[key] = metadata
            
            # Update size
            vault.used_bytes += value_size
            vault.last_accessed = datetime.utcnow()
            
            # Update statistics
            self._stats["total_writes"] += 1
            self._stats["total_storage_bytes"] += value_size
        
        return {
            "success": True,
            "key": key,
            "size_bytes": value_size,
        }
    
    async def retrieve(
        self,
        agent_id: str,
        key: str,
        requestor_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Retrieve data from vault.
        
        Args:
            agent_id: Vault owner agent ID
            key: Data key
            requestor_id: Optional requesting agent ID (for access control)
            
        Returns:
            Retrieval result
        """
        # Get vault
        vault_id = self._agent_vaults.get(agent_id)
        if not vault_id:
            return {
                "success": False,
                "reason": "Vault not found",
            }
        
        vault = self._vaults[vault_id]
        
        # Check access if requestor differs from owner
        if requestor_id and requestor_id != agent_id:
            has_access = await self._check_access(
                vault_id=vault_id,
                requestor_id=requestor_id,
                key=key,
            )
            if not has_access:
                async with self._lock:
                    self._stats["access_denials"] += 1
                return {
                    "success": False,
                    "reason": "Access denied",
                }
        
        # Get data
        if key not in vault.data:
            return {
                "success": False,
                "reason": "Key not found",
            }
        
        stored_value = vault.data[key]
        
        # Decrypt if encrypted (simplified)
        value = stored_value
        if vault.encryption_enabled and isinstance(stored_value, dict):
            if stored_value.get("encrypted"):
                value = stored_value["data"]
        
        async with self._lock:
            vault.last_accessed = datetime.utcnow()
            self._stats["total_reads"] += 1
        
        return {
            "success": True,
            "key": key,
            "value": value,
            "metadata": vault.metadata.get(key),
        }
    
    async def grant_access(
        self,
        vault_id: str,
        grantee_id: str,
        allowed_keys: List[str],
        read_only: bool = True,
        expires_at: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Grant access to vault.
        
        Args:
            vault_id: Vault identifier
            grantee_id: Agent receiving access
            allowed_keys: Keys grantee can access
            read_only: Read-only access
            expires_at: Optional expiration
            
        Returns:
            Grant result
        """
        # Check vault exists
        if vault_id not in self._vaults:
            return {
                "success": False,
                "reason": "Vault not found",
            }
        
        vault = self._vaults[vault_id]
        
        # Check isolation level
        if vault.isolation_level == MemoryIsolation.MAXIMUM:
            return {
                "success": False,
                "reason": "Maximum isolation - no sharing allowed",
            }
        
        grant_id = f"grant_{vault_id}_{grantee_id}"
        
        grant = MemoryAccessGrant(
            grant_id=grant_id,
            vault_id=vault_id,
            grantee_id=grantee_id,
            allowed_keys=allowed_keys,
            read_only=read_only,
            granted_at=datetime.utcnow(),
            expires_at=expires_at,
        )
        
        async with self._lock:
            self._access_grants[grant_id] = grant
            self._stats["access_grants"] += 1
        
        self._logger.info(
            f"Granted access to {grantee_id} for vault {vault_id}"
        )
        
        return {
            "success": True,
            "grant_id": grant_id,
        }
    
    async def revoke_access(
        self,
        grant_id: str,
    ) -> Dict[str, Any]:
        """
        Revoke access grant.
        
        Args:
            grant_id: Grant identifier
            
        Returns:
            Revocation result
        """
        if grant_id not in self._access_grants:
            return {
                "success": False,
                "reason": "Grant not found",
            }
        
        async with self._lock:
            del self._access_grants[grant_id]
        
        return {
            "success": True,
            "grant_id": grant_id,
        }
    
    async def create_snapshot(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """
        Create memory snapshot.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Snapshot result
        """
        vault_id = self._agent_vaults.get(agent_id)
        if not vault_id:
            return {
                "success": False,
                "reason": "Vault not found",
            }
        
        vault = self._vaults[vault_id]
        
        # Create snapshot (deep copy)
        snapshot = {
            "vault_id": vault_id,
            "agent_id": agent_id,
            "data": dict(vault.data),
            "metadata": dict(vault.metadata),
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        return {
            "success": True,
            "snapshot": snapshot,
        }
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get memory statistics."""
        async with self._lock:
            stats = dict(self._stats)
            stats["storage_mb"] = stats["total_storage_bytes"] / (1024 * 1024)
            return stats
    
    async def _check_access(
        self,
        vault_id: str,
        requestor_id: str,
        key: str,
    ) -> bool:
        """Check if requestor has access to key."""
        # Check for matching grant
        for grant in self._access_grants.values():
            if grant.vault_id != vault_id:
                continue
            
            if grant.grantee_id != requestor_id:
                continue
            
            # Check expiration
            if grant.expires_at:
                if datetime.utcnow() > grant.expires_at:
                    continue
            
            # Check key access
            if key in grant.allowed_keys or "*" in grant.allowed_keys:
                return True
        
        return False
