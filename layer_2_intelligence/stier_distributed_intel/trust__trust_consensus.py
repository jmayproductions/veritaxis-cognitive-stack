# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Trust Consensus
# ═══════════════════════════════════════════════════════════════════════════════

"""
Trust consensus.

Achieves consensus on trust scores across network.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class ConsensusAlgorithm(Enum):
    """Consensus algorithms."""
    AVERAGE = "average"
    WEIGHTED_AVERAGE = "weighted_average"
    MEDIAN = "median"
    QUORUM = "quorum"
    BYZANTINE = "byzantine"


class ConsensusState(Enum):
    """Consensus states."""
    COLLECTING = "collecting"
    COMPUTING = "computing"
    COMMITTED = "committed"
    FAILED = "failed"


@dataclass
class TrustVote:
    """Vote on trust score."""
    voter: str
    subject: str
    score: float
    weight: float = 1.0
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ConsensusRound:
    """Consensus round."""
    id: str
    subject: str
    algorithm: ConsensusAlgorithm
    state: ConsensusState
    votes: List[TrustVote] = field(default_factory=list)
    result: Optional[float] = None
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class TrustConsensus:
    """
    Trust consensus engine.
    
    Achieves consensus on trust scores.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._rounds: Dict[str, ConsensusRound] = {}
        self._committed: Dict[str, float] = {}
        
        # Consensus settings
        self._quorum_threshold = 0.5
        self._byzantine_threshold = 0.33
        self._algorithm = ConsensusAlgorithm.WEIGHTED_AVERAGE
        
        # Statistics
        self._stats = {
            "rounds_initiated": 0,
            "rounds_completed": 0,
            "votes_cast": 0,
        }
    
    def initiate_round(
        self,
        subject: str,
        algorithm: Optional[ConsensusAlgorithm] = None,
    ) -> ConsensusRound:
        """Initiate consensus round."""
        algorithm = algorithm or self._algorithm
        
        round_obj = ConsensusRound(
            id=f"CONS-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            subject=subject,
            algorithm=algorithm,
            state=ConsensusState.COLLECTING,
        )
        
        self._rounds[round_obj.id] = round_obj
        self._stats["rounds_initiated"] += 1
        
        return round_obj
    
    def vote(
        self,
        round_id: str,
        score: float,
        voter: Optional[str] = None,
        weight: float = 1.0,
    ) -> Dict[str, Any]:
        """Submit vote to round."""
        if round_id not in self._rounds:
            return {"voted": False, "reason": "round_not_found"}
        
        round_obj = self._rounds[round_id]
        
        if round_obj.state != ConsensusState.COLLECTING:
            return {"voted": False, "reason": "round_not_collecting"}
        
        vote = TrustVote(
            voter=voter or self._node_id,
            subject=round_obj.subject,
            score=score,
            weight=weight,
        )
        
        round_obj.votes.append(vote)
        self._stats["votes_cast"] += 1
        
        return {
            "voted": True,
            "round_id": round_id,
            "votes_count": len(round_obj.votes),
        }
    
    def compute_consensus(
        self,
        round_id: str,
        expected_voters: int,
    ) -> Dict[str, Any]:
        """Compute consensus result."""
        if round_id not in self._rounds:
            return {"computed": False, "reason": "round_not_found"}
        
        round_obj = self._rounds[round_id]
        round_obj.state = ConsensusState.COMPUTING
        
        # Check quorum
        if len(round_obj.votes) < expected_voters * self._quorum_threshold:
            round_obj.state = ConsensusState.FAILED
            return {"computed": False, "reason": "no_quorum"}
        
        # Compute based on algorithm
        if round_obj.algorithm == ConsensusAlgorithm.AVERAGE:
            result = self._compute_average(round_obj.votes)
        elif round_obj.algorithm == ConsensusAlgorithm.WEIGHTED_AVERAGE:
            result = self._compute_weighted_average(round_obj.votes)
        elif round_obj.algorithm == ConsensusAlgorithm.MEDIAN:
            result = self._compute_median(round_obj.votes)
        elif round_obj.algorithm == ConsensusAlgorithm.BYZANTINE:
            result = self._compute_byzantine(round_obj.votes)
        else:
            result = self._compute_average(round_obj.votes)
        
        round_obj.result = result
        round_obj.state = ConsensusState.COMMITTED
        round_obj.completed_at = datetime.now()
        
        self._committed[round_obj.subject] = result
        self._stats["rounds_completed"] += 1
        
        return {
            "computed": True,
            "round_id": round_id,
            "result": result,
        }
    
    def _compute_average(self, votes: List[TrustVote]) -> float:
        """Compute simple average."""
        if not votes:
            return 0.0
        return sum(v.score for v in votes) / len(votes)
    
    def _compute_weighted_average(self, votes: List[TrustVote]) -> float:
        """Compute weighted average."""
        if not votes:
            return 0.0
        
        total = sum(v.score * v.weight for v in votes)
        weights = sum(v.weight for v in votes)
        
        return total / weights if weights > 0 else 0.0
    
    def _compute_median(self, votes: List[TrustVote]) -> float:
        """Compute median."""
        if not votes:
            return 0.0
        
        scores = sorted(v.score for v in votes)
        mid = len(scores) // 2
        
        if len(scores) % 2 == 0:
            return (scores[mid - 1] + scores[mid]) / 2
        return scores[mid]
    
    def _compute_byzantine(self, votes: List[TrustVote]) -> float:
        """Compute Byzantine-tolerant consensus."""
        if not votes:
            return 0.0
        
        # Remove outliers (top and bottom third if enough votes)
        scores = sorted(v.score for v in votes)
        
        if len(scores) >= 3:
            trim = int(len(scores) * self._byzantine_threshold)
            scores = scores[trim:-trim] if trim > 0 else scores
        
        return sum(scores) / len(scores) if scores else 0.0
    
    def get_committed_score(
        self,
        subject: str,
    ) -> Optional[float]:
        """Get committed consensus score."""
        return self._committed.get(subject)
    
    def get_round(
        self,
        round_id: str,
    ) -> Optional[ConsensusRound]:
        """Get consensus round."""
        return self._rounds.get(round_id)
    
    def get_active_rounds(self) -> List[ConsensusRound]:
        """Get active rounds."""
        return [
            r for r in self._rounds.values()
            if r.state in (ConsensusState.COLLECTING, ConsensusState.COMPUTING)
        ]
    
    def set_algorithm(self, algorithm: ConsensusAlgorithm) -> None:
        """Set default consensus algorithm."""
        self._algorithm = algorithm
    
    def get_stats(self) -> Dict[str, Any]:
        """Get consensus statistics."""
        return {
            "node_id": self._node_id,
            "algorithm": self._algorithm.value,
            "total_rounds": len(self._rounds),
            "committed_scores": len(self._committed),
            **self._stats,
        }
