# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - State Sync
# ═══════════════════════════════════════════════════════════════════════════════

"""
State synchronization.

Synchronizes state across distributed nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class SyncStrategy(Enum):
    """Synchronization strategies."""
    FULL = "full"
    INCREMENTAL = "incremental"
    DELTA = "delta"
    CRDT = "crdt"


class SyncStatus(Enum):
    """Sync statuses."""
    SYNCED = "synced"
    SYNCING = "syncing"
    DIVERGED = "diverged"
    CONFLICTED = "conflicted"


@dataclass
class StateVersion:
    """State version."""
    version: int
    hash: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SyncOperation:
    """Sync operation."""
    id: str
    source: str
    target: str
    strategy: SyncStrategy
    status: SyncStatus
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    changes: int = 0


class StateSync:
    """
    State synchronization engine.
    
    Synchronizes state across nodes.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._state: Dict[str, Any] = {}
        self._versions: Dict[str, StateVersion] = {}
        self._operations: Dict[str, SyncOperation] = {}
        
        # Sync tracking
        self._peers: Set[str] = set()
        self._peer_versions: Dict[str, int] = {}
        self._current_version = 0
        
        # Statistics
        self._stats = {
            "syncs_initiated": 0,
            "syncs_completed": 0,
            "conflicts_resolved": 0,
        }
    
    def set_state(
        self,
        key: str,
        value: Any,
    ) -> StateVersion:
        """Set local state."""
        self._state[key] = value
        self._current_version += 1
        
        # Create version
        import hashlib
        hash_val = hashlib.sha256(str(value).encode()).hexdigest()[:16]
        
        version = StateVersion(
            version=self._current_version,
            hash=hash_val,
        )
        
        self._versions[key] = version
        
        return version
    
    def get_state(
        self,
        key: str,
    ) -> Optional[Any]:
        """Get local state."""
        return self._state.get(key)
    
    def get_version(
        self,
        key: str,
    ) -> Optional[StateVersion]:
        """Get state version."""
        return self._versions.get(key)
    
    def register_peer(
        self,
        peer_id: str,
    ) -> Dict[str, Any]:
        """Register sync peer."""
        self._peers.add(peer_id)
        self._peer_versions[peer_id] = 0
        
        return {"registered": True, "peer_id": peer_id}
    
    def initiate_sync(
        self,
        target: str,
        strategy: SyncStrategy = SyncStrategy.INCREMENTAL,
    ) -> SyncOperation:
        """Initiate sync with peer."""
        op = SyncOperation(
            id=f"sync-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            source=self._node_id,
            target=target,
            strategy=strategy,
            status=SyncStatus.SYNCING,
        )
        
        self._operations[op.id] = op
        self._stats["syncs_initiated"] += 1
        
        return op
    
    def receive_state(
        self,
        key: str,
        value: Any,
        version: int,
        source: str,
    ) -> Dict[str, Any]:
        """Receive state from peer."""
        local_version = self._versions.get(key)
        
        # Check for conflict
        if local_version and local_version.version >= version:
            # Conflict - local is newer or equal
            return {
                "accepted": False,
                "reason": "conflict",
                "local_version": local_version.version,
                "remote_version": version,
            }
        
        # Accept update
        self.set_state(key, value)
        self._peer_versions[source] = version
        
        return {"accepted": True, "key": key}
    
    def compute_delta(
        self,
        peer_version: int,
    ) -> Dict[str, Any]:
        """Compute delta since peer version."""
        changes = {}
        
        for key, version in self._versions.items():
            if version.version > peer_version:
                changes[key] = {
                    "value": self._state[key],
                    "version": version.version,
                }
        
        return changes
    
    def apply_delta(
        self,
        delta: Dict[str, Any],
        source: str,
    ) -> Dict[str, Any]:
        """Apply delta from peer."""
        applied = 0
        conflicts = 0
        
        for key, data in delta.items():
            result = self.receive_state(
                key,
                data["value"],
                data["version"],
                source,
            )
            
            if result.get("accepted"):
                applied += 1
            else:
                conflicts += 1
        
        if conflicts > 0:
            self._stats["conflicts_resolved"] += conflicts
        
        return {"applied": applied, "conflicts": conflicts}
    
    def complete_sync(
        self,
        operation_id: str,
        changes: int = 0,
    ) -> Dict[str, Any]:
        """Complete sync operation."""
        if operation_id not in self._operations:
            return {"completed": False, "reason": "not_found"}
        
        op = self._operations[operation_id]
        op.status = SyncStatus.SYNCED
        op.completed_at = datetime.now()
        op.changes = changes
        
        self._stats["syncs_completed"] += 1
        
        return {"completed": True, "operation_id": operation_id}
    
    def get_sync_status(
        self,
        peer_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get sync status."""
        if peer_id:
            peer_ver = self._peer_versions.get(peer_id, 0)
            return {
                "peer_id": peer_id,
                "peer_version": peer_ver,
                "local_version": self._current_version,
                "synced": peer_ver == self._current_version,
            }
        
        return {
            "local_version": self._current_version,
            "peers": len(self._peers),
            "synced_peers": len([
                p for p, v in self._peer_versions.items()
                if v == self._current_version
            ]),
        }
    
    def get_operation(
        self,
        operation_id: str,
    ) -> Optional[SyncOperation]:
        """Get sync operation."""
        return self._operations.get(operation_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get sync statistics."""
        return {
            "node_id": self._node_id,
            "current_version": self._current_version,
            "state_keys": len(self._state),
            "peers": len(self._peers),
            **self._stats,
        }
