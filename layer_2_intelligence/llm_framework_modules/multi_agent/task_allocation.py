"""
Task Allocation
===============

Allocate tasks to agents based on capabilities and workload.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
import heapq


class AllocationStrategy(Enum):
    """Task allocation strategies"""
    RANDOM = "random"  # Random assignment
    ROUND_ROBIN = "round_robin"  # Distribute evenly
    BEST_FIT = "best_fit"  # Best capability match
    LOAD_BALANCE = "load_balance"  # Balance workload
    AUCTION = "auction"  # Bid-based allocation
    CONTRACT_NET = "contract_net"  # Contract net protocol


@dataclass
class ResourceConstraint:
    """Resource constraint for task allocation"""
    resource_type: str
    min_required: float
    max_available: float
    
    def is_satisfied(self, available: float) -> bool:
        """Check if constraint is satisfied"""
        return self.min_required <= available <= self.max_available


@dataclass
class Allocation:
    """Task allocation to agent"""
    allocation_id: str
    task_id: str
    agent_id: str
    
    # Allocation details
    allocated_at: Any  # datetime
    
    # Scores
    capability_match: float = 0.0  # How well capabilities match
    workload_score: float = 0.0  # Workload impact
    overall_score: float = 0.0  # Combined score
    
    # Status
    is_accepted: bool = False
    is_completed: bool = False
    
    def accept(self):
        """Accept allocation"""
        self.is_accepted = True
    
    def complete(self):
        """Mark as completed"""
        self.is_completed = True


class SkillMatcher:
    """
    Match tasks to agents based on skills/capabilities
    
    Uses capability matching and proficiency scoring
    """
    
    def __init__(self):
        # Capability requirements cache
        self.requirements_cache: Dict[str, List[str]] = {}
    
    def calculate_match_score(
        self,
        task_capabilities: List[str],
        agent_capabilities: Dict[str, Any],
        proficiency_weights: bool = True
    ) -> float:
        """
        Calculate how well agent matches task
        
        Returns score 0.0-1.0
        """
        if not task_capabilities:
            return 1.0
        
        total_score = 0.0
        
        for cap in task_capabilities:
            if cap in agent_capabilities:
                if proficiency_weights:
                    # Use proficiency level
                    proficiency = agent_capabilities[cap].proficiency
                    total_score += proficiency
                else:
                    # Binary match
                    total_score += 1.0
        
        # Normalize
        return total_score / len(task_capabilities)
    
    def find_best_match(
        self,
        task_capabilities: List[str],
        agents: List[Any],
        min_score: float = 0.5
    ) -> Optional[Any]:
        """Find best matching agent for task"""
        best_agent = None
        best_score = 0.0
        
        for agent in agents:
            score = self.calculate_match_score(
                task_capabilities,
                agent.capabilities
            )
            
            if score >= min_score and score > best_score:
                best_score = score
                best_agent = agent
        
        return best_agent
    
    def rank_agents(
        self,
        task_capabilities: List[str],
        agents: List[Any]
    ) -> List[Tuple[Any, float]]:
        """Rank agents by match score"""
        rankings = []
        
        for agent in agents:
            score = self.calculate_match_score(
                task_capabilities,
                agent.capabilities
            )
            rankings.append((agent, score))
        
        # Sort by score descending
        rankings.sort(key=lambda x: x[1], reverse=True)
        
        return rankings


class WorkloadBalancer:
    """
    Balance workload across agents
    
    Tracks agent workloads and distributes tasks evenly
    """
    
    def __init__(self):
        # Current workload per agent
        self.workloads: Dict[str, float] = {}
        
        # Task assignments
        self.assignments: Dict[str, List[str]] = {}  # {agent_id: [task_ids]}
    
    def get_workload(self, agent_id: str) -> float:
        """Get current workload for agent"""
        return self.workloads.get(agent_id, 0.0)
    
    def assign_task(
        self,
        agent_id: str,
        task_id: str,
        task_effort: float
    ):
        """Assign task to agent"""
        # Update workload
        current = self.workloads.get(agent_id, 0.0)
        self.workloads[agent_id] = current + task_effort
        
        # Track assignment
        if agent_id not in self.assignments:
            self.assignments[agent_id] = []
        self.assignments[agent_id].append(task_id)
    
    def complete_task(
        self,
        agent_id: str,
        task_id: str,
        task_effort: float
    ):
        """Mark task as complete and reduce workload"""
        if agent_id in self.workloads:
            self.workloads[agent_id] = max(
                0.0,
                self.workloads[agent_id] - task_effort
            )
        
        # Remove from assignments
        if agent_id in self.assignments:
            if task_id in self.assignments[agent_id]:
                self.assignments[agent_id].remove(task_id)
    
    def find_least_loaded_agent(
        self,
        agents: List[Any]
    ) -> Optional[Any]:
        """Find agent with least workload"""
        if not agents:
            return None
        
        return min(
            agents,
            key=lambda a: self.get_workload(a.agent_id)
        )
    
    def get_balanced_allocation(
        self,
        agents: List[Any],
        tasks: List[Any]
    ) -> Dict[str, List[str]]:
        """
        Allocate tasks to balance workload
        
        Returns {agent_id: [task_ids]}
        """
        allocation: Dict[str, List[str]] = {
            agent.agent_id: [] for agent in agents
        }
        
        # Sort tasks by effort (descending)
        sorted_tasks = sorted(
            tasks,
            key=lambda t: t.estimated_effort,
            reverse=True
        )
        
        # Greedy allocation to least loaded agent
        for task in sorted_tasks:
            least_loaded = self.find_least_loaded_agent(agents)
            
            if least_loaded:
                allocation[least_loaded.agent_id].append(task.task_id)
                self.assign_task(
                    least_loaded.agent_id,
                    task.task_id,
                    task.estimated_effort
                )
        
        return allocation


class TaskAllocator:
    """
    Task allocation system
    
    Combines skill matching and load balancing
    """
    
    def __init__(self, strategy: AllocationStrategy = AllocationStrategy.BEST_FIT):
        self.strategy = strategy
        
        # Components
        self.skill_matcher = SkillMatcher()
        self.workload_balancer = WorkloadBalancer()
        
        # Allocations
        self.allocations: Dict[str, Allocation] = {}
        
        # Round-robin counter
        self.round_robin_index = 0
        
        # Statistics
        self.stats = {
            'total_allocations': 0,
            'accepted_allocations': 0,
            'completed_allocations': 0
        }
    
    def allocate_task(
        self,
        task: Any,
        agents: List[Any],
        constraints: Optional[List[ResourceConstraint]] = None
    ) -> Optional[Allocation]:
        """Allocate task to agent"""
        # Filter agents based on constraints
        eligible_agents = self._filter_by_constraints(agents, constraints)
        
        if not eligible_agents:
            return None
        
        # Select agent based on strategy
        selected_agent = self._select_agent(task, eligible_agents)
        
        if not selected_agent:
            return None
        
        # Create allocation
        from datetime import datetime
        
        allocation = Allocation(
            allocation_id=f"alloc_{len(self.allocations)}",
            task_id=task.task_id,
            agent_id=selected_agent.agent_id,
            allocated_at=datetime.now()
        )
        
        # Calculate scores
        allocation.capability_match = self.skill_matcher.calculate_match_score(
            task.required_capabilities,
            selected_agent.capabilities
        )
        
        allocation.workload_score = 1.0 - min(
            1.0,
            self.workload_balancer.get_workload(selected_agent.agent_id) / 100.0
        )
        
        allocation.overall_score = (
            allocation.capability_match * 0.7 +
            allocation.workload_score * 0.3
        )
        
        self.allocations[allocation.allocation_id] = allocation
        self.stats['total_allocations'] += 1
        
        # Update workload
        self.workload_balancer.assign_task(
            selected_agent.agent_id,
            task.task_id,
            task.estimated_effort
        )
        
        return allocation
    
    def _filter_by_constraints(
        self,
        agents: List[Any],
        constraints: Optional[List[ResourceConstraint]]
    ) -> List[Any]:
        """Filter agents by resource constraints"""
        if not constraints:
            return agents
        
        eligible = []
        
        for agent in agents:
            satisfies_all = True
            
            for constraint in constraints:
                available = agent.available_resources
                
                if not constraint.is_satisfied(available):
                    satisfies_all = False
                    break
            
            if satisfies_all:
                eligible.append(agent)
        
        return eligible
    
    def _select_agent(
        self,
        task: Any,
        agents: List[Any]
    ) -> Optional[Any]:
        """Select agent based on allocation strategy"""
        if self.strategy == AllocationStrategy.RANDOM:
            import random
            return random.choice(agents) if agents else None
        
        elif self.strategy == AllocationStrategy.ROUND_ROBIN:
            if not agents:
                return None
            selected = agents[self.round_robin_index % len(agents)]
            self.round_robin_index += 1
            return selected
        
        elif self.strategy == AllocationStrategy.BEST_FIT:
            return self.skill_matcher.find_best_match(
                task.required_capabilities,
                agents
            )
        
        elif self.strategy == AllocationStrategy.LOAD_BALANCE:
            return self.workload_balancer.find_least_loaded_agent(agents)
        
        return None
    
    def accept_allocation(self, allocation_id: str):
        """Accept allocation"""
        if allocation_id in self.allocations:
            self.allocations[allocation_id].accept()
            self.stats['accepted_allocations'] += 1
    
    def complete_allocation(self, allocation_id: str, task_effort: float):
        """Complete allocation"""
        if allocation_id in self.allocations:
            allocation = self.allocations[allocation_id]
            allocation.complete()
            
            self.stats['completed_allocations'] += 1
            
            # Update workload
            self.workload_balancer.complete_task(
                allocation.agent_id,
                allocation.task_id,
                task_effort
            )
    
    def get_agent_allocations(self, agent_id: str) -> List[Allocation]:
        """Get all allocations for agent"""
        return [
            alloc for alloc in self.allocations.values()
            if alloc.agent_id == agent_id
        ]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get allocation statistics"""
        return {
            **self.stats,
            'acceptance_rate': (
                self.stats['accepted_allocations'] / self.stats['total_allocations']
                if self.stats['total_allocations'] > 0 else 0.0
            ),
            'completion_rate': (
                self.stats['completed_allocations'] / self.stats['total_allocations']
                if self.stats['total_allocations'] > 0 else 0.0
            )
        }
