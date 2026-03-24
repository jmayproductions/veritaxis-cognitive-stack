# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Resolution Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ResolutionStrategy(str, Enum):
    """Resolution strategies."""
    AUTOMATIC = "automatic"
    MEDIATED = "mediated"
    NEGOTIATED = "negotiated"
    ARBITRATED = "arbitrated"
    VOTING = "voting"
    CONSENSUS = "consensus"


class ResolutionPhase(str, Enum):
    """Phases of resolution."""
    INITIATED = "initiated"
    ANALYZING = "analyzing"
    PROPOSING = "proposing"
    NEGOTIATING = "negotiating"
    FINALIZING = "finalizing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ResolutionProposal:
    """A proposed resolution."""
    proposal_id: str
    proposed_by: str
    description: str
    terms: Dict[str, Any]
    acceptances: List[str] = field(default_factory=list)
    rejections: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class ResolutionResult:
    """Result of resolution process."""
    result_id: str
    conflict_id: str
    strategy: ResolutionStrategy
    phase: ResolutionPhase
    proposals: List[ResolutionProposal]
    final_decision: Optional[str]
    parties_satisfied: Dict[str, bool]
    started_at: datetime
    completed_at: Optional[datetime]
    metadata: Dict[str, Any] = field(default_factory=dict)


class ResolutionEngine:
    """
    Comprehensive resolution engine.
    
    Provides:
    - Multi-strategy resolution
    - Proposal management
    - Negotiation support
    """
    
    def __init__(self, default_strategy: ResolutionStrategy = ResolutionStrategy.AUTOMATIC):
        self._results: Dict[str, ResolutionResult] = {}
        self._active: Dict[str, str] = {}  # conflict_id -> result_id
        self._strategies: Dict[ResolutionStrategy, Callable] = {}
        self._default_strategy = default_strategy
    
    def register_strategy(
        self,
        strategy: ResolutionStrategy,
        handler: Callable[[str, List[str], Dict[str, Any]], Optional[str]],
    ) -> None:
        """Register strategy handler."""
        self._strategies[strategy] = handler
    
    def initiate(
        self,
        conflict_id: str,
        parties: List[str],
        context: Dict[str, Any],
        strategy: Optional[ResolutionStrategy] = None,
    ) -> ResolutionResult:
        """Initiate resolution process."""
        strategy = strategy or self._default_strategy
        
        result = ResolutionResult(
            result_id=str(uuid.uuid4()),
            conflict_id=conflict_id,
            strategy=strategy,
            phase=ResolutionPhase.INITIATED,
            proposals=[],
            final_decision=None,
            parties_satisfied={p: False for p in parties},
            started_at=datetime.now(),
            completed_at=None,
            metadata={"context": context},
        )
        
        self._results[result.result_id] = result
        self._active[conflict_id] = result.result_id
        
        return result
    
    def add_proposal(
        self,
        result_id: str,
        proposed_by: str,
        description: str,
        terms: Dict[str, Any],
    ) -> Optional[ResolutionProposal]:
        """Add a resolution proposal."""
        if result_id not in self._results:
            return None
        
        result = self._results[result_id]
        
        proposal = ResolutionProposal(
            proposal_id=str(uuid.uuid4()),
            proposed_by=proposed_by,
            description=description,
            terms=terms,
        )
        
        result.proposals.append(proposal)
        result.phase = ResolutionPhase.PROPOSING
        
        return proposal
    
    def respond_to_proposal(
        self,
        result_id: str,
        proposal_id: str,
        party: str,
        accept: bool,
    ) -> bool:
        """Respond to a proposal."""
        if result_id not in self._results:
            return False
        
        result = self._results[result_id]
        
        for proposal in result.proposals:
            if proposal.proposal_id == proposal_id:
                if accept:
                    if party not in proposal.acceptances:
                        proposal.acceptances.append(party)
                    if party in proposal.rejections:
                        proposal.rejections.remove(party)
                else:
                    if party not in proposal.rejections:
                        proposal.rejections.append(party)
                    if party in proposal.acceptances:
                        proposal.acceptances.remove(party)
                
                result.phase = ResolutionPhase.NEGOTIATING
                return True
        
        return False
    
    def check_consensus(self, result_id: str) -> Optional[ResolutionProposal]:
        """Check if any proposal has consensus."""
        if result_id not in self._results:
            return None
        
        result = self._results[result_id]
        parties = list(result.parties_satisfied.keys())
        
        for proposal in result.proposals:
            if set(proposal.acceptances) == set(parties):
                return proposal
        
        return None
    
    def finalize(
        self,
        result_id: str,
        decision: str,
        proposal_id: Optional[str] = None,
    ) -> bool:
        """Finalize the resolution."""
        if result_id not in self._results:
            return False
        
        result = self._results[result_id]
        result.final_decision = decision
        result.phase = ResolutionPhase.COMPLETED
        result.completed_at = datetime.now()
        
        if proposal_id:
            for proposal in result.proposals:
                if proposal.proposal_id == proposal_id:
                    for party in proposal.acceptances:
                        result.parties_satisfied[party] = True
        
        # Remove from active
        if result.conflict_id in self._active:
            del self._active[result.conflict_id]
        
        return True
    
    def fail(self, result_id: str, reason: str) -> bool:
        """Mark resolution as failed."""
        if result_id not in self._results:
            return False
        
        result = self._results[result_id]
        result.phase = ResolutionPhase.FAILED
        result.completed_at = datetime.now()
        result.metadata["failure_reason"] = reason
        
        if result.conflict_id in self._active:
            del self._active[result.conflict_id]
        
        return True
    
    def resolve_automatically(
        self,
        conflict_id: str,
        parties: List[str],
        context: Dict[str, Any],
    ) -> ResolutionResult:
        """Resolve conflict automatically."""
        result = self.initiate(conflict_id, parties, context, ResolutionStrategy.AUTOMATIC)
        result.phase = ResolutionPhase.ANALYZING
        
        # Use registered strategy if available
        if ResolutionStrategy.AUTOMATIC in self._strategies:
            decision = self._strategies[ResolutionStrategy.AUTOMATIC](
                conflict_id, parties, context
            )
            if decision:
                self.finalize(result.result_id, decision)
                return result
        
        # Default: first party wins
        decision = f"Granted to {parties[0]}"
        self.finalize(result.result_id, decision)
        
        return result
    
    def get_result(self, result_id: str) -> Optional[ResolutionResult]:
        """Get a resolution result."""
        return self._results.get(result_id)
    
    def get_active_resolution(self, conflict_id: str) -> Optional[ResolutionResult]:
        """Get active resolution for a conflict."""
        result_id = self._active.get(conflict_id)
        return self._results.get(result_id) if result_id else None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get resolution engine statistics."""
        by_phase = {}
        by_strategy = {}
        
        for r in self._results.values():
            by_phase[r.phase.value] = by_phase.get(r.phase.value, 0) + 1
            by_strategy[r.strategy.value] = by_strategy.get(r.strategy.value, 0) + 1
        
        return {
            "total_resolutions": len(self._results),
            "active": len(self._active),
            "by_phase": by_phase,
            "by_strategy": by_strategy,
        }
