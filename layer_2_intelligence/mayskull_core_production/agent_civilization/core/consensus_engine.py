# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Consensus Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid


class ConsensusModel(str, Enum):
    """Consensus models."""
    MAJORITY = "majority"
    SUPERMAJORITY = "supermajority"
    UNANIMOUS = "unanimous"
    WEIGHTED = "weighted"
    QUORUM = "quorum"
    DELEGATED = "delegated"


class VoteValue(str, Enum):
    """Vote values."""
    APPROVE = "approve"
    REJECT = "reject"
    ABSTAIN = "abstain"


@dataclass
class Vote:
    """A single vote."""
    vote_id: str
    voter_id: str
    proposal_id: str
    value: VoteValue
    weight: float = 1.0
    timestamp: datetime = field(default_factory=datetime.now)
    reasoning: Optional[str] = None


@dataclass
class Proposal:
    """A proposal for consensus."""
    proposal_id: str
    title: str
    description: str
    proposer_id: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConsensusResult:
    """Result of consensus process."""
    result_id: str
    proposal_id: str
    model: ConsensusModel
    reached: bool
    outcome: VoteValue
    votes_approve: int
    votes_reject: int
    votes_abstain: int
    total_weight: float
    threshold_met: bool
    completed_at: datetime


class ConsensusEngine:
    """
    Manages consensus among agents.
    
    Provides:
    - Multiple consensus models
    - Voting mechanisms
    - Quorum handling
    """
    
    def __init__(self, default_model: ConsensusModel = ConsensusModel.MAJORITY):
        self._default_model = default_model
        self._proposals: Dict[str, Proposal] = {}
        self._votes: Dict[str, List[Vote]] = {}  # proposal_id -> votes
        self._results: List[ConsensusResult] = []
        self._thresholds = {
            ConsensusModel.MAJORITY: 0.5,
            ConsensusModel.SUPERMAJORITY: 0.67,
            ConsensusModel.UNANIMOUS: 1.0,
            ConsensusModel.QUORUM: 0.5,
            ConsensusModel.WEIGHTED: 0.5,
            ConsensusModel.DELEGATED: 0.5,
        }
        self._quorum_ratio = 0.5
        self._delegates: Dict[str, str] = {}  # voter_id -> delegate_id
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Proposal Management
    # ═══════════════════════════════════════════════════════════════════════════
    
    def create_proposal(
        self,
        title: str,
        description: str,
        proposer_id: str,
        data: Optional[Dict[str, Any]] = None,
        expires_at: Optional[datetime] = None,
    ) -> Proposal:
        """Create a new proposal."""
        proposal = Proposal(
            proposal_id=str(uuid.uuid4()),
            title=title,
            description=description,
            proposer_id=proposer_id,
            created_at=datetime.now(),
            expires_at=expires_at,
            data=data or {},
        )
        
        self._proposals[proposal.proposal_id] = proposal
        self._votes[proposal.proposal_id] = []
        
        return proposal
    
    def get_proposal(self, proposal_id: str) -> Optional[Proposal]:
        """Get a proposal by ID."""
        return self._proposals.get(proposal_id)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Voting
    # ═══════════════════════════════════════════════════════════════════════════
    
    def cast_vote(
        self,
        proposal_id: str,
        voter_id: str,
        value: VoteValue,
        weight: float = 1.0,
        reasoning: Optional[str] = None,
    ) -> Optional[Vote]:
        """Cast a vote on a proposal."""
        if proposal_id not in self._proposals:
            return None
        
        # Check for delegation
        if voter_id in self._delegates:
            delegate_id = self._delegates[voter_id]
            # Delegate votes on behalf
            voter_id = delegate_id
        
        # Check for existing vote
        existing = [v for v in self._votes[proposal_id] if v.voter_id == voter_id]
        if existing:
            # Update existing vote
            existing[0].value = value
            existing[0].timestamp = datetime.now()
            existing[0].reasoning = reasoning
            return existing[0]
        
        vote = Vote(
            vote_id=str(uuid.uuid4()),
            voter_id=voter_id,
            proposal_id=proposal_id,
            value=value,
            weight=weight,
            reasoning=reasoning,
        )
        
        self._votes[proposal_id].append(vote)
        return vote
    
    def get_votes(self, proposal_id: str) -> List[Vote]:
        """Get all votes for a proposal."""
        return self._votes.get(proposal_id, [])
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Consensus
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def seek_consensus(
        self,
        proposal: Dict[str, Any],
        voters: List[Any],
        model: Optional[ConsensusModel] = None,
    ) -> ConsensusResult:
        """Seek consensus on a proposal."""
        model = model or self._default_model
        
        # Create proposal if dict
        if isinstance(proposal, dict):
            p = self.create_proposal(
                title=proposal.get("title", "Untitled"),
                description=proposal.get("description", ""),
                proposer_id=proposal.get("proposer_id", "system"),
                data=proposal,
            )
        else:
            p = proposal
        
        # Collect votes from voters
        for voter in voters:
            voter_id = getattr(voter, "agent_id", str(voter))
            
            # Simulate vote based on agent evaluation
            if hasattr(voter, "evaluate"):
                try:
                    import asyncio
                    if asyncio.iscoroutinefunction(voter.evaluate):
                        decision = await voter.evaluate(p)
                    else:
                        decision = voter.evaluate(p)
                    value = VoteValue.APPROVE if decision else VoteValue.REJECT
                except Exception:
                    value = VoteValue.ABSTAIN
            else:
                # Default to approve
                value = VoteValue.APPROVE
            
            weight = getattr(voter, "trust_score", 1.0)
            self.cast_vote(p.proposal_id, voter_id, value, weight)
        
        # Evaluate consensus
        return self._evaluate_consensus(p.proposal_id, model, len(voters))
    
    def _evaluate_consensus(
        self,
        proposal_id: str,
        model: ConsensusModel,
        total_voters: int,
    ) -> ConsensusResult:
        """Evaluate if consensus is reached."""
        votes = self._votes.get(proposal_id, [])
        
        # Count votes
        approve = sum(1 for v in votes if v.value == VoteValue.APPROVE)
        reject = sum(1 for v in votes if v.value == VoteValue.REJECT)
        abstain = sum(1 for v in votes if v.value == VoteValue.ABSTAIN)
        
        # Calculate weighted totals
        approve_weight = sum(v.weight for v in votes if v.value == VoteValue.APPROVE)
        reject_weight = sum(v.weight for v in votes if v.value == VoteValue.REJECT)
        total_weight = sum(v.weight for v in votes)
        
        # Check quorum
        quorum_met = len(votes) >= (total_voters * self._quorum_ratio)
        
        # Determine outcome based on model
        threshold = self._thresholds.get(model, 0.5)
        
        if model == ConsensusModel.UNANIMOUS:
            reached = approve == len(votes) and len(votes) > 0 and reject == 0
            outcome = VoteValue.APPROVE if reached else VoteValue.REJECT
        
        elif model == ConsensusModel.WEIGHTED:
            ratio = approve_weight / total_weight if total_weight > 0 else 0
            reached = ratio >= threshold
            outcome = VoteValue.APPROVE if reached else VoteValue.REJECT
        
        elif model == ConsensusModel.QUORUM:
            if not quorum_met:
                reached = False
                outcome = VoteValue.ABSTAIN
            else:
                ratio = approve / (approve + reject) if (approve + reject) > 0 else 0
                reached = ratio >= threshold
                outcome = VoteValue.APPROVE if reached else VoteValue.REJECT
        
        else:  # MAJORITY, SUPERMAJORITY
            ratio = approve / (approve + reject) if (approve + reject) > 0 else 0
            reached = ratio >= threshold
            outcome = VoteValue.APPROVE if reached else VoteValue.REJECT
        
        result = ConsensusResult(
            result_id=str(uuid.uuid4()),
            proposal_id=proposal_id,
            model=model,
            reached=reached,
            outcome=outcome,
            votes_approve=approve,
            votes_reject=reject,
            votes_abstain=abstain,
            total_weight=total_weight,
            threshold_met=reached,
            completed_at=datetime.now(),
        )
        
        self._results.append(result)
        return result
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Delegation
    # ═══════════════════════════════════════════════════════════════════════════
    
    def set_delegate(self, voter_id: str, delegate_id: str) -> None:
        """Set voting delegation."""
        self._delegates[voter_id] = delegate_id
    
    def remove_delegate(self, voter_id: str) -> bool:
        """Remove voting delegation."""
        if voter_id in self._delegates:
            del self._delegates[voter_id]
            return True
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Configuration
    # ═══════════════════════════════════════════════════════════════════════════
    
    def set_threshold(self, model: ConsensusModel, threshold: float) -> None:
        """Set threshold for a consensus model."""
        self._thresholds[model] = max(0.0, min(1.0, threshold))
    
    def set_quorum_ratio(self, ratio: float) -> None:
        """Set quorum ratio."""
        self._quorum_ratio = max(0.0, min(1.0, ratio))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # History & Stats
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_results(
        self,
        reached: Optional[bool] = None,
        model: Optional[ConsensusModel] = None,
        limit: int = 100,
    ) -> List[ConsensusResult]:
        """Get consensus results."""
        results = self._results
        
        if reached is not None:
            results = [r for r in results if r.reached == reached]
        if model:
            results = [r for r in results if r.model == model]
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get consensus statistics."""
        model_counts = {}
        reached_count = 0
        
        for r in self._results:
            m = r.model.value
            model_counts[m] = model_counts.get(m, 0) + 1
            if r.reached:
                reached_count += 1
        
        return {
            "active_proposals": len(self._proposals),
            "total_votes": sum(len(v) for v in self._votes.values()),
            "total_results": len(self._results),
            "consensus_reached_rate": reached_count / len(self._results) if self._results else 0,
            "model_usage": model_counts,
            "active_delegations": len(self._delegates),
        }
