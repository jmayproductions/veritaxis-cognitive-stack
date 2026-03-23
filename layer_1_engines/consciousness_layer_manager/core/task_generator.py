"""
Task Generator — Stage 4.

Generates actionable tasks from identified gaps.

Gap type → Task type mapping:
  missing_capability  → research (find out what's needed) then build
  incomplete          → build / test
  blocked             → research (investigate blocker)
  high_failure_rate   → optimize (fix root cause)
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import GapItem, Goal, Task, TaskStatus, TaskType

# Gap type → task type
_GAP_TASK_MAP: Dict[str, TaskType] = {
    "missing_capability": TaskType.RESEARCH,
    "incomplete":         TaskType.BUILD,
    "blocked":            TaskType.RESEARCH,
    "high_failure_rate":  TaskType.OPTIMIZE,
}

# Verb in goal description → task type override
_VERB_TASK_OVERRIDE: Dict[str, TaskType] = {
    "deploy":    TaskType.DEPLOY,
    "test":      TaskType.TEST,
    "optimize":  TaskType.OPTIMIZE,
    "build":     TaskType.BUILD,
    "research":  TaskType.RESEARCH,
    "analyse":   TaskType.RESEARCH,
    "analyze":   TaskType.RESEARCH,
    "evaluate":  TaskType.TEST,
    "monitor":   TaskType.TEST,
}

# System hints per task type (will be confirmed by SystemTriggerRouter)
_TASK_SYSTEM_HINT: Dict[TaskType, str] = {
    TaskType.RESEARCH: "AME",
    TaskType.BUILD:    "ASC",
    TaskType.OPTIMIZE: "AEE",
    TaskType.TEST:     "ASC",
    TaskType.DEPLOY:   "MIO",
}


def _new_id() -> str:
    return "T-" + str(uuid.uuid4())[:6].upper()


def _infer_task_type(gap: GapItem, goal: Goal) -> TaskType:
    # Check goal description for verb override
    desc_lower = goal.description.lower()
    for verb, tt in _VERB_TASK_OVERRIDE.items():
        if verb in desc_lower:
            return tt
    return _GAP_TASK_MAP.get(gap.gap_type, TaskType.BUILD)


class TaskGenerator:
    """Create actionable tasks from gaps."""

    def generate(
        self,
        gaps: List[GapItem],
        goals: List[Goal],
        existing_tasks: List[Task] = None,
    ) -> List[Task]:
        """
        Generate new tasks for open gaps.
        Avoids creating duplicates for gaps that already have pending tasks.
        """
        existing = existing_tasks or []
        goal_map  = {g.goal_id: g for g in goals}

        # Which goals already have pending/active tasks (don't re-generate)
        covered_goals = {
            t.goal_id for t in existing
            if t.status in (TaskStatus.PENDING, TaskStatus.IN_PROGRESS)
        }

        tasks: List[Task] = []
        for gap in sorted(gaps, key=lambda g: g.severity, reverse=True):
            goal = goal_map.get(gap.goal_id)
            if not goal:
                continue

            # Skip if this goal already has work in flight
            if gap.goal_id in covered_goals and gap.gap_type != "missing_capability":
                continue

            task_type  = _infer_task_type(gap, goal)
            system     = _TASK_SYSTEM_HINT.get(task_type, "ASC")
            task_desc  = self._describe_task(gap, goal, task_type)

            task = Task(
                task_id=_new_id(),
                task_type=task_type,
                description=task_desc,
                assigned_system=system,
                goal_id=gap.goal_id,
                status=TaskStatus.PENDING,
                impact_score=round(gap.severity, 3),
                urgency_score=round(0.8 if gap.blocking else 0.5, 1),
                effort_estimate=self._estimate_effort(task_type),
                dependency_weight=0.3 if gap.blocking else 0.0,
            )
            tasks.append(task)
            covered_goals.add(gap.goal_id)

        return tasks

    @staticmethod
    def _describe_task(gap: GapItem, goal: Goal, task_type: TaskType) -> str:
        action = {
            TaskType.RESEARCH: "Research and document",
            TaskType.BUILD:    "Build and implement",
            TaskType.OPTIMIZE: "Investigate and optimise",
            TaskType.TEST:     "Test and validate",
            TaskType.DEPLOY:   "Deploy and verify",
        }.get(task_type, "Address")
        return f"{action}: {goal.description[:60]}"

    @staticmethod
    def _estimate_effort(task_type: TaskType) -> float:
        return {
            TaskType.RESEARCH: 0.3,
            TaskType.BUILD:    0.7,
            TaskType.OPTIMIZE: 0.5,
            TaskType.TEST:     0.4,
            TaskType.DEPLOY:   0.6,
        }.get(task_type, 0.5)
