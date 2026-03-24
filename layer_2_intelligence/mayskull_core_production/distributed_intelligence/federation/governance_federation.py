# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Governance Federation
# ═══════════════════════════════════════════════════════════════════════════════

"""
Governance federation management.

Cross-federation governance coordination.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class GovernanceAction(Enum):
    """Governance actions."""
    VOTE = "vote"
    PROPOSE = "propose"
    RATIFY = "ratify"
    VETO = "veto"
    DELEGATE = "delegate"


class ProposalStatus(Enum):
    """Proposal status."""
    DRAFT = "draft"
    VOTING = "voting"
    PASSED = "passed"
    REJECTED = "rejected"
    VETOED = "vetoed"


@dataclass
class GovernanceProposal:
    """Cross-federation proposal."""
    id: str
    title: str
    description: str
    proposer: str
    federation_id: str
    status: ProposalStatus = ProposalStatus.DRAFT
    votes_for: Set[str] = field(default_factory=set)
    votes_against: Set[str] = field(default_factory=set)
    vetoes: Set[str] = field(default_factory=set)
    created_at: datetime = field(default_factory=datetime.now)


class GovernanceFederation:
    """
    Governance federation manager.
    
    Coordinates governance across federations.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._proposals: Dict[str, GovernanceProposal] = {}
        self._voting_rights: Dict[str, Set[str]] = {}  # federation -> nodes
        self._veto_holders: Dict[str, Set[str]] = {}
        
        # Governance settings
        self._quorum_threshold = 0.5
        self._pass_threshold = 0.6
        
        # Statistics
        self._stats = {
            "proposals_created": 0,
            "votes_cast": 0,
            "proposals_passed": 0,
        }
    
    def create_proposal(
        self,
        title: str,
        description: str,
        federation_id: str,
    ) -> GovernanceProposal:
        """Create governance proposal."""
        proposal = GovernanceProposal(
            id=f"PROP-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            title=title,
            description=description,
            proposer=self._node_id,
            federation_id=federation_id,
        )
        
        self._proposals[proposal.id] = proposal
        self._stats["proposals_created"] += 1
        
        return proposal
    
    def submit_proposal(
        self,
        proposal_id: str,
    ) -> Dict[str, Any]:
        """Submit proposal for voting."""
        if proposal_id not in self._proposals:
            return {"submitted": False, "reason": "proposal_not_found"}
        
        proposal = self._proposals[proposal_id]
        proposal.status = ProposalStatus.VOTING
        
        return {
            "submitted": True,
            "proposal_id": proposal_id,
            "status": proposal.status.value,
        }
    
    def vote(
        self,
        proposal_id: str,
        support: bool,
        voter: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Cast vote on proposal."""
        if proposal_id not in self._proposals:
            return {"voted": False, "reason": "proposal_not_found"}
        
        proposal = self._proposals[proposal_id]
        voter = voter or self._node_id
        
        if proposal.status != ProposalStatus.VOTING:
            return {"voted": False, "reason": "not_in_voting"}
        
        # Remove from opposite set if changing vote
        proposal.votes_for.discard(voter)
        proposal.votes_against.discard(voter)
        
        if support:
            proposal.votes_for.add(voter)
        else:
            proposal.votes_against.add(voter)
        
        self._stats["votes_cast"] += 1
        
        return {
            "voted": True,
            "proposal_id": proposal_id,
            "support": support,
            "votes_for": len(proposal.votes_for),
            "votes_against": len(proposal.votes_against),
        }
    
    def veto(
        self,
        proposal_id: str,
        vetoer: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Veto proposal."""
        if proposal_id not in self._proposals:
            return {"vetoed": False, "reason": "proposal_not_found"}
        
        proposal = self._proposals[proposal_id]
        vetoer = vetoer or self._node_id
        
        # Check veto rights
        fed_id = proposal.federation_id
        if fed_id in self._veto_holders:
            if vetoer not in self._veto_holders[fed_id]:
                return {"vetoed": False, "reason": "no_veto_rights"}
        
        proposal.vetoes.add(vetoer)
        proposal.status = ProposalStatus.VETOED
        
        return {
            "vetoed": True,
            "proposal_id": proposal_id,
            "vetoer": vetoer,
        }
    
    def finalize_vote(
        self,
        proposal_id: str,
        total_eligible: int,
    ) -> Dict[str, Any]:
        """Finalize voting on proposal."""
        if proposal_id not in self._proposals:
            return {"finalized": False, "reason": "proposal_not_found"}
        
        proposal = self._proposals[proposal_id]
        
        if proposal.status == ProposalStatus.VETOED:
            return {
                "finalized": True,
                "result": "vetoed",
                "proposal_id": proposal_id,
            }
        
        total_votes = len(proposal.votes_for) + len(proposal.votes_against)
        
        # Check quorum
        if total_votes < total_eligible * self._quorum_threshold:
            proposal.status = ProposalStatus.REJECTED
            return {
                "finalized": True,
                "result": "no_quorum",
                "proposal_id": proposal_id,
            }
        
        # Check pass threshold
        if len(proposal.votes_for) >= total_votes * self._pass_threshold:
            proposal.status = ProposalStatus.PASSED
            self._stats["proposals_passed"] += 1
            return {
                "finalized": True,
                "result": "passed",
                "proposal_id": proposal_id,
            }
        else:
            proposal.status = ProposalStatus.REJECTED
            return {
                "finalized": True,
                "result": "rejected",
                "proposal_id": proposal_id,
            }
    
    def grant_voting_rights(
        self,
        federation_id: str,
        node_id: str,
    ) -> None:
        """Grant voting rights."""
        if federation_id not in self._voting_rights:
            self._voting_rights[federation_id] = set()
        self._voting_rights[federation_id].add(node_id)
    
    def grant_veto_rights(
        self,
        federation_id: str,
        node_id: str,
    ) -> None:
        """Grant veto rights."""
        if federation_id not in self._veto_holders:
            self._veto_holders[federation_id] = set()
        self._veto_holders[federation_id].add(node_id)
    
    def get_proposal(
        self,
        proposal_id: str,
    ) -> Optional[GovernanceProposal]:
        """Get proposal by ID."""
        return self._proposals.get(proposal_id)
    
    def get_proposals(
        self,
        status: Optional[ProposalStatus] = None,
        federation_id: Optional[str] = None,
    ) -> List[GovernanceProposal]:
        """Get proposals."""
        proposals = list(self._proposals.values())
        
        if status:
            proposals = [p for p in proposals if p.status == status]
        
        if federation_id:
            proposals = [p for p in proposals if p.federation_id == federation_id]
        
        return proposals
    
    def get_stats(self) -> Dict[str, Any]:
        """Get governance statistics."""
        return {
            "node_id": self._node_id,
            "total_proposals": len(self._proposals),
            **self._stats,
        }
