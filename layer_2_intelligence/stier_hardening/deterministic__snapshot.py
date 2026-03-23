# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - State Snapshot
# ═══════════════════════════════════════════════════════════════════════════════
# Point-in-time state capture for recovery and debugging.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import gzip
import hashlib
import json
import pickle
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, ClassVar, Dict, List, Optional, Set, Type, TypeVar

from ...core import BaseModule, Result, Ok, Err, CoreException


T = TypeVar('T')


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class StateSnapshot:
    """
    A point-in-time capture of system state.
    
    Captures:
    - Memory contents
    - Agent states
    - Pipeline states
    - Custom state data
    """
    id: str
    created_at: datetime
    run_id: Optional[str] = None
    sequence_number: int = 0
    
    # State components
    memory_state: Dict[str, Any] = field(default_factory=dict)
    agent_state: Dict[str, Any] = field(default_factory=dict)
    pipeline_state: Dict[str, Any] = field(default_factory=dict)
    custom_state: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    checksum: Optional[str] = None
    parent_snapshot_id: Optional[str] = None
    
    def compute_checksum(self) -> str:
        """Compute a checksum of the snapshot contents."""
        content = json.dumps({
            "memory_state": self.memory_state,
            "agent_state": self.agent_state,
            "pipeline_state": self.pipeline_state,
            "custom_state": self.custom_state,
        }, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "run_id": self.run_id,
            "sequence_number": self.sequence_number,
            "memory_state": self.memory_state,
            "agent_state": self.agent_state,
            "pipeline_state": self.pipeline_state,
            "custom_state": self.custom_state,
            "metadata": self.metadata,
            "checksum": self.checksum,
            "parent_snapshot_id": self.parent_snapshot_id,
        }
    
    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> 'StateSnapshot':
        """Create from dictionary."""
        return cls(
            id=d["id"],
            created_at=datetime.fromisoformat(d["created_at"]),
            run_id=d.get("run_id"),
            sequence_number=d.get("sequence_number", 0),
            memory_state=d.get("memory_state", {}),
            agent_state=d.get("agent_state", {}),
            pipeline_state=d.get("pipeline_state", {}),
            custom_state=d.get("custom_state", {}),
            metadata=d.get("metadata", {}),
            checksum=d.get("checksum"),
            parent_snapshot_id=d.get("parent_snapshot_id"),
        )
    
    @classmethod
    def create(
        cls,
        run_id: Optional[str] = None,
        sequence_number: int = 0,
        **kwargs,
    ) -> 'StateSnapshot':
        """Create a new snapshot."""
        snapshot = cls(
            id=f"snap-{uuid.uuid4().hex[:16]}",
            created_at=datetime.utcnow(),
            run_id=run_id,
            sequence_number=sequence_number,
            **kwargs,
        )
        snapshot.checksum = snapshot.compute_checksum()
        return snapshot


# ═══════════════════════════════════════════════════════════════════════════════
# SNAPSHOT STORE
# ═══════════════════════════════════════════════════════════════════════════════

class SnapshotStore(BaseModule):
    """
    Persistent storage for state snapshots.
    
    Features:
    - File-based storage
    - Compression support
    - Snapshot chains
    - Garbage collection
    
    Example:
        store = SnapshotStore(base_path=Path("snapshots"))
        
        async with store.lifecycle():
            # Save a snapshot
            snapshot = StateSnapshot.create(run_id="run-123")
            snapshot.memory_state = {"key": "value"}
            
            await store.save(snapshot)
            
            # Load later
            loaded = await store.load(snapshot.id)
    """
    
    MODULE_NAME: ClassVar[str] = "SnapshotStore"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"storage", "snapshots", "persistence"}
    
    def __init__(
        self,
        base_path: Optional[Path] = None,
        compress: bool = True,
        max_snapshots: int = 100,
        **kwargs,
    ):
        """
        Initialize the snapshot store.
        
        Args:
            base_path: Base directory for snapshots
            compress: Use compression
            max_snapshots: Maximum snapshots to retain
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._base_path = base_path or Path("snapshots")
        self._compress = compress
        self._max_snapshots = max_snapshots
        self._index: Dict[str, Path] = {}
    
    async def _on_initialize(self) -> None:
        """Initialize the store."""
        self._base_path.mkdir(parents=True, exist_ok=True)
        await self._rebuild_index()
    
    async def _rebuild_index(self) -> None:
        """Rebuild the snapshot index from disk."""
        self._index = {}
        
        pattern = "*.snap.gz" if self._compress else "*.snap"
        for path in self._base_path.glob(pattern):
            snapshot_id = path.stem.replace(".snap", "")
            self._index[snapshot_id] = path
    
    async def save(
        self,
        snapshot: StateSnapshot,
        overwrite: bool = False,
    ) -> Result[Path, Exception]:
        """
        Save a snapshot to disk.
        
        Args:
            snapshot: The snapshot to save
            overwrite: Allow overwriting existing
            
        Returns:
            Result containing the file path
        """
        try:
            # Compute checksum if not set
            if not snapshot.checksum:
                snapshot.checksum = snapshot.compute_checksum()
            
            # Build path
            ext = ".snap.gz" if self._compress else ".snap"
            path = self._base_path / f"{snapshot.id}{ext}"
            
            if path.exists() and not overwrite:
                return Err(CoreException(f"Snapshot {snapshot.id} already exists"))
            
            # Serialize
            data = json.dumps(snapshot.to_dict()).encode()
            
            if self._compress:
                data = gzip.compress(data)
            
            # Write
            path.write_bytes(data)
            
            self._index[snapshot.id] = path
            
            # Garbage collection
            await self._gc()
            
            return Ok(path)
            
        except Exception as e:
            return Err(e)
    
    async def load(self, snapshot_id: str) -> Result[StateSnapshot, Exception]:
        """
        Load a snapshot from disk.
        
        Args:
            snapshot_id: ID of the snapshot to load
            
        Returns:
            Result containing the snapshot
        """
        try:
            if snapshot_id not in self._index:
                return Err(CoreException(f"Snapshot {snapshot_id} not found"))
            
            path = self._index[snapshot_id]
            
            # Read
            data = path.read_bytes()
            
            if self._compress:
                data = gzip.decompress(data)
            
            # Deserialize
            d = json.loads(data.decode())
            snapshot = StateSnapshot.from_dict(d)
            
            # Verify checksum
            computed = snapshot.compute_checksum()
            if snapshot.checksum and computed != snapshot.checksum:
                return Err(CoreException(f"Checksum mismatch: {computed} != {snapshot.checksum}"))
            
            return Ok(snapshot)
            
        except Exception as e:
            return Err(e)
    
    async def delete(self, snapshot_id: str) -> Result[bool, Exception]:
        """Delete a snapshot."""
        try:
            if snapshot_id not in self._index:
                return Ok(False)
            
            path = self._index[snapshot_id]
            path.unlink()
            del self._index[snapshot_id]
            
            return Ok(True)
            
        except Exception as e:
            return Err(e)
    
    async def list_snapshots(
        self,
        run_id: Optional[str] = None,
    ) -> List[str]:
        """List snapshot IDs, optionally filtered by run."""
        if not run_id:
            return list(self._index.keys())
        
        # Need to load metadata to filter by run
        matching = []
        for snapshot_id in self._index:
            result = await self.load(snapshot_id)
            if result.is_ok() and result.value.run_id == run_id:
                matching.append(snapshot_id)
        
        return matching
    
    async def get_chain(self, snapshot_id: str) -> List[StateSnapshot]:
        """Get the chain of snapshots leading to this one."""
        chain = []
        current_id = snapshot_id
        
        while current_id:
            result = await self.load(current_id)
            if result.is_err():
                break
            
            snapshot = result.value
            chain.insert(0, snapshot)
            current_id = snapshot.parent_snapshot_id
        
        return chain
    
    async def _gc(self) -> int:
        """Garbage collect old snapshots."""
        if len(self._index) <= self._max_snapshots:
            return 0
        
        # Sort by creation time (from filename or load)
        # Simple: just delete oldest by sorted ID
        sorted_ids = sorted(self._index.keys())
        to_delete = sorted_ids[:len(self._index) - self._max_snapshots]
        
        deleted = 0
        for snapshot_id in to_delete:
            result = await self.delete(snapshot_id)
            if result.is_ok() and result.value:
                deleted += 1
        
        return deleted
    
    @property
    def snapshot_count(self) -> int:
        """Get number of stored snapshots."""
        return len(self._index)
