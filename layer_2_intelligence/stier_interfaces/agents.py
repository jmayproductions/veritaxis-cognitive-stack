"""
Agent Interfaces - Protocol Definitions
=========================================

Defines protocols (interfaces) for agent systems and coordination.

These protocols enable:
- Type-safe contracts for agent implementations
- Single agent execution and lifecycle
- Multi-agent coordination and collaboration
- Supervisor patterns and hierarchies
- Agent communication and state management

Protocols defined:
1. IAgent - Base agent interface
2. ISupervisor - Supervisor/coordinator agent
3. IMultiAgentSystem - Multi-agent orchestration

Usage:
    from S_TIER_LLM_CORE.interfaces import IAgent
    
    class MyAgent:
        async def execute(self, task: str, context: dict) -> dict:
            # Implementation
            pass
    
    # Type checking ensures protocol compliance
    agent: IAgent = MyAgent()
"""

from typing import Protocol, Dict, List, Any, Optional, Union, Callable
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


# ═══════════════════════════════════════════════════════════════════════════
# Data Structures
# ═══════════════════════════════════════════════════════════════════════════

class AgentStatus(Enum):
    """Agent execution status"""
    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    WAITING = "waiting"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class MessageType(Enum):
    """Agent communication message types"""
    TASK = "task"
    QUERY = "query"
    RESPONSE = "response"
    UPDATE = "update"
    REQUEST = "request"
    COMMAND = "command"
    NOTIFICATION = "notification"


class CoordinationMode(Enum):
    """Multi-agent coordination modes"""
    HIERARCHICAL = "hierarchical"      # Tree structure with supervisor
    PEER_TO_PEER = "peer_to_peer"      # Equal agents collaborate
    PIPELINE = "pipeline"              # Sequential processing
    BLACKBOARD = "blackboard"          # Shared knowledge space
    MARKET = "market"                  # Auction/bidding based


@dataclass
class AgentMessage:
    """Message between agents"""
    message_id: str
    sender_id: str
    receiver_id: str
    message_type: MessageType
    content: Any
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class AgentTask:
    """Task for agent execution"""
    task_id: str
    description: str
    requirements: Dict[str, Any]
    constraints: Dict[str, Any]
    priority: int
    deadline: Optional[datetime]
    metadata: Dict[str, Any]


@dataclass
class AgentResult:
    """Result from agent execution"""
    task_id: str
    agent_id: str
    status: AgentStatus
    output: Any
    reasoning: List[str]
    metrics: Dict[str, Any]
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class AgentState:
    """Current state of an agent"""
    agent_id: str
    status: AgentStatus
    current_task: Optional[str]
    capabilities: List[str]
    resources: Dict[str, Any]
    performance: Dict[str, float]
    last_updated: datetime


@dataclass
class TeamComposition:
    """Composition of multi-agent team"""
    team_id: str
    agent_ids: List[str]
    coordination_mode: CoordinationMode
    roles: Dict[str, str]              # agent_id -> role
    communication_graph: Dict[str, List[str]]  # agent_id -> [connected agents]
    metadata: Dict[str, Any]


# ═══════════════════════════════════════════════════════════════════════════
# Base Agent Interface
# ═══════════════════════════════════════════════════════════════════════════

class IAgent(Protocol):
    """
    Base protocol for autonomous agents.
    
    All agent implementations should conform to this interface.
    Provides standard methods for task execution, state management,
    and capability queries.
    """
    
    async def execute(
        self,
        task: AgentTask,
        context: Optional[Dict[str, Any]] = None,
    ) -> AgentResult:
        """
        Execute a task.
        
        Args:
            task: Task to execute
            context: Additional execution context
        
        Returns:
            Execution result with output and metadata
        """
        ...
    
    async def plan(
        self,
        task: AgentTask,
    ) -> List[Dict[str, Any]]:
        """
        Create execution plan for task.
        
        Args:
            task: Task to plan for
        
        Returns:
            List of planned steps
        """
        ...
    
    def get_capabilities(self) -> List[str]:
        """
        Get agent capabilities.
        
        Returns:
            List of capability identifiers
        """
        ...
    
    def can_handle(
        self,
        task: AgentTask,
    ) -> bool:
        """
        Check if agent can handle task.
        
        Args:
            task: Task to check
        
        Returns:
            True if agent can handle task
        """
        ...
    
    def get_state(self) -> AgentState:
        """
        Get current agent state.
        
        Returns:
            Current state snapshot
        """
        ...
    
    async def pause(self) -> bool:
        """
        Pause current execution.
        
        Returns:
            True if paused successfully
        """
        ...
    
    async def resume(self) -> bool:
        """
        Resume paused execution.
        
        Returns:
            True if resumed successfully
        """
        ...
    
    async def cancel(self, task_id: str) -> bool:
        """
        Cancel a running task.
        
        Args:
            task_id: Task to cancel
        
        Returns:
            True if cancelled successfully
        """
        ...
    
    def get_performance_metrics(self) -> Dict[str, float]:
        """
        Get agent performance metrics.
        
        Returns:
            Dictionary of metrics (success_rate, avg_duration, etc.)
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Supervisor Agent Interface
# ═══════════════════════════════════════════════════════════════════════════

class ISupervisor(Protocol):
    """
    Protocol for supervisor/coordinator agents.
    
    Supervisors manage and coordinate multiple sub-agents,
    decompose complex tasks, and orchestrate execution.
    """
    
    async def delegate(
        self,
        task: AgentTask,
        agent_id: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AgentResult:
        """
        Delegate task to specific agent.
        
        Args:
            task: Task to delegate
            agent_id: Target agent ID
            context: Delegation context
        
        Returns:
            Result from delegated execution
        """
        ...
    
    async def decompose_task(
        self,
        task: AgentTask,
    ) -> List[AgentTask]:
        """
        Decompose complex task into subtasks.
        
        Args:
            task: Task to decompose
        
        Returns:
            List of subtasks
        """
        ...
    
    async def assign_tasks(
        self,
        tasks: List[AgentTask],
    ) -> Dict[str, str]:
        """
        Assign tasks to agents optimally.
        
        Args:
            tasks: Tasks to assign
        
        Returns:
            Mapping of task_id to agent_id
        """
        ...
    
    def register_agent(
        self,
        agent_id: str,
        capabilities: List[str],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Register an agent under supervision.
        
        Args:
            agent_id: Agent identifier
            capabilities: Agent capabilities
            metadata: Additional metadata
        
        Returns:
            True if registered successfully
        """
        ...
    
    def unregister_agent(
        self,
        agent_id: str,
    ) -> bool:
        """
        Unregister an agent.
        
        Args:
            agent_id: Agent to unregister
        
        Returns:
            True if unregistered successfully
        """
        ...
    
    def get_available_agents(
        self,
        capability: Optional[str] = None,
    ) -> List[str]:
        """
        Get available agents.
        
        Args:
            capability: Filter by capability
        
        Returns:
            List of available agent IDs
        """
        ...
    
    async def monitor_progress(
        self,
        task_id: str,
    ) -> Dict[str, Any]:
        """
        Monitor task progress.
        
        Args:
            task_id: Task to monitor
        
        Returns:
            Progress information
        """
        ...
    
    async def handle_failure(
        self,
        task_id: str,
        agent_id: str,
        error: Exception,
    ) -> AgentResult:
        """
        Handle agent failure.
        
        Args:
            task_id: Failed task
            agent_id: Agent that failed
            error: Exception that occurred
        
        Returns:
            Recovery result
        """
        ...
    
    def get_team_metrics(self) -> Dict[str, Any]:
        """
        Get team performance metrics.
        
        Returns:
            Aggregated team metrics
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Multi-Agent System Interface
# ═══════════════════════════════════════════════════════════════════════════

class IMultiAgentSystem(Protocol):
    """
    Protocol for multi-agent system orchestration.
    
    Manages agent teams, communication, and collaborative problem solving.
    """
    
    async def create_team(
        self,
        agent_ids: List[str],
        coordination_mode: CoordinationMode,
        roles: Optional[Dict[str, str]] = None,
    ) -> str:
        """
        Create agent team.
        
        Args:
            agent_ids: Agents in team
            coordination_mode: How team coordinates
            roles: Optional role assignments
        
        Returns:
            Team ID
        """
        ...
    
    async def execute_collaborative(
        self,
        task: AgentTask,
        team_id: str,
    ) -> AgentResult:
        """
        Execute task collaboratively.
        
        Args:
            task: Task for team
            team_id: Team to use
        
        Returns:
            Collaborative result
        """
        ...
    
    async def send_message(
        self,
        message: AgentMessage,
    ) -> bool:
        """
        Send message between agents.
        
        Args:
            message: Message to send
        
        Returns:
            True if delivered
        """
        ...
    
    async def broadcast(
        self,
        sender_id: str,
        content: Any,
        message_type: MessageType = MessageType.NOTIFICATION,
        team_id: Optional[str] = None,
    ) -> int:
        """
        Broadcast message to agents.
        
        Args:
            sender_id: Sender agent
            content: Message content
            message_type: Type of message
            team_id: Broadcast to specific team (all if None)
        
        Returns:
            Number of agents reached
        """
        ...
    
    def get_team_composition(
        self,
        team_id: str,
    ) -> TeamComposition:
        """
        Get team composition.
        
        Args:
            team_id: Team identifier
        
        Returns:
            Team composition details
        """
        ...
    
    async def negotiate(
        self,
        task: AgentTask,
        agent_ids: List[str],
    ) -> str:
        """
        Negotiate task assignment.
        
        Args:
            task: Task to negotiate
            agent_ids: Potential agents
        
        Returns:
            Selected agent ID
        """
        ...
    
    def get_communication_history(
        self,
        agent_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[AgentMessage]:
        """
        Get communication history.
        
        Args:
            agent_id: Filter by agent (all if None)
            limit: Maximum messages to return
        
        Returns:
            List of messages
        """
        ...
    
    async def consensus(
        self,
        question: str,
        team_id: str,
        threshold: float = 0.7,
    ) -> Dict[str, Any]:
        """
        Reach consensus on question.
        
        Args:
            question: Question for consensus
            team_id: Team to query
            threshold: Agreement threshold
        
        Returns:
            Consensus result with agreement level
        """
        ...
    
    def dissolve_team(
        self,
        team_id: str,
    ) -> bool:
        """
        Dissolve agent team.
        
        Args:
            team_id: Team to dissolve
        
        Returns:
            True if dissolved
        """
        ...
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """
        Get system-wide metrics.
        
        Returns:
            System performance metrics
        """
        ...


__all__ = [
    # Enums
    "AgentStatus",
    "MessageType",
    "CoordinationMode",
    # Data structures
    "AgentMessage",
    "AgentTask",
    "AgentResult",
    "AgentState",
    "TeamComposition",
    # Protocols
    "IAgent",
    "ISupervisor",
    "IMultiAgentSystem",
]
