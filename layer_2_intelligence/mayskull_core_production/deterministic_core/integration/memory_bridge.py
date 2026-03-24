# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Memory Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
import copy


@dataclass
class MemorySnapshot:
    """Snapshot of memory state."""
    snapshot_id: str
    memory_id: str
    captured_at: datetime
    content: Dict[str, Any]
    metadata: Dict[str, Any]


@dataclass
class MemoryDiff:
    """Difference between memory states."""
    diff_id: str
    from_snapshot: str
    to_snapshot: str
    added: Dict[str, Any]
    removed: Dict[str, Any]
    modified: Dict[str, Any]


class MemoryBridge:
    """
    Bridge for memory system integration.
    
    Provides:
    - Memory state capture
    - Memory diffing
    - Memory replay
    """
    
    def __init__(self):
        self._memories: Dict[str, Any] = {}
        self._snapshots: Dict[str, List[MemorySnapshot]] = {}
        self._operations: List[Dict[str, Any]] = []
    
    def register_memory(
        self,
        memory_id: str,
        memory_instance: Any,
    ) -> None:
        """Register a memory instance."""
        self._memories[memory_id] = memory_instance
        self._snapshots[memory_id] = []
    
    def unregister_memory(self, memory_id: str) -> bool:
        """Unregister a memory instance."""
        if memory_id in self._memories:
            del self._memories[memory_id]
            return True
        return False
    
    def capture(self, memory_id: str) -> Optional[MemorySnapshot]:
        """Capture memory state."""
        if memory_id not in self._memories:
            return None
        
        memory = self._memories[memory_id]
        
        # Get content
        content = {}
        metadata = {}
        
        if hasattr(memory, "get_all"):
            content = memory.get_all()
        elif hasattr(memory, "items"):
            content = dict(memory.items())
        elif isinstance(memory, dict):
            content = copy.deepcopy(memory)
        
        if hasattr(memory, "get_metadata"):
            metadata = memory.get_metadata()
        
        snapshot = MemorySnapshot(
            snapshot_id=str(uuid.uuid4()),
            memory_id=memory_id,
            captured_at=datetime.now(),
            content=copy.deepcopy(content),
            metadata=metadata,
        )
        
        self._snapshots[memory_id].append(snapshot)
        return snapshot
    
    def restore(
        self,
        memory_id: str,
        snapshot_id: str,
    ) -> bool:
        """Restore memory from snapshot."""
        if memory_id not in self._memories:
            return False
        
        # Find snapshot
        snapshot = None
        for s in self._snapshots.get(memory_id, []):
            if s.snapshot_id == snapshot_id:
                snapshot = s
                break
        
        if not snapshot:
            return False
        
        memory = self._memories[memory_id]
        
        # Restore content
        if hasattr(memory, "clear"):
            memory.clear()
        if hasattr(memory, "update"):
            memory.update(copy.deepcopy(snapshot.content))
        elif isinstance(memory, dict):
            memory.clear()
            memory.update(copy.deepcopy(snapshot.content))
        
        return True
    
    def diff(
        self,
        memory_id: str,
        snapshot_id_1: str,
        snapshot_id_2: str,
    ) -> Optional[MemoryDiff]:
        """Compute diff between snapshots."""
        snapshots = self._snapshots.get(memory_id, [])
        
        s1 = None
        s2 = None
        for s in snapshots:
            if s.snapshot_id == snapshot_id_1:
                s1 = s
            if s.snapshot_id == snapshot_id_2:
                s2 = s
        
        if not s1 or not s2:
            return None
        
        added = {}
        removed = {}
        modified = {}
        
        keys1 = set(s1.content.keys())
        keys2 = set(s2.content.keys())
        
        for key in keys2 - keys1:
            added[key] = s2.content[key]
        
        for key in keys1 - keys2:
            removed[key] = s1.content[key]
        
        for key in keys1 & keys2:
            if s1.content[key] != s2.content[key]:
                modified[key] = {
                    "before": s1.content[key],
                    "after": s2.content[key],
                }
        
        return MemoryDiff(
            diff_id=str(uuid.uuid4()),
            from_snapshot=snapshot_id_1,
            to_snapshot=snapshot_id_2,
            added=added,
            removed=removed,
            modified=modified,
        )
    
    def log_operation(
        self,
        memory_id: str,
        operation: str,
        key: Optional[str] = None,
        value: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Log a memory operation."""
        entry = {
            "operation_id": str(uuid.uuid4()),
            "memory_id": memory_id,
            "operation": operation,
            "key": key,
            "value": value,
            "timestamp": datetime.now().isoformat(),
        }
        
        self._operations.append(entry)
        return entry
    
    def get_operations(
        self,
        memory_id: Optional[str] = None,
        operation: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get operation log."""
        ops = self._operations
        
        if memory_id:
            ops = [o for o in ops if o["memory_id"] == memory_id]
        if operation:
            ops = [o for o in ops if o["operation"] == operation]
        
        return ops[-limit:]
    
    def replay_operations(
        self,
        memory_id: str,
        operations: List[Dict[str, Any]],
    ) -> int:
        """Replay operations on a memory."""
        if memory_id not in self._memories:
            return 0
        
        memory = self._memories[memory_id]
        count = 0
        
        for op in operations:
            try:
                if op["operation"] == "set":
                    if hasattr(memory, "__setitem__"):
                        memory[op["key"]] = op["value"]
                        count += 1
                elif op["operation"] == "delete":
                    if hasattr(memory, "__delitem__") and op["key"] in memory:
                        del memory[op["key"]]
                        count += 1
            except Exception:
                pass
        
        return count
    
    def get_snapshots(
        self,
        memory_id: str,
        limit: int = 50,
    ) -> List[MemorySnapshot]:
        """Get snapshots for a memory."""
        return self._snapshots.get(memory_id, [])[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        return {
            "registered_memories": len(self._memories),
            "total_snapshots": sum(len(s) for s in self._snapshots.values()),
            "total_operations": len(self._operations),
        }
