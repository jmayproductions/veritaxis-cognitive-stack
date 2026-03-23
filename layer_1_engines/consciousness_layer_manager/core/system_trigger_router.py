"""
System Trigger Router — Stage 6.

Maps tasks to the appropriate system and produces trigger payloads:
  research → AME  (extract intelligence from documents)
  build    → ASC  (compose agents to build the thing)
  optimize → AEE  (evolve and improve agents)
  test     → ASC  (validate with swarm)
  deploy   → MIO  (orchestrate cross-system deployment)
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..models import Task, TaskType

_TASK_SYSTEM_MAP: Dict[TaskType, str] = {
    TaskType.RESEARCH: "AME",
    TaskType.BUILD:    "ASC",
    TaskType.OPTIMIZE: "AEE",
    TaskType.TEST:     "ASC",
    TaskType.DEPLOY:   "MIO",
}


class SystemTriggerRouter:
    """Build system trigger payloads for each task."""

    def route(
        self,
        tasks: List[Task],
        mission_context: Dict[str, Any] = None,
    ) -> List[Dict[str, Any]]:
        """
        Return a list of trigger dicts, one per task, in priority order.
        """
        ctx     = mission_context or {}
        triggers: List[Dict[str, Any]] = []

        for task in tasks:
            # Allow task's assigned_system to override the map
            system = (
                task.assigned_system
                if task.assigned_system
                else _TASK_SYSTEM_MAP.get(task.task_type, "ASC")
            )
            # Update task assignment to match routing
            task.assigned_system = system

            triggers.append({
                "task_id":          task.task_id,
                "system_id":        system,
                "task_type":        task.task_type.value,
                "description":      task.description,
                "goal_id":          task.goal_id,
                "priority_score":   task.priority_score,
                "requires_approval":task.requires_approval,
                "context": {
                    **ctx,
                    "task_description": task.description,
                    "task_type":        task.task_type.value,
                },
            })

        return triggers
