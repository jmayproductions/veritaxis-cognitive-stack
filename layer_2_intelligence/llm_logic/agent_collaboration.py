"""
Function #8: Multi-Agent Collaboration
======================================

Multi-agent coordination patterns inspired by LangGraph/LangChain 2025.

Features:
- Agent communication protocols
- Task delegation and coordination
- Shared workspace and message passing
- Role-based agent orchestration
- Consensus and voting mechanisms

Integration: Audit Logging for agent interactions and consensus decisions
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
from uuid import uuid4

try:
    from .audit_trail import AuditTrail, EventType
except ImportError:
    AuditTrail = None
    EventType = None

logger = logging.getLogger(__name__)


# Enums

class AgentRole(Enum):
    """Agent role types"""
    COORDINATOR = "coordinator"  # Manages workflow
    WORKER = "worker"  # Executes tasks
    REVIEWER = "reviewer"  # Reviews outputs
    SPECIALIST = "specialist"  # Domain expert
    CRITIC = "critic"  # Provides critique


class MessageType(Enum):
    """Message types in agent communication"""
    REQUEST = "request"  # Task request
    RESPONSE = "response"  # Task response
    QUERY = "query"  # Information query
    BROADCAST = "broadcast"  # Broadcast to all
    DELEGATION = "delegation"  # Delegate task
    CONSENSUS = "consensus"  # Consensus request
    VOTE = "vote"  # Vote on decision


class TaskStatus(Enum):
    """Status of collaborative tasks"""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ConsensusStrategy(Enum):
    """Consensus building strategies"""
    MAJORITY = "majority"  # Simple majority
    UNANIMOUS = "unanimous"  # All must agree
    WEIGHTED = "weighted"  # Weighted by expertise
    THRESHOLD = "threshold"  # Meet threshold


# Data Classes

@dataclass
class Message:
    """Message in agent communication"""
    id: str = field(default_factory=lambda: str(uuid4()))
    sender_id: str = ""
    receiver_id: Optional[str] = None  # None = broadcast
    message_type: MessageType = MessageType.REQUEST
    content: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    reply_to: Optional[str] = None  # Reply to message ID
    priority: int = 0  # Higher = more urgent


@dataclass
class AgentProfile:
    """Agent profile and capabilities"""
    id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    role: AgentRole = AgentRole.WORKER
    capabilities: List[str] = field(default_factory=list)
    expertise_areas: List[str] = field(default_factory=list)
    trust_score: float = 1.0  # 0-1 trust level
    max_concurrent_tasks: int = 3


@dataclass
class Task:
    """Collaborative task"""
    id: str = field(default_factory=lambda: str(uuid4()))
    description: str = ""
    required_capabilities: List[str] = field(default_factory=list)
    assigned_to: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    priority: int = 0
    result: Optional[Any] = None
    error: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    dependencies: List[str] = field(default_factory=list)  # Task IDs


@dataclass
class ConsensusRequest:
    """Request for consensus decision"""
    id: str = field(default_factory=lambda: str(uuid4()))
    question: str = ""
    options: List[str] = field(default_factory=list)
    strategy: ConsensusStrategy = ConsensusStrategy.MAJORITY
    threshold: float = 0.5  # For threshold strategy
    votes: Dict[str, str] = field(default_factory=dict)  # agent_id -> option
    weights: Dict[str, float] = field(default_factory=dict)  # agent_id -> weight
    deadline: Optional[datetime] = None


@dataclass
class CollaborationMetrics:
    """Metrics for collaboration session"""
    total_messages: int = 0
    total_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    average_response_time: float = 0.0
    agent_participation: Dict[str, int] = field(default_factory=dict)


# Agent Base Class

class CollaborativeAgent(ABC):
    """
    Base class for collaborative agents
    
    Agents can:
    - Send and receive messages
    - Execute tasks
    - Vote on decisions
    - Collaborate with other agents
    """
    
    def __init__(self, profile: AgentProfile):
        self.profile = profile
        self.inbox: List[Message] = []
        self.outbox: List[Message] = []
        self.current_tasks: Set[str] = set()
        self.is_active = False
    
    @abstractmethod
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming message and optionally respond"""
        pass
    
    @abstractmethod
    async def execute_task(self, task: Task) -> Any:
        """Execute a task"""
        pass
    
    def can_handle_task(self, task: Task) -> bool:
        """Check if agent can handle task"""
        # Check capabilities
        for cap in task.required_capabilities:
            if cap not in self.profile.capabilities:
                return False
        
        # Check capacity
        if len(self.current_tasks) >= self.profile.max_concurrent_tasks:
            return False
        
        return True
    
    async def send_message(
        self,
        receiver_id: Optional[str],
        message_type: MessageType,
        content: Dict[str, Any],
        reply_to: Optional[str] = None,
        priority: int = 0
    ) -> Message:
        """Send message to another agent"""
        message = Message(
            sender_id=self.profile.id,
            receiver_id=receiver_id,
            message_type=message_type,
            content=content,
            reply_to=reply_to,
            priority=priority
        )
        self.outbox.append(message)
        logger.info(f"Agent {self.profile.name} sent {message_type.value} to {receiver_id or 'all'}")
        return message
    
    def receive_message(self, message: Message) -> None:
        """Receive message"""
        self.inbox.append(message)
        logger.debug(f"Agent {self.profile.name} received {message.message_type.value}")


# Message Bus

class MessageBus:
    """
    Central message bus for agent communication
    
    Features:
    - Message routing
    - Priority queuing
    - Broadcast support
    - Message history
    """
    
    def __init__(self):
        self.agents: Dict[str, CollaborativeAgent] = {}
        self.message_history: List[Message] = []
        self.pending_messages: List[Message] = []
    
    def register_agent(self, agent: CollaborativeAgent) -> None:
        """Register agent with message bus"""
        self.agents[agent.profile.id] = agent
        logger.info(f"Registered agent: {agent.profile.name} ({agent.profile.role.value})")
    
    def unregister_agent(self, agent_id: str) -> None:
        """Unregister agent"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            logger.info(f"Unregistered agent: {agent_id}")
    
    async def send_message(self, message: Message) -> None:
        """Send message through bus"""
        self.message_history.append(message)
        
        if message.receiver_id:
            # Direct message
            if message.receiver_id in self.agents:
                self.agents[message.receiver_id].receive_message(message)
            else:
                logger.warning(f"Agent {message.receiver_id} not found")
        else:
            # Broadcast
            for agent in self.agents.values():
                if agent.profile.id != message.sender_id:
                    agent.receive_message(message)
        
        logger.debug(f"Message {message.id} routed")
    
    async def broadcast(
        self,
        sender_id: str,
        content: Dict[str, Any],
        message_type: MessageType = MessageType.BROADCAST
    ) -> None:
        """Broadcast message to all agents"""
        message = Message(
            sender_id=sender_id,
            receiver_id=None,
            message_type=message_type,
            content=content
        )
        await self.send_message(message)
    
    def get_messages_for_agent(
        self,
        agent_id: str,
        message_type: Optional[MessageType] = None
    ) -> List[Message]:
        """Get messages for specific agent"""
        messages = [
            msg for msg in self.message_history
            if msg.receiver_id == agent_id or msg.receiver_id is None
        ]
        
        if message_type:
            messages = [msg for msg in messages if msg.message_type == message_type]
        
        return messages


# Task Coordinator

class TaskCoordinator:
    """
    Coordinates task distribution and execution
    
    Features:
    - Task assignment based on capabilities
    - Dependency resolution
    - Load balancing
    - Task monitoring
    """
    
    def __init__(self, message_bus: MessageBus):
        self.message_bus = message_bus
        self.tasks: Dict[str, Task] = {}
        self.task_queue: List[Task] = []
    
    def add_task(self, task: Task) -> None:
        """Add task to queue"""
        self.tasks[task.id] = task
        self.task_queue.append(task)
        logger.info(f"Task added: {task.description}")
    
    def _get_capable_agents(self, task: Task) -> List[CollaborativeAgent]:
        """Get agents capable of handling task"""
        capable = []
        for agent in self.message_bus.agents.values():
            if agent.can_handle_task(task):
                capable.append(agent)
        return capable
    
    def _select_best_agent(
        self,
        agents: List[CollaborativeAgent],
        task: Task
    ) -> Optional[CollaborativeAgent]:
        """Select best agent for task"""
        if not agents:
            return None
        
        # Score agents
        scores = []
        for agent in agents:
            score = 0.0
            
            # Trust score
            score += agent.profile.trust_score * 10
            
            # Load (prefer less loaded)
            load = len(agent.current_tasks) / agent.profile.max_concurrent_tasks
            score += (1 - load) * 5
            
            # Expertise match
            expertise_match = sum(
                1 for area in task.required_capabilities
                if area in agent.profile.expertise_areas
            )
            score += expertise_match * 3
            
            scores.append((agent, score))
        
        # Return highest scoring
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[0][0]
    
    async def assign_task(self, task: Task) -> bool:
        """Assign task to capable agent"""
        # Check dependencies
        for dep_id in task.dependencies:
            if dep_id in self.tasks:
                dep = self.tasks[dep_id]
                if dep.status != TaskStatus.COMPLETED:
                    logger.warning(f"Task {task.id} has unmet dependency: {dep_id}")
                    return False
        
        # Find capable agents
        capable_agents = self._get_capable_agents(task)
        if not capable_agents:
            logger.warning(f"No capable agents for task: {task.description}")
            return False
        
        # Select best agent
        agent = self._select_best_agent(capable_agents, task)
        if not agent:
            return False
        
        # Assign task
        task.assigned_to = agent.profile.id
        task.status = TaskStatus.ASSIGNED
        agent.current_tasks.add(task.id)
        
        # Send delegation message
        message = Message(
            sender_id="coordinator",
            receiver_id=agent.profile.id,
            message_type=MessageType.DELEGATION,
            content={
                "task_id": task.id,
                "description": task.description,
                "priority": task.priority
            }
        )
        await self.message_bus.send_message(message)
        
        logger.info(f"Task {task.id} assigned to {agent.profile.name}")
        return True
    
    async def execute_assigned_tasks(self) -> None:
        """Execute all assigned tasks"""
        for task in self.tasks.values():
            if task.status == TaskStatus.ASSIGNED and task.assigned_to:
                agent = self.message_bus.agents.get(task.assigned_to)
                if agent:
                    try:
                        task.status = TaskStatus.IN_PROGRESS
                        result = await agent.execute_task(task)
                        task.result = result
                        task.status = TaskStatus.COMPLETED
                        task.completed_at = datetime.now()
                        agent.current_tasks.discard(task.id)
                        logger.info(f"Task {task.id} completed by {agent.profile.name}")
                    except Exception as e:
                        task.status = TaskStatus.FAILED
                        task.error = str(e)
                        agent.current_tasks.discard(task.id)
                        logger.error(f"Task {task.id} failed: {e}")
    
    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get status of task"""
        task = self.tasks.get(task_id)
        return task.status if task else None


# Consensus Manager

class ConsensusManager:
    """
    Manages consensus decision-making
    
    Features:
    - Multiple consensus strategies
    - Weighted voting
    - Deadline enforcement
    - Vote collection
    """
    
    def __init__(
        self,
        message_bus: MessageBus,
        enable_audit: bool = True
    ):
        self.message_bus = message_bus
        self.requests: Dict[str, ConsensusRequest] = {}
        self.enable_audit = enable_audit
        
        # Security components
        self.audit = AuditTrail() if enable_audit else None
    
    def create_request(
        self,
        question: str,
        options: List[str],
        strategy: ConsensusStrategy = ConsensusStrategy.MAJORITY,
        threshold: float = 0.5,
        weights: Optional[Dict[str, float]] = None
    ) -> ConsensusRequest:
        """Create consensus request"""
        request = ConsensusRequest(
            question=question,
            options=options,
            strategy=strategy,
            threshold=threshold,
            weights=weights or {}
        )
        self.requests[request.id] = request
        logger.info(f"Created consensus request: {question}")
        return request
    
    async def broadcast_request(self, request: ConsensusRequest) -> None:
        """Broadcast consensus request to all agents"""
        await self.message_bus.broadcast(
            sender_id="consensus_manager",
            content={
                "request_id": request.id,
                "question": request.question,
                "options": request.options
            },
            message_type=MessageType.CONSENSUS
        )
        logger.info(f"Broadcast consensus request: {request.id}")
    
    def record_vote(
        self,
        request_id: str,
        agent_id: str,
        option: str
    ) -> bool:
        """Record agent vote"""
        if request_id not in self.requests:
            return False
        
        request = self.requests[request_id]
        if option not in request.options:
            logger.warning(f"Invalid option: {option}")
            return False
        
        request.votes[agent_id] = option
        
        # Audit vote submission
        if self.enable_audit:
            self.audit.log_event(
                event_type=EventType.LLM_CALL,
                component="agent_collaboration",
                user_id=agent_id,
                details={
                    "action": "vote_recorded",
                    "request_id": request_id,
                    "agent_id": agent_id,
                    "option": option,
                    "total_votes": len(request.votes),
                    "strategy": request.strategy.value
                }
            )
        
        logger.info(f"Vote recorded: {agent_id} -> {option}")
        return True
    
    def calculate_result(self, request_id: str) -> Optional[str]:
        """Calculate consensus result"""
        if request_id not in self.requests:
            return None
        
        request = self.requests[request_id]
        
        result = None
        if request.strategy == ConsensusStrategy.MAJORITY:
            result = self._majority_vote(request)
        elif request.strategy == ConsensusStrategy.UNANIMOUS:
            result = self._unanimous_vote(request)
        elif request.strategy == ConsensusStrategy.WEIGHTED:
            result = self._weighted_vote(request)
        elif request.strategy == ConsensusStrategy.THRESHOLD:
            result = self._threshold_vote(request)
        
        # Audit consensus result
        if self.enable_audit and result is not None:
            self.audit.log_event(
                event_type=EventType.COMPLETION,
                component="agent_collaboration",
                details={
                    "action": "consensus_reached",
                    "request_id": request_id,
                    "question": request.question,
                    "result": result,
                    "strategy": request.strategy.value,
                    "total_votes": len(request.votes),
                    "options": request.options
                }
            )
        
        return result
    
    def _majority_vote(self, request: ConsensusRequest) -> Optional[str]:
        """Simple majority voting"""
        if not request.votes:
            return None
        
        vote_counts = {}
        for option in request.options:
            vote_counts[option] = sum(1 for v in request.votes.values() if v == option)
        
        max_votes = max(vote_counts.values())
        winners = [opt for opt, count in vote_counts.items() if count == max_votes]
        
        return winners[0] if len(winners) == 1 else None
    
    def _unanimous_vote(self, request: ConsensusRequest) -> Optional[str]:
        """Unanimous voting - all must agree"""
        if not request.votes:
            return None
        
        votes = list(request.votes.values())
        if len(set(votes)) == 1:
            return votes[0]
        return None
    
    def _weighted_vote(self, request: ConsensusRequest) -> Optional[str]:
        """Weighted voting by expertise"""
        if not request.votes:
            return None
        
        weighted_counts = {}
        for option in request.options:
            weighted_counts[option] = 0.0
        
        for agent_id, option in request.votes.items():
            weight = request.weights.get(agent_id, 1.0)
            weighted_counts[option] += weight
        
        max_weight = max(weighted_counts.values())
        winners = [opt for opt, weight in weighted_counts.items() if weight == max_weight]
        
        return winners[0] if len(winners) == 1 else None
    
    def _threshold_vote(self, request: ConsensusRequest) -> Optional[str]:
        """Threshold voting - option must meet threshold"""
        if not request.votes:
            return None
        
        total_votes = len(request.votes)
        for option in request.options:
            count = sum(1 for v in request.votes.values() if v == option)
            if count / total_votes >= request.threshold:
                return option
        
        return None


# Collaboration Session

class CollaborationSession:
    """
    Complete multi-agent collaboration session
    
    Combines:
    - Message bus
    - Task coordination
    - Consensus management
    - Metrics tracking
    """
    
    def __init__(self):
        self.message_bus = MessageBus()
        self.task_coordinator = TaskCoordinator(self.message_bus)
        self.consensus_manager = ConsensusManager(self.message_bus)
        self.metrics = CollaborationMetrics()
        self.is_running = False
    
    def add_agent(self, agent: CollaborativeAgent) -> None:
        """Add agent to session"""
        self.message_bus.register_agent(agent)
        self.metrics.agent_participation[agent.profile.id] = 0
    
    def remove_agent(self, agent_id: str) -> None:
        """Remove agent from session"""
        self.message_bus.unregister_agent(agent_id)
    
    async def start(self) -> None:
        """Start collaboration session"""
        self.is_running = True
        logger.info("Collaboration session started")
    
    async def stop(self) -> None:
        """Stop collaboration session"""
        self.is_running = False
        logger.info("Collaboration session stopped")
    
    async def add_task(self, task: Task) -> None:
        """Add and assign task"""
        self.task_coordinator.add_task(task)
        self.metrics.total_tasks += 1
        await self.task_coordinator.assign_task(task)
    
    async def execute_tasks(self) -> None:
        """Execute all pending tasks"""
        await self.task_coordinator.execute_assigned_tasks()
        
        # Update metrics
        for task in self.task_coordinator.tasks.values():
            if task.status == TaskStatus.COMPLETED:
                self.metrics.completed_tasks += 1
            elif task.status == TaskStatus.FAILED:
                self.metrics.failed_tasks += 1
    
    async def request_consensus(
        self,
        question: str,
        options: List[str],
        strategy: ConsensusStrategy = ConsensusStrategy.MAJORITY
    ) -> Optional[str]:
        """Request consensus decision"""
        request = self.consensus_manager.create_request(question, options, strategy)
        await self.consensus_manager.broadcast_request(request)
        
        # Wait for votes (in real scenario, would have timeout)
        await asyncio.sleep(0.1)
        
        return self.consensus_manager.calculate_result(request.id)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get collaboration metrics"""
        return {
            "total_messages": len(self.message_bus.message_history),
            "total_tasks": self.metrics.total_tasks,
            "completed_tasks": self.metrics.completed_tasks,
            "failed_tasks": self.metrics.failed_tasks,
            "success_rate": self.metrics.completed_tasks / self.metrics.total_tasks if self.metrics.total_tasks > 0 else 0,
            "active_agents": len(self.message_bus.agents),
            "agent_participation": self.metrics.agent_participation
        }


# Helper Functions

def create_simple_worker(name: str, capabilities: List[str]) -> AgentProfile:
    """Create simple worker agent profile"""
    return AgentProfile(
        name=name,
        role=AgentRole.WORKER,
        capabilities=capabilities,
        expertise_areas=capabilities
    )


def create_coordinator_profile(name: str) -> AgentProfile:
    """Create coordinator agent profile"""
    return AgentProfile(
        name=name,
        role=AgentRole.COORDINATOR,
        capabilities=["coordinate", "delegate", "monitor"],
        max_concurrent_tasks=10
    )


# Example Agent Implementation

class SimpleWorkerAgent(CollaborativeAgent):
    """Simple worker agent that executes tasks"""
    
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process message"""
        if message.message_type == MessageType.DELEGATION:
            # Acknowledge task
            return await self.send_message(
                receiver_id=message.sender_id,
                message_type=MessageType.RESPONSE,
                content={"status": "acknowledged"},
                reply_to=message.id
            )
        return None
    
    async def execute_task(self, task: Task) -> Any:
        """Execute task"""
        # Simulate work
        await asyncio.sleep(0.01)
        return f"Completed: {task.description}"


if __name__ == "__main__":
    # Example usage
    async def main():
        print("Multi-Agent Collaboration Example")
        print("=" * 60)
        
        # Create session
        session = CollaborationSession()
        await session.start()
        
        # Create agents
        agent1 = SimpleWorkerAgent(create_simple_worker("Worker1", ["coding", "testing"]))
        agent2 = SimpleWorkerAgent(create_simple_worker("Worker2", ["design", "review"]))
        
        session.add_agent(agent1)
        session.add_agent(agent2)
        
        # Add tasks
        task1 = Task(
            description="Write code",
            required_capabilities=["coding"],
            priority=1
        )
        task2 = Task(
            description="Design UI",
            required_capabilities=["design"],
            priority=2
        )
        
        await session.add_task(task1)
        await session.add_task(task2)
        
        # Execute tasks
        await session.execute_tasks()
        
        # Get metrics
        metrics = session.get_metrics()
        print(f"\nMetrics: {metrics}")
        
        await session.stop()
        
        print("\n✅ Multi-agent collaboration complete!")
    
    asyncio.run(main())
