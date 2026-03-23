"""
Swarm Memory — tracks agent performance across runs for adaptive selection.

Stores: task_history, agent success rates, latency, accuracy signals.
Optionally persists to a JSON file.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional


class SwarmMemory:
    """Lightweight in-process memory for swarm performance tracking."""

    def __init__(self, persist_path: Optional[str] = None) -> None:
        self._path = Path(persist_path) if persist_path else None
        self._data: Dict[str, Any] = {
            "swarm_count": 0,
            "agents": {},       # agent_name → {success, failure, total_latency_ms, runs}
            "task_history": [],
        }
        if self._path and self._path.exists():
            self._load()

    def record_swarm(
        self,
        query: str,
        trace: List[Dict[str, Any]],
        success: bool,
    ) -> None:
        """Record the outcome of a swarm run."""
        self._data["swarm_count"] += 1
        timestamp = time.time()

        for entry in trace:
            name = entry.get("agent_name", "unknown")
            status = entry.get("status", "failed")
            latency = entry.get("latency_ms", 0.0)

            if name not in self._data["agents"]:
                self._data["agents"][name] = {
                    "success": 0, "failure": 0,
                    "total_latency_ms": 0.0, "runs": 0,
                }

            rec = self._data["agents"][name]
            rec["runs"] += 1
            rec["total_latency_ms"] += latency
            if status == "done":
                rec["success"] += 1
            else:
                rec["failure"] += 1

        self._data["task_history"].append({
            "query": query[:100],
            "timestamp": timestamp,
            "success": success,
            "agents_used": [e.get("agent_name") for e in trace],
        })

        # Keep last 50 tasks only
        self._data["task_history"] = self._data["task_history"][-50:]

        if self._path:
            self._save()

    def get_agent_stats(self, agent_name: str) -> Dict[str, Any]:
        rec = self._data["agents"].get(agent_name, {})
        if not rec or rec.get("runs", 0) == 0:
            return {"success_rate": None, "avg_latency_ms": None, "runs": 0}
        return {
            "success_rate": round(rec["success"] / rec["runs"], 3),
            "avg_latency_ms": round(rec["total_latency_ms"] / rec["runs"], 1),
            "runs": rec["runs"],
        }

    def top_agents(self, n: int = 5) -> List[str]:
        """Return top-n agent names by success rate (min 2 runs)."""
        eligible = {
            name: rec
            for name, rec in self._data["agents"].items()
            if rec.get("runs", 0) >= 2
        }
        ranked = sorted(
            eligible,
            key=lambda n: eligible[n]["success"] / max(1, eligible[n]["runs"]),
            reverse=True,
        )
        return ranked[:n]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "swarm_count": self._data["swarm_count"],
            "top_agents": self.top_agents(),
            "agent_count": len(self._data["agents"]),
        }

    def _save(self) -> None:
        if self._path:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")

    def _load(self) -> None:
        if self._path and self._path.exists():
            try:
                self._data = json.loads(self._path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
