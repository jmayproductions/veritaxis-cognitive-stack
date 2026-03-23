"""
Agent Selector — picks optimal agents per task given execution mode constraints.

Modes:
  fast     → 1 agent per task (highest score)
  balanced → 2 agents per task (primary + fallback)
  deep     → 3+ agents per task (ensemble reasoning)

Constraints: max_agents total, no agent used twice.
"""
from __future__ import annotations

from typing import Any, Dict, List, Set, Tuple

from ..models import AgentCandidate, ExecutionMode, SubTask


def _agent_name(agent: Any) -> str:
    if isinstance(agent, dict):
        return agent.get("agent_name", "unknown")
    return getattr(agent, "agent_name", "unknown")


class AgentSelector:
    """Select the best agents per sub-task within the given constraints."""

    _AGENTS_PER_TASK: dict[ExecutionMode, int] = {
        ExecutionMode.FAST: 1,
        ExecutionMode.BALANCED: 2,
        ExecutionMode.DEEP: 3,
    }

    def select(
        self,
        tasks: List[SubTask],
        ranked_candidates: Dict[str, List[AgentCandidate]],
        mode: ExecutionMode = ExecutionMode.BALANCED,
        max_agents: int = 8,
    ) -> List[Tuple[SubTask, List[AgentCandidate]]]:
        """
        Return (task, [selected_candidates]) pairs.

        Agents are deduplicated globally — once an agent is assigned it
        won't appear in another task's primary slot.
        """
        per_task = self._AGENTS_PER_TASK.get(mode, 2)
        used_names: Set[str] = set()
        total_selected = 0
        selections: List[Tuple[SubTask, List[AgentCandidate]]] = []

        for task in tasks:
            if total_selected >= max_agents:
                break

            candidates = ranked_candidates.get(task.task_id, [])
            selected: List[AgentCandidate] = []

            for cand in candidates:
                if total_selected >= max_agents:
                    break
                if len(selected) >= per_task:
                    break
                name = _agent_name(cand.agent)
                if name not in used_names or mode == ExecutionMode.DEEP:
                    selected.append(cand)
                    used_names.add(name)
                    total_selected += 1

            selections.append((task, selected))

        return selections

    def apply_constraints(
        self,
        selections: List[Tuple[SubTask, List[AgentCandidate]]],
        max_agents: int,
    ) -> List[Tuple[SubTask, List[AgentCandidate]]]:
        """Prune lowest-scoring agents if total exceeds max_agents."""
        all_cands = [
            (cand, task_idx, cand_idx)
            for task_idx, (_, cands) in enumerate(selections)
            for cand_idx, cand in enumerate(cands)
        ]
        total = sum(len(cands) for _, cands in selections)
        if total <= max_agents:
            return selections

        # Sort all candidates by score, prune from the bottom
        all_cands.sort(key=lambda x: x[0].score)
        to_prune = total - max_agents
        pruned_coords: Set[Tuple[int, int]] = set()
        for _, ti, ci in all_cands[:to_prune]:
            pruned_coords.add((ti, ci))

        result = []
        for ti, (task, cands) in enumerate(selections):
            kept = [c for ci, c in enumerate(cands) if (ti, ci) not in pruned_coords]
            result.append((task, kept))

        return result
