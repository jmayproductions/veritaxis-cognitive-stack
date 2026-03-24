# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Coordination Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable
from enum import Enum
import uuid
import asyncio


class CoordinationStatus(str, Enum):
    """Coordination statuses."""
    PENDING = "pending"
    ROUTING = "routing"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class CoordinationResult:
    """Result of coordination."""
    result_id: str
    task_id: str
    coordinator_id: Optional[str]
    assigned_agents: List[str]
    status: CoordinationStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    result: Optional[Any] = None
    error: Optional[str] = None


@dataclass
class Coordinator:
    """A task coordinator."""
    coordinator_id: str
    name: str
    task_types: List[str]
    handler: Callable
    priority: int = 0
    max_concurrent: int = 10
    current_load: int = 0


class CoordinationEngine:
    """
    Routes and coordinates tasks across agents.
    
    Provides:
    - Task routing
    - Load balancing
    - Multi-agent coordination
    """
    
    def __init__(self):
        self._coordinators: Dict[str, Coordinator] = {}
        self._task_routes: Dict[str, str] = {}  # task_type -> coordinator_id
        self._active_coordinations: Dict[str, CoordinationResult] = {}
        self._history: List[CoordinationResult] = []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Coordinator Management
    # ═══════════════════════════════════════════════════════════════════════════
    
    def register_coordinator(
        self,
        name: str,
        task_types: List[str],
        handler: Callable,
        priority: int = 0,
        max_concurrent: int = 10,
    ) -> Coordinator:
        """Register a task coordinator."""
        coordinator = Coordinator(
            coordinator_id=str(uuid.uuid4()),
            name=name,
            task_types=task_types,
            handler=handler,
            priority=priority,
            max_concurrent=max_concurrent,
        )
        
        self._coordinators[coordinator.coordinator_id] = coordinator
        
        # Register routes
        for task_type in task_types:
            if task_type not in self._task_routes:
                self._task_routes[task_type] = coordinator.coordinator_id
        
        return coordinator
    
    def unregister_coordinator(self, coordinator_id: str) -> bool:
        """Unregister a coordinator."""
        if coordinator_id not in self._coordinators:
            return False
        
        coordinator = self._coordinators[coordinator_id]
        
        # Remove routes
        for task_type in coordinator.task_types:
            if self._task_routes.get(task_type) == coordinator_id:
                del self._task_routes[task_type]
        
        del self._coordinators[coordinator_id]
        return True
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Task Routing
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def route(
        self,
        task: Dict[str, Any],
    ) -> Optional[Coordinator]:
        """Route a task to an appropriate coordinator."""
        task_type = task.get("type", "default")
        
        # Check direct route
        if task_type in self._task_routes:
            coordinator_id = self._task_routes[task_type]
            coordinator = self._coordinators.get(coordinator_id)
            if coordinator and coordinator.current_load < coordinator.max_concurrent:
                return coordinator
        
        # Find best available coordinator
        candidates = [
            c for c in self._coordinators.values()
            if task_type in c.task_types or "*" in c.task_types
        ]
        
        if not candidates:
            return None
        
        # Sort by priority then load
        candidates.sort(
            key=lambda c: (-c.priority, c.current_load / c.max_concurrent)
        )
        
        for candidate in candidates:
            if candidate.current_load < candidate.max_concurrent:
                return candidate
        
        return None
    
    async def coordinate(
        self,
        task: Dict[str, Any],
        agents: Optional[List[Any]] = None,
    ) -> CoordinationResult:
        """Coordinate a task execution."""
        task_id = task.get("task_id", str(uuid.uuid4()))
        
        result = CoordinationResult(
            result_id=str(uuid.uuid4()),
            task_id=task_id,
            coordinator_id=None,
            assigned_agents=[],
            status=CoordinationStatus.PENDING,
            started_at=datetime.now(),
        )
        
        self._active_coordinations[result.result_id] = result
        
        try:
            # Route to coordinator
            result.status = CoordinationStatus.ROUTING
            coordinator = await self.route(task)
            
            if not coordinator:
                result.status = CoordinationStatus.FAILED
                result.error = "No available coordinator"
                return result
            
            result.coordinator_id = coordinator.coordinator_id
            coordinator.current_load += 1
            
            try:
                # Execute through coordinator
                result.status = CoordinationStatus.IN_PROGRESS
                
                if agents:
                    result.assigned_agents = [
                        getattr(a, "agent_id", str(a)) for a in agents
                    ]
                
                if asyncio.iscoroutinefunction(coordinator.handler):
                    output = await coordinator.handler(task, agents)
                else:
                    output = coordinator.handler(task, agents)
                
                result.result = output
                result.status = CoordinationStatus.COMPLETED
                
            finally:
                coordinator.current_load -= 1
        
        except Exception as e:
            result.status = CoordinationStatus.FAILED
            result.error = str(e)
        
        result.completed_at = datetime.now()
        del self._active_coordinations[result.result_id]
        self._history.append(result)
        
        return result
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Load Balancing
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_load_stats(self) -> Dict[str, Any]:
        """Get load statistics across coordinators."""
        stats = {}
        for coord in self._coordinators.values():
            stats[coord.name] = {
                "current_load": coord.current_load,
                "max_concurrent": coord.max_concurrent,
                "utilization": coord.current_load / coord.max_concurrent if coord.max_concurrent > 0 else 0,
            }
        return stats
    
    def rebalance(self) -> None:
        """Rebalance task routes based on current load."""
        for task_type in list(self._task_routes.keys()):
            candidates = [
                c for c in self._coordinators.values()
                if task_type in c.task_types
            ]
            
            if candidates:
                # Route to least loaded
                best = min(
                    candidates,
                    key=lambda c: c.current_load / c.max_concurrent if c.max_concurrent > 0 else 0
                )
                self._task_routes[task_type] = best.coordinator_id
    
    # ═══════════════════════════════════════════════════════════════════════════
    # History & Stats
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_active(self) -> List[CoordinationResult]:
        """Get active coordinations."""
        return list(self._active_coordinations.values())
    
    def get_history(
        self,
        coordinator_id: Optional[str] = None,
        status: Optional[CoordinationStatus] = None,
        limit: int = 100,
    ) -> List[CoordinationResult]:
        """Get coordination history."""
        results = self._history
        
        if coordinator_id:
            results = [r for r in results if r.coordinator_id == coordinator_id]
        if status:
            results = [r for r in results if r.status == status]
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get coordination statistics."""
        status_counts = {}
        for r in self._history:
            s = r.status.value
            status_counts[s] = status_counts.get(s, 0) + 1
        
        return {
            "total_coordinators": len(self._coordinators),
            "active_coordinations": len(self._active_coordinations),
            "total_completed": len(self._history),
            "status_breakdown": status_counts,
            "load_stats": self.get_load_stats(),
        }
