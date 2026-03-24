# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Synchronization Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
State synchronization engine.

Synchronizes state across distributed nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class SyncType(Enum):
    """Types of synchronization."""
    STATE = "state"
    MEMORY = "memory"
    POLICY = "policy"
    TRUST = "trust"
    MODEL = "model"
    FULL = "full"


class SyncStrategy(Enum):
    """Synchronization strategies."""
    PUSH = "push"
    PULL = "pull"
    BIDIRECTIONAL = "bidirectional"
    CRDT = "crdt"
    EVENTUAL = "eventual"


class SyncStatus(Enum):
    """Sync operation status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CONFLICT = "conflict"


@dataclass
class SyncOperation:
    """Synchronization operation."""
    id: str
    sync_type: SyncType
    source: str
    target: str
    strategy: SyncStrategy
    status: SyncStatus
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    items_synced: int = 0
    conflicts: int = 0


class SynchronizationEngine:
    """
    State synchronization engine.
    
    Manages state synchronization across nodes.
    """
    
    def __init__(self, node_id: str = "primary"):
        self._node_id = node_id
        self._operations: Dict[str, SyncOperation] = {}
        self._state: Dict[str, Any] = {}
        self._versions: Dict[str, int] = {}
        
        # Sync settings
        self._default_strategy = SyncStrategy.BIDIRECTIONAL
        self._conflict_resolution = "last_write_wins"
        
        # Statistics
        self._stats = {
            "syncs_initiated": 0,
            "syncs_completed": 0,
            "syncs_failed": 0,
            "conflicts_resolved": 0,
        }
    
    def sync(
        self,
        target_node: str,
        sync_type: SyncType = SyncType.STATE,
        strategy: Optional[SyncStrategy] = None,
    ) -> SyncOperation:
        """Initiate synchronization with target node."""
        strategy = strategy or self._default_strategy
        
        operation = SyncOperation(
            id=f"SYNC-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            sync_type=sync_type,
            source=self._node_id,
            target=target_node,
            strategy=strategy,
            status=SyncStatus.IN_PROGRESS,
        )
        
        self._operations[operation.id] = operation
        self._stats["syncs_initiated"] += 1
        
        # Simulate sync completion
        operation.status = SyncStatus.COMPLETED
        operation.completed_at = datetime.now()
        self._stats["syncs_completed"] += 1
        
        return operation
    
    def sync_state(
        self,
        target_node: str,
        keys: Optional[List[str]] = None,
    ) -> SyncOperation:
        """Sync state with target node."""
        return self.sync(target_node, SyncType.STATE)
    
    def sync_memory(
        self,
        target_node: str,
    ) -> SyncOperation:
        """Sync memory with target node."""
        return self.sync(target_node, SyncType.MEMORY)
    
    def sync_policy(
        self,
        target_node: str,
    ) -> SyncOperation:
        """Sync policies with target node."""
        return self.sync(target_node, SyncType.POLICY)
    
    def merge_state(
        self,
        remote_state: Dict[str, Any],
        remote_versions: Dict[str, int],
    ) -> Dict[str, Any]:
        """Merge remote state into local state."""
        merged = {}
        conflicts = []
        
        all_keys = set(self._state.keys()) | set(remote_state.keys())
        
        for key in all_keys:
            local_val = self._state.get(key)
            remote_val = remote_state.get(key)
            local_ver = self._versions.get(key, 0)
            remote_ver = remote_versions.get(key, 0)
            
            if local_val == remote_val:
                merged[key] = local_val
            elif remote_ver > local_ver:
                merged[key] = remote_val
                self._versions[key] = remote_ver
            elif local_ver > remote_ver:
                merged[key] = local_val
            else:
                # Conflict - use resolution strategy
                if self._conflict_resolution == "last_write_wins":
                    merged[key] = remote_val
                else:
                    merged[key] = local_val
                conflicts.append(key)
        
        self._state = merged
        self._stats["conflicts_resolved"] += len(conflicts)
        
        return {
            "merged_keys": len(merged),
            "conflicts": conflicts,
        }
    
    def set_state(
        self,
        key: str,
        value: Any,
    ) -> Dict[str, Any]:
        """Set local state value."""
        self._state[key] = value
        self._versions[key] = self._versions.get(key, 0) + 1
        
        return {
            "key": key,
            "version": self._versions[key],
        }
    
    def get_state(
        self,
        key: Optional[str] = None,
    ) -> Any:
        """Get local state."""
        if key:
            return self._state.get(key)
        return self._state.copy()
    
    def get_version(self, key: str) -> int:
        """Get version for key."""
        return self._versions.get(key, 0)
    
    def get_sync_diff(
        self,
        remote_versions: Dict[str, int],
    ) -> Dict[str, Any]:
        """Get diff between local and remote versions."""
        local_newer = []
        remote_newer = []
        
        all_keys = set(self._versions.keys()) | set(remote_versions.keys())
        
        for key in all_keys:
            local_ver = self._versions.get(key, 0)
            remote_ver = remote_versions.get(key, 0)
            
            if local_ver > remote_ver:
                local_newer.append(key)
            elif remote_ver > local_ver:
                remote_newer.append(key)
        
        return {
            "local_newer": local_newer,
            "remote_newer": remote_newer,
            "in_sync": len(local_newer) == 0 and len(remote_newer) == 0,
        }
    
    def get_operation(
        self,
        operation_id: str,
    ) -> Optional[SyncOperation]:
        """Get sync operation by ID."""
        return self._operations.get(operation_id)
    
    def get_pending_syncs(self) -> List[SyncOperation]:
        """Get pending sync operations."""
        return [
            op for op in self._operations.values()
            if op.status in (SyncStatus.PENDING, SyncStatus.IN_PROGRESS)
        ]
    
    def set_conflict_resolution(self, strategy: str) -> None:
        """Set conflict resolution strategy."""
        self._conflict_resolution = strategy
    
    def get_stats(self) -> Dict[str, Any]:
        """Get synchronization statistics."""
        return {
            "node_id": self._node_id,
            "state_keys": len(self._state),
            "operations": len(self._operations),
            **self._stats,
        }
