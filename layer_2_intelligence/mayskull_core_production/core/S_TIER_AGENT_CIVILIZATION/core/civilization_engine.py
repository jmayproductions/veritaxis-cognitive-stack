# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Civilization Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, TYPE_CHECKING
from enum import Enum
import uuid


class CivilizationState(str, Enum):
    """States of the civilization."""
    INITIALIZING = "initializing"
    STABLE = "stable"
    COORDINATING = "coordinating"
    ARBITRATING = "arbitrating"
    DEGRADED = "degraded"
    RECOVERING = "recovering"
    SHUTDOWN = "shutdown"


@dataclass
class Agent:
    """An agent in the civilization."""
    agent_id: str
    name: str
    role_id: Optional[str] = None
    trust_score: float = 0.5
    reputation: float = 0.5
    capabilities: List[str] = field(default_factory=list)
    state: str = "active"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CivilizationEvent:
    """An event in the civilization."""
    event_id: str
    event_type: str
    agent_id: Optional[str]
    timestamp: datetime
    details: Dict[str, Any]


class CivilizationEngine:
    """
    The master engine coordinating agent civilization.
    
    Manages:
    - Agent registration and lifecycle
    - Role assignments
    - Cross-engine coordination
    - Civilization state
    """
    
    def __init__(self):
        self._state = CivilizationState.INITIALIZING
        self._agents: Dict[str, Agent] = {}
        self._roles: Dict[str, str] = {}  # agent_id -> role_id
        self._events: List[CivilizationEvent] = []
        
        # Sub-engines (lazy initialized)
        self._governance = None
        self._coordination = None
        self._delegation = None
        self._arbitration = None
        self._trust = None
        self._consensus = None
        self._hierarchy = None
        self._role_engine = None
        
        self._initialized_at = datetime.now()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Engine Initialization
    # ═══════════════════════════════════════════════════════════════════════════
    
    def initialize(
        self,
        governance=None,
        coordination=None,
        delegation=None,
        arbitration=None,
        trust=None,
        consensus=None,
        hierarchy=None,
        role_engine=None,
    ) -> None:
        """Initialize with sub-engines."""
        self._governance = governance
        self._coordination = coordination
        self._delegation = delegation
        self._arbitration = arbitration
        self._trust = trust
        self._consensus = consensus
        self._hierarchy = hierarchy
        self._role_engine = role_engine
        
        self._state = CivilizationState.STABLE
        self._log_event("civilization_initialized", None, {})
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Agent Management
    # ═══════════════════════════════════════════════════════════════════════════
    
    def register_agent(
        self,
        agent_id: str,
        name: str,
        role_id: Optional[str] = None,
        capabilities: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Agent:
        """Register an agent in the civilization."""
        agent = Agent(
            agent_id=agent_id,
            name=name,
            role_id=role_id,
            capabilities=capabilities or [],
            metadata=metadata or {},
        )
        
        self._agents[agent_id] = agent
        
        if role_id:
            self._roles[agent_id] = role_id
        
        self._log_event("agent_registered", agent_id, {
            "name": name,
            "role_id": role_id,
        })
        
        return agent
    
    def unregister_agent(self, agent_id: str) -> bool:
        """Unregister an agent."""
        if agent_id not in self._agents:
            return False
        
        del self._agents[agent_id]
        if agent_id in self._roles:
            del self._roles[agent_id]
        
        self._log_event("agent_unregistered", agent_id, {})
        return True
    
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """Get an agent by ID."""
        return self._agents.get(agent_id)
    
    def get_agents_by_role(self, role_id: str) -> List[Agent]:
        """Get all agents with a specific role."""
        return [
            a for a in self._agents.values()
            if a.role_id == role_id
        ]
    
    def assign_role(self, agent_id: str, role_id: str) -> bool:
        """Assign a role to an agent."""
        if agent_id not in self._agents:
            return False
        
        self._agents[agent_id].role_id = role_id
        self._roles[agent_id] = role_id
        
        self._log_event("role_assigned", agent_id, {"role_id": role_id})
        return True
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Task Execution
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def execute(
        self,
        task: Dict[str, Any],
        requester_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute a task through the civilization."""
        task_id = task.get("task_id", str(uuid.uuid4()))
        
        self._log_event("task_received", requester_id, {
            "task_id": task_id,
            "task_type": task.get("type"),
        })
        
        # Route through coordination
        if self._coordination:
            coordinator = await self._coordination.route(task)
            if coordinator:
                return await coordinator.handle(task)
        
        # Fallback: direct execution
        return {
            "task_id": task_id,
            "status": "completed",
            "result": None,
            "message": "No coordinator available",
        }
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Governance
    # ═══════════════════════════════════════════════════════════════════════════
    
    def authorize(
        self,
        agent_id: str,
        action: str,
        resource: Optional[str] = None,
    ) -> bool:
        """Check if an agent is authorized for an action."""
        if self._governance:
            agent = self._agents.get(agent_id)
            if agent:
                return self._governance.authorize(agent, action, resource)
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Trust
    # ═══════════════════════════════════════════════════════════════════════════
    
    def update_trust(
        self,
        agent_id: str,
        delta: float,
        reason: str,
    ) -> Optional[float]:
        """Update an agent's trust score."""
        agent = self._agents.get(agent_id)
        if not agent:
            return None
        
        old_score = agent.trust_score
        agent.trust_score = max(0.0, min(1.0, agent.trust_score + delta))
        
        self._log_event("trust_updated", agent_id, {
            "old_score": old_score,
            "new_score": agent.trust_score,
            "delta": delta,
            "reason": reason,
        })
        
        return agent.trust_score
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Delegation
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def delegate(
        self,
        task: Dict[str, Any],
        candidates: Optional[List[str]] = None,
    ) -> Optional[str]:
        """Delegate a task to an appropriate agent."""
        if self._delegation:
            if candidates:
                agents = [self._agents[c] for c in candidates if c in self._agents]
            else:
                agents = list(self._agents.values())
            
            result = await self._delegation.delegate(task, agents)
            if result:
                return result.agent_id
        return None
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Arbitration
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def arbitrate(
        self,
        conflict: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Arbitrate a conflict between agents."""
        self._state = CivilizationState.ARBITRATING
        
        try:
            if self._arbitration:
                result = await self._arbitration.arbitrate(conflict)
                return result
            return {"resolution": None, "reason": "No arbitration engine"}
        finally:
            self._state = CivilizationState.STABLE
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Consensus
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def seek_consensus(
        self,
        proposal: Dict[str, Any],
        voter_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Seek consensus on a proposal."""
        if self._consensus:
            if voter_ids:
                voters = [self._agents[v] for v in voter_ids if v in self._agents]
            else:
                voters = list(self._agents.values())
            
            result = await self._consensus.seek_consensus(proposal, voters)
            return result
        
        return {"consensus": False, "reason": "No consensus engine"}
    
    # ═══════════════════════════════════════════════════════════════════════════
    # State & Events
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _log_event(
        self,
        event_type: str,
        agent_id: Optional[str],
        details: Dict[str, Any],
    ) -> None:
        """Log a civilization event."""
        event = CivilizationEvent(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            agent_id=agent_id,
            timestamp=datetime.now(),
            details=details,
        )
        self._events.append(event)
    
    def get_state(self) -> CivilizationState:
        """Get current civilization state."""
        return self._state
    
    def get_events(
        self,
        event_type: Optional[str] = None,
        agent_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[CivilizationEvent]:
        """Get civilization events."""
        events = self._events
        
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        if agent_id:
            events = [e for e in events if e.agent_id == agent_id]
        
        return events[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get civilization statistics."""
        role_counts = {}
        for agent in self._agents.values():
            role = agent.role_id or "unassigned"
            role_counts[role] = role_counts.get(role, 0) + 1
        
        return {
            "state": self._state.value,
            "total_agents": len(self._agents),
            "role_distribution": role_counts,
            "total_events": len(self._events),
            "initialized_at": self._initialized_at.isoformat(),
            "engines": {
                "governance": self._governance is not None,
                "coordination": self._coordination is not None,
                "delegation": self._delegation is not None,
                "arbitration": self._arbitration is not None,
                "trust": self._trust is not None,
                "consensus": self._consensus is not None,
                "hierarchy": self._hierarchy is not None,
            },
        }
