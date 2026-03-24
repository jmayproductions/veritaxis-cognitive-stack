# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Voting Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import uuid


class VotingMethod(str, Enum):
    """Voting methods."""
    SIMPLE_MAJORITY = "simple_majority"
    SUPERMAJORITY = "supermajority"
    UNANIMITY = "unanimity"
    PLURALITY = "plurality"
    RANKED_CHOICE = "ranked_choice"
    WEIGHTED = "weighted"


class VoteType(str, Enum):
    """Types of votes."""
    YES = "yes"
    NO = "no"
    ABSTAIN = "abstain"
    VETO = "veto"


@dataclass
class Vote:
    """A single vote."""
    vote_id: str
    voter_id: str
    ballot_id: str
    vote_type: VoteType
    weight: float = 1.0
    ranking: Optional[List[str]] = None  # For ranked choice
    cast_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Ballot:
    """A ballot for voting."""
    ballot_id: str
    topic: str
    description: str
    options: List[str]
    method: VotingMethod
    eligible_voters: Set[str]
    votes: Dict[str, Vote] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    closes_at: Optional[datetime] = None
    is_open: bool = True
    result: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class VotingEngine:
    """
    Voting engine for consensus.
    
    Provides:
    - Multiple voting methods
    - Vote tallying
    - Result determination
    """
    
    def __init__(self):
        self._ballots: Dict[str, Ballot] = {}
        self._voter_weights: Dict[str, float] = {}
        self._veto_holders: Set[str] = set()
    
    def set_voter_weight(self, voter_id: str, weight: float) -> None:
        """Set weight for a voter."""
        self._voter_weights[voter_id] = weight
    
    def grant_veto(self, voter_id: str) -> None:
        """Grant veto power to a voter."""
        self._veto_holders.add(voter_id)
    
    def revoke_veto(self, voter_id: str) -> None:
        """Revoke veto power."""
        self._veto_holders.discard(voter_id)
    
    def create_ballot(
        self,
        topic: str,
        description: str,
        options: List[str],
        eligible_voters: List[str],
        method: VotingMethod = VotingMethod.SIMPLE_MAJORITY,
        closes_at: Optional[datetime] = None,
    ) -> Ballot:
        """Create a new ballot."""
        ballot = Ballot(
            ballot_id=str(uuid.uuid4()),
            topic=topic,
            description=description,
            options=options,
            method=method,
            eligible_voters=set(eligible_voters),
            closes_at=closes_at,
        )
        
        self._ballots[ballot.ballot_id] = ballot
        return ballot
    
    def cast_vote(
        self,
        ballot_id: str,
        voter_id: str,
        vote_type: VoteType,
        option: Optional[str] = None,
        ranking: Optional[List[str]] = None,
    ) -> Optional[Vote]:
        """Cast a vote on a ballot."""
        if ballot_id not in self._ballots:
            return None
        
        ballot = self._ballots[ballot_id]
        
        if not ballot.is_open:
            return None
        
        if voter_id not in ballot.eligible_voters:
            return None
        
        # Check if already voted
        if voter_id in ballot.votes:
            return None
        
        weight = self._voter_weights.get(voter_id, 1.0)
        
        vote = Vote(
            vote_id=str(uuid.uuid4()),
            voter_id=voter_id,
            ballot_id=ballot_id,
            vote_type=vote_type,
            weight=weight,
            ranking=ranking,
        )
        
        if option:
            vote.metadata["option"] = option
        
        ballot.votes[voter_id] = vote
        
        return vote
    
    def close_ballot(self, ballot_id: str) -> Optional[str]:
        """Close a ballot and determine result."""
        if ballot_id not in self._ballots:
            return None
        
        ballot = self._ballots[ballot_id]
        ballot.is_open = False
        
        result = self._tally(ballot)
        ballot.result = result
        
        return result
    
    def _tally(self, ballot: Ballot) -> Optional[str]:
        """Tally votes according to method."""
        # Check for veto
        for voter_id, vote in ballot.votes.items():
            if vote.vote_type == VoteType.VETO and voter_id in self._veto_holders:
                return "VETOED"
        
        if ballot.method == VotingMethod.SIMPLE_MAJORITY:
            return self._tally_simple_majority(ballot)
        elif ballot.method == VotingMethod.SUPERMAJORITY:
            return self._tally_supermajority(ballot)
        elif ballot.method == VotingMethod.UNANIMITY:
            return self._tally_unanimity(ballot)
        elif ballot.method == VotingMethod.WEIGHTED:
            return self._tally_weighted(ballot)
        else:
            return self._tally_simple_majority(ballot)
    
    def _tally_simple_majority(self, ballot: Ballot) -> Optional[str]:
        """Tally using simple majority."""
        yes_votes = 0.0
        no_votes = 0.0
        
        for vote in ballot.votes.values():
            if vote.vote_type == VoteType.YES:
                yes_votes += vote.weight
            elif vote.vote_type == VoteType.NO:
                no_votes += vote.weight
        
        total = yes_votes + no_votes
        if total == 0:
            return "NO_QUORUM"
        
        if yes_votes > total / 2:
            return "PASSED"
        elif no_votes >= total / 2:
            return "REJECTED"
        else:
            return "TIE"
    
    def _tally_supermajority(self, ballot: Ballot, threshold: float = 0.67) -> Optional[str]:
        """Tally using supermajority."""
        yes_votes = sum(v.weight for v in ballot.votes.values() if v.vote_type == VoteType.YES)
        total = sum(v.weight for v in ballot.votes.values() if v.vote_type != VoteType.ABSTAIN)
        
        if total == 0:
            return "NO_QUORUM"
        
        if yes_votes / total >= threshold:
            return "PASSED"
        return "REJECTED"
    
    def _tally_unanimity(self, ballot: Ballot) -> Optional[str]:
        """Tally requiring unanimity."""
        for vote in ballot.votes.values():
            if vote.vote_type == VoteType.NO:
                return "REJECTED"
        
        return "PASSED"
    
    def _tally_weighted(self, ballot: Ballot) -> Optional[str]:
        """Tally using weighted votes."""
        yes_weight = sum(v.weight for v in ballot.votes.values() if v.vote_type == VoteType.YES)
        no_weight = sum(v.weight for v in ballot.votes.values() if v.vote_type == VoteType.NO)
        
        if yes_weight > no_weight:
            return "PASSED"
        elif no_weight > yes_weight:
            return "REJECTED"
        return "TIE"
    
    def get_ballot(self, ballot_id: str) -> Optional[Ballot]:
        """Get a ballot."""
        return self._ballots.get(ballot_id)
    
    def get_participation_rate(self, ballot_id: str) -> float:
        """Get participation rate for a ballot."""
        if ballot_id not in self._ballots:
            return 0.0
        
        ballot = self._ballots[ballot_id]
        if not ballot.eligible_voters:
            return 0.0
        
        return len(ballot.votes) / len(ballot.eligible_voters)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get voting engine statistics."""
        by_method = {}
        by_result = {}
        
        for ballot in self._ballots.values():
            by_method[ballot.method.value] = by_method.get(ballot.method.value, 0) + 1
            if ballot.result:
                by_result[ballot.result] = by_result.get(ballot.result, 0) + 1
        
        return {
            "total_ballots": len(self._ballots),
            "open_ballots": sum(1 for b in self._ballots.values() if b.is_open),
            "by_method": by_method,
            "by_result": by_result,
            "veto_holders": len(self._veto_holders),
        }
