"""
MaySkull Agent Fusion v1.0.0

Unified agent registry with shared resources,
communication channels, and coordination protocols.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any, Set, Callable, Tuple
from uuid import UUID, uuid4
from dataclasses import dataclass, field
import threading
import asyncio
from collections import defaultdict
from enum import Enum

from .schemas import (
    AgentRegistration, FusionState, FusionResult
)


class AgentState(Enum):
    """Agent lifecycle states"""
    INITIALIZING = "initializing"
    READY = "ready"
    BUSY = "busy"
    PAUSED = "paused"
    ERROR = "error"
    TERMINATED = "terminated"


@dataclass
class AgentMessage:
    """Message between agents"""
    message_id: UUID
    timestamp: datetime
    sender: UUID
    recipients: List[UUID]
    message_type: str
    payload: Dict[str, Any]
    priority: int = 0
    ttl_seconds: int = 300
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentTask:
    """Task assigned to an agent"""
    task_id: UUID
    agent_id: UUID
    task_type: str
    payload: Dict[str, Any]
    status: str = "pending"  # pending, running, completed, failed
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@dataclass
class ResourceAllocation:
    """Resource allocated to an agent"""
    allocation_id: UUID
    agent_id: UUID
    resource_type: str
    amount: float
    unit: str
    expires_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CoordinationProtocol:
    """Protocol for agent coordination"""
    protocol_id: UUID
    name: str
    protocol_type: str  # consensus, leader_election, task_distribution
    participants: List[UUID]
    rules: Dict[str, Any]
    state: Dict[str, Any] = field(default_factory=dict)
    active: bool = True


class AgentFusionEngine:
    """
    MaySkull Agent Fusion Engine
    
    Provides:
    - Unified agent registry
    - Shared resource pool
    - Communication channels
    - Coordination protocols
    - Task distribution
    """
    
    def __init__(self):
        self._agents: Dict[UUID, AgentRegistration] = {}
        self._agent_states: Dict[UUID, AgentState] = {}
        self._messages: List[AgentMessage] = []
        self._tasks: Dict[UUID, AgentTask] = {}
        self._allocations: Dict[UUID, ResourceAllocation] = {}
        self._protocols: Dict[UUID, CoordinationProtocol] = {}
        
        self._type_index: Dict[str, Set[UUID]] = defaultdict(set)
        self._capability_index: Dict[str, Set[UUID]] = defaultdict(set)
        self._message_queues: Dict[UUID, List[AgentMessage]] = defaultdict(list)
        
        self._lock = threading.RLock()
        self._async_lock = asyncio.Lock()
        
        # Resource pools
        self._resource_pools: Dict[str, float] = {}
    
    # =========================================================================
    # AGENT REGISTRATION
    # =========================================================================
    
    def register_agent(
        self,
        name: str,
        agent_type: str,
        capabilities: List[str],
        version: str = "1.0.0",
        namespace: str = "default",
        resource_quota: Optional[Dict[str, float]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> AgentRegistration:
        """Register an agent"""
        with self._lock:
            agent = AgentRegistration(
                agent_id=uuid4(),
                name=name,
                agent_type=agent_type,
                version=version,
                namespace=namespace,
                capabilities=capabilities,
                resource_quota=resource_quota or {},
                metadata=metadata or {}
            )
            
            self._agents[agent.agent_id] = agent
            self._agent_states[agent.agent_id] = AgentState.INITIALIZING
            self._type_index[agent_type].add(agent.agent_id)
            
            for cap in capabilities:
                self._capability_index[cap].add(agent.agent_id)
            
            return agent
    
    def get_agent(self, agent_id: UUID) -> Optional[AgentRegistration]:
        """Get agent by ID"""
        return self._agents.get(agent_id)
    
    def get_agent_by_name(self, name: str, namespace: str = "default") -> Optional[AgentRegistration]:
        """Get agent by name and namespace"""
        for agent in self._agents.values():
            if agent.name == name and agent.namespace == namespace:
                return agent
        return None
    
    def list_agents(
        self,
        agent_type: Optional[str] = None,
        capability: Optional[str] = None,
        state: Optional[AgentState] = None
    ) -> List[AgentRegistration]:
        """List agents with optional filters"""
        if agent_type:
            agent_ids = self._type_index.get(agent_type, set())
        elif capability:
            agent_ids = self._capability_index.get(capability, set())
        else:
            agent_ids = set(self._agents.keys())
        
        agents = [self._agents[aid] for aid in agent_ids if aid in self._agents]
        
        if state:
            agents = [a for a in agents if self._agent_states.get(a.agent_id) == state]
        
        return agents
    
    def update_agent_state(self, agent_id: UUID, state: AgentState) -> bool:
        """Update agent state"""
        with self._lock:
            if agent_id not in self._agents:
                return False
            
            self._agent_states[agent_id] = state
            return True
    
    def get_agent_state(self, agent_id: UUID) -> Optional[AgentState]:
        """Get agent state"""
        return self._agent_states.get(agent_id)
    
    def deregister_agent(self, agent_id: UUID) -> bool:
        """Deregister an agent"""
        with self._lock:
            agent = self._agents.get(agent_id)
            if not agent:
                return False
            
            # Remove from indices
            self._type_index[agent.agent_type].discard(agent_id)
            for cap in agent.capabilities:
                self._capability_index[cap].discard(agent_id)
            
            # Clean up resources
            self._release_all_allocations(agent_id)
            
            del self._agents[agent_id]
            del self._agent_states[agent_id]
            self._message_queues.pop(agent_id, None)
            
            return True
    
    # =========================================================================
    # MESSAGING
    # =========================================================================
    
    def send_message(
        self,
        sender: UUID,
        recipients: List[UUID],
        message_type: str,
        payload: Dict[str, Any],
        priority: int = 0,
        ttl_seconds: int = 300
    ) -> AgentMessage:
        """Send a message between agents"""
        with self._lock:
            message = AgentMessage(
                message_id=uuid4(),
                timestamp=datetime.utcnow(),
                sender=sender,
                recipients=recipients,
                message_type=message_type,
                payload=payload,
                priority=priority,
                ttl_seconds=ttl_seconds
            )
            
            self._messages.append(message)
            
            # Add to recipient queues
            for recipient in recipients:
                if recipient in self._agents:
                    self._message_queues[recipient].append(message)
            
            return message
    
    def broadcast_message(
        self,
        sender: UUID,
        message_type: str,
        payload: Dict[str, Any],
        agent_type: Optional[str] = None,
        capability: Optional[str] = None
    ) -> AgentMessage:
        """Broadcast message to multiple agents"""
        if agent_type:
            recipients = list(self._type_index.get(agent_type, set()))
        elif capability:
            recipients = list(self._capability_index.get(capability, set()))
        else:
            recipients = [aid for aid in self._agents.keys() if aid != sender]
        
        return self.send_message(sender, recipients, message_type, payload)
    
    def receive_messages(
        self,
        agent_id: UUID,
        message_type: Optional[str] = None,
        limit: int = 100
    ) -> List[AgentMessage]:
        """Receive messages for an agent"""
        with self._lock:
            messages = self._message_queues.get(agent_id, [])
            
            # Filter expired messages
            now = datetime.utcnow()
            valid_messages = []
            for msg in messages:
                from datetime import timedelta
                if now - msg.timestamp < timedelta(seconds=msg.ttl_seconds):
                    if message_type is None or msg.message_type == message_type:
                        valid_messages.append(msg)
            
            # Sort by priority and timestamp
            valid_messages.sort(key=lambda m: (-m.priority, m.timestamp))
            
            # Remove from queue and return
            result = valid_messages[:limit]
            self._message_queues[agent_id] = [
                m for m in valid_messages[limit:] if m not in result
            ]
            
            return result
    
    # =========================================================================
    # TASK MANAGEMENT
    # =========================================================================
    
    def create_task(
        self,
        agent_id: UUID,
        task_type: str,
        payload: Dict[str, Any]
    ) -> Optional[AgentTask]:
        """Create a task for an agent"""
        with self._lock:
            if agent_id not in self._agents:
                return None
            
            task = AgentTask(
                task_id=uuid4(),
                agent_id=agent_id,
                task_type=task_type,
                payload=payload
            )
            
            self._tasks[task.task_id] = task
            return task
    
    def get_task(self, task_id: UUID) -> Optional[AgentTask]:
        """Get task by ID"""
        return self._tasks.get(task_id)
    
    def get_agent_tasks(
        self,
        agent_id: UUID,
        status: Optional[str] = None
    ) -> List[AgentTask]:
        """Get tasks for an agent"""
        tasks = [t for t in self._tasks.values() if t.agent_id == agent_id]
        if status:
            tasks = [t for t in tasks if t.status == status]
        return tasks
    
    def start_task(self, task_id: UUID) -> bool:
        """Mark task as started"""
        with self._lock:
            task = self._tasks.get(task_id)
            if not task or task.status != "pending":
                return False
            
            task.status = "running"
            task.started_at = datetime.utcnow()
            
            # Update agent state
            self._agent_states[task.agent_id] = AgentState.BUSY
            
            return True
    
    def complete_task(
        self,
        task_id: UUID,
        result: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Mark task as completed"""
        with self._lock:
            task = self._tasks.get(task_id)
            if not task or task.status != "running":
                return False
            
            task.status = "completed"
            task.completed_at = datetime.utcnow()
            task.result = result
            
            # Update agent state if no more running tasks
            running_tasks = [
                t for t in self._tasks.values()
                if t.agent_id == task.agent_id and t.status == "running"
            ]
            if not running_tasks:
                self._agent_states[task.agent_id] = AgentState.READY
            
            return True
    
    def fail_task(self, task_id: UUID, error: str) -> bool:
        """Mark task as failed"""
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return False
            
            task.status = "failed"
            task.completed_at = datetime.utcnow()
            task.error = error
            
            return True
    
    def distribute_task(
        self,
        task_type: str,
        payload: Dict[str, Any],
        required_capability: Optional[str] = None,
        strategy: str = "round_robin"
    ) -> Optional[AgentTask]:
        """Distribute task to an available agent"""
        with self._lock:
            # Find suitable agents
            if required_capability:
                candidates = list(self._capability_index.get(required_capability, set()))
            else:
                candidates = list(self._agents.keys())
            
            # Filter by state
            ready_agents = [
                aid for aid in candidates
                if self._agent_states.get(aid) == AgentState.READY
            ]
            
            if not ready_agents:
                return None
            
            # Select agent based on strategy
            if strategy == "round_robin":
                selected = ready_agents[0]
            elif strategy == "least_loaded":
                loads = {
                    aid: len([t for t in self._tasks.values() if t.agent_id == aid and t.status == "running"])
                    for aid in ready_agents
                }
                selected = min(loads, key=loads.get)
            else:
                selected = ready_agents[0]
            
            return self.create_task(selected, task_type, payload)
    
    # =========================================================================
    # RESOURCE MANAGEMENT
    # =========================================================================
    
    def set_resource_pool(self, resource_type: str, amount: float) -> None:
        """Set resource pool amount"""
        self._resource_pools[resource_type] = amount
    
    def allocate_resource(
        self,
        agent_id: UUID,
        resource_type: str,
        amount: float,
        unit: str = "units",
        duration_seconds: Optional[int] = None
    ) -> Optional[ResourceAllocation]:
        """Allocate resource to an agent"""
        with self._lock:
            agent = self._agents.get(agent_id)
            if not agent:
                return None
            
            # Check quota
            quota = agent.resource_quota.get(resource_type, float('inf'))
            current_allocated = sum(
                a.amount for a in self._allocations.values()
                if a.agent_id == agent_id and a.resource_type == resource_type
            )
            
            if current_allocated + amount > quota:
                return None
            
            # Check pool availability
            pool_total = self._resource_pools.get(resource_type, float('inf'))
            pool_allocated = sum(
                a.amount for a in self._allocations.values()
                if a.resource_type == resource_type
            )
            
            if pool_allocated + amount > pool_total:
                return None
            
            expires_at = None
            if duration_seconds:
                from datetime import timedelta
                expires_at = datetime.utcnow() + timedelta(seconds=duration_seconds)
            
            allocation = ResourceAllocation(
                allocation_id=uuid4(),
                agent_id=agent_id,
                resource_type=resource_type,
                amount=amount,
                unit=unit,
                expires_at=expires_at
            )
            
            self._allocations[allocation.allocation_id] = allocation
            return allocation
    
    def release_allocation(self, allocation_id: UUID) -> bool:
        """Release a resource allocation"""
        with self._lock:
            if allocation_id in self._allocations:
                del self._allocations[allocation_id]
                return True
            return False
    
    def _release_all_allocations(self, agent_id: UUID) -> int:
        """Release all allocations for an agent"""
        to_remove = [
            aid for aid, alloc in self._allocations.items()
            if alloc.agent_id == agent_id
        ]
        for aid in to_remove:
            del self._allocations[aid]
        return len(to_remove)
    
    def get_agent_allocations(self, agent_id: UUID) -> List[ResourceAllocation]:
        """Get allocations for an agent"""
        return [
            a for a in self._allocations.values()
            if a.agent_id == agent_id
        ]
    
    # =========================================================================
    # COORDINATION PROTOCOLS
    # =========================================================================
    
    def create_protocol(
        self,
        name: str,
        protocol_type: str,
        participants: List[UUID],
        rules: Dict[str, Any]
    ) -> CoordinationProtocol:
        """Create a coordination protocol"""
        with self._lock:
            protocol = CoordinationProtocol(
                protocol_id=uuid4(),
                name=name,
                protocol_type=protocol_type,
                participants=participants,
                rules=rules
            )
            
            self._protocols[protocol.protocol_id] = protocol
            return protocol
    
    def get_protocol(self, protocol_id: UUID) -> Optional[CoordinationProtocol]:
        """Get protocol by ID"""
        return self._protocols.get(protocol_id)
    
    def update_protocol_state(
        self,
        protocol_id: UUID,
        state: Dict[str, Any]
    ) -> Optional[CoordinationProtocol]:
        """Update protocol state"""
        with self._lock:
            protocol = self._protocols.get(protocol_id)
            if not protocol:
                return None
            
            protocol.state.update(state)
            return protocol
    
    def terminate_protocol(self, protocol_id: UUID) -> bool:
        """Terminate a protocol"""
        with self._lock:
            protocol = self._protocols.get(protocol_id)
            if not protocol:
                return False
            
            protocol.active = False
            return True
    
    # =========================================================================
    # AGENT FUSION
    # =========================================================================
    
    def fuse_agents(
        self,
        agent_configs: List[Dict[str, Any]]
    ) -> FusionResult:
        """Fuse multiple agent systems"""
        fusion_id = uuid4()
        result = FusionResult(
            fusion_id=fusion_id,
            fusion_type="agent",
            state=FusionState.FUSING,
            source_systems=[c.get("system", "unknown") for c in agent_configs],
            target_system="mayskull.agents"
        )
        
        try:
            with self._lock:
                for config in agent_configs:
                    # Import agents
                    for agent_config in config.get("agents", []):
                        self.register_agent(
                            name=agent_config.get("name"),
                            agent_type=agent_config.get("type", "generic"),
                            capabilities=agent_config.get("capabilities", []),
                            version=agent_config.get("version", "1.0.0"),
                            namespace=config.get("system", "default"),
                            resource_quota=agent_config.get("quota", {}),
                            metadata={
                                "source": config.get("system"),
                                "fusion_id": str(fusion_id)
                            }
                        )
                        result.nodes_fused += 1
                    
                    # Import protocols
                    for protocol_config in config.get("protocols", []):
                        self.create_protocol(
                            name=protocol_config.get("name"),
                            protocol_type=protocol_config.get("type"),
                            participants=[],  # Will need remapping
                            rules=protocol_config.get("rules", {})
                        )
                        result.nodes_fused += 1
                    
                    result.mappings_created += 1
                
                result.state = FusionState.ACTIVE
                result.completed_at = datetime.utcnow()
                
        except Exception as e:
            result.state = FusionState.FAILED
            result.errors.append(str(e))
        
        return result
    
    # =========================================================================
    # STATISTICS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get agent statistics"""
        state_counts = defaultdict(int)
        for state in self._agent_states.values():
            state_counts[state.value] += 1
        
        task_status_counts = defaultdict(int)
        for task in self._tasks.values():
            task_status_counts[task.status] += 1
        
        return {
            "total_agents": len(self._agents),
            "agent_states": dict(state_counts),
            "total_messages": len(self._messages),
            "pending_messages": sum(len(q) for q in self._message_queues.values()),
            "total_tasks": len(self._tasks),
            "task_statuses": dict(task_status_counts),
            "total_allocations": len(self._allocations),
            "active_protocols": sum(1 for p in self._protocols.values() if p.active),
            "agent_types": list(self._type_index.keys()),
            "capabilities": list(self._capability_index.keys())
        }
