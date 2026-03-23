# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Conflict Resolver
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid

from .conflict_detector import Conflict, ConflictType


class ResolutionMethod(str, Enum):
    """Methods for resolving conflicts."""
    PRIORITY_BASED = "priority_based"
    TRUST_BASED = "trust_based"
    VOTING = "voting"
    FIRST_COME = "first_come"
    HIERARCHICAL = "hierarchical"
    NEGOTIATION = "negotiation"
    MEDIATION = "mediation"
    RULE_BASED = "rule_based"


class ResolutionStatus(str, Enum):
    """Status of resolution."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    FAILED = "failed"
    ESCALATED = "escalated"


@dataclass
class Resolution:
    """A conflict resolution."""
    resolution_id: str
    conflict_id: str
    method: ResolutionMethod
    winner: Optional[str]
    losers: List[str]
    decision: str
    rationale: str
    status: ResolutionStatus = ResolutionStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ConflictResolver:
    """
    Resolves conflicts between agents.
    
    Provides:
    - Multiple resolution methods
    - Priority/trust-based resolution
    - Escalation handling
    """
    
    def __init__(self):
        self._resolutions: Dict[str, Resolution] = {}
        self._priorities: Dict[str, int] = {}
        self._trust_scores: Dict[str, float] = {}
        self._hierarchy: Dict[str, int] = {}  # agent -> level
        self._resolvers: Dict[ResolutionMethod, Callable] = {}
        self._default_method = ResolutionMethod.PRIORITY_BASED
    
    def set_priority(self, agent_id: str, priority: int) -> None:
        """Set agent priority."""
        self._priorities[agent_id] = priority
    
    def set_trust_score(self, agent_id: str, score: float) -> None:
        """Set agent trust score."""
        self._trust_scores[agent_id] = score
    
    def set_hierarchy_level(self, agent_id: str, level: int) -> None:
        """Set agent hierarchy level."""
        self._hierarchy[agent_id] = level
    
    def register_resolver(
        self,
        method: ResolutionMethod,
        resolver: Callable[[Conflict], Resolution],
    ) -> None:
        """Register custom resolver for a method."""
        self._resolvers[method] = resolver
    
    def resolve(
        self,
        conflict: Conflict,
        method: Optional[ResolutionMethod] = None,
    ) -> Resolution:
        """Resolve a conflict."""
        method = method or self._default_method
        
        # Check for custom resolver
        if method in self._resolvers:
            resolution = self._resolvers[method](conflict)
            self._resolutions[resolution.resolution_id] = resolution
            return resolution
        
        # Built-in resolution methods
        if method == ResolutionMethod.PRIORITY_BASED:
            return self._resolve_by_priority(conflict)
        elif method == ResolutionMethod.TRUST_BASED:
            return self._resolve_by_trust(conflict)
        elif method == ResolutionMethod.FIRST_COME:
            return self._resolve_first_come(conflict)
        elif method == ResolutionMethod.HIERARCHICAL:
            return self._resolve_hierarchical(conflict)
        else:
            return self._resolve_by_priority(conflict)
    
    def _resolve_by_priority(self, conflict: Conflict) -> Resolution:
        """Resolve by priority."""
        parties = conflict.parties
        
        # Get priorities
        party_priorities = [
            (p, self._priorities.get(p, 50))
            for p in parties
        ]
        
        # Sort by priority
        sorted_parties = sorted(party_priorities, key=lambda x: x[1], reverse=True)
        
        winner = sorted_parties[0][0]
        losers = [p for p, _ in sorted_parties[1:]]
        
        resolution = Resolution(
            resolution_id=str(uuid.uuid4()),
            conflict_id=conflict.conflict_id,
            method=ResolutionMethod.PRIORITY_BASED,
            winner=winner,
            losers=losers,
            decision=f"Resource granted to {winner}",
            rationale=f"Highest priority ({sorted_parties[0][1]})",
            status=ResolutionStatus.RESOLVED,
            resolved_at=datetime.now(),
        )
        
        self._resolutions[resolution.resolution_id] = resolution
        return resolution
    
    def _resolve_by_trust(self, conflict: Conflict) -> Resolution:
        """Resolve by trust score."""
        parties = conflict.parties
        
        party_trust = [
            (p, self._trust_scores.get(p, 0.5))
            for p in parties
        ]
        
        sorted_parties = sorted(party_trust, key=lambda x: x[1], reverse=True)
        
        winner = sorted_parties[0][0]
        losers = [p for p, _ in sorted_parties[1:]]
        
        resolution = Resolution(
            resolution_id=str(uuid.uuid4()),
            conflict_id=conflict.conflict_id,
            method=ResolutionMethod.TRUST_BASED,
            winner=winner,
            losers=losers,
            decision=f"Resource granted to {winner}",
            rationale=f"Highest trust score ({sorted_parties[0][1]:.2f})",
            status=ResolutionStatus.RESOLVED,
            resolved_at=datetime.now(),
        )
        
        self._resolutions[resolution.resolution_id] = resolution
        return resolution
    
    def _resolve_first_come(self, conflict: Conflict) -> Resolution:
        """Resolve by first-come-first-served."""
        winner = conflict.parties[0] if conflict.parties else None
        losers = conflict.parties[1:] if len(conflict.parties) > 1 else []
        
        resolution = Resolution(
            resolution_id=str(uuid.uuid4()),
            conflict_id=conflict.conflict_id,
            method=ResolutionMethod.FIRST_COME,
            winner=winner,
            losers=losers,
            decision=f"Resource granted to {winner}",
            rationale="First claim priority",
            status=ResolutionStatus.RESOLVED,
            resolved_at=datetime.now(),
        )
        
        self._resolutions[resolution.resolution_id] = resolution
        return resolution
    
    def _resolve_hierarchical(self, conflict: Conflict) -> Resolution:
        """Resolve by hierarchy level."""
        parties = conflict.parties
        
        party_levels = [
            (p, self._hierarchy.get(p, 0))
            for p in parties
        ]
        
        sorted_parties = sorted(party_levels, key=lambda x: x[1], reverse=True)
        
        winner = sorted_parties[0][0]
        losers = [p for p, _ in sorted_parties[1:]]
        
        resolution = Resolution(
            resolution_id=str(uuid.uuid4()),
            conflict_id=conflict.conflict_id,
            method=ResolutionMethod.HIERARCHICAL,
            winner=winner,
            losers=losers,
            decision=f"Resource granted to {winner}",
            rationale=f"Higher hierarchy level ({sorted_parties[0][1]})",
            status=ResolutionStatus.RESOLVED,
            resolved_at=datetime.now(),
        )
        
        self._resolutions[resolution.resolution_id] = resolution
        return resolution
    
    def escalate(
        self,
        conflict: Conflict,
        reason: str,
    ) -> Resolution:
        """Escalate conflict for external resolution."""
        resolution = Resolution(
            resolution_id=str(uuid.uuid4()),
            conflict_id=conflict.conflict_id,
            method=ResolutionMethod.MEDIATION,
            winner=None,
            losers=[],
            decision="Escalated for mediation",
            rationale=reason,
            status=ResolutionStatus.ESCALATED,
        )
        
        self._resolutions[resolution.resolution_id] = resolution
        return resolution
    
    def get_resolution(self, conflict_id: str) -> Optional[Resolution]:
        """Get resolution for a conflict."""
        for r in self._resolutions.values():
            if r.conflict_id == conflict_id:
                return r
        return None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get resolver statistics."""
        by_method = {}
        by_status = {}
        
        for r in self._resolutions.values():
            by_method[r.method.value] = by_method.get(r.method.value, 0) + 1
            by_status[r.status.value] = by_status.get(r.status.value, 0) + 1
        
        return {
            "total_resolutions": len(self._resolutions),
            "by_method": by_method,
            "by_status": by_status,
            "agents_with_priority": len(self._priorities),
            "agents_with_trust": len(self._trust_scores),
        }
