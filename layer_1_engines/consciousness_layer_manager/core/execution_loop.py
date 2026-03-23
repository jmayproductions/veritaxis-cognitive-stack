"""
Execution Loop — Stage 7.

Implements the WHILE goals_not_met execution cycle with three autonomy modes:

  advisory        — no execution; returns planned tasks as-is (status=SKIPPED)
  semi_autonomous — executes RESEARCH tasks automatically;
                    flags BUILD/DEPLOY tasks as requires_approval=True
  autonomous      — executes all tasks; respects runaway + resource fail-safes

Fail-safes active during loop:
  runaway_loop_prevention — stops after MAX_ITERATIONS
  resource_guard          — stops if wall-time budget is exceeded
  drift_guard             — re-aligns if tasks diverge from mission goals
"""
from __future__ import annotations

import time
from typing import Any, Callable, Dict, List, Optional, Tuple

from ..models import (
    AutonomyMode, FailSafeEvent, Goal, GoalStatus,
    Task, TaskStatus, TaskType,
)

_MAX_ITERATIONS      = 50
_MAX_DURATION_S      = 30.0   # wall-clock budget per run (seconds)
_LOW_RISK_TASK_TYPES = {TaskType.RESEARCH, TaskType.TEST}


def _dry_run_executor(task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
    """Default executor: simulates task completion without real system calls."""
    return {
        "status":     "done",
        "output":     f"[{task.assigned_system}] completed: {task.description[:60]}",
        "confidence": 0.75,
    }


class ExecutionLoop:
    """Run the autonomous execution cycle."""

    def run(
        self,
        goals: List[Goal],
        prioritized_tasks: List[Task],
        mode: AutonomyMode,
        executor: Optional[Callable[[Task, Dict], Dict]] = None,
        context: Dict[str, Any] = None,
        max_iterations: int = _MAX_ITERATIONS,
    ) -> Tuple[List[Task], List[FailSafeEvent]]:
        """
        Returns:
            (updated_tasks, failsafe_events)
        """
        ctx            = context or {}
        exec_fn        = executor or _dry_run_executor
        failsafes:     List[FailSafeEvent] = []
        updated_tasks  = list(prioritized_tasks)
        t_start        = time.perf_counter()
        iterations     = 0

        if mode == AutonomyMode.ADVISORY:
            # Mark all pending tasks as SKIPPED — advisory only
            for t in updated_tasks:
                if t.status == TaskStatus.PENDING:
                    t.status = TaskStatus.SKIPPED
            return updated_tasks, []

        while not self._all_goals_met(goals) and iterations < max_iterations:
            # Resource guard
            elapsed = time.perf_counter() - t_start
            if elapsed > _MAX_DURATION_S:
                failsafes.append(FailSafeEvent(
                    trigger="resource_guard",
                    action="throttle",
                    description=f"Execution budget exceeded ({elapsed:.1f}s > {_MAX_DURATION_S}s). Loop paused.",
                ))
                break

            # Runaway guard (secondary check)
            iterations += 1
            if iterations >= max_iterations:
                failsafes.append(FailSafeEvent(
                    trigger="runaway_loop_prevention",
                    action="pause",
                    description=f"Max iterations ({max_iterations}) reached. Pausing for review.",
                ))
                break

            # Pick next pending task
            pending = [t for t in updated_tasks if t.status == TaskStatus.PENDING]
            if not pending:
                break

            task = pending[0]  # highest priority (tasks are pre-sorted)

            # Semi-autonomous mode: only execute low-risk tasks automatically
            if mode == AutonomyMode.SEMI_AUTONOMOUS:
                if task.task_type not in _LOW_RISK_TASK_TYPES:
                    task.requires_approval = True
                    task.status = TaskStatus.BLOCKED  # wait for approval
                    failsafes.append(FailSafeEvent(
                        trigger="approval_required",
                        action="pause",
                        description=f"Task {task.task_id} ({task.task_type.value}) requires approval.",
                    ))
                    # Skip to next task
                    pending = [t for t in updated_tasks
                               if t.status == TaskStatus.PENDING and t.task_id != task.task_id]
                    if not pending:
                        break
                    task = pending[0]
                    if task.task_type not in _LOW_RISK_TASK_TYPES:
                        break  # no more auto-executable tasks

            # Execute task
            task.status = TaskStatus.IN_PROGRESS
            try:
                result = exec_fn(task, ctx)
                task.result       = result
                task.completed_at = time.time()

                if result.get("status") == "done":
                    task.status = TaskStatus.COMPLETED
                else:
                    task.status = TaskStatus.FAILED
            except Exception as exc:
                task.status = TaskStatus.FAILED
                task.result = {"error": str(exc)}
                failsafes.append(FailSafeEvent(
                    trigger="task_failure",
                    action="continue",
                    description=f"Task {task.task_id} failed: {exc}",
                ))

            # Drift guard: if too many tasks fail, re-align
            failed_count = sum(1 for t in updated_tasks if t.status == TaskStatus.FAILED)
            total_done   = sum(1 for t in updated_tasks
                               if t.status in (TaskStatus.COMPLETED, TaskStatus.FAILED))
            if total_done >= 3 and failed_count / max(total_done, 1) > 0.5:
                failsafes.append(FailSafeEvent(
                    trigger="drift_guard",
                    action="re-align",
                    description=f"Failure rate > 50% ({failed_count}/{total_done}). Re-aligning priorities.",
                ))
                # Re-align: mark remaining pending tasks for re-evaluation
                for t in updated_tasks:
                    if t.status == TaskStatus.PENDING:
                        t.urgency_score = min(1.0, t.urgency_score + 0.1)

        return updated_tasks, failsafes

    @staticmethod
    def _all_goals_met(goals: List[Goal]) -> bool:
        return all(g.status == GoalStatus.COMPLETED for g in goals) if goals else False
