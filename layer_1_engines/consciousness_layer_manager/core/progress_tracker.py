"""
Progress Tracker — Stage 8.

Computes mission advancement metrics:
  overall_completion  — weighted average across all goals
  goal_progress       — per-goal completion percentage
  velocity            — tasks completed in this run
  blockers            — list of blocking issues
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..models import Goal, GoalStatus, ProgressReport, Task, TaskStatus


class ProgressTracker:
    """Measure mission progress and generate a progress report."""

    def track(
        self,
        mission_id: str,
        goals: List[Goal],
        all_tasks: List[Task],
        run_completed_count: int = 0,
    ) -> ProgressReport:
        goal_progress: Dict[str, float] = {}
        blockers:      List[str]        = []

        if not goals:
            completed = sum(1 for t in all_tasks if t.status == TaskStatus.COMPLETED)
            active    = sum(1 for t in all_tasks if t.status == TaskStatus.IN_PROGRESS)
            pending   = sum(1 for t in all_tasks if t.status == TaskStatus.PENDING)
            failed    = sum(1 for t in all_tasks if t.status == TaskStatus.FAILED)
            return ProgressReport(
                mission_id=mission_id,
                overall_completion=0.0,
                goal_progress={},
                velocity=float(run_completed_count),
                active_tasks=active,
                pending_tasks=pending,
                completed_tasks=completed,
                failed_tasks=failed,
                blockers=[],
            )

        for goal in goals:
            goal_progress[goal.goal_id] = round(goal.completion_pct, 4)
            if goal.status == GoalStatus.BLOCKED:
                blockers.append(f"Goal blocked: {goal.description[:60]}")

        # Overall = mean of primary goals (no parent_id)
        primary = [g for g in goals if g.parent_id is None]
        if primary:
            overall = round(
                sum(g.completion_pct for g in primary) / len(primary), 4
            )
        else:
            overall = round(
                sum(g.completion_pct for g in goals) / max(len(goals), 1), 4
            )

        completed = sum(1 for t in all_tasks if t.status == TaskStatus.COMPLETED)
        active    = sum(1 for t in all_tasks if t.status == TaskStatus.IN_PROGRESS)
        pending   = sum(1 for t in all_tasks if t.status == TaskStatus.PENDING)
        failed    = sum(1 for t in all_tasks if t.status == TaskStatus.FAILED)

        # Add task-level blockers
        for t in all_tasks:
            if t.status == TaskStatus.BLOCKED:
                blockers.append(f"Task blocked: {t.description[:60]}")

        return ProgressReport(
            mission_id=mission_id,
            overall_completion=overall,
            goal_progress=goal_progress,
            velocity=float(run_completed_count),
            active_tasks=active,
            pending_tasks=pending,
            completed_tasks=completed,
            failed_tasks=failed,
            blockers=blockers,
        )
