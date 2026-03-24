# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Replay Metrics
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid


@dataclass
class MetricSnapshot:
    """Snapshot of replay metrics."""
    snapshot_id: str
    timestamp: datetime
    total_replays: int = 0
    successful_replays: int = 0
    failed_replays: int = 0
    deterministic_replays: int = 0
    non_deterministic_replays: int = 0
    avg_replay_time_ms: float = 0.0
    total_steps_replayed: int = 0


@dataclass
class ReplayMetricEntry:
    """Single replay metric entry."""
    entry_id: str
    execution_id: str
    timestamp: datetime
    success: bool
    deterministic: bool
    replay_time_ms: float
    steps: int
    divergence_step: Optional[int] = None


class ReplayMetrics:
    """
    Tracks replay performance and accuracy metrics.
    
    Provides:
    - Success rates
    - Determinism tracking
    - Performance metrics
    - Trend analysis
    """
    
    def __init__(self):
        self._entries: List[ReplayMetricEntry] = []
        self._snapshots: List[MetricSnapshot] = []
    
    def record(
        self,
        execution_id: str,
        success: bool,
        deterministic: bool,
        replay_time_ms: float,
        steps: int,
        divergence_step: Optional[int] = None,
    ) -> ReplayMetricEntry:
        """Record a replay metric."""
        entry = ReplayMetricEntry(
            entry_id=str(uuid.uuid4()),
            execution_id=execution_id,
            timestamp=datetime.now(),
            success=success,
            deterministic=deterministic,
            replay_time_ms=replay_time_ms,
            steps=steps,
            divergence_step=divergence_step,
        )
        
        self._entries.append(entry)
        return entry
    
    def snapshot(self) -> MetricSnapshot:
        """Take a snapshot of current metrics."""
        total = len(self._entries)
        successful = sum(1 for e in self._entries if e.success)
        deterministic = sum(1 for e in self._entries if e.deterministic)
        total_time = sum(e.replay_time_ms for e in self._entries)
        total_steps = sum(e.steps for e in self._entries)
        
        snapshot = MetricSnapshot(
            snapshot_id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            total_replays=total,
            successful_replays=successful,
            failed_replays=total - successful,
            deterministic_replays=deterministic,
            non_deterministic_replays=total - deterministic,
            avg_replay_time_ms=total_time / total if total > 0 else 0.0,
            total_steps_replayed=total_steps,
        )
        
        self._snapshots.append(snapshot)
        return snapshot
    
    def get_success_rate(self) -> float:
        """Get overall success rate."""
        if not self._entries:
            return 0.0
        return sum(1 for e in self._entries if e.success) / len(self._entries)
    
    def get_determinism_rate(self) -> float:
        """Get overall determinism rate."""
        if not self._entries:
            return 0.0
        return sum(1 for e in self._entries if e.deterministic) / len(self._entries)
    
    def get_avg_replay_time(self) -> float:
        """Get average replay time."""
        if not self._entries:
            return 0.0
        return sum(e.replay_time_ms for e in self._entries) / len(self._entries)
    
    def get_metrics_for_execution(
        self,
        execution_id: str,
    ) -> List[ReplayMetricEntry]:
        """Get metrics for a specific execution."""
        return [e for e in self._entries if e.execution_id == execution_id]
    
    def get_recent_entries(self, limit: int = 100) -> List[ReplayMetricEntry]:
        """Get recent metric entries."""
        return self._entries[-limit:]
    
    def get_failed_replays(self) -> List[ReplayMetricEntry]:
        """Get failed replay entries."""
        return [e for e in self._entries if not e.success]
    
    def get_non_deterministic_replays(self) -> List[ReplayMetricEntry]:
        """Get non-deterministic replay entries."""
        return [e for e in self._entries if not e.deterministic]
    
    def get_summary(self) -> Dict[str, Any]:
        """Get metrics summary."""
        total = len(self._entries)
        
        if total == 0:
            return {"total_replays": 0}
        
        successful = sum(1 for e in self._entries if e.success)
        deterministic = sum(1 for e in self._entries if e.deterministic)
        total_time = sum(e.replay_time_ms for e in self._entries)
        total_steps = sum(e.steps for e in self._entries)
        
        return {
            "total_replays": total,
            "successful": successful,
            "failed": total - successful,
            "success_rate": successful / total,
            "deterministic": deterministic,
            "non_deterministic": total - deterministic,
            "determinism_rate": deterministic / total,
            "avg_replay_time_ms": total_time / total,
            "total_steps_replayed": total_steps,
            "avg_steps_per_replay": total_steps / total,
        }
    
    def get_trends(self, window_size: int = 10) -> Dict[str, List[float]]:
        """Get metric trends over time."""
        if len(self._entries) < window_size:
            return {}
        
        success_trend = []
        determinism_trend = []
        time_trend = []
        
        for i in range(len(self._entries) - window_size + 1):
            window = self._entries[i:i + window_size]
            
            success_rate = sum(1 for e in window if e.success) / window_size
            success_trend.append(success_rate)
            
            det_rate = sum(1 for e in window if e.deterministic) / window_size
            determinism_trend.append(det_rate)
            
            avg_time = sum(e.replay_time_ms for e in window) / window_size
            time_trend.append(avg_time)
        
        return {
            "success_rate": success_trend,
            "determinism_rate": determinism_trend,
            "avg_replay_time": time_trend,
        }
    
    def clear(self) -> None:
        """Clear all entries."""
        self._entries.clear()
        self._snapshots.clear()
