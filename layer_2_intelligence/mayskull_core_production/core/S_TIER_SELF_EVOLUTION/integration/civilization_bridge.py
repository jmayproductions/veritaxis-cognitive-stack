# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Civilization Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class AgentRole(str, Enum):
    """Agent roles in civilization."""
    OBSERVER = "observer"
    PARTICIPANT = "participant"
    COORDINATOR = "coordinator"
    GOVERNOR = "governor"


class CollaborationMode(str, Enum):
    """Collaboration modes."""
    INDEPENDENT = "independent"
    COOPERATIVE = "cooperative"
    COMPETITIVE = "competitive"
    HIERARCHICAL = "hierarchical"


@dataclass
class CivilizationLink:
    """Link to civilization component."""
    link_id: str
    component: str
    role: AgentRole
    collaboration: CollaborationMode
    active: bool = True


@dataclass
class CivilizationSync:
    """A civilization sync operation."""
    sync_id: str
    agents_involved: List[str]
    consensus_reached: bool
    evolution_approved: bool
    votes: Dict[str, bool]
    timestamp: datetime = field(default_factory=datetime.now)


class CivilizationBridge:
    """
    Bridge to S_TIER_AGENT_CIVILIZATION.
    
    Integrates:
    - Multi-agent coordination
    - Consensus mechanisms
    - Collective evolution
    """
    
    def __init__(self):
        self._links: Dict[str, CivilizationLink] = {}
        self._syncs: List[CivilizationSync] = []
        self._agents: Dict[str, Dict[str, Any]] = {}
        self._evolution_proposals: List[Dict[str, Any]] = []
    
    def link(
        self,
        component: str,
        role: AgentRole = AgentRole.PARTICIPANT,
        collaboration: CollaborationMode = CollaborationMode.COOPERATIVE,
    ) -> CivilizationLink:
        """Link to a civilization component."""
        link = CivilizationLink(
            link_id=str(uuid.uuid4()),
            component=component,
            role=role,
            collaboration=collaboration,
        )
        
        self._links[component] = link
        return link
    
    def register_agent(
        self,
        agent_id: str,
        capabilities: List[str],
        role: AgentRole = AgentRole.PARTICIPANT,
    ) -> None:
        """Register an agent."""
        self._agents[agent_id] = {
            "capabilities": capabilities,
            "role": role.value,
            "active": True,
            "registered": datetime.now().isoformat(),
        }
    
    def propose_evolution(
        self,
        evolution: Dict[str, Any],
        proposer: str,
    ) -> Dict[str, Any]:
        """Propose an evolution to the civilization."""
        proposal = {
            "proposal_id": str(uuid.uuid4()),
            "evolution": evolution,
            "proposer": proposer,
            "status": "pending",
            "votes": {},
            "timestamp": datetime.now().isoformat(),
        }
        
        self._evolution_proposals.append(proposal)
        return proposal
    
    def vote_on_evolution(
        self,
        proposal_id: str,
        agent_id: str,
        approve: bool,
        reason: str = "",
    ) -> bool:
        """Vote on an evolution proposal."""
        for proposal in self._evolution_proposals:
            if proposal["proposal_id"] == proposal_id:
                proposal["votes"][agent_id] = {
                    "approve": approve,
                    "reason": reason,
                    "timestamp": datetime.now().isoformat(),
                }
                return True
        return False
    
    def check_consensus(
        self,
        proposal_id: str,
        threshold: float = 0.7,
    ) -> CivilizationSync:
        """Check if consensus is reached for a proposal."""
        proposal = None
        for p in self._evolution_proposals:
            if p["proposal_id"] == proposal_id:
                proposal = p
                break
        
        if not proposal:
            return CivilizationSync(
                sync_id=str(uuid.uuid4()),
                agents_involved=[],
                consensus_reached=False,
                evolution_approved=False,
                votes={},
            )
        
        votes = proposal.get("votes", {})
        if not votes:
            return CivilizationSync(
                sync_id=str(uuid.uuid4()),
                agents_involved=list(self._agents.keys()),
                consensus_reached=False,
                evolution_approved=False,
                votes={},
            )
        
        approvals = sum(1 for v in votes.values() if v.get("approve"))
        total = len(votes)
        approval_rate = approvals / total if total > 0 else 0
        
        consensus_reached = approval_rate >= threshold
        
        sync = CivilizationSync(
            sync_id=str(uuid.uuid4()),
            agents_involved=list(votes.keys()),
            consensus_reached=consensus_reached,
            evolution_approved=consensus_reached,
            votes={k: v.get("approve", False) for k, v in votes.items()},
        )
        
        self._syncs.append(sync)
        
        if consensus_reached:
            proposal["status"] = "approved"
        
        return sync
    
    def coordinate_evolution(
        self,
        evolution: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Coordinate a multi-agent evolution."""
        # Create proposal
        proposal = self.propose_evolution(evolution, "self_evolution_system")
        
        # Simulate votes from registered agents
        for agent_id in self._agents:
            approve = True  # Simulated approval
            self.vote_on_evolution(proposal["proposal_id"], agent_id, approve)
        
        # Check consensus
        sync = self.check_consensus(proposal["proposal_id"])
        
        return {
            "proposal": proposal,
            "consensus": sync.consensus_reached,
            "approved": sync.evolution_approved,
            "participating_agents": sync.agents_involved,
        }
    
    def broadcast_evolution(
        self,
        evolution: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Broadcast evolution to all agents."""
        recipients = list(self._agents.keys())
        
        return {
            "evolution_id": evolution.get("id", str(uuid.uuid4())),
            "broadcast_to": recipients,
            "recipient_count": len(recipients),
            "timestamp": datetime.now().isoformat(),
        }
    
    def get_active_agents(self) -> List[str]:
        """Get list of active agents."""
        return [
            agent_id for agent_id, data in self._agents.items()
            if data.get("active")
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        by_role = {}
        for link in self._links.values():
            role = link.role.value
            by_role[role] = by_role.get(role, 0) + 1
        
        return {
            "total_links": len(self._links),
            "active_links": sum(1 for l in self._links.values() if l.active),
            "registered_agents": len(self._agents),
            "active_agents": len(self.get_active_agents()),
            "evolution_proposals": len(self._evolution_proposals),
            "total_syncs": len(self._syncs),
            "by_role": by_role,
        }
