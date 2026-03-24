"""
Multi-Agent Core
================

Core agent definitions and multi-agent system management.
"""

from typing import Dict, List, Optional, Any, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class AgentType(Enum):
    """Types of agents"""
    REACTIVE = "reactive"  # Stimulus-response
    DELIBERATIVE = "deliberative"  # Planning-based
    HYBRID = "hybrid"  # Reactive + deliberative
    LEARNING = "learning"  # Adaptive
    COGNITIVE = "cognitive"  # Reasoning-based
    UTILITY = "utility"  # Utility maximizing


class AgentRole(Enum):
    """Agent roles in multi-agent system"""
    COORDINATOR = "coordinator"  # Coordinates other agents
    EXECUTOR = "executor"  # Executes tasks
    MONITOR = "monitor"  # Observes and reports
    ADVISOR = "advisor"  # Provides recommendations
    SPECIALIST = "specialist"  # Domain expert
    GENERALIST = "generalist"  # Multi-domain
    FACILITATOR = "facilitator"  # Enables collaboration


class AgentState(Enum):
    """Agent operational states"""
    IDLE = "idle"
    BUSY = "busy"
    WAITING = "waiting"
    COMMUNICATING = "communicating"
    PLANNING = "planning"
    EXECUTING = "executing"
    LEARNING = "learning"
    OFFLINE = "offline"


@dataclass
class AgentCapability:
    """Capability of an agent"""
    capability_id: str
    name: str
    description: str
    
    # Proficiency level (0.0-1.0)
    proficiency: float = 0.5
    
    # Resource requirements
    time_cost: float = 1.0  # Time units
    resource_cost: float = 1.0  # Resource units
    
    # Constraints
    prerequisites: List[str] = field(default_factory=list)
    
    def can_perform(self, available_resources: float) -> bool:
        """Check if capability can be performed"""
        return available_resources >= self.resource_cost


@dataclass
class AgentGoal:
    """Goal for an agent"""
    goal_id: str
    description: str
    
    # Priority (higher = more important)
    priority: float = 1.0
    
    # Deadline
    deadline: Optional[datetime] = None
    
    # Success criteria
    success_condition: Optional[Callable] = None
    
    # Status
    is_achieved: bool = False
    progress: float = 0.0
    
    def check_success(self, state: Dict[str, Any]) -> bool:
        """Check if goal is achieved"""
        if self.success_condition:
            return self.success_condition(state)
        return self.is_achieved


@dataclass
class Agent:
    """
    Autonomous agent in multi-agent system
    
    Can perceive, reason, communicate, and act
    """
    agent_id: str
    name: str
    
    # Agent properties
    agent_type: AgentType = AgentType.HYBRID
    role: AgentRole = AgentRole.EXECUTOR
    
    # Capabilities
    capabilities: Dict[str, AgentCapability] = field(default_factory=dict)
    
    # Goals
    goals: List[AgentGoal] = field(default_factory=list)
    
    # State
    state: AgentState = AgentState.IDLE
    
    # Resources
    available_resources: float = 100.0
    max_resources: float = 100.0
    
    # Knowledge
    beliefs: Dict[str, Any] = field(default_factory=dict)
    knowledge: Dict[str, Any] = field(default_factory=dict)
    
    # Communication
    inbox: List[Any] = field(default_factory=list)  # Messages
    outbox: List[Any] = field(default_factory=list)
    
    # Relationships
    trusted_agents: Set[str] = field(default_factory=set)
    collaborators: Set[str] = field(default_factory=set)
    
    # Metrics
    tasks_completed: int = 0
    messages_sent: int = 0
    messages_received: int = 0
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_capability(self, capability: AgentCapability):
        """Add capability to agent"""
        self.capabilities[capability.capability_id] = capability
    
    def has_capability(self, capability_id: str) -> bool:
        """Check if agent has capability"""
        return capability_id in self.capabilities
    
    def get_capability_proficiency(self, capability_id: str) -> float:
        """Get proficiency level for capability"""
        if capability_id in self.capabilities:
            return self.capabilities[capability_id].proficiency
        return 0.0
    
    def add_goal(self, goal: AgentGoal):
        """Add goal to agent"""
        self.goals.append(goal)
        # Sort by priority
        self.goals.sort(key=lambda g: g.priority, reverse=True)
    
    def get_active_goals(self) -> List[AgentGoal]:
        """Get goals not yet achieved"""
        return [g for g in self.goals if not g.is_achieved]
    
    def receive_message(self, message: Any):
        """Receive message"""
        self.inbox.append(message)
        self.messages_received += 1
    
    def send_message(self, message: Any):
        """Send message"""
        self.outbox.append(message)
        self.messages_sent += 1
    
    def update_belief(self, key: str, value: Any):
        """Update belief"""
        self.beliefs[key] = value
    
    def trust_agent(self, agent_id: str):
        """Add agent to trusted set"""
        self.trusted_agents.add(agent_id)
    
    def collaborate_with(self, agent_id: str):
        """Mark agent as collaborator"""
        self.collaborators.add(agent_id)
    
    def consume_resources(self, amount: float) -> bool:
        """Consume resources, return success"""
        if self.available_resources >= amount:
            self.available_resources -= amount
            return True
        return False
    
    def replenish_resources(self, amount: float):
        """Replenish resources"""
        self.available_resources = min(
            self.available_resources + amount,
            self.max_resources
        )
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        return {
            'agent_id': self.agent_id,
            'name': self.name,
            'type': self.agent_type.value,
            'role': self.role.value,
            'state': self.state.value,
            'capabilities': len(self.capabilities),
            'active_goals': len(self.get_active_goals()),
            'resources': f"{self.available_resources}/{self.max_resources}",
            'tasks_completed': self.tasks_completed,
            'messages_sent': self.messages_sent,
            'messages_received': self.messages_received,
            'collaborators': len(self.collaborators)
        }


class MultiAgentModule:
    """
    Multi-Agent System
    
    Manages multiple autonomous agents
    """
    
    def __init__(self):
        # Agents
        self.agents: Dict[str, Agent] = {}
        
        # Active tasks
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self.stats = {
            'total_agents': 0,
            'total_messages': 0,
            'total_tasks': 0,
            'tasks_completed': 0
        }
    
    def add_agent(self, agent: Agent):
        """Add agent to system"""
        self.agents[agent.agent_id] = agent
        self.stats['total_agents'] = len(self.agents)
    
    def create_agent(
        self,
        name: str,
        agent_type: AgentType = AgentType.HYBRID,
        role: AgentRole = AgentRole.EXECUTOR,
        capabilities: Optional[List[AgentCapability]] = None
    ) -> Agent:
        """Create and add agent"""
        agent = Agent(
            agent_id=f"agent_{uuid.uuid4().hex[:8]}",
            name=name,
            agent_type=agent_type,
            role=role
        )
        
        if capabilities:
            for cap in capabilities:
                agent.add_capability(cap)
        
        self.add_agent(agent)
        
        return agent
    
    def remove_agent(self, agent_id: str):
        """Remove agent from system"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            self.stats['total_agents'] = len(self.agents)
    
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """Get agent by ID"""
        return self.agents.get(agent_id)
    
    def get_agents_by_role(self, role: AgentRole) -> List[Agent]:
        """Get all agents with specific role"""
        return [
            agent for agent in self.agents.values()
            if agent.role == role
        ]
    
    def get_agents_by_capability(
        self,
        capability_id: str,
        min_proficiency: float = 0.0
    ) -> List[Agent]:
        """Get agents with specific capability"""
        result = []
        
        for agent in self.agents.values():
            if agent.has_capability(capability_id):
                proficiency = agent.get_capability_proficiency(capability_id)
                if proficiency >= min_proficiency:
                    result.append(agent)
        
        # Sort by proficiency
        result.sort(
            key=lambda a: a.get_capability_proficiency(capability_id),
            reverse=True
        )
        
        return result
    
    def get_available_agents(self) -> List[Agent]:
        """Get agents in idle state"""
        return [
            agent for agent in self.agents.values()
            if agent.state == AgentState.IDLE
        ]
    
    def broadcast_message(self, message: Any, sender_id: Optional[str] = None):
        """Broadcast message to all agents"""
        for agent in self.agents.values():
            if sender_id is None or agent.agent_id != sender_id:
                agent.receive_message(message)
                self.stats['total_messages'] += 1
    
    def send_message(
        self,
        from_agent: str,
        to_agent: str,
        message: Any
    ):
        """Send message between agents"""
        sender = self.get_agent(from_agent)
        receiver = self.get_agent(to_agent)
        
        if sender and receiver:
            sender.send_message(message)
            receiver.receive_message(message)
            self.stats['total_messages'] += 1
    
    def assign_task(
        self,
        task_id: str,
        agent_id: str,
        task_data: Dict[str, Any]
    ):
        """Assign task to agent"""
        agent = self.get_agent(agent_id)
        
        if agent:
            self.active_tasks[task_id] = {
                'task_id': task_id,
                'agent_id': agent_id,
                'task_data': task_data,
                'status': 'assigned',
                'assigned_at': datetime.now()
            }
            
            agent.state = AgentState.BUSY
            self.stats['total_tasks'] += 1
    
    def complete_task(self, task_id: str):
        """Mark task as completed"""
        if task_id in self.active_tasks:
            task = self.active_tasks[task_id]
            task['status'] = 'completed'
            task['completed_at'] = datetime.now()
            
            agent = self.get_agent(task['agent_id'])
            if agent:
                agent.tasks_completed += 1
                agent.state = AgentState.IDLE
            
            self.stats['tasks_completed'] += 1
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status"""
        agents_by_state = {}
        for agent in self.agents.values():
            state = agent.state.value
            agents_by_state[state] = agents_by_state.get(state, 0) + 1
        
        agents_by_role = {}
        for agent in self.agents.values():
            role = agent.role.value
            agents_by_role[role] = agents_by_role.get(role, 0) + 1
        
        return {
            'total_agents': self.stats['total_agents'],
            'agents_by_state': agents_by_state,
            'agents_by_role': agents_by_role,
            'total_messages': self.stats['total_messages'],
            'total_tasks': self.stats['total_tasks'],
            'tasks_completed': self.stats['tasks_completed'],
            'active_tasks': len([
                t for t in self.active_tasks.values()
                if t['status'] != 'completed'
            ])
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        return self.stats.copy()
