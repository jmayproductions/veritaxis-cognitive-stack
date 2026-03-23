"""
MIO Memory — Stage 7 (global cross-session memory).

Three layers:
  system_performance  — success_rate, avg_latency, domain_strength per system
  user_behavior       — preferred output formats, task frequency per user
  workflow_patterns   — best system chains keyed by chain string
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class MIOMemory:
    """Three-layer persistent memory for the Meta Intelligence Orchestrator."""

    def __init__(self, persist_path: Optional[str] = None) -> None:
        self._path = Path(persist_path) if persist_path else None
        self._data: Dict[str, Any] = {
            "system_performance": {},   # system_id → {successes, failures, latencies[], domains{}}
            "user_behavior":      {},   # user_id   → {tasks[], formats{}}
            "workflow_patterns":  {},   # "AME→ASC→AEE" → {score_sum, count, last_seen}
        }
        if self._path and self._path.exists():
            self._load()

    # ── System performance ─────────────────────────────────────────────────────

    def record_system(
        self,
        system_id: str,
        status: str,
        latency_ms: float,
        domain: str = "general",
    ) -> None:
        sp = self._data["system_performance"]
        if system_id not in sp:
            sp[system_id] = {"successes": 0, "failures": 0, "latencies": [], "domains": {}}
        rec = sp[system_id]
        if status == "done":
            rec["successes"] += 1
        else:
            rec["failures"] += 1
        rec["latencies"] = (rec["latencies"] + [latency_ms])[-50:]
        rec["domains"][domain] = rec["domains"].get(domain, 0) + 1

    def system_stats(self, system_id: str) -> Dict[str, Any]:
        rec       = self._data["system_performance"].get(system_id, {})
        latencies = rec.get("latencies", [])
        total     = rec.get("successes", 0) + rec.get("failures", 0)
        return {
            "success_rate":    round(rec.get("successes", 0) / max(total, 1), 4),
            "avg_latency_ms":  round(sum(latencies) / max(len(latencies), 1), 2),
            "total_runs":      total,
            "domain_strengths": rec.get("domains", {}),
        }

    def top_systems(self, n: int = 3) -> List[Tuple[str, float]]:
        """Return [(system_id, success_rate)] sorted descending."""
        return sorted(
            [(s, self.system_stats(s)["success_rate"])
             for s in self._data["system_performance"]],
            key=lambda x: x[1],
            reverse=True,
        )[:n]

    # ── User behavior ──────────────────────────────────────────────────────────

    def record_user_task(
        self,
        user_id: str,
        task_type: str,
        output_format: str = "structured",
    ) -> None:
        ub = self._data["user_behavior"]
        if user_id not in ub:
            ub[user_id] = {"tasks": [], "formats": {}}
        ub[user_id]["tasks"] = (ub[user_id]["tasks"] + [task_type])[-100:]
        ub[user_id]["formats"][output_format] = (
            ub[user_id]["formats"].get(output_format, 0) + 1
        )

    def preferred_format(self, user_id: str) -> str:
        formats = self._data["user_behavior"].get(user_id, {}).get("formats", {})
        return max(formats, key=formats.get) if formats else "structured"

    def common_tasks(self, user_id: str, n: int = 3) -> List[str]:
        tasks = self._data["user_behavior"].get(user_id, {}).get("tasks", [])
        if not tasks:
            return []
        from collections import Counter
        return [t for t, _ in Counter(tasks).most_common(n)]

    # ── Workflow patterns ──────────────────────────────────────────────────────

    def record_workflow(self, system_chain: List[str], score: float) -> None:
        key = "→".join(system_chain)
        wp  = self._data["workflow_patterns"]
        if key not in wp:
            wp[key] = {"score_sum": 0.0, "count": 0, "last_seen": 0.0}
        wp[key]["score_sum"]  += score
        wp[key]["count"]      += 1
        wp[key]["last_seen"]   = time.time()

    def best_workflow(self) -> Optional[List[str]]:
        wp = self._data["workflow_patterns"]
        if not wp:
            return None
        best_key = max(wp, key=lambda k: wp[k]["score_sum"] / max(wp[k]["count"], 1))
        return best_key.split("→")

    def workflow_score(self, chain: List[str]) -> Optional[float]:
        key = "→".join(chain)
        rec = self._data["workflow_patterns"].get(key)
        if not rec:
            return None
        return round(rec["score_sum"] / max(rec["count"], 1), 4)

    # ── Summary ───────────────────────────────────────────────────────────────

    def summary(self) -> Dict[str, Any]:
        return {
            "systems_tracked":   len(self._data["system_performance"]),
            "users_tracked":     len(self._data["user_behavior"]),
            "workflow_patterns": len(self._data["workflow_patterns"]),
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
