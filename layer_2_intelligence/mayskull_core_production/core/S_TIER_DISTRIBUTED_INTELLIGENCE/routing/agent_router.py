# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Agent Router
# ═══════════════════════════════════════════════════════════════════════════════

"""
Agent router.

Routes requests to specialized agents.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class AgentRole(Enum):
    """Agent roles."""
    ORCHESTRATOR = "orchestrator"
    EXECUTOR = "executor"
    ANALYZER = "analyzer"
    VALIDATOR = "validator"
    MONITOR = "monitor"
    SPECIALIST = "specialist"


class AgentStatus(Enum):
    """Agent statuses."""
    AVAILABLE = "available"
    BUSY = "busy"
    OFFLINE = "offline"
    DEGRADED = "degraded"


@dataclass
class AgentEndpoint:
    """Agent endpoint."""
    id: str
    role: AgentRole
    specializations: Set[str]
    status: AgentStatus = AgentStatus.AVAILABLE
    current_load: int = 0
    max_load: int = 10
    trust_score: float = 1.0
    last_seen: datetime = field(default_factory=datetime.now)


@dataclass
class AgentRoute:
    """Agent routing decision."""
    id: str
    request_id: str
    selected_agent: str
    role: AgentRole
    reason: str
    created_at: datetime = field(default_factory=datetime.now)


class AgentRouter:
    """
    Agent router.
    
    Routes requests to specialized agents.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._agents: Dict[str, AgentEndpoint] = {}
        self._routes: Dict[str, AgentRoute] = {}
        
        # Role indexes
        self._by_role: Dict[AgentRole, Set[str]] = {r: set() for r in AgentRole}
        self._by_specialization: Dict[str, Set[str]] = {}
        
        # Statistics
        self._stats = {
            "routes_created": 0,
            "routes_failed": 0,
        }
    
    def register_agent(
        self,
        agent_id: str,
        role: AgentRole,
        specializations: Optional[Set[str]] = None,
        max_load: int = 10,
    ) -> AgentEndpoint:
        """Register agent endpoint."""
        agent = AgentEndpoint(
            id=agent_id,
            role=role,
            specializations=specializations or set(),
            max_load=max_load,
        )
        
        self._agents[agent_id] = agent
        self._by_role[role].add(agent_id)
        
        for spec in agent.specializations:
            if spec not in self._by_specialization:
                self._by_specialization[spec] = set()
            self._by_specialization[spec].add(agent_id)
        
        return agent
    
    def route(
        self,
        request_id: str,
        role: Optional[AgentRole] = None,
        specialization: Optional[str] = None,
        min_trust: float = 0.0,
    ) -> AgentRoute:
        """Route request to agent."""
        candidates = self._find_candidates(role, specialization, min_trust)
        
        if not candidates:
            route = AgentRoute(
                id=f"aroute-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                request_id=request_id,
                selected_agent="",
                role=role or AgentRole.EXECUTOR,
                reason="no_available_agents",
            )
            self._stats["routes_failed"] += 1
        else:
            # Select best candidate (least loaded with highest trust)
            candidates.sort(
                key=lambda a: (a.current_load / a.max_load) - (a.trust_score * 0.5)
            )
            selected = candidates[0]
            
            route = AgentRoute(
                id=f"aroute-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                request_id=request_id,
                selected_agent=selected.id,
                role=selected.role,
                reason=f"best_match_{selected.role.value}",
            )
            
            # Update load
            selected.current_load += 1
        
        self._routes[route.id] = route
        self._stats["routes_created"] += 1
        
        return route
    
    def _find_candidates(
        self,
        role: Optional[AgentRole],
        specialization: Optional[str],
        min_trust: float,
    ) -> List[AgentEndpoint]:
        """Find candidate agents."""
        candidates = []
        
        # Start with all agents or role-specific
        if role:
            agent_ids = self._by_role.get(role, set())
        else:
            agent_ids = set(self._agents.keys())
        
        # Filter by specialization
        if specialization:
            spec_agents = self._by_specialization.get(specialization, set())
            agent_ids = agent_ids.intersection(spec_agents)
        
        for agent_id in agent_ids:
            agent = self._agents[agent_id]
            
            # Check availability
            if agent.status not in (AgentStatus.AVAILABLE, AgentStatus.DEGRADED):
                continue
            
            # Check load
            if agent.current_load >= agent.max_load:
                continue
            
            # Check trust
            if agent.trust_score < min_trust:
                continue
            
            candidates.append(agent)
        
        return candidates
    
    def release_agent(
        self,
        route_id: str,
    ) -> Dict[str, Any]:
        """Release agent from route."""
        if route_id not in self._routes:
            return {"released": False, "reason": "route_not_found"}
        
        route = self._routes[route_id]
        
        if route.selected_agent and route.selected_agent in self._agents:
            agent = self._agents[route.selected_agent]
            agent.current_load = max(0, agent.current_load - 1)
        
        return {"released": True, "route_id": route_id}
    
    def update_status(
        self,
        agent_id: str,
        status: AgentStatus,
    ) -> Dict[str, Any]:
        """Update agent status."""
        if agent_id not in self._agents:
            return {"updated": False, "reason": "not_found"}
        
        self._agents[agent_id].status = status
        self._agents[agent_id].last_seen = datetime.now()
        
        return {"updated": True, "agent_id": agent_id, "status": status.value}
    
    def update_trust(
        self,
        agent_id: str,
        trust_score: float,
    ) -> Dict[str, Any]:
        """Update agent trust score."""
        if agent_id not in self._agents:
            return {"updated": False, "reason": "not_found"}
        
        self._agents[agent_id].trust_score = max(0.0, min(1.0, trust_score))
        
        return {"updated": True, "agent_id": agent_id}
    
    def unregister_agent(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """Unregister agent."""
        if agent_id not in self._agents:
            return {"unregistered": False, "reason": "not_found"}
        
        agent = self._agents[agent_id]
        
        # Remove from indexes
        self._by_role[agent.role].discard(agent_id)
        
        for spec in agent.specializations:
            if spec in self._by_specialization:
                self._by_specialization[spec].discard(agent_id)
        
        del self._agents[agent_id]
        
        return {"unregistered": True, "agent_id": agent_id}
    
    def get_agent(
        self,
        agent_id: str,
    ) -> Optional[AgentEndpoint]:
        """Get agent by ID."""
        return self._agents.get(agent_id)
    
    def list_agents(
        self,
        role: Optional[AgentRole] = None,
        status: Optional[AgentStatus] = None,
    ) -> List[AgentEndpoint]:
        """List agents with filters."""
        agents = list(self._agents.values())
        
        if role:
            agents = [a for a in agents if a.role == role]
        
        if status:
            agents = [a for a in agents if a.status == status]
        
        return agents
    
    def get_load_summary(self) -> Dict[str, Any]:
        """Get agent load summary."""
        summary = {}
        
        for role in AgentRole:
            role_agents = [self._agents[id] for id in self._by_role[role] if id in self._agents]
            if role_agents:
                total_load = sum(a.current_load for a in role_agents)
                total_capacity = sum(a.max_load for a in role_agents)
                summary[role.value] = {
                    "agents": len(role_agents),
                    "load": total_load,
                    "capacity": total_capacity,
                    "utilization": total_load / total_capacity if total_capacity > 0 else 0,
                }
        
        return summary
    
    def get_stats(self) -> Dict[str, Any]:
        """Get router statistics."""
        return {
            "node_id": self._node_id,
            "registered_agents": len(self._agents),
            "available_agents": len([a for a in self._agents.values() if a.status == AgentStatus.AVAILABLE]),
            **self._stats,
        }
