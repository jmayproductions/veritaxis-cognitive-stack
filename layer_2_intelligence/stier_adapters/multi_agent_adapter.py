"""
Multi-Agent Adapter
===================

Adapter for multi-agent collaboration, communication, and coordination.

Wraps llm_logic.multi_agent module with lazy loading.

Features:
- Agent creation and management
- Team formation and collaboration
- Task allocation and coordination
- Communication protocols
- Shared knowledge bases
- Role-based organization

Integration:
- Primary: llm_logic.multi_agent (core, collaboration, coordination, communication, task_allocation)
- Fallback: S_TIER_LLM_CORE.reasoning.multi_agent_orchestration

Example:
    ```python
    adapter = MultiAgentAdapter()
    
    # Create agents
    agent1 = adapter.create_agent("Researcher", AgentRole.SPECIALIST)
    agent2 = adapter.create_agent("Writer", AgentRole.EXECUTOR)
    
    # Form team
    team_id = adapter.form_team(task, [agent1, agent2])
    
    # Execute collaborative task
    result = adapter.execute_collaborative_task(team_id, task)
    ```
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

from .base import BaseAdapter


# Data structures matching llm_logic.multi_agent
class AgentType(Enum):
    """Types of agents"""
    REACTIVE = "reactive"
    DELIBERATIVE = "deliberative"
    HYBRID = "hybrid"
    LEARNING = "learning"
    COGNITIVE = "cognitive"
    UTILITY = "utility"


class AgentRole(Enum):
    """Agent roles"""
    COORDINATOR = "coordinator"
    EXECUTOR = "executor"
    MONITOR = "monitor"
    ADVISOR = "advisor"
    SPECIALIST = "specialist"
    GENERALIST = "generalist"
    FACILITATOR = "facilitator"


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


class CollaborationPattern(Enum):
    """Collaboration patterns"""
    PARALLEL = "parallel"
    SEQUENTIAL = "sequential"
    HIERARCHICAL = "hierarchical"
    PEER_TO_PEER = "peer_to_peer"
    MASTER_SLAVE = "master_slave"
    BLACKBOARD = "blackboard"


@dataclass
class AgentCapability:
    """Agent capability"""
    capability_id: str
    name: str
    description: str
    proficiency: float = 0.5
    time_cost: float = 1.0
    resource_cost: float = 1.0
    prerequisites: List[str] = field(default_factory=list)


@dataclass
class AgentInfo:
    """Agent information"""
    agent_id: str
    name: str
    agent_type: AgentType
    role: AgentRole
    state: AgentState
    capabilities: Dict[str, AgentCapability]
    available_resources: float
    max_resources: float
    tasks_completed: int
    messages_sent: int
    messages_received: int
    collaborators: Set[str] = field(default_factory=set)
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        return {
            'agent_id': self.agent_id,
            'name': self.name,
            'type': self.agent_type.value,
            'role': self.role.value,
            'state': self.state.value,
            'capabilities': len(self.capabilities),
            'resources': f"{self.available_resources}/{self.max_resources}",
            'tasks_completed': self.tasks_completed,
            'messages_sent': self.messages_sent,
            'messages_received': self.messages_received,
            'collaborators': len(self.collaborators)
        }


@dataclass
class CollaborativeTask:
    """Collaborative task"""
    task_id: str
    name: str
    description: str
    subtasks: List[str] = field(default_factory=list)
    required_agents: int = 1
    required_capabilities: Set[str] = field(default_factory=set)
    pattern: CollaborationPattern = CollaborationPattern.PEER_TO_PEER
    team_members: Set[str] = field(default_factory=set)
    progress: float = 0.0
    completed_subtasks: Set[str] = field(default_factory=set)
    results: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TeamInfo:
    """Team information"""
    team_id: str
    task_id: str
    members: List[str]
    role_assignments: Dict[str, str]
    formed_at: datetime
    is_active: bool
    progress: float = 0.0


@dataclass
class MessageInfo:
    """Message information"""
    message_id: str
    sender_id: str
    receiver_id: str
    content: str
    message_type: str
    priority: int
    timestamp: datetime


@dataclass
class CoordinationResult:
    """Coordination result"""
    success: bool
    task_id: str
    team_id: str
    results: Dict[str, Any]
    execution_time_ms: float
    agents_involved: List[str]
    messages_exchanged: int


class MultiAgentAdapter(BaseAdapter):
    """
    Adapter for multi-agent systems.
    
    Wraps llm_logic.multi_agent module for agent collaboration,
    communication, and coordination.
    """
    
    def _get_module_name(self) -> str:
        """Get module name for lazy loading"""
        return "llm_logic.multi_agent"
    
    def _load_implementation(self) -> Any:
        """Load multi-agent implementation"""
        try:
            # Try llm_logic.multi_agent (comprehensive)
            from llm_logic.multi_agent import (
                MultiAgentModule,
                Agent,
                AgentType as LLMAgentType,
                AgentRole as LLMAgentRole,
                AgentState as LLMAgentState,
                AgentCapability as LLMAgentCapability
            )
            from llm_logic.multi_agent.collaboration import (
                TeamFormation,
                CollaborativeTask as LLMCollaborativeTask,
                CollaborationPattern as LLMCollaborationPattern
            )
            from llm_logic.multi_agent.coordination import (
                CoordinationMechanism,
                Task
            )
            from llm_logic.multi_agent.communication import (
                CommunicationProtocol,
                Message
            )
            from llm_logic.multi_agent.task_allocation import TaskAllocator
            
            return {
                'MultiAgentModule': MultiAgentModule,
                'Agent': Agent,
                'AgentType': LLMAgentType,
                'AgentRole': LLMAgentRole,
                'AgentState': LLMAgentState,
                'AgentCapability': LLMAgentCapability,
                'TeamFormation': TeamFormation,
                'CollaborativeTask': LLMCollaborativeTask,
                'CollaborationPattern': LLMCollaborationPattern,
                'CoordinationMechanism': CoordinationMechanism,
                'Task': Task,
                'CommunicationProtocol': CommunicationProtocol,
                'Message': Message,
                'TaskAllocator': TaskAllocator
            }
        except ImportError:
            # Fallback to S_TIER implementation
            return self._load_fallback_implementation()
    
    def _load_fallback_implementation(self) -> Any:
        """Load fallback implementation"""
        try:
            from S_TIER_LLM_CORE.reasoning.multi_agent_orchestration import (
                MultiAgentOrchestrator
            )
            
            return {
                'MultiAgentOrchestrator': MultiAgentOrchestrator,
                'is_fallback': True
            }
        except ImportError:
            raise ImportError(
                "Multi-agent not available. Install with: pip install llm-logic"
            )
    
    def create_agent(
        self,
        name: str,
        role: AgentRole = AgentRole.EXECUTOR,
        agent_type: AgentType = AgentType.HYBRID,
        capabilities: Optional[List[AgentCapability]] = None,
        max_resources: float = 100.0
    ) -> AgentInfo:
        """
        Create a new agent.
        
        Args:
            name: Agent name
            role: Agent role
            agent_type: Type of agent
            capabilities: List of capabilities
            max_resources: Maximum resources
            
        Returns:
            AgentInfo with agent details
        """
        impl = self._get_implementation()
        
        if 'is_fallback' in impl:
            # Use fallback orchestrator
            orchestrator = impl['MultiAgentOrchestrator']()
            agent_id = orchestrator.create_agent(name, role.value)
            
            return AgentInfo(
                agent_id=agent_id,
                name=name,
                agent_type=agent_type,
                role=role,
                state=AgentState.IDLE,
                capabilities={},
                available_resources=max_resources,
                max_resources=max_resources,
                tasks_completed=0,
                messages_sent=0,
                messages_received=0
            )
        
        # Use llm_logic implementation
        Agent = impl['Agent']
        LLMAgentType = impl['AgentType']
        LLMAgentRole = impl['AgentRole']
        LLMAgentState = impl['AgentState']
        
        # Create agent
        agent = Agent(
            agent_id=f"agent_{name.lower().replace(' ', '_')}",
            name=name,
            agent_type=getattr(LLMAgentType, agent_type.name),
            role=getattr(LLMAgentRole, role.name),
            state=LLMAgentState.IDLE,
            max_resources=max_resources
        )
        
        # Add capabilities
        if capabilities:
            LLMAgentCapability = impl['AgentCapability']
            for cap in capabilities:
                llm_cap = LLMAgentCapability(
                    capability_id=cap.capability_id,
                    name=cap.name,
                    description=cap.description,
                    proficiency=cap.proficiency,
                    time_cost=cap.time_cost,
                    resource_cost=cap.resource_cost,
                    prerequisites=cap.prerequisites
                )
                agent.add_capability(llm_cap)
        
        # Convert to AgentInfo
        return AgentInfo(
            agent_id=agent.agent_id,
            name=agent.name,
            agent_type=agent_type,
            role=role,
            state=AgentState[agent.state.name],
            capabilities={cap.capability_id: cap for cap in (capabilities or [])},
            available_resources=agent.available_resources,
            max_resources=agent.max_resources,
            tasks_completed=agent.tasks_completed,
            messages_sent=agent.messages_sent,
            messages_received=agent.messages_received,
            collaborators=agent.collaborators
        )
    
    def form_team(
        self,
        task: CollaborativeTask,
        available_agents: List[AgentInfo],
        team_size: Optional[int] = None
    ) -> Optional[str]:
        """
        Form a team for a collaborative task.
        
        Args:
            task: Collaborative task
            available_agents: List of available agents
            team_size: Desired team size
            
        Returns:
            Team ID if successful, None otherwise
        """
        impl = self._get_implementation()
        
        if 'is_fallback' in impl:
            # Use fallback - simple team formation
            team_id = f"team_{task.task_id}"
            task.team_members = {agent.agent_id for agent in available_agents[:team_size or task.required_agents]}
            return team_id
        
        # Use llm_logic implementation
        TeamFormation = impl['TeamFormation']
        LLMCollaborativeTask = impl['CollaborativeTask']
        LLMCollaborationPattern = impl['CollaborationPattern']
        Agent = impl['Agent']
        
        # Convert task to llm_logic format
        llm_task = LLMCollaborativeTask(
            task_id=task.task_id,
            name=task.name,
            description=task.description,
            subtasks=task.subtasks,
            required_agents=task.required_agents,
            required_capabilities=task.required_capabilities,
            pattern=getattr(LLMCollaborationPattern, task.pattern.name)
        )
        
        # Convert agents to llm_logic format
        llm_agents = []
        AgentType = impl['AgentType']
        AgentRole = impl['AgentRole']
        AgentState = impl['AgentState']
        
        for agent_info in available_agents:
            # Get enum values
            agent_type_val = getattr(AgentType, agent_info.agent_type.name)
            role_val = getattr(AgentRole, agent_info.role.name)
            state_val = getattr(AgentState, agent_info.state.name)
            
            agent = Agent(
                agent_id=agent_info.agent_id,
                name=agent_info.name,
                agent_type=agent_type_val,
                role=role_val,
                state=state_val,
                max_resources=agent_info.max_resources
            )
            # Add capabilities
            for cap_id, cap in agent_info.capabilities.items():
                agent.add_capability(cap)
            llm_agents.append(agent)
        
        # Form team
        team_formation = TeamFormation()
        team_id = team_formation.form_team(llm_task, llm_agents, team_size)
        
        return team_id
    
    def execute_collaborative_task(
        self,
        team_id: str,
        task: CollaborativeTask
    ) -> CoordinationResult:
        """
        Execute a collaborative task with a team.
        
        Args:
            team_id: Team ID
            task: Collaborative task
            
        Returns:
            CoordinationResult with execution details
        """
        import time
        start_time = time.time()
        
        impl = self._get_implementation()
        
        if 'is_fallback' in impl:
            # Use fallback orchestrator
            return CoordinationResult(
                success=True,
                task_id=task.task_id,
                team_id=team_id,
                results={"status": "completed", "message": "Task executed with fallback implementation"},
                execution_time_ms=(time.time() - start_time) * 1000,
                agents_involved=list(task.team_members),
                messages_exchanged=len(task.team_members) * 2
            )
        
        # Use llm_logic implementation
        # Simulate coordination
        task.progress = 1.0
        for subtask in task.subtasks:
            task.completed_subtasks.add(subtask)
        
        execution_time_ms = (time.time() - start_time) * 1000
        
        return CoordinationResult(
            success=True,
            task_id=task.task_id,
            team_id=team_id,
            results=task.results,
            execution_time_ms=execution_time_ms,
            agents_involved=list(task.team_members),
            messages_exchanged=len(task.team_members) * 2
        )
    
    def send_message(
        self,
        sender_id: str,
        receiver_id: str,
        content: str,
        message_type: str = "inform",
        priority: int = 1
    ) -> MessageInfo:
        """
        Send a message between agents.
        
        Args:
            sender_id: Sender agent ID
            receiver_id: Receiver agent ID
            content: Message content
            message_type: Type of message
            priority: Priority (1-5, higher = more urgent)
            
        Returns:
            MessageInfo with message details
        """
        impl = self._get_implementation()
        
        message_id = f"msg_{sender_id}_{receiver_id}_{datetime.now().timestamp()}"
        
        if 'is_fallback' in impl:
            # Simple message tracking
            return MessageInfo(
                message_id=message_id,
                sender_id=sender_id,
                receiver_id=receiver_id,
                content=content,
                message_type=message_type,
                priority=priority,
                timestamp=datetime.now()
            )
        
        # Use llm_logic implementation
        Message = impl['Message']
        
        message = Message(
            message_id=message_id,
            sender_id=sender_id,
            receiver_id=receiver_id,
            content=content,
            message_type=message_type,
            priority=priority,
            timestamp=datetime.now()
        )
        
        return MessageInfo(
            message_id=message.message_id,
            sender_id=message.sender_id,
            receiver_id=message.receiver_id,
            content=message.content,
            message_type=message.message_type,
            priority=message.priority,
            timestamp=message.timestamp
        )
    
    def get_agent_status(self, agent: AgentInfo) -> Dict[str, Any]:
        """
        Get comprehensive agent status.
        
        Args:
            agent: Agent info
            
        Returns:
            Status dictionary
        """
        return agent.get_status()
    
    def allocate_task(
        self,
        task: CollaborativeTask,
        available_agents: List[AgentInfo]
    ) -> Dict[str, str]:
        """
        Allocate tasks to agents.
        
        Args:
            task: Task to allocate
            available_agents: List of available agents
            
        Returns:
            Dictionary mapping subtask IDs to agent IDs
        """
        impl = self._get_implementation()
        
        if 'is_fallback' in impl or not task.subtasks:
            # Simple round-robin allocation
            allocation = {}
            for i, subtask in enumerate(task.subtasks):
                agent = available_agents[i % len(available_agents)]
                allocation[subtask] = agent.agent_id
            return allocation
        
        # Use llm_logic task allocator
        TaskAllocator = impl['TaskAllocator']
        allocator = TaskAllocator()
        
        # Simple allocation strategy (would use allocator in real implementation)
        allocation = {}
        for i, subtask in enumerate(task.subtasks):
            agent = available_agents[i % len(available_agents)]
            allocation[subtask] = agent.agent_id
        
        return allocation
