# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Runtime Capture
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
import hashlib
import sys
import os


@dataclass
class RuntimeSnapshot:
    """Snapshot of runtime state."""
    snapshot_id: str
    captured_at: datetime
    process_id: int
    memory_info: Dict[str, Any]
    cpu_info: Dict[str, Any]
    timing_info: Dict[str, Any]
    hash: str


class RuntimeCapture:
    """
    Captures runtime information for reproducibility.
    
    Captures:
    - Process info
    - Memory state
    - CPU info
    - Timing info
    """
    
    def __init__(self):
        self._snapshots: Dict[str, RuntimeSnapshot] = {}
        self._start_time = datetime.now()
    
    def capture(self) -> RuntimeSnapshot:
        """Capture current runtime state."""
        # Get memory info
        memory_info = self._get_memory_info()
        
        # Get CPU info
        cpu_info = self._get_cpu_info()
        
        # Get timing info
        timing_info = {
            "capture_time": datetime.now().isoformat(),
            "uptime_seconds": (datetime.now() - self._start_time).total_seconds(),
        }
        
        # Compute hash
        hash_data = {
            "process_id": os.getpid(),
            "python_version": sys.version,
            "platform": sys.platform,
        }
        hash_str = hashlib.sha256(
            str(sorted(hash_data.items())).encode()
        ).hexdigest()
        
        snapshot = RuntimeSnapshot(
            snapshot_id=str(uuid.uuid4()),
            captured_at=datetime.now(),
            process_id=os.getpid(),
            memory_info=memory_info,
            cpu_info=cpu_info,
            timing_info=timing_info,
            hash=hash_str,
        )
        
        self._snapshots[snapshot.snapshot_id] = snapshot
        return snapshot
    
    def _get_memory_info(self) -> Dict[str, Any]:
        """Get memory information."""
        info = {
            "python_allocator": "default",
        }
        
        # Try to get more detailed info
        try:
            import resource
            rusage = resource.getrusage(resource.RUSAGE_SELF)
            info.update({
                "max_rss_kb": rusage.ru_maxrss,
                "shared_mem_kb": rusage.ru_ixrss,
                "unshared_data_kb": rusage.ru_idrss,
            })
        except (ImportError, AttributeError):
            pass
        
        # Get Python memory info
        try:
            import gc
            info["gc_stats"] = {
                "collections": gc.get_count(),
                "thresholds": gc.get_threshold(),
            }
        except Exception:
            pass
        
        return info
    
    def _get_cpu_info(self) -> Dict[str, Any]:
        """Get CPU information."""
        info = {
            "python_version": sys.version,
            "platform": sys.platform,
        }
        
        # Get CPU count
        try:
            info["cpu_count"] = os.cpu_count()
        except Exception:
            pass
        
        return info
    
    def compare(
        self,
        snapshot1: RuntimeSnapshot,
        snapshot2: RuntimeSnapshot,
    ) -> Dict[str, Any]:
        """Compare two runtime snapshots."""
        differences = {}
        
        # Compare process IDs
        if snapshot1.process_id != snapshot2.process_id:
            differences["process_id"] = {
                "snapshot1": snapshot1.process_id,
                "snapshot2": snapshot2.process_id,
            }
        
        # Compare memory info
        mem_diff = self._compare_dicts(
            snapshot1.memory_info,
            snapshot2.memory_info,
        )
        if mem_diff:
            differences["memory"] = mem_diff
        
        # Compare CPU info
        cpu_diff = self._compare_dicts(
            snapshot1.cpu_info,
            snapshot2.cpu_info,
        )
        if cpu_diff:
            differences["cpu"] = cpu_diff
        
        return differences
    
    def _compare_dicts(
        self,
        d1: Dict[str, Any],
        d2: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Compare two dictionaries."""
        diff = {}
        all_keys = set(d1.keys()) | set(d2.keys())
        
        for key in all_keys:
            if key not in d1:
                diff[key] = {"added": d2[key]}
            elif key not in d2:
                diff[key] = {"removed": d1[key]}
            elif d1[key] != d2[key]:
                diff[key] = {"before": d1[key], "after": d2[key]}
        
        return diff
    
    def get_snapshot(self, snapshot_id: str) -> Optional[RuntimeSnapshot]:
        """Get a snapshot by ID."""
        return self._snapshots.get(snapshot_id)
    
    def get_uptime(self) -> float:
        """Get capture uptime in seconds."""
        return (datetime.now() - self._start_time).total_seconds()
    
    def export_snapshot(self, snapshot: RuntimeSnapshot) -> Dict[str, Any]:
        """Export snapshot to dictionary."""
        return {
            "snapshot_id": snapshot.snapshot_id,
            "captured_at": snapshot.captured_at.isoformat(),
            "process_id": snapshot.process_id,
            "memory_info": snapshot.memory_info,
            "cpu_info": snapshot.cpu_info,
            "timing_info": snapshot.timing_info,
            "hash": snapshot.hash,
        }
    
    def import_snapshot(self, data: Dict[str, Any]) -> RuntimeSnapshot:
        """Import snapshot from dictionary."""
        snapshot = RuntimeSnapshot(
            snapshot_id=data["snapshot_id"],
            captured_at=datetime.fromisoformat(data["captured_at"]),
            process_id=data["process_id"],
            memory_info=data["memory_info"],
            cpu_info=data["cpu_info"],
            timing_info=data["timing_info"],
            hash=data["hash"],
        )
        self._snapshots[snapshot.snapshot_id] = snapshot
        return snapshot
    
    def get_stats(self) -> Dict[str, Any]:
        """Get capture statistics."""
        return {
            "total_snapshots": len(self._snapshots),
            "uptime_seconds": self.get_uptime(),
            "process_id": os.getpid(),
        }
