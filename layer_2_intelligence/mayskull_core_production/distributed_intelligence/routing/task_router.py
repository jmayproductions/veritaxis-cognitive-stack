# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Task Router
# ═══════════════════════════════════════════════════════════════════════════════

"""
Task router.

Routes tasks to appropriate nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class TaskPriority(Enum):
    """Task priorities."""
    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4
    BACKGROUND = 5


class TaskStatus(Enum):
    """Task statuses."""
    QUEUED = "queued"
    ROUTING = "routing"
    DISPATCHED = "dispatched"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class RoutableTask:
    """Routable task."""
    id: str
    type: str
    priority: TaskPriority
    payload: Dict[str, Any]
    required_capabilities: Set[str] = field(default_factory=set)
    assigned_node: Optional[str] = None
    status: TaskStatus = TaskStatus.QUEUED
    created_at: datetime = field(default_factory=datetime.now)
    dispatched_at: Optional[datetime] = None


class TaskRouter:
    """
    Task router.
    
    Routes tasks to nodes based on capabilities and load.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._tasks: Dict[str, RoutableTask] = {}
        self._queues: Dict[TaskPriority, List[str]] = {p: [] for p in TaskPriority}
        
        # Node capabilities
        self._node_capabilities: Dict[str, Set[str]] = {}
        self._node_load: Dict[str, int] = {}
        
        # Statistics
        self._stats = {
            "tasks_routed": 0,
            "tasks_completed": 0,
            "tasks_failed": 0,
        }
    
    def submit_task(
        self,
        task_type: str,
        payload: Dict[str, Any],
        priority: TaskPriority = TaskPriority.NORMAL,
        required_capabilities: Optional[Set[str]] = None,
    ) -> RoutableTask:
        """Submit task for routing."""
        task_id = f"task-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        task = RoutableTask(
            id=task_id,
            type=task_type,
            priority=priority,
            payload=payload,
            required_capabilities=required_capabilities or set(),
        )
        
        self._tasks[task_id] = task
        self._queues[priority].append(task_id)
        
        return task
    
    def route_task(
        self,
        task_id: str,
    ) -> Dict[str, Any]:
        """Route task to best node."""
        if task_id not in self._tasks:
            return {"routed": False, "reason": "task_not_found"}
        
        task = self._tasks[task_id]
        task.status = TaskStatus.ROUTING
        
        # Find capable nodes
        capable_nodes = self._find_capable_nodes(task.required_capabilities)
        
        if not capable_nodes:
            task.status = TaskStatus.FAILED
            self._stats["tasks_failed"] += 1
            return {"routed": False, "reason": "no_capable_nodes"}
        
        # Select least loaded node
        node_id = min(capable_nodes, key=lambda n: self._node_load.get(n, 0))
        
        task.assigned_node = node_id
        task.status = TaskStatus.DISPATCHED
        task.dispatched_at = datetime.now()
        
        # Update load
        self._node_load[node_id] = self._node_load.get(node_id, 0) + 1
        
        self._stats["tasks_routed"] += 1
        
        return {
            "routed": True,
            "task_id": task_id,
            "assigned_node": node_id,
        }
    
    def _find_capable_nodes(
        self,
        required_capabilities: Set[str],
    ) -> List[str]:
        """Find nodes with required capabilities."""
        if not required_capabilities:
            return list(self._node_capabilities.keys())
        
        capable = []
        for node_id, caps in self._node_capabilities.items():
            if required_capabilities.issubset(caps):
                capable.append(node_id)
        
        return capable
    
    def register_node(
        self,
        node_id: str,
        capabilities: Set[str],
    ) -> Dict[str, Any]:
        """Register node with capabilities."""
        self._node_capabilities[node_id] = capabilities
        self._node_load[node_id] = 0
        
        return {"registered": True, "node_id": node_id}
    
    def complete_task(
        self,
        task_id: str,
    ) -> Dict[str, Any]:
        """Mark task as completed."""
        if task_id not in self._tasks:
            return {"completed": False, "reason": "not_found"}
        
        task = self._tasks[task_id]
        task.status = TaskStatus.COMPLETED
        
        # Decrease load
        if task.assigned_node:
            self._node_load[task.assigned_node] = max(
                0,
                self._node_load.get(task.assigned_node, 1) - 1,
            )
        
        self._stats["tasks_completed"] += 1
        
        return {"completed": True, "task_id": task_id}
    
    def fail_task(
        self,
        task_id: str,
        reason: str = "unknown",
    ) -> Dict[str, Any]:
        """Mark task as failed."""
        if task_id not in self._tasks:
            return {"failed": False, "reason": "not_found"}
        
        task = self._tasks[task_id]
        task.status = TaskStatus.FAILED
        
        if task.assigned_node:
            self._node_load[task.assigned_node] = max(
                0,
                self._node_load.get(task.assigned_node, 1) - 1,
            )
        
        self._stats["tasks_failed"] += 1
        
        return {"failed": True, "task_id": task_id, "reason": reason}
    
    def route_next(self) -> Optional[RoutableTask]:
        """Route next priority task."""
        for priority in TaskPriority:
            queue = self._queues[priority]
            
            for task_id in queue:
                task = self._tasks.get(task_id)
                if task and task.status == TaskStatus.QUEUED:
                    result = self.route_task(task_id)
                    if result.get("routed"):
                        return task
        
        return None
    
    def get_task(
        self,
        task_id: str,
    ) -> Optional[RoutableTask]:
        """Get task by ID."""
        return self._tasks.get(task_id)
    
    def get_queue_depth(self) -> Dict[str, int]:
        """Get queue depths by priority."""
        return {
            p.name: len([
                t for t in self._queues[p]
                if self._tasks.get(t, RoutableTask("", "", TaskPriority.NORMAL, {})).status == TaskStatus.QUEUED
            ])
            for p in TaskPriority
        }
    
    def get_node_load(self) -> Dict[str, int]:
        """Get node loads."""
        return self._node_load.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get router statistics."""
        return {
            "node_id": self._node_id,
            "registered_nodes": len(self._node_capabilities),
            "total_tasks": len(self._tasks),
            **self._stats,
        }
