# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Task Distribution
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class DistributionStrategy(str, Enum):
    """Task distribution strategies."""
    ROUND_ROBIN = "round_robin"
    LEAST_LOADED = "least_loaded"
    CAPABILITY_MATCH = "capability_match"
    PRIORITY_BASED = "priority_based"
    AFFINITY = "affinity"
    RANDOM = "random"


class AssignmentStatus(str, Enum):
    """Status of task assignment."""
    PENDING = "pending"
    ASSIGNED = "assigned"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class TaskAssignment:
    """A task assignment."""
    assignment_id: str
    task_id: str
    agent_id: str
    strategy_used: DistributionStrategy
    status: AssignmentStatus = AssignmentStatus.PENDING
    priority: int = 50
    assigned_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class TaskDistributor:
    """
    Distributes tasks to agents.
    
    Provides:
    - Multiple distribution strategies
    - Capability matching
    - Load awareness
    """
    
    def __init__(
        self,
        default_strategy: DistributionStrategy = DistributionStrategy.LEAST_LOADED,
    ):
        self._default_strategy = default_strategy
        self._assignments: Dict[str, TaskAssignment] = {}
        self._agent_loads: Dict[str, float] = {}
        self._agent_capabilities: Dict[str, set] = {}
        self._agent_affinities: Dict[str, Dict[str, float]] = {}
        self._round_robin_index = 0
        self._custom_strategies: Dict[str, Callable] = {}
    
    def register_agent(
        self,
        agent_id: str,
        capabilities: Optional[set] = None,
        initial_load: float = 0.0,
    ) -> None:
        """Register an agent."""
        self._agent_capabilities[agent_id] = capabilities or set()
        self._agent_loads[agent_id] = initial_load
    
    def set_affinity(
        self,
        agent_id: str,
        task_type: str,
        affinity: float,
    ) -> None:
        """Set agent affinity for task type."""
        if agent_id not in self._agent_affinities:
            self._agent_affinities[agent_id] = {}
        self._agent_affinities[agent_id][task_type] = affinity
    
    def distribute(
        self,
        task_id: str,
        required_capabilities: Optional[set] = None,
        task_type: Optional[str] = None,
        priority: int = 50,
        strategy: Optional[DistributionStrategy] = None,
        exclude_agents: Optional[List[str]] = None,
    ) -> Optional[TaskAssignment]:
        """Distribute a task to an agent."""
        strategy = strategy or self._default_strategy
        exclude = set(exclude_agents or [])
        
        # Get eligible agents
        eligible = self._get_eligible_agents(required_capabilities, exclude)
        if not eligible:
            return None
        
        # Select agent based on strategy
        selected = self._select_agent(eligible, strategy, task_type, priority)
        if not selected:
            return None
        
        # Create assignment
        assignment = TaskAssignment(
            assignment_id=str(uuid.uuid4()),
            task_id=task_id,
            agent_id=selected,
            strategy_used=strategy,
            priority=priority,
        )
        
        self._assignments[assignment.assignment_id] = assignment
        self._agent_loads[selected] = self._agent_loads.get(selected, 0) + 0.1
        
        return assignment
    
    def _get_eligible_agents(
        self,
        required_capabilities: Optional[set],
        exclude: set,
    ) -> List[str]:
        """Get agents eligible for task."""
        eligible = []
        
        for agent_id, capabilities in self._agent_capabilities.items():
            if agent_id in exclude:
                continue
            
            if required_capabilities:
                if not required_capabilities.issubset(capabilities):
                    continue
            
            eligible.append(agent_id)
        
        return eligible
    
    def _select_agent(
        self,
        eligible: List[str],
        strategy: DistributionStrategy,
        task_type: Optional[str],
        priority: int,
    ) -> Optional[str]:
        """Select agent based on strategy."""
        if not eligible:
            return None
        
        if strategy == DistributionStrategy.ROUND_ROBIN:
            self._round_robin_index = (self._round_robin_index + 1) % len(eligible)
            return eligible[self._round_robin_index]
        
        elif strategy == DistributionStrategy.LEAST_LOADED:
            return min(eligible, key=lambda a: self._agent_loads.get(a, 0))
        
        elif strategy == DistributionStrategy.CAPABILITY_MATCH:
            # Agent with most matching capabilities
            return max(
                eligible,
                key=lambda a: len(self._agent_capabilities.get(a, set())),
            )
        
        elif strategy == DistributionStrategy.AFFINITY:
            if task_type:
                def get_affinity(a: str) -> float:
                    return self._agent_affinities.get(a, {}).get(task_type, 0.5)
                return max(eligible, key=get_affinity)
            return eligible[0]
        
        elif strategy == DistributionStrategy.PRIORITY_BASED:
            # For high priority, pick least loaded
            if priority > 70:
                return min(eligible, key=lambda a: self._agent_loads.get(a, 0))
            return eligible[0]
        
        elif strategy == DistributionStrategy.RANDOM:
            import random
            return random.choice(eligible)
        
        return eligible[0]
    
    def update_assignment(
        self,
        assignment_id: str,
        status: AssignmentStatus,
    ) -> bool:
        """Update assignment status."""
        if assignment_id not in self._assignments:
            return False
        
        assignment = self._assignments[assignment_id]
        assignment.status = status
        
        if status in (AssignmentStatus.COMPLETED, AssignmentStatus.FAILED):
            assignment.completed_at = datetime.now()
            self._agent_loads[assignment.agent_id] = max(
                0, self._agent_loads.get(assignment.agent_id, 0) - 0.1
            )
        
        return True
    
    def get_agent_assignments(
        self,
        agent_id: str,
        active_only: bool = True,
    ) -> List[TaskAssignment]:
        """Get assignments for an agent."""
        assignments = [
            a for a in self._assignments.values()
            if a.agent_id == agent_id
        ]
        
        if active_only:
            active_statuses = {
                AssignmentStatus.PENDING,
                AssignmentStatus.ASSIGNED,
                AssignmentStatus.ACCEPTED,
            }
            assignments = [a for a in assignments if a.status in active_statuses]
        
        return assignments
    
    def get_stats(self) -> Dict[str, Any]:
        """Get distributor statistics."""
        by_status = {}
        for a in self._assignments.values():
            s = a.status.value
            by_status[s] = by_status.get(s, 0) + 1
        
        return {
            "total_assignments": len(self._assignments),
            "by_status": by_status,
            "registered_agents": len(self._agent_capabilities),
            "default_strategy": self._default_strategy.value,
        }
