"""
Evolution Memory — Step 7.

Three persistent memory layers:
  agent_memory   — performance history per agent (score timeline)
  swarm_memory   — best DAG configs keyed by query fingerprint
  failure_memory — known bad (agent, failure_type) patterns with occurrence count

Optionally persists to JSON. In-memory by default.
"""
from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..models import FailureReport


class EvolutionMemory:
    """Three-layer evolution memory with optional JSON persistence."""

    def __init__(self, persist_path: Optional[str] = None) -> None:
        self._path = Path(persist_path) if persist_path else None
        self._data: Dict[str, Any] = {
            "agent_memory":   {},   # name → {scores:[], versions:[]}
            "swarm_memory":   {},   # query_fp → {dag_summary, score, timestamp}
            "failure_memory": {},   # "name::failure_type" → count
        }
        if self._path and self._path.exists():
            self._load()

    # ── Agent memory ──────────────────────────────────────────────────────────

    def record_agent(self, name: str, score: float, version: str = "1.0") -> None:
        am = self._data["agent_memory"]
        if name not in am:
            am[name] = {"scores": [], "versions": [], "best_score": 0.0}
        am[name]["scores"].append({"score": round(score, 4), "ts": time.time()})
        am[name]["versions"].append(version)
        am[name]["best_score"] = max(am[name]["best_score"], score)
        # Keep last 20 entries
        am[name]["scores"] = am[name]["scores"][-20:]

    def agent_trend(self, name: str) -> Optional[float]:
        """Positive = improving, negative = degrading, None = insufficient data."""
        history = self._data["agent_memory"].get(name, {}).get("scores", [])
        if len(history) < 2:
            return None
        recent = [h["score"] for h in history[-5:]]
        older  = [h["score"] for h in history[-10:-5]] or recent
        return round(sum(recent)/len(recent) - sum(older)/len(older), 4)

    def get_agent_stats(self, name: str) -> Dict[str, Any]:
        rec = self._data["agent_memory"].get(name, {})
        scores = [h["score"] for h in rec.get("scores", [])]
        if not scores:
            return {"runs": 0, "best": None, "avg": None, "trend": None}
        return {
            "runs":  len(scores),
            "best":  round(max(scores), 4),
            "avg":   round(sum(scores)/len(scores), 4),
            "trend": self.agent_trend(name),
        }

    # ── Swarm memory ──────────────────────────────────────────────────────────

    def record_swarm(
        self, query: str, agent_sequence: List[str], score: float
    ) -> None:
        fp  = self._fingerprint(query)
        rec = self._data["swarm_memory"]
        existing = rec.get(fp, {})
        if score >= existing.get("score", 0.0):
            rec[fp] = {
                "query_snippet": query[:80],
                "agent_sequence": agent_sequence,
                "score": round(score, 4),
                "timestamp": time.time(),
            }

    def best_swarm_config(self, query: str) -> Optional[List[str]]:
        """Return best known agent sequence for similar queries."""
        fp = self._fingerprint(query)
        rec = self._data["swarm_memory"].get(fp)
        return rec["agent_sequence"] if rec else None

    # ── Failure memory ────────────────────────────────────────────────────────

    def record_failures(self, reports: List[FailureReport]) -> None:
        fm = self._data["failure_memory"]
        for r in reports:
            for name in r.affected_agents:
                key = f"{name}::{r.failure_type.value}"
                fm[key] = fm.get(key, 0) + 1

    def known_bad_patterns(self, name: str) -> List[Tuple[str, int]]:
        """Return [(failure_type, count)] for an agent sorted by frequency."""
        prefix = f"{name}::"
        patterns = [
            (k[len(prefix):], v)
            for k, v in self._data["failure_memory"].items()
            if k.startswith(prefix)
        ]
        return sorted(patterns, key=lambda x: x[1], reverse=True)

    def is_chronic_failure(self, name: str, threshold: int = 3) -> bool:
        patterns = self.known_bad_patterns(name)
        return bool(patterns and patterns[0][1] >= threshold)

    # ── Bulk summary ──────────────────────────────────────────────────────────

    def summary(self) -> Dict[str, Any]:
        return {
            "agents_tracked":  len(self._data["agent_memory"]),
            "swarm_configs":   len(self._data["swarm_memory"]),
            "failure_patterns": len(self._data["failure_memory"]),
        }

    # ── Persistence ───────────────────────────────────────────────────────────

    def _fingerprint(self, query: str) -> str:
        import hashlib
        return hashlib.md5(query.lower().strip().encode()).hexdigest()[:12]

    def save(self) -> None:
        if self._path:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(
                json.dumps(self._data, indent=2), encoding="utf-8"
            )

    def _load(self) -> None:
        try:
            self._data = json.loads(self._path.read_text(encoding="utf-8"))  # type: ignore[union-attr]
        except (json.JSONDecodeError, OSError):
            pass
