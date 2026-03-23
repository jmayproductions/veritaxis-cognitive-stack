# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Snapshot Store
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class StoredSnapshot:
    """Stored snapshot record."""
    snapshot_id: str
    execution_id: str
    hash: str
    created_at: datetime
    size_bytes: int
    compressed: bool = False
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class SnapshotStore:
    """
    Persistent storage for snapshots.
    
    Provides:
    - Content-addressable storage
    - Hash-based retrieval
    - Compression support
    - Chain tracking
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        self._storage_path = Path(storage_path) if storage_path else None
        self._snapshots: Dict[str, StoredSnapshot] = {}
        self._hash_index: Dict[str, str] = {}  # hash -> snapshot_id
        self._execution_index: Dict[str, List[str]] = {}  # execution_id -> [snapshot_ids]
        
        if self._storage_path:
            self._load_from_disk()
    
    def _load_from_disk(self) -> None:
        """Load snapshots from disk."""
        if not self._storage_path or not self._storage_path.exists():
            return
        
        index_file = self._storage_path / "snapshot_index.json"
        if not index_file.exists():
            return
        
        try:
            with open(index_file) as f:
                index_data = json.load(f)
            
            for snapshot_id in index_data.get("snapshots", []):
                snap_file = self._storage_path / f"{snapshot_id}.json"
                if snap_file.exists():
                    with open(snap_file) as f:
                        snap_data = json.load(f)
                    
                    snapshot = StoredSnapshot(
                        snapshot_id=snap_data["snapshot_id"],
                        execution_id=snap_data["execution_id"],
                        hash=snap_data["hash"],
                        created_at=datetime.fromisoformat(snap_data["created_at"]),
                        size_bytes=snap_data.get("size_bytes", 0),
                        compressed=snap_data.get("compressed", False),
                        data=snap_data.get("data", {}),
                        metadata=snap_data.get("metadata", {}),
                    )
                    
                    self._add_to_indices(snapshot)
        except Exception:
            pass
    
    def _save_to_disk(self) -> None:
        """Save snapshots to disk."""
        if not self._storage_path:
            return
        
        self._storage_path.mkdir(parents=True, exist_ok=True)
        
        # Save index
        index_data = {"snapshots": list(self._snapshots.keys())}
        with open(self._storage_path / "snapshot_index.json", "w") as f:
            json.dump(index_data, f, indent=2)
        
        # Save individual snapshots
        for snapshot_id, snapshot in self._snapshots.items():
            snap_data = {
                "snapshot_id": snapshot.snapshot_id,
                "execution_id": snapshot.execution_id,
                "hash": snapshot.hash,
                "created_at": snapshot.created_at.isoformat(),
                "size_bytes": snapshot.size_bytes,
                "compressed": snapshot.compressed,
                "data": snapshot.data,
                "metadata": snapshot.metadata,
            }
            with open(self._storage_path / f"{snapshot_id}.json", "w") as f:
                json.dump(snap_data, f, indent=2, default=str)
    
    def _add_to_indices(self, snapshot: StoredSnapshot) -> None:
        """Add snapshot to indices."""
        self._snapshots[snapshot.snapshot_id] = snapshot
        self._hash_index[snapshot.hash] = snapshot.snapshot_id
        
        if snapshot.execution_id not in self._execution_index:
            self._execution_index[snapshot.execution_id] = []
        self._execution_index[snapshot.execution_id].append(snapshot.snapshot_id)
    
    def store(
        self,
        snapshot_id: str,
        execution_id: str,
        data: Dict[str, Any],
        data_hash: str,
        compressed: bool = False,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> StoredSnapshot:
        """Store a snapshot."""
        size_bytes = len(json.dumps(data, default=str).encode())
        
        snapshot = StoredSnapshot(
            snapshot_id=snapshot_id,
            execution_id=execution_id,
            hash=data_hash,
            created_at=datetime.now(),
            size_bytes=size_bytes,
            compressed=compressed,
            data=data,
            metadata=metadata or {},
        )
        
        self._add_to_indices(snapshot)
        
        if self._storage_path:
            self._save_to_disk()
        
        return snapshot
    
    def get(self, snapshot_id: str) -> Optional[StoredSnapshot]:
        """Get snapshot by ID."""
        return self._snapshots.get(snapshot_id)
    
    def get_by_hash(self, data_hash: str) -> Optional[StoredSnapshot]:
        """Get snapshot by hash."""
        snapshot_id = self._hash_index.get(data_hash)
        if snapshot_id:
            return self._snapshots.get(snapshot_id)
        return None
    
    def get_by_execution(self, execution_id: str) -> List[StoredSnapshot]:
        """Get all snapshots for an execution."""
        snapshot_ids = self._execution_index.get(execution_id, [])
        return [
            self._snapshots[sid]
            for sid in snapshot_ids
            if sid in self._snapshots
        ]
    
    def get_latest_for_execution(self, execution_id: str) -> Optional[StoredSnapshot]:
        """Get latest snapshot for an execution."""
        snapshots = self.get_by_execution(execution_id)
        if snapshots:
            return max(snapshots, key=lambda s: s.created_at)
        return None
    
    def exists(self, snapshot_id: str) -> bool:
        """Check if snapshot exists."""
        return snapshot_id in self._snapshots
    
    def exists_hash(self, data_hash: str) -> bool:
        """Check if hash exists."""
        return data_hash in self._hash_index
    
    def delete(self, snapshot_id: str) -> bool:
        """Delete a snapshot."""
        if snapshot_id not in self._snapshots:
            return False
        
        snapshot = self._snapshots[snapshot_id]
        
        # Remove from indices
        if snapshot.hash in self._hash_index:
            del self._hash_index[snapshot.hash]
        
        if snapshot.execution_id in self._execution_index:
            self._execution_index[snapshot.execution_id] = [
                sid for sid in self._execution_index[snapshot.execution_id]
                if sid != snapshot_id
            ]
        
        del self._snapshots[snapshot_id]
        
        if self._storage_path:
            snap_file = self._storage_path / f"{snapshot_id}.json"
            if snap_file.exists():
                snap_file.unlink()
            self._save_to_disk()
        
        return True
    
    def list_all(self, limit: int = 100) -> List[StoredSnapshot]:
        """List all snapshots."""
        snapshots = sorted(
            self._snapshots.values(),
            key=lambda s: s.created_at,
            reverse=True,
        )
        return snapshots[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get store statistics."""
        total_size = sum(s.size_bytes for s in self._snapshots.values())
        compressed_count = sum(1 for s in self._snapshots.values() if s.compressed)
        
        return {
            "total_snapshots": len(self._snapshots),
            "total_size_bytes": total_size,
            "compressed_count": compressed_count,
            "executions_tracked": len(self._execution_index),
            "persistent": self._storage_path is not None,
        }
    
    def clear(self) -> None:
        """Clear all snapshots."""
        self._snapshots.clear()
        self._hash_index.clear()
        self._execution_index.clear()
        
        if self._storage_path:
            self._save_to_disk()
