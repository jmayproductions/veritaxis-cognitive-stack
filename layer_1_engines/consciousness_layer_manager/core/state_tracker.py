"""
State Tracker — Stage 2.

Maintains awareness of current system state:
  - which goals are in-progress vs completed
  - which tasks are done / active / failed
  - resource usage summary
  - detected blockers
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

from ..models import Goal, GoalStatus, Task, TaskStatus


class CurrentState:
    __slots__ = (
        "goal_statuses", "completed_task_ids", "active_task_ids",
        "failed_task_ids", "blockers", "resource_usage",
    )

    def __init__(self) -> None:
        self.goal_statuses:      Dict[str, GoalStatus] = {}
        self.completed_task_ids: List[str] = []
        self.active_task_ids:    List[str] = []
        self.failed_task_ids:    List[str] = []
        self.blockers:           List[str] = []
        self.resource_usage:     Dict[str, float] = {}


class StateTracker:
    """Build a snapshot of current mission state from goals and tasks."""

    def track(
        self,
        goals: List[Goal],
        all_tasks: List[Task],
        resource_usage: Dict[str, Any] = None,
    ) -> CurrentState:
        state = CurrentState()
        state.resource_usage = dict(resource_usage or {})

        task_map: Dict[str, Task] = {t.task_id: t for t in all_tasks}

        for goal in goals:
            goal_tasks = [t for t in all_tasks if t.goal_id == goal.goal_id]
            status, pct = self._compute_goal_status(goal_tasks)
            goal.status         = status
            goal.completion_pct = pct
            state.goal_statuses[goal.goal_id] = status

        for task in all_tasks:
            if task.status == TaskStatus.COMPLETED:
                state.completed_task_ids.append(task.task_id)
            elif task.status == TaskStatus.IN_PROGRESS:
                state.active_task_ids.append(task.task_id)
            elif task.status == TaskStatus.FAILED:
                state.failed_task_ids.append(task.task_id)
            elif task.status == TaskStatus.BLOCKED:
                state.blockers.append(f"Task {task.task_id} ({task.description[:40]}) is blocked")

        # Goal-level blockers
        for goal in goals:
            if goal.status == GoalStatus.BLOCKED:
                state.blockers.append(f"Goal {goal.goal_id} ({goal.description[:40]}) is blocked")

        return state

    @staticmethod
    def _compute_goal_status(
        tasks: List[Task],
    ) -> Tuple[GoalStatus, float]:
        if not tasks:
            return GoalStatus.NOT_STARTED, 0.0
        total = len(tasks)
        done  = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        fail  = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        active= sum(1 for t in tasks if t.status == TaskStatus.IN_PROGRESS)
        blkd  = sum(1 for t in tasks if t.status == TaskStatus.BLOCKED)

        pct = round(done / total, 4)

        if done == total:
            return GoalStatus.COMPLETED, 1.0
        if blkd > 0 and active == 0 and done == 0:
            return GoalStatus.BLOCKED, pct
        if active > 0 or done > 0:
            return GoalStatus.IN_PROGRESS, pct
        return GoalStatus.NOT_STARTED, 0.0
