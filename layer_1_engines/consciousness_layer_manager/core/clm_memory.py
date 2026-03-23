"""
CLM Memory — three-layer persistent memory.

  mission_memory    — current goals, priorities, mission context
  execution_memory  — completed/failed tasks, timing, results
  strategic_memory  — what worked best (task→success correlations), long-term patterns
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class CLMMemory:
    """Three-layer persistent memory for the Consciousness Layer Manager."""

    def __init__(self, persist_path: Optional[str] = None) -> None:
        self._path = Path(persist_path) if persist_path else None
        self._data: Dict[str, Any] = {
            "mission_memory":   {},   # mission_id → {goals[], priorities{}, context{}}
            "execution_memory": {},   # task_id → {status, result, duration_ms, goal_id}
            "strategic_memory": {},   # "task_type::system" → {successes, failures, avg_duration}
        }
        if self._path and self._path.exists():
            self._load()

    # ── Mission memory ─────────────────────────────────────────────────────────

    def save_mission(
        self,
        mission_id: str,
        goals: List[Dict],
        context: Dict[str, Any] = None,
    ) -> None:
        self._data["mission_memory"][mission_id] = {
            "goals":    goals,
            "context":  context or {},
            "saved_at": time.time(),
        }

    def load_mission(self, mission_id: str) -> Optional[Dict[str, Any]]:
        return self._data["mission_memory"].get(mission_id)

    def all_missions(self) -> List[str]:
        return list(self._data["mission_memory"].keys())

    # ── Execution memory ───────────────────────────────────────────────────────

    def record_task(
        self,
        task_id: str,
        status: str,
        goal_id: str,
        duration_ms: float = 0.0,
        result: Dict = None,
    ) -> None:
        self._data["execution_memory"][task_id] = {
            "status":      status,
            "goal_id":     goal_id,
            "duration_ms": duration_ms,
            "result":      result or {},
            "recorded_at": time.time(),
        }

    def task_history(self, goal_id: str) -> List[Dict]:
        return [
            {"task_id": tid, **rec}
            for tid, rec in self._data["execution_memory"].items()
            if rec.get("goal_id") == goal_id
        ]

    def completed_count(self) -> int:
        return sum(
            1 for r in self._data["execution_memory"].values()
            if r.get("status") == "completed"
        )

    def failed_count(self) -> int:
        return sum(
            1 for r in self._data["execution_memory"].values()
            if r.get("status") == "failed"
        )

    # ── Strategic memory ───────────────────────────────────────────────────────

    def record_strategy(
        self,
        task_type: str,
        system_id: str,
        success: bool,
        duration_ms: float = 0.0,
    ) -> None:
        key = f"{task_type}::{system_id}"
        sm  = self._data["strategic_memory"]
        if key not in sm:
            sm[key] = {"successes": 0, "failures": 0, "durations": []}
        if success:
            sm[key]["successes"] += 1
        else:
            sm[key]["failures"] += 1
        sm[key]["durations"] = (sm[key]["durations"] + [duration_ms])[-20:]

    def best_system_for(self, task_type: str) -> Optional[str]:
        """Return the system with highest success rate for this task_type."""
        prefix = f"{task_type}::"
        candidates = {
            k[len(prefix):]: v
            for k, v in self._data["strategic_memory"].items()
            if k.startswith(prefix)
        }
        if not candidates:
            return None
        def _rate(rec):
            total = rec["successes"] + rec["failures"]
            return rec["successes"] / max(total, 1)
        return max(candidates, key=lambda s: _rate(candidates[s]))

    def top_patterns(self, n: int = 3) -> List[Tuple[str, float]]:
        """Return [(task_type::system, success_rate)] sorted desc."""
        results = []
        for key, rec in self._data["strategic_memory"].items():
            total = rec["successes"] + rec["failures"]
            rate  = round(rec["successes"] / max(total, 1), 4)
            results.append((key, rate))
        return sorted(results, key=lambda x: x[1], reverse=True)[:n]

    # ── Summary ───────────────────────────────────────────────────────────────

    def summary(self) -> Dict[str, Any]:
        return {
            "missions_stored":    len(self._data["mission_memory"]),
            "tasks_recorded":     len(self._data["execution_memory"]),
            "strategic_patterns": len(self._data["strategic_memory"]),
            "total_completed":    self.completed_count(),
            "total_failed":       self.failed_count(),
        }

    # ── Persistence ───────────────────────────────────────────────────────────

    def save(self) -> None:
        if self._path:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(
                json.dumps(self._data, indent=2), encoding="utf-8"
            )

    def _load(self) -> None:
        try:
            self._data = json.loads(
                self._path.read_text(encoding="utf-8")  # type: ignore[union-attr]
            )
        except (json.JSONDecodeError, OSError):
            pass
