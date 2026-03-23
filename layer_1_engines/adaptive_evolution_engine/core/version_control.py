"""
Version Control — Step 8.

Tracks agent versions with semantic versioning:
  patch  (x.y → x.y+1) — rule_adjustment, prompt_refinement
  minor  (x.y → x+1.0) — capability_expansion
  rollback supported

Format: agent_v1.0 → agent_v1.1 → agent_v2.0
"""
from __future__ import annotations

import copy
import time
from typing import Any, Dict, List, Optional

from ..models import AgentVersion, Mutation, MutationType


def _get(agent: Any, field: str, default: Any = None) -> Any:
    if isinstance(agent, dict):
        return agent.get(field, default)
    return getattr(agent, field, default)


class VersionControl:
    """Track, commit, and roll back agent versions."""

    def __init__(self) -> None:
        # agent_name → list of AgentVersion (oldest first)
        self._history: Dict[str, List[AgentVersion]] = {}

    def commit(
        self,
        agent: Any,
        score: float,
        mutations: List[Mutation],
    ) -> AgentVersion:
        """
        Commit a (possibly mutated) agent as a new version.

        Version bump rules:
          capability_expansion → minor bump (1.0 → 2.0)
          everything else      → patch bump (1.0 → 1.1)
        """
        name = _get(agent, "agent_name", "unknown")
        history = self._history.setdefault(name, [])

        # Determine new version string
        if history:
            prev_ver = history[-1].version
            major, minor = self._parse_version(prev_ver)
            is_major = any(
                m.mutation_type == MutationType.CAPABILITY_EXPANSION
                for m in mutations
                if m.agent_name == name
            )
            if is_major:
                new_ver = f"{major + 1}.0"
            else:
                new_ver = f"{major}.{minor + 1}"
        else:
            new_ver = "1.0"

        mutation_labels = [
            f"{m.mutation_type.value}@v{new_ver}"
            for m in mutations
            if m.agent_name == name
        ]

        version = AgentVersion(
            agent_name=name,
            version=new_ver,
            agent_spec=copy.deepcopy(agent),
            score=round(score, 4),
            mutation_history=mutation_labels,
            created_at=time.time(),
        )
        history.append(version)
        return version

    def rollback(self, agent_name: str) -> Optional[AgentVersion]:
        """Revert to the previous version. Returns the restored version or None."""
        history = self._history.get(agent_name, [])
        if len(history) < 2:
            return None
        history.pop()          # discard current
        return history[-1]     # return previous (now current)

    def current(self, agent_name: str) -> Optional[AgentVersion]:
        history = self._history.get(agent_name, [])
        return history[-1] if history else None

    def get_history(self, agent_name: str) -> List[AgentVersion]:
        return list(self._history.get(agent_name, []))

    def all_current_agents(self) -> List[Any]:
        """Return the latest agent_spec for every tracked agent."""
        return [
            history[-1].agent_spec
            for history in self._history.values()
            if history
        ]

    def regression_detected(self, agent_name: str, min_delta: float = 0.05) -> bool:
        """True if latest score dropped by more than min_delta vs previous."""
        history = self._history.get(agent_name, [])
        if len(history) < 2:
            return False
        prev_score = history[-2].score
        curr_score = history[-1].score
        return (prev_score - curr_score) > min_delta

    def rollback_regressions(self, min_delta: float = 0.05) -> List[str]:
        """Rollback all agents that regressed. Returns list of rolled-back names."""
        rolled_back = []
        for name in list(self._history.keys()):
            if self.regression_detected(name, min_delta):
                if self.rollback(name):
                    rolled_back.append(name)
        return rolled_back

    @staticmethod
    def _parse_version(ver: str) -> tuple[int, int]:
        parts = ver.split(".")
        try:
            return int(parts[0]), int(parts[1])
        except (IndexError, ValueError):
            return 1, 0
