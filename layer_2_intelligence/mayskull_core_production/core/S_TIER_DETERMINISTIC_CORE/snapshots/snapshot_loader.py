# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Snapshot Loader
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .snapshot_store import SnapshotStore, StoredSnapshot


@dataclass
class LoadResult:
    """Result of snapshot loading."""
    success: bool
    snapshot: Optional[StoredSnapshot]
    error: Optional[str] = None
    load_time_ms: float = 0.0


class SnapshotLoader:
    """
    Loads snapshots from various sources.
    
    Supports:
    - Store loading
    - File loading
    - Remote loading
    - Decompression
    """
    
    def __init__(self, store: Optional[SnapshotStore] = None):
        self._store = store or SnapshotStore()
        self._load_history: List[LoadResult] = []
    
    def load(self, snapshot_id: str) -> LoadResult:
        """Load a snapshot by ID."""
        import time
        start = time.time()
        
        try:
            snapshot = self._store.get(snapshot_id)
            load_time = (time.time() - start) * 1000
            
            if snapshot:
                result = LoadResult(
                    success=True,
                    snapshot=snapshot,
                    load_time_ms=load_time,
                )
            else:
                result = LoadResult(
                    success=False,
                    snapshot=None,
                    error=f"Snapshot {snapshot_id} not found",
                    load_time_ms=load_time,
                )
            
            self._load_history.append(result)
            return result
            
        except Exception as e:
            load_time = (time.time() - start) * 1000
            result = LoadResult(
                success=False,
                snapshot=None,
                error=str(e),
                load_time_ms=load_time,
            )
            self._load_history.append(result)
            return result
    
    def load_by_hash(self, data_hash: str) -> LoadResult:
        """Load a snapshot by hash."""
        import time
        start = time.time()
        
        try:
            snapshot = self._store.get_by_hash(data_hash)
            load_time = (time.time() - start) * 1000
            
            if snapshot:
                result = LoadResult(
                    success=True,
                    snapshot=snapshot,
                    load_time_ms=load_time,
                )
            else:
                result = LoadResult(
                    success=False,
                    snapshot=None,
                    error=f"Snapshot with hash {data_hash[:16]}... not found",
                    load_time_ms=load_time,
                )
            
            self._load_history.append(result)
            return result
            
        except Exception as e:
            load_time = (time.time() - start) * 1000
            result = LoadResult(
                success=False,
                snapshot=None,
                error=str(e),
                load_time_ms=load_time,
            )
            self._load_history.append(result)
            return result
    
    def load_from_file(self, file_path: str) -> LoadResult:
        """Load a snapshot from file."""
        import time
        import uuid
        start = time.time()
        
        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            with open(path) as f:
                data = json.load(f)
            
            snapshot = StoredSnapshot(
                snapshot_id=data.get("snapshot_id", str(uuid.uuid4())),
                execution_id=data.get("execution_id", ""),
                hash=data.get("hash", ""),
                created_at=datetime.fromisoformat(data.get("created_at", datetime.now().isoformat())),
                size_bytes=len(json.dumps(data).encode()),
                compressed=data.get("compressed", False),
                data=data.get("data", data),
                metadata=data.get("metadata", {}),
            )
            
            load_time = (time.time() - start) * 1000
            result = LoadResult(
                success=True,
                snapshot=snapshot,
                load_time_ms=load_time,
            )
            
            self._load_history.append(result)
            return result
            
        except Exception as e:
            load_time = (time.time() - start) * 1000
            result = LoadResult(
                success=False,
                snapshot=None,
                error=str(e),
                load_time_ms=load_time,
            )
            self._load_history.append(result)
            return result
    
    def load_latest_for_execution(self, execution_id: str) -> LoadResult:
        """Load latest snapshot for an execution."""
        import time
        start = time.time()
        
        try:
            snapshot = self._store.get_latest_for_execution(execution_id)
            load_time = (time.time() - start) * 1000
            
            if snapshot:
                result = LoadResult(
                    success=True,
                    snapshot=snapshot,
                    load_time_ms=load_time,
                )
            else:
                result = LoadResult(
                    success=False,
                    snapshot=None,
                    error=f"No snapshots found for execution {execution_id}",
                    load_time_ms=load_time,
                )
            
            self._load_history.append(result)
            return result
            
        except Exception as e:
            load_time = (time.time() - start) * 1000
            result = LoadResult(
                success=False,
                snapshot=None,
                error=str(e),
                load_time_ms=load_time,
            )
            self._load_history.append(result)
            return result
    
    def load_chain(self, execution_id: str) -> List[StoredSnapshot]:
        """Load all snapshots in an execution chain."""
        snapshots = self._store.get_by_execution(execution_id)
        return sorted(snapshots, key=lambda s: s.created_at)
    
    def get_load_history(self, limit: int = 100) -> List[LoadResult]:
        """Get load history."""
        return self._load_history[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get loader statistics."""
        if not self._load_history:
            return {"total_loads": 0}
        
        successful = sum(1 for r in self._load_history if r.success)
        avg_time = sum(r.load_time_ms for r in self._load_history) / len(self._load_history)
        
        return {
            "total_loads": len(self._load_history),
            "successful": successful,
            "failed": len(self._load_history) - successful,
            "success_rate": successful / len(self._load_history),
            "avg_load_time_ms": avg_time,
        }
