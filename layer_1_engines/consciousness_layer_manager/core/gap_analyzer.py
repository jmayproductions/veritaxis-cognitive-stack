"""
Gap Analyzer — Stage 3.

Compares current state to target state (goals) and identifies what's missing.

Gap types:
  missing_capability  — goal has no tasks at all
  incomplete          — goal has tasks but not fully done
  blocked             — goal cannot proceed due to a blocker
  high_failure_rate   — too many tasks for this goal have failed
"""
from __future__ import annotations

from typing import List

from ..models import GapItem, Goal, GoalStatus, Task, TaskStatus
from .state_tracker import CurrentState

_HIGH_FAILURE_THRESHOLD = 0.5   # > 50% of goal tasks failed → high-severity gap


class GapAnalyzer:
    """Identify gaps between current state and mission goals."""

    def analyze(
        self,
        goals: List[Goal],
        all_tasks: List[Task],
        state: CurrentState,
    ) -> List[GapItem]:
        gaps: List[GapItem] = []
        task_by_goal: dict[str, List[Task]] = {}
        for t in all_tasks:
            task_by_goal.setdefault(t.goal_id, []).append(t)

        for goal in goals:
            if goal.status == GoalStatus.COMPLETED:
                continue  # no gap

            goal_tasks = task_by_goal.get(goal.goal_id, [])

            if not goal_tasks:
                # No tasks exist for this goal — missing capability
                gaps.append(GapItem(
                    goal_id=goal.goal_id,
                    description=f"No tasks exist for goal: {goal.description[:60]}",
                    severity=0.9,
                    blocking=True,
                    gap_type="missing_capability",
                ))
                continue

            total  = len(goal_tasks)
            done   = sum(1 for t in goal_tasks if t.status == TaskStatus.COMPLETED)
            failed = sum(1 for t in goal_tasks if t.status == TaskStatus.FAILED)
            blkd   = sum(1 for t in goal_tasks if t.status == TaskStatus.BLOCKED)

            # High failure rate
            if total > 0 and (failed / total) > _HIGH_FAILURE_THRESHOLD:
                gaps.append(GapItem(
                    goal_id=goal.goal_id,
                    description=(
                        f"High failure rate for goal '{goal.description[:50]}': "
                        f"{failed}/{total} tasks failed."
                    ),
                    severity=0.85,
                    blocking=False,
                    gap_type="high_failure_rate",
                ))

            # Blocked
            if blkd > 0 and done == 0:
                gaps.append(GapItem(
                    goal_id=goal.goal_id,
                    description=(
                        f"Goal '{goal.description[:50]}' has {blkd} blocked task(s)."
                    ),
                    severity=0.75,
                    blocking=True,
                    gap_type="blocked",
                ))

            # Incomplete (has tasks, not done)
            if done < total:
                completion = done / total if total > 0 else 0.0
                severity   = round(1.0 - completion, 2)
                gaps.append(GapItem(
                    goal_id=goal.goal_id,
                    description=(
                        f"Goal '{goal.description[:50]}' is {completion*100:.0f}% complete "
                        f"({done}/{total} tasks done)."
                    ),
                    severity=severity,
                    blocking=False,
                    gap_type="incomplete",
                ))

        return gaps
