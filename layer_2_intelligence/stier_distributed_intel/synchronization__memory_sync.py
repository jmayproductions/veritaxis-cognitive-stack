# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Memory Sync
# ═══════════════════════════════════════════════════════════════════════════════

"""
Memory synchronization.

Synchronizes memory across distributed stores.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class MemoryScope(Enum):
    """Memory synchronization scope."""
    LOCAL = "local"
    REGIONAL = "regional"
    GLOBAL = "global"


class MemoryPriority(Enum):
    """Memory sync priority."""
    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4


@dataclass
class MemoryEntry:
    """Memory entry."""
    id: str
    key: str
    value: Any
    scope: MemoryScope
    priority: MemoryPriority
    version: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class MemorySyncEvent:
    """Memory sync event."""
    id: str
    entry_id: str
    source: str
    targets: List[str]
    scope: MemoryScope
    status: str = "pending"
    timestamp: datetime = field(default_factory=datetime.now)


class MemorySync:
    """
    Memory synchronization engine.
    
    Synchronizes memory across stores.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._entries: Dict[str, MemoryEntry] = {}
        self._events: Dict[str, MemorySyncEvent] = {}
        
        # Scope mappings
        self._regional_peers: Set[str] = set()
        self._global_peers: Set[str] = set()
        
        # Statistics
        self._stats = {
            "memories_synced": 0,
            "entries_created": 0,
            "entries_updated": 0,
        }
    
    def store(
        self,
        key: str,
        value: Any,
        scope: MemoryScope = MemoryScope.LOCAL,
        priority: MemoryPriority = MemoryPriority.NORMAL,
    ) -> MemoryEntry:
        """Store memory entry."""
        # Check if exists
        existing = None
        for entry in self._entries.values():
            if entry.key == key:
                existing = entry
                break
        
        if existing:
            existing.value = value
            existing.version += 1
            existing.updated_at = datetime.now()
            self._stats["entries_updated"] += 1
            return existing
        
        entry_id = f"mem-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        entry = MemoryEntry(
            id=entry_id,
            key=key,
            value=value,
            scope=scope,
            priority=priority,
        )
        
        self._entries[entry_id] = entry
        self._stats["entries_created"] += 1
        
        return entry
    
    def retrieve(
        self,
        key: str,
    ) -> Optional[Any]:
        """Retrieve memory by key."""
        for entry in self._entries.values():
            if entry.key == key:
                return entry.value
        return None
    
    def sync(
        self,
        entry_id: str,
        targets: Optional[List[str]] = None,
    ) -> MemorySyncEvent:
        """Sync memory entry."""
        entry = self._entries.get(entry_id)
        
        if not entry:
            return MemorySyncEvent(
                id=f"msync-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                entry_id=entry_id,
                source=self._node_id,
                targets=[],
                scope=MemoryScope.LOCAL,
                status="failed",
            )
        
        # Determine targets based on scope
        if targets is None:
            if entry.scope == MemoryScope.LOCAL:
                targets = []
            elif entry.scope == MemoryScope.REGIONAL:
                targets = list(self._regional_peers)
            else:
                targets = list(self._global_peers)
        
        event = MemorySyncEvent(
            id=f"msync-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            entry_id=entry_id,
            source=self._node_id,
            targets=targets,
            scope=entry.scope,
            status="completed" if targets else "skipped",
        )
        
        self._events[event.id] = event
        
        if targets:
            self._stats["memories_synced"] += 1
        
        return event
    
    def receive(
        self,
        key: str,
        value: Any,
        version: int,
        source: str,
        scope: MemoryScope,
    ) -> Dict[str, Any]:
        """Receive synced memory."""
        # Check local version
        for entry in self._entries.values():
            if entry.key == key:
                if entry.version >= version:
                    return {"accepted": False, "reason": "local_newer"}
                
                entry.value = value
                entry.version = version
                entry.updated_at = datetime.now()
                return {"accepted": True, "action": "updated"}
        
        # Create new entry
        entry = self.store(key, value, scope)
        entry.version = version
        
        return {"accepted": True, "action": "created"}
    
    def add_regional_peer(
        self,
        peer_id: str,
    ) -> Dict[str, Any]:
        """Add regional peer."""
        self._regional_peers.add(peer_id)
        return {"added": True, "scope": "regional"}
    
    def add_global_peer(
        self,
        peer_id: str,
    ) -> Dict[str, Any]:
        """Add global peer."""
        self._global_peers.add(peer_id)
        return {"added": True, "scope": "global"}
    
    def sync_all(
        self,
        scope: Optional[MemoryScope] = None,
    ) -> Dict[str, Any]:
        """Sync all matching entries."""
        synced = 0
        
        for entry_id, entry in self._entries.items():
            if scope and entry.scope != scope:
                continue
            
            if entry.scope == MemoryScope.LOCAL:
                continue
            
            self.sync(entry_id)
            synced += 1
        
        return {"synced": synced}
    
    def get_entry(
        self,
        entry_id: str,
    ) -> Optional[MemoryEntry]:
        """Get memory entry."""
        return self._entries.get(entry_id)
    
    def list_entries(
        self,
        scope: Optional[MemoryScope] = None,
        priority: Optional[MemoryPriority] = None,
    ) -> List[MemoryEntry]:
        """List memory entries."""
        entries = list(self._entries.values())
        
        if scope:
            entries = [e for e in entries if e.scope == scope]
        
        if priority:
            entries = [e for e in entries if e.priority == priority]
        
        return entries
    
    def delete(
        self,
        key: str,
    ) -> Dict[str, Any]:
        """Delete memory entry."""
        for entry_id, entry in list(self._entries.items()):
            if entry.key == key:
                del self._entries[entry_id]
                return {"deleted": True, "entry_id": entry_id}
        
        return {"deleted": False, "reason": "not_found"}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get sync statistics."""
        return {
            "node_id": self._node_id,
            "total_entries": len(self._entries),
            "regional_peers": len(self._regional_peers),
            "global_peers": len(self._global_peers),
            **self._stats,
        }
