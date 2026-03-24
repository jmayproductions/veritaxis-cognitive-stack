"""
Agent Collaboration
===================

Collaborative problem solving and team formation.
"""

from typing import Dict, List, Optional, Any, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class CollaborationPattern(Enum):
    """Collaboration patterns"""
    PARALLEL = "parallel"  # Work independently on parts
    SEQUENTIAL = "sequential"  # Pass work in sequence
    HIERARCHICAL = "hierarchical"  # Coordinator + workers
    PEER_TO_PEER = "peer_to_peer"  # Equal collaboration
    MASTER_SLAVE = "master_slave"  # Master controls slaves
    BLACKBOARD = "blackboard"  # Shared workspace


@dataclass
class SharedKnowledge:
    """Shared knowledge base for collaboration"""
    knowledge_id: str
    
    # Knowledge content
    knowledge: Dict[str, Any] = field(default_factory=dict)
    
    # Contributors
    contributors: Set[str] = field(default_factory=set)
    
    # Access control
    readers: Set[str] = field(default_factory=set)
    writers: Set[str] = field(default_factory=set)
    
    # Version tracking
    version: int = 1
    last_updated: datetime = field(default_factory=datetime.now)
    
    def can_read(self, agent_id: str) -> bool:
        """Check if agent can read"""
        return agent_id in self.readers or agent_id in self.writers
    
    def can_write(self, agent_id: str) -> bool:
        """Check if agent can write"""
        return agent_id in self.writers
    
    def update(self, agent_id: str, key: str, value: Any) -> bool:
        """Update knowledge"""
        if not self.can_write(agent_id):
            return False
        
        self.knowledge[key] = value
        self.contributors.add(agent_id)
        self.version += 1
        self.last_updated = datetime.now()
        
        return True
    
    def get(self, agent_id: str, key: str) -> Optional[Any]:
        """Get knowledge"""
        if not self.can_read(agent_id):
            return None
        
        return self.knowledge.get(key)


@dataclass
class RoleAssignment:
    """Role assignment in team"""
    agent_id: str
    role: str
    responsibilities: List[str] = field(default_factory=list)
    
    # Authority
    can_coordinate: bool = False
    can_delegate: bool = False
    
    # Status
    is_active: bool = True


@dataclass
class CollaborativeTask:
    """Task requiring collaboration"""
    task_id: str
    name: str
    description: str
    
    # Decomposition
    subtasks: List[str] = field(default_factory=list)
    
    # Requirements
    required_agents: int = 1
    required_capabilities: Set[str] = field(default_factory=set)
    
    # Collaboration pattern
    pattern: CollaborationPattern = CollaborationPattern.PEER_TO_PEER
    
    # Shared resources
    shared_knowledge: Optional[SharedKnowledge] = None
    
    # Team
    team_members: Set[str] = field(default_factory=set)
    
    # Progress
    progress: float = 0.0
    completed_subtasks: Set[str] = field(default_factory=set)
    
    # Results
    results: Dict[str, Any] = field(default_factory=dict)
    
    def add_team_member(self, agent_id: str):
        """Add agent to team"""
        self.team_members.add(agent_id)
    
    def complete_subtask(self, subtask_id: str):
        """Mark subtask as complete"""
        self.completed_subtasks.add(subtask_id)
        
        # Update progress
        if self.subtasks:
            self.progress = len(self.completed_subtasks) / len(self.subtasks)


class TeamFormation:
    """
    Form teams for collaborative tasks
    
    Assembles agents into effective teams
    """
    
    def __init__(self):
        # Teams
        self.teams: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self.total_teams_formed = 0
    
    def form_team(
        self,
        task: CollaborativeTask,
        available_agents: List[Any],
        team_size: Optional[int] = None
    ) -> Optional[str]:
        """
        Form team for task
        
        Returns team ID
        """
        # Determine team size
        if team_size is None:
            team_size = max(
                task.required_agents,
                len(task.required_capabilities)
            )
        
        # Select agents
        selected_agents = self._select_team_members(
            task,
            available_agents,
            team_size
        )
        
        if len(selected_agents) < task.required_agents:
            return None
        
        # Create team
        team_id = f"team_{uuid.uuid4().hex[:8]}"
        
        team = {
            'team_id': team_id,
            'task': task,
            'members': [a.agent_id for a in selected_agents],
            'role_assignments': {},
            'formed_at': datetime.now(),
            'is_active': True
        }
        
        # Assign roles
        team['role_assignments'] = self._assign_roles(
            task,
            selected_agents
        )
        
        # Add members to task
        for agent in selected_agents:
            task.add_team_member(agent.agent_id)
        
        self.teams[team_id] = team
        self.total_teams_formed += 1
        
        return team_id
    
    def _select_team_members(
        self,
        task: CollaborativeTask,
        agents: List[Any],
        team_size: int
    ) -> List[Any]:
        """Select team members"""
        selected = []
        
        # First, select agents with required capabilities
        capabilities_covered = set()
        
        for cap in task.required_capabilities:
            # Find agent with this capability
            for agent in agents:
                if agent.has_capability(cap) and agent not in selected:
                    selected.append(agent)
                    capabilities_covered.add(cap)
                    break
        
        # Fill remaining spots with best available agents
        remaining_agents = [a for a in agents if a not in selected]
        
        while len(selected) < team_size and remaining_agents:
            # Select agent with most capabilities
            best_agent = max(
                remaining_agents,
                key=lambda a: len(a.capabilities)
            )
            selected.append(best_agent)
            remaining_agents.remove(best_agent)
        
        return selected
    
    def _assign_roles(
        self,
        task: CollaborativeTask,
        agents: List[Any]
    ) -> Dict[str, RoleAssignment]:
        """Assign roles to team members"""
        assignments = {}
        
        # Select coordinator (if hierarchical)
        if task.pattern == CollaborationPattern.HIERARCHICAL:
            # Agent with most capabilities becomes coordinator
            coordinator = max(agents, key=lambda a: len(a.capabilities))
            
            assignments[coordinator.agent_id] = RoleAssignment(
                agent_id=coordinator.agent_id,
                role="coordinator",
                can_coordinate=True,
                can_delegate=True
            )
            
            # Others are workers
            for agent in agents:
                if agent.agent_id != coordinator.agent_id:
                    assignments[agent.agent_id] = RoleAssignment(
                        agent_id=agent.agent_id,
                        role="worker"
                    )
        
        else:
            # Peer roles
            for agent in agents:
                assignments[agent.agent_id] = RoleAssignment(
                    agent_id=agent.agent_id,
                    role="peer"
                )
        
        return assignments
    
    def dissolve_team(self, team_id: str):
        """Dissolve team"""
        if team_id in self.teams:
            self.teams[team_id]['is_active'] = False


class CollaborationFramework:
    """
    Collaborative problem solving framework
    
    Manages collaborative tasks and team coordination
    """
    
    def __init__(self):
        self.team_formation = TeamFormation()
        
        # Tasks
        self.collaborative_tasks: Dict[str, CollaborativeTask] = {}
        
        # Shared knowledge bases
        self.knowledge_bases: Dict[str, SharedKnowledge] = {}
        
        # Statistics
        self.stats = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'active_teams': 0
        }
    
    def create_collaborative_task(
        self,
        name: str,
        description: str,
        required_agents: int,
        pattern: CollaborationPattern = CollaborationPattern.PEER_TO_PEER,
        **kwargs
    ) -> CollaborativeTask:
        """Create collaborative task"""
        task = CollaborativeTask(
            task_id=f"collab_task_{uuid.uuid4().hex[:8]}",
            name=name,
            description=description,
            required_agents=required_agents,
            pattern=pattern,
            **kwargs
        )
        
        # Create shared knowledge base
        kb = SharedKnowledge(
            knowledge_id=f"kb_{task.task_id}"
        )
        task.shared_knowledge = kb
        self.knowledge_bases[kb.knowledge_id] = kb
        
        self.collaborative_tasks[task.task_id] = task
        self.stats['total_tasks'] += 1
        
        return task
    
    def form_team_for_task(
        self,
        task_id: str,
        available_agents: List[Any]
    ) -> Optional[str]:
        """Form team for task"""
        if task_id not in self.collaborative_tasks:
            return None
        
        task = self.collaborative_tasks[task_id]
        
        team_id = self.team_formation.form_team(task, available_agents)
        
        if team_id:
            self.stats['active_teams'] += 1
            
            # Grant knowledge base access to team
            for agent_id in task.team_members:
                task.shared_knowledge.readers.add(agent_id)
                task.shared_knowledge.writers.add(agent_id)
        
        return team_id
    
    def update_shared_knowledge(
        self,
        task_id: str,
        agent_id: str,
        key: str,
        value: Any
    ) -> bool:
        """Update shared knowledge"""
        if task_id not in self.collaborative_tasks:
            return False
        
        task = self.collaborative_tasks[task_id]
        
        if task.shared_knowledge:
            return task.shared_knowledge.update(agent_id, key, value)
        
        return False
    
    def get_shared_knowledge(
        self,
        task_id: str,
        agent_id: str,
        key: str
    ) -> Optional[Any]:
        """Get shared knowledge"""
        if task_id not in self.collaborative_tasks:
            return None
        
        task = self.collaborative_tasks[task_id]
        
        if task.shared_knowledge:
            return task.shared_knowledge.get(agent_id, key)
        
        return None
    
    def complete_task(self, task_id: str, results: Dict[str, Any]):
        """Complete collaborative task"""
        if task_id in self.collaborative_tasks:
            task = self.collaborative_tasks[task_id]
            task.results = results
            task.progress = 1.0
            
            self.stats['completed_tasks'] += 1
    
    def get_task_progress(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task progress"""
        if task_id not in self.collaborative_tasks:
            return None
        
        task = self.collaborative_tasks[task_id]
        
        return {
            'task_id': task.task_id,
            'name': task.name,
            'progress': task.progress,
            'team_size': len(task.team_members),
            'subtasks_total': len(task.subtasks),
            'subtasks_completed': len(task.completed_subtasks),
            'pattern': task.pattern.value
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get collaboration statistics"""
        return {
            **self.stats,
            'team_formation': {
                'total_teams_formed': self.team_formation.total_teams_formed
            },
            'completion_rate': (
                self.stats['completed_tasks'] / self.stats['total_tasks']
                if self.stats['total_tasks'] > 0 else 0.0
            )
        }
