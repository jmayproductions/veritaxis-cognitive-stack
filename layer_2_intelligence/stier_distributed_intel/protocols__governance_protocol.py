# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Governance Protocol
# ═══════════════════════════════════════════════════════════════════════════════

"""
Governance protocol.

Protocol for distributed governance.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class GovernanceMessageType(Enum):
    """Governance message types."""
    PROPOSAL = "proposal"
    VOTE = "vote"
    VETO = "veto"
    RATIFICATION = "ratification"
    POLICY_ANNOUNCEMENT = "policy_announcement"
    AMENDMENT = "amendment"


class VoteChoice(Enum):
    """Vote choices."""
    APPROVE = "approve"
    REJECT = "reject"
    ABSTAIN = "abstain"


@dataclass
class GovernanceProposal:
    """Governance proposal."""
    id: str
    proposer: str
    title: str
    content: Dict[str, Any]
    votes: Dict[str, VoteChoice] = field(default_factory=dict)
    vetoed: bool = False
    ratified: bool = False
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class GovernanceMessage:
    """Governance protocol message."""
    id: str
    type: GovernanceMessageType
    source: str
    target: str
    payload: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


class GovernanceProtocol:
    """
    Governance protocol.
    
    Handles distributed governance.
    """
    
    def __init__(self, node_id: str, federation_id: str):
        self._node_id = node_id
        self._federation_id = federation_id
        self._proposals: Dict[str, GovernanceProposal] = {}
        self._messages: List[GovernanceMessage] = []
        
        # Governance settings
        self._approval_threshold = 0.5
        self._veto_enabled = True
        
        # Statistics
        self._stats = {
            "proposals_created": 0,
            "votes_cast": 0,
            "proposals_ratified": 0,
        }
    
    def create_proposal(
        self,
        title: str,
        content: Dict[str, Any],
    ) -> GovernanceProposal:
        """Create governance proposal."""
        proposal = GovernanceProposal(
            id=f"prop-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            proposer=self._node_id,
            title=title,
            content=content,
        )
        
        self._proposals[proposal.id] = proposal
        self._stats["proposals_created"] += 1
        
        return proposal
    
    def broadcast_proposal(
        self,
        proposal_id: str,
        targets: List[str],
    ) -> List[GovernanceMessage]:
        """Broadcast proposal to peers."""
        proposal = self._proposals.get(proposal_id)
        if not proposal:
            return []
        
        messages = []
        
        for target in targets:
            message = GovernanceMessage(
                id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                type=GovernanceMessageType.PROPOSAL,
                source=self._node_id,
                target=target,
                payload={
                    "proposal_id": proposal.id,
                    "title": proposal.title,
                    "content": proposal.content,
                },
            )
            
            self._messages.append(message)
            messages.append(message)
        
        return messages
    
    def vote(
        self,
        proposal_id: str,
        choice: VoteChoice,
        target: Optional[str] = None,
    ) -> GovernanceMessage:
        """Cast vote on proposal."""
        # Record local vote
        if proposal_id in self._proposals:
            self._proposals[proposal_id].votes[self._node_id] = choice
        
        message = GovernanceMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=GovernanceMessageType.VOTE,
            source=self._node_id,
            target=target or "broadcast",
            payload={
                "proposal_id": proposal_id,
                "choice": choice.value,
            },
        )
        
        self._messages.append(message)
        self._stats["votes_cast"] += 1
        
        return message
    
    def veto(
        self,
        proposal_id: str,
        reason: str,
        targets: List[str],
    ) -> List[GovernanceMessage]:
        """Veto proposal."""
        if not self._veto_enabled:
            return []
        
        if proposal_id in self._proposals:
            self._proposals[proposal_id].vetoed = True
        
        messages = []
        
        for target in targets:
            message = GovernanceMessage(
                id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                type=GovernanceMessageType.VETO,
                source=self._node_id,
                target=target,
                payload={
                    "proposal_id": proposal_id,
                    "reason": reason,
                },
            )
            
            self._messages.append(message)
            messages.append(message)
        
        return messages
    
    def check_ratification(
        self,
        proposal_id: str,
        total_voters: int,
    ) -> Dict[str, Any]:
        """Check if proposal can be ratified."""
        if proposal_id not in self._proposals:
            return {"can_ratify": False, "reason": "not_found"}
        
        proposal = self._proposals[proposal_id]
        
        if proposal.vetoed:
            return {"can_ratify": False, "reason": "vetoed"}
        
        approvals = sum(
            1 for v in proposal.votes.values()
            if v == VoteChoice.APPROVE
        )
        
        threshold_met = (approvals / total_voters) >= self._approval_threshold if total_voters > 0 else False
        
        return {
            "can_ratify": threshold_met,
            "approvals": approvals,
            "threshold": self._approval_threshold,
            "total_voters": total_voters,
        }
    
    def ratify(
        self,
        proposal_id: str,
        targets: List[str],
    ) -> List[GovernanceMessage]:
        """Ratify proposal."""
        if proposal_id in self._proposals:
            self._proposals[proposal_id].ratified = True
            self._stats["proposals_ratified"] += 1
        
        messages = []
        
        for target in targets:
            message = GovernanceMessage(
                id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                type=GovernanceMessageType.RATIFICATION,
                source=self._node_id,
                target=target,
                payload={"proposal_id": proposal_id},
            )
            
            self._messages.append(message)
            messages.append(message)
        
        return messages
    
    def receive_message(
        self,
        message_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Receive and process message."""
        msg_type = GovernanceMessageType(message_data.get("type"))
        payload = message_data.get("payload", {})
        source = message_data.get("source", "")
        
        if msg_type == GovernanceMessageType.VOTE:
            proposal_id = payload.get("proposal_id")
            choice = VoteChoice(payload.get("choice"))
            
            if proposal_id in self._proposals:
                self._proposals[proposal_id].votes[source] = choice
            
            return {"received": True, "type": "vote"}
        
        elif msg_type == GovernanceMessageType.VETO:
            proposal_id = payload.get("proposal_id")
            if proposal_id in self._proposals:
                self._proposals[proposal_id].vetoed = True
            return {"received": True, "type": "veto"}
        
        return {"received": True}
    
    def get_proposal(
        self,
        proposal_id: str,
    ) -> Optional[GovernanceProposal]:
        """Get proposal."""
        return self._proposals.get(proposal_id)
    
    def set_approval_threshold(
        self,
        threshold: float,
    ) -> None:
        """Set approval threshold."""
        self._approval_threshold = max(0.0, min(1.0, threshold))
    
    def get_stats(self) -> Dict[str, Any]:
        """Get protocol statistics."""
        return {
            "node_id": self._node_id,
            "federation_id": self._federation_id,
            "proposals": len(self._proposals),
            "approval_threshold": self._approval_threshold,
            **self._stats,
        }
