"""
Supervisor Engine

Supervisor modes and task distribution mechanisms.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from .core import AgentAssignment, AgentStatus


class SupervisorMode(Enum):
    """Supervisor operational modes"""
    ACTIVE = "active"
    PASSIVE = "passive"
    COLLABORATIVE = "collaborative"
    DELEGATING = "delegating"


class RoutingDecision(Enum):
    """Routing decisions"""
    ASSIGN_PRIMARY = "assign_primary"
    ASSIGN_BACKUP = "assign_backup"
    SPLIT_TASK = "split_task"
    ESCALATE = "escalate"
    QUEUE = "queue"


@dataclass
class TaskRoute:
    """Task routing decision"""
    task_id: str
    decision: RoutingDecision
    assigned_agents: List[str]
    reasoning: str
    confidence: float = 1.0


class AgentRouter:
    """
    Route tasks to appropriate agents.
    
    Features:
    - Intelligent routing based on capabilities
    - Load balancing
    - Fallback strategies
    """
    
    def __init__(self, routing_strategy: str = "capability_match"):
        self.routing_strategy = routing_strategy
        self.routing_history: List[TaskRoute] = []
    
    def route_task(
        self,
        task: Dict[str, Any],
        available_agents: Dict[str, Dict[str, Any]],
        agent_status: Dict[str, AgentStatus]
    ) -> TaskRoute:
        """Route task to agent(s)"""
        required_capability = task.get('required_capability')
        
        # Find capable agents
        capable = [
            agent_id for agent_id, info in available_agents.items()
            if not required_capability or required_capability in info['capabilities']
            and agent_status.get(agent_id) == AgentStatus.IDLE
        ]
        
        if not capable:
            # No capable agents available
            route = TaskRoute(
                task_id=task['id'],
                decision=RoutingDecision.QUEUE,
                assigned_agents=[],
                reasoning="No capable agents available",
                confidence=1.0
            )
        elif len(capable) == 1:
            # Single capable agent
            route = TaskRoute(
                task_id=task['id'],
                decision=RoutingDecision.ASSIGN_PRIMARY,
                assigned_agents=[capable[0]],
                reasoning="Single capable agent",
                confidence=1.0
            )
        else:
            # Multiple capable agents - choose best
            best_agent = self._select_best_agent(capable, available_agents)
            route = TaskRoute(
                task_id=task['id'],
                decision=RoutingDecision.ASSIGN_PRIMARY,
                assigned_agents=[best_agent],
                reasoning="Best match from capable agents",
                confidence=0.9
            )
        
        self.routing_history.append(route)
        return route
    
    def _select_best_agent(
        self,
        candidates: List[str],
        agent_info: Dict[str, Dict[str, Any]]
    ) -> str:
        """Select best agent from candidates"""
        # Simple selection: first in list
        # In production, use more sophisticated scoring
        return candidates[0]
    
    def get_routing_stats(self) -> Dict[str, Any]:
        """Get routing statistics"""
        if not self.routing_history:
            return {'total_routes': 0}
        
        decision_counts = {}
        for route in self.routing_history:
            decision = route.decision.value
            decision_counts[decision] = decision_counts.get(decision, 0) + 1
        
        return {
            'total_routes': len(self.routing_history),
            'by_decision': decision_counts,
            'average_confidence': sum(r.confidence for r in self.routing_history) / len(self.routing_history)
        }


class TaskDistributor:
    """
    Distribute tasks across multiple agents.
    
    Features:
    - Task splitting
    - Parallel distribution
    - Priority-based assignment
    """
    
    def __init__(self, max_parallel_tasks: int = 5):
        self.max_parallel_tasks = max_parallel_tasks
        self.distribution_queue: List[Dict[str, Any]] = []
        self.active_distributions: Dict[str, List[str]] = {}  # task_id -> agent_ids
    
    def distribute(
        self,
        tasks: List[Dict[str, Any]],
        available_agents: List[str],
        distribution_mode: str = "balanced"
    ) -> Dict[str, List[str]]:
        """Distribute tasks to agents"""
        assignments = {}
        
        if distribution_mode == "balanced":
            # Distribute evenly
            for i, task in enumerate(tasks):
                agent_index = i % len(available_agents)
                task_id = task['id']
                agent_id = available_agents[agent_index]
                
                assignments[task_id] = [agent_id]
        
        elif distribution_mode == "parallel":
            # Assign each task to all agents (collaborative)
            for task in tasks:
                assignments[task['id']] = available_agents.copy()
        
        elif distribution_mode == "priority":
            # Sort by priority and assign to best agents
            sorted_tasks = sorted(tasks, key=lambda t: t.get('priority', 1), reverse=True)
            
            for task in sorted_tasks:
                if available_agents:
                    assignments[task['id']] = [available_agents[0]]
        
        # Track active distributions
        self.active_distributions.update(assignments)
        
        return assignments
    
    def split_task(
        self,
        task: Dict[str, Any],
        num_splits: int
    ) -> List[Dict[str, Any]]:
        """Split task into subtasks"""
        subtasks = []
        
        for i in range(num_splits):
            subtask = {
                'id': f"{task['id']}_split_{i}",
                'parent_id': task['id'],
                'description': f"Subtask {i+1}/{num_splits}: {task['description']}",
                'split_index': i,
                'total_splits': num_splits
            }
            subtasks.append(subtask)
        
        return subtasks
    
    def get_distribution_summary(self) -> Dict[str, Any]:
        """Get distribution statistics"""
        return {
            'queued_tasks': len(self.distribution_queue),
            'active_distributions': len(self.active_distributions),
            'max_parallel': self.max_parallel_tasks
        }


class WorkloadBalancer:
    """
    Balance workload across agents.
    
    Features:
    - Monitor agent load
    - Redistribute tasks
    - Prevent overload
    """
    
    def __init__(self, max_load_per_agent: int = 5):
        self.max_load_per_agent = max_load_per_agent
        self.agent_loads: Dict[str, int] = {}
    
    def can_assign(self, agent_id: str) -> bool:
        """Check if agent can accept more work"""
        current_load = self.agent_loads.get(agent_id, 0)
        return current_load < self.max_load_per_agent
    
    def assign_task(self, agent_id: str) -> bool:
        """Assign task to agent (increment load)"""
        if self.can_assign(agent_id):
            self.agent_loads[agent_id] = self.agent_loads.get(agent_id, 0) + 1
            return True
        return False
    
    def complete_task(self, agent_id: str) -> None:
        """Task completed (decrement load)"""
        if agent_id in self.agent_loads:
            self.agent_loads[agent_id] = max(0, self.agent_loads[agent_id] - 1)
    
    def get_least_loaded_agent(self, available_agents: List[str]) -> Optional[str]:
        """Get agent with lowest current load"""
        if not available_agents:
            return None
        
        return min(available_agents, key=lambda a: self.agent_loads.get(a, 0))
    
    def get_load_distribution(self) -> Dict[str, Any]:
        """Get current load distribution"""
        if not self.agent_loads:
            return {'total_load': 0, 'agents': 0}
        
        return {
            'total_load': sum(self.agent_loads.values()),
            'agents': len(self.agent_loads),
            'average_load': sum(self.agent_loads.values()) / len(self.agent_loads),
            'max_load': max(self.agent_loads.values()),
            'by_agent': self.agent_loads.copy()
        }
    
    def rebalance(
        self,
        agent_tasks: Dict[str, List[str]]
    ) -> Dict[str, List[str]]:
        """Rebalance tasks across agents"""
        # Calculate current loads
        loads = {agent: len(tasks) for agent, tasks in agent_tasks.items()}
        
        if not loads:
            return agent_tasks
        
        avg_load = sum(loads.values()) / len(loads)
        
        # Find overloaded and underloaded agents
        overloaded = [a for a, l in loads.items() if l > avg_load + 1]
        underloaded = [a for a, l in loads.items() if l < avg_load - 1]
        
        # Redistribute
        new_assignments = {agent: tasks.copy() for agent, tasks in agent_tasks.items()}
        
        for over_agent in overloaded:
            while loads[over_agent] > avg_load and underloaded:
                under_agent = underloaded[0]
                
                # Move task
                if new_assignments[over_agent]:
                    task = new_assignments[over_agent].pop()
                    new_assignments[under_agent].append(task)
                    
                    loads[over_agent] -= 1
                    loads[under_agent] += 1
                    
                    # Update underloaded list
                    if loads[under_agent] >= avg_load:
                        underloaded.pop(0)
                else:
                    break
        
        return new_assignments


class SupervisorEngine:
    """
    Comprehensive supervisor engine.
    
    Features:
    - Multiple supervisor modes
    - Intelligent routing
    - Task distribution
    - Workload balancing
    """
    
    def __init__(
        self,
        mode: SupervisorMode = SupervisorMode.ACTIVE,
        enable_balancing: bool = True
    ):
        self.mode = mode
        self.enable_balancing = enable_balancing
        
        self.router = AgentRouter()
        self.distributor = TaskDistributor()
        
        if enable_balancing:
            self.balancer = WorkloadBalancer()
    
    def supervise(
        self,
        tasks: List[Dict[str, Any]],
        agents: Dict[str, Dict[str, Any]],
        agent_status: Dict[str, AgentStatus]
    ) -> Dict[str, Any]:
        """Supervise task execution"""
        results = {
            'routes': [],
            'assignments': {},
            'queued': []
        }
        
        for task in tasks:
            # Route task
            route = self.router.route_task(task, agents, agent_status)
            results['routes'].append(route)
            
            if route.decision == RoutingDecision.ASSIGN_PRIMARY:
                # Assign to primary agent
                if self.enable_balancing:
                    agent_id = route.assigned_agents[0]
                    if self.balancer.can_assign(agent_id):
                        self.balancer.assign_task(agent_id)
                        results['assignments'][task['id']] = agent_id
                    else:
                        results['queued'].append(task['id'])
                else:
                    results['assignments'][task['id']] = route.assigned_agents[0]
            
            elif route.decision == RoutingDecision.QUEUE:
                results['queued'].append(task['id'])
        
        return results
    
    def get_supervisor_summary(self) -> Dict[str, Any]:
        """Get supervisor statistics"""
        summary = {
            'mode': self.mode.value,
            'routing_stats': self.router.get_routing_stats(),
            'distribution_stats': self.distributor.get_distribution_summary()
        }
        
        if self.enable_balancing:
            summary['load_distribution'] = self.balancer.get_load_distribution()
        
        return summary
