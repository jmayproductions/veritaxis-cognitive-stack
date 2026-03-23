"""
Prioritization Engine — Stage 5.

Scores and ranks tasks using four factors:
  impact_score       — how much this unblocks / advances the mission (0-1)
  urgency_score      — time sensitivity (0-1)
  dependency_weight  — how many other tasks are unblocked by this one (0-1)
  effort_estimate    — normalised effort cost (lower = more attractive)

Formula:
  priority = (impact × 0.40) + (urgency × 0.30) + (dependency × 0.20) – (effort × 0.10)
  Clamped to [0.0, 1.0].
"""
from __future__ import annotations

from typing import List

from ..models import Task, TaskStatus

_W_IMPACT = 0.40
_W_URGENCY = 0.30
_W_DEPENDENCY = 0.20
_W_EFFORT_PENALTY = 0.10


class PrioritizationEngine:
    """Rank pending tasks by composite priority score."""

    def prioritize(self, tasks: List[Task]) -> List[Task]:
        """
        Compute priority_score for every pending/blocked task and return
        the full list sorted descending by priority_score.
        Active and completed tasks are appended at the end unchanged.
        """
        pending  = [t for t in tasks if t.status == TaskStatus.PENDING]
        others   = [t for t in tasks if t.status != TaskStatus.PENDING]

        for task in pending:
            task.priority_score = self._score(task)

        ranked  = sorted(pending, key=lambda t: t.priority_score, reverse=True)
        return ranked + others

    @staticmethod
    def _score(task: Task) -> float:
        raw = (
            task.impact_score      * _W_IMPACT
            + task.urgency_score   * _W_URGENCY
            + task.dependency_weight * _W_DEPENDENCY
            - task.effort_estimate * _W_EFFORT_PENALTY
        )
        return round(max(0.0, min(1.0, raw)), 4)
