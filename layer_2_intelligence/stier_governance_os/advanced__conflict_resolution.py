"""
Conflict Resolution Engine
===========================
Production-grade conflict resolution for S_TIER_LLM_CORE.
Migrated and streamlined from llm_framework/enterprise/governance/

Core resolution strategies:
- Weighted dominance (highest weight wins)
- Majority consensus (independent entity agreement)
- Authority override (high-authority entity supersedes)
- Policy precedence (governance rules override)
- Risk minimization (choose lowest worst-case)

Module: S_TIER_LLM_CORE.governance.advanced.conflict_resolution
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

from .conflict_models import (
    ConflictType,
    DetectedConflict,
    EntityReference,
    ResolutionClass,
    SeverityLevel,
    generate_conflict_id,
    compute_reproducibility_hash,
)


logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# RESOLUTION STRATEGIES
# ═══════════════════════════════════════════════════════════════════════════════

class ResolutionStrategy(Enum):
    """Resolution strategies for conflict resolution."""
    
    WEIGHTED_DOMINANCE = "weighted_dominance"  # Highest weight wins
    MAJORITY_CONSENSUS = "majority_consensus"  # Independent agreement
    AUTHORITY_OVERRIDE = "authority_override"  # High-authority supersedes
    POLICY_PRECEDENCE = "policy_precedence"    # Governance rules override
    RISK_MINIMIZATION = "risk_minimization"    # Lowest worst-case impact
    TEMPORAL_ORDERING = "temporal_ordering"    # Most recent wins
    ESCALATION = "escalation"                  # Human decision required


class ResolutionStatus(Enum):
    """Status of resolution attempt."""
    
    RESOLVED = "resolved"              # Successfully resolved
    FAILED = "failed"                  # Resolution failed
    ESCALATED = "escalated"            # Escalated to human
    DEFERRED = "deferred"              # Postponed for later
    PARTIALLY_RESOLVED = "partial"    # Some conflicts resolved


# ═══════════════════════════════════════════════════════════════════════════════
# RESOLUTION DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ResolutionDecision:
    """
    Outcome of conflict resolution.
    Immutable record of how conflict was resolved.
    """
    
    # Unique resolution ID
    resolution_id: str
    
    # Original conflict being resolved
    conflict: DetectedConflict
    
    # Strategy used for resolution
    strategy: ResolutionStrategy
    
    # Status of resolution
    status: ResolutionStatus
    
    # Selected outcome (winner)
    selected_entity: Optional[EntityReference]
    
    # Rejected alternatives
    rejected_entities: Tuple[EntityReference, ...]
    
    # Reasoning for selection
    reasoning: str
    
    # Confidence in resolution (0.0 - 1.0)
    confidence: float
    
    # Timestamp of resolution
    resolved_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Resolver identity (human/system)
    resolved_by: str = "system"
    
    # Additional metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate resolution decision."""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"confidence must be 0.0-1.0, got {self.confidence}")
        
        if self.status == ResolutionStatus.RESOLVED and not self.selected_entity:
            raise ValueError("RESOLVED status requires selected_entity")
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "resolution_id": self.resolution_id,
            "conflict_id": self.conflict.conflict_id,
            "strategy": self.strategy.value,
            "status": self.status.value,
            "selected_entity": self.selected_entity.to_dict() if self.selected_entity else None,
            "rejected_entities": [e.to_dict() for e in self.rejected_entities],
            "reasoning": self.reasoning,
            "confidence": self.confidence,
            "resolved_at": self.resolved_at.isoformat(),
            "resolved_by": self.resolved_by,
            "metadata": self.metadata,
        }


@dataclass
class ResolutionPolicy:
    """
    Policy governing resolution behavior.
    Defines thresholds and preferences for resolution strategies.
    """
    
    # Minimum confidence to resolve automatically
    min_confidence: float = 0.7
    
    # Weight separation threshold for weighted dominance
    weight_separation_threshold: float = 0.1
    
    # Majority threshold for consensus (0.5 = 50%+)
    majority_threshold: float = 0.5
    
    # Authority threshold for overrides
    authority_threshold: float = 0.8
    
    # Whether to allow escalation
    allow_escalation: bool = True
    
    # Maximum severity to auto-resolve (above this, escalate)
    max_auto_resolve_severity: float = 0.8
    
    # Preferred strategy order (try in this order)
    strategy_preference: Tuple[ResolutionStrategy, ...] = (
        ResolutionStrategy.POLICY_PRECEDENCE,
        ResolutionStrategy.AUTHORITY_OVERRIDE,
        ResolutionStrategy.WEIGHTED_DOMINANCE,
        ResolutionStrategy.MAJORITY_CONSENSUS,
        ResolutionStrategy.TEMPORAL_ORDERING,
        ResolutionStrategy.RISK_MINIMIZATION,
        ResolutionStrategy.ESCALATION,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# RESOLUTION ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class ConflictResolutionEngine:
    """
    Main conflict resolution engine.
    Applies resolution strategies to detected conflicts.
    """
    
    def __init__(self, policy: Optional[ResolutionPolicy] = None):
        """
        Initialize resolution engine.
        
        Args:
            policy: Resolution policy (uses defaults if None)
        """
        self.policy = policy or ResolutionPolicy()
        self._resolution_history: List[ResolutionDecision] = []
        
        logger.info(
            f"Initialized ConflictResolutionEngine with policy: "
            f"min_confidence={self.policy.min_confidence}, "
            f"allow_escalation={self.policy.allow_escalation}"
        )
    
    def resolve(
        self,
        conflict: DetectedConflict,
        context: Optional[Dict[str, Any]] = None
    ) -> ResolutionDecision:
        """
        Resolve a conflict using configured policy.
        
        Args:
            conflict: Detected conflict to resolve
            context: Additional context for resolution
            
        Returns:
            Resolution decision
        """
        logger.info(f"Resolving conflict {conflict.conflict_id} ({conflict.conflict_type.value})")
        
        # Check if severity requires escalation
        if conflict.severity_score > self.policy.max_auto_resolve_severity:
            return self._escalate(conflict, "Severity exceeds auto-resolve threshold")
        
        # Try strategies in preference order
        for strategy in self.policy.strategy_preference:
            try:
                decision = self._try_strategy(conflict, strategy, context or {})
                if decision.status == ResolutionStatus.RESOLVED:
                    self._resolution_history.append(decision)
                    logger.info(
                        f"Resolved conflict {conflict.conflict_id} "
                        f"using {strategy.value} (confidence: {decision.confidence:.2f})"
                    )
                    return decision
            except Exception as e:
                logger.warning(f"Strategy {strategy.value} failed: {e}")
                continue
        
        # No strategy succeeded - escalate
        return self._escalate(conflict, "No applicable resolution strategy")
    
    def _try_strategy(
        self,
        conflict: DetectedConflict,
        strategy: ResolutionStrategy,
        context: Dict[str, Any]
    ) -> ResolutionDecision:
        """Try a specific resolution strategy."""
        
        if strategy == ResolutionStrategy.WEIGHTED_DOMINANCE:
            return self._resolve_weighted_dominance(conflict, context)
        elif strategy == ResolutionStrategy.MAJORITY_CONSENSUS:
            return self._resolve_majority_consensus(conflict, context)
        elif strategy == ResolutionStrategy.AUTHORITY_OVERRIDE:
            return self._resolve_authority_override(conflict, context)
        elif strategy == ResolutionStrategy.POLICY_PRECEDENCE:
            return self._resolve_policy_precedence(conflict, context)
        elif strategy == ResolutionStrategy.TEMPORAL_ORDERING:
            return self._resolve_temporal_ordering(conflict, context)
        elif strategy == ResolutionStrategy.RISK_MINIMIZATION:
            return self._resolve_risk_minimization(conflict, context)
        elif strategy == ResolutionStrategy.ESCALATION:
            return self._escalate(conflict, "Escalation strategy selected")
        else:
            raise ValueError(f"Unknown strategy: {strategy}")
    
    def _resolve_weighted_dominance(
        self,
        conflict: DetectedConflict,
        context: Dict[str, Any]
    ) -> ResolutionDecision:
        """Resolve using weighted dominance (highest weight wins)."""
        
        if len(conflict.involved_entities) < 2:
            raise ValueError("Need at least 2 entities for weighted dominance")
        
        # Get entity weights from context
        entity_weights = context.get("entity_weights", {})
        if not entity_weights:
            raise ValueError("No entity weights provided")
        
        # Find highest weight entity
        weighted_entities = [
            (entity, entity_weights.get(entity.entity_id, 0.0))
            for entity in conflict.involved_entities
        ]
        weighted_entities.sort(key=lambda x: x[1], reverse=True)
        
        winner, winner_weight = weighted_entities[0]
        runner_up_weight = weighted_entities[1][1] if len(weighted_entities) > 1 else 0.0
        
        separation = winner_weight - runner_up_weight
        
        # Check if separation is sufficient
        if separation < self.policy.weight_separation_threshold:
            raise ValueError(f"Weight separation insufficient: {separation:.3f}")
        
        confidence = min(1.0, separation * 2)  # Simple confidence mapping
        
        return ResolutionDecision(
            resolution_id=generate_conflict_id().replace("CONF-", "RES-"),
            conflict=conflict,
            strategy=ResolutionStrategy.WEIGHTED_DOMINANCE,
            status=ResolutionStatus.RESOLVED,
            selected_entity=winner,
            rejected_entities=tuple(e for e, _ in weighted_entities[1:]),
            reasoning=f"Weighted dominance: {winner.entity_id} weight={winner_weight:.3f}, separation={separation:.3f}",
            confidence=confidence,
        )
    
    def _resolve_majority_consensus(
        self,
        conflict: DetectedConflict,
        context: Dict[str, Any]
    ) -> ResolutionDecision:
        """Resolve using majority consensus."""
        
        if len(conflict.involved_entities) < 3:
            raise ValueError("Need at least 3 entities for consensus")
        
        # Get entity votes from context
        entity_votes = context.get("entity_votes", {})
        if not entity_votes:
            raise ValueError("No entity votes provided")
        
        # Count votes
        vote_counts: Dict[str, int] = {}
        for entity in conflict.involved_entities:
            vote = entity_votes.get(entity.entity_id)
            if vote:
                vote_counts[vote] = vote_counts.get(vote, 0) + 1
        
        if not vote_counts:
            raise ValueError("No votes found")
        
        # Find majority
        total_votes = sum(vote_counts.values())
        majority_threshold = total_votes * self.policy.majority_threshold
        
        winner_vote = max(vote_counts.items(), key=lambda x: x[1])
        if winner_vote[1] <= majority_threshold:
            raise ValueError(f"No majority: {winner_vote[1]}/{total_votes}")
        
        # Find entity that cast winning vote
        winner = next(
            e for e in conflict.involved_entities
            if entity_votes.get(e.entity_id) == winner_vote[0]
        )
        
        confidence = winner_vote[1] / total_votes
        
        return ResolutionDecision(
            resolution_id=generate_conflict_id().replace("CONF-", "RES-"),
            conflict=conflict,
            strategy=ResolutionStrategy.MAJORITY_CONSENSUS,
            status=ResolutionStatus.RESOLVED,
            selected_entity=winner,
            rejected_entities=tuple(e for e in conflict.involved_entities if e != winner),
            reasoning=f"Majority consensus: {winner_vote[1]}/{total_votes} votes for {winner_vote[0]}",
            confidence=confidence,
        )
    
    def _resolve_authority_override(
        self,
        conflict: DetectedConflict,
        context: Dict[str, Any]
    ) -> ResolutionDecision:
        """Resolve using authority override."""
        
        # Get entity authority levels from context
        entity_authority = context.get("entity_authority", {})
        if not entity_authority:
            raise ValueError("No entity authority levels provided")
        
        # Find highest authority
        authority_levels = [
            (entity, entity_authority.get(entity.entity_id, 0.0))
            for entity in conflict.involved_entities
        ]
        authority_levels.sort(key=lambda x: x[1], reverse=True)
        
        winner, winner_authority = authority_levels[0]
        
        if winner_authority < self.policy.authority_threshold:
            raise ValueError(f"Insufficient authority: {winner_authority:.3f}")
        
        return ResolutionDecision(
            resolution_id=generate_conflict_id().replace("CONF-", "RES-"),
            conflict=conflict,
            strategy=ResolutionStrategy.AUTHORITY_OVERRIDE,
            status=ResolutionStatus.RESOLVED,
            selected_entity=winner,
            rejected_entities=tuple(e for e, _ in authority_levels[1:]),
            reasoning=f"Authority override: {winner.entity_id} authority={winner_authority:.3f}",
            confidence=winner_authority,
        )
    
    def _resolve_policy_precedence(
        self,
        conflict: DetectedConflict,
        context: Dict[str, Any]
    ) -> ResolutionDecision:
        """Resolve using policy precedence."""
        
        # Get policy decision from context
        policy_decision = context.get("policy_decision")
        if not policy_decision:
            raise ValueError("No policy decision provided")
        
        # Find entity matching policy decision
        winner = next(
            (e for e in conflict.involved_entities if e.entity_id == policy_decision),
            None
        )
        
        if not winner:
            raise ValueError(f"Policy decision {policy_decision} not found in entities")
        
        return ResolutionDecision(
            resolution_id=generate_conflict_id().replace("CONF-", "RES-"),
            conflict=conflict,
            strategy=ResolutionStrategy.POLICY_PRECEDENCE,
            status=ResolutionStatus.RESOLVED,
            selected_entity=winner,
            rejected_entities=tuple(e for e in conflict.involved_entities if e != winner),
            reasoning=f"Policy precedence: policy mandates {policy_decision}",
            confidence=1.0,  # Policy decisions are definitive
        )
    
    def _resolve_temporal_ordering(
        self,
        conflict: DetectedConflict,
        context: Dict[str, Any]
    ) -> ResolutionDecision:
        """Resolve using temporal ordering (most recent wins)."""
        
        # Find most recent entity by timestamp
        entities_with_time = [
            (e, e.timestamp or datetime.min.replace(tzinfo=timezone.utc))
            for e in conflict.involved_entities
        ]
        entities_with_time.sort(key=lambda x: x[1], reverse=True)
        
        winner = entities_with_time[0][0]
        
        return ResolutionDecision(
            resolution_id=generate_conflict_id().replace("CONF-", "RES-"),
            conflict=conflict,
            strategy=ResolutionStrategy.TEMPORAL_ORDERING,
            status=ResolutionStatus.RESOLVED,
            selected_entity=winner,
            rejected_entities=tuple(e for e, _ in entities_with_time[1:]),
            reasoning=f"Temporal ordering: {winner.entity_id} is most recent",
            confidence=0.8,  # Temporal ordering has moderate confidence
        )
    
    def _resolve_risk_minimization(
        self,
        conflict: DetectedConflict,
        context: Dict[str, Any]
    ) -> ResolutionDecision:
        """Resolve using risk minimization."""
        
        # Get risk scores from context
        entity_risks = context.get("entity_risks", {})
        if not entity_risks:
            raise ValueError("No entity risk scores provided")
        
        # Find lowest risk
        risk_levels = [
            (entity, entity_risks.get(entity.entity_id, 1.0))
            for entity in conflict.involved_entities
        ]
        risk_levels.sort(key=lambda x: x[1])  # Ascending (lowest first)
        
        winner, winner_risk = risk_levels[0]
        
        confidence = 1.0 - winner_risk  # Lower risk = higher confidence
        
        return ResolutionDecision(
            resolution_id=generate_conflict_id().replace("CONF-", "RES-"),
            conflict=conflict,
            strategy=ResolutionStrategy.RISK_MINIMIZATION,
            status=ResolutionStatus.RESOLVED,
            selected_entity=winner,
            rejected_entities=tuple(e for e, _ in risk_levels[1:]),
            reasoning=f"Risk minimization: {winner.entity_id} risk={winner_risk:.3f}",
            confidence=confidence,
        )
    
    def _escalate(
        self,
        conflict: DetectedConflict,
        reason: str
    ) -> ResolutionDecision:
        """Escalate conflict to human decision."""
        
        if not self.policy.allow_escalation:
            raise ValueError(f"Escalation not allowed: {reason}")
        
        logger.warning(f"Escalating conflict {conflict.conflict_id}: {reason}")
        
        decision = ResolutionDecision(
            resolution_id=generate_conflict_id().replace("CONF-", "RES-"),
            conflict=conflict,
            strategy=ResolutionStrategy.ESCALATION,
            status=ResolutionStatus.ESCALATED,
            selected_entity=None,
            rejected_entities=tuple(conflict.involved_entities),
            reasoning=f"Escalated: {reason}",
            confidence=0.0,
            resolved_by="awaiting_human",
        )
        
        self._resolution_history.append(decision)
        return decision
    
    def get_resolution_history(self) -> List[ResolutionDecision]:
        """Get all resolution decisions made by this engine."""
        return self._resolution_history.copy()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get resolution statistics."""
        if not self._resolution_history:
            return {
                "total_resolutions": 0,
                "by_strategy": {},
                "by_status": {},
                "avg_confidence": 0.0,
            }
        
        by_strategy = {}
        by_status = {}
        total_confidence = 0.0
        
        for decision in self._resolution_history:
            by_strategy[decision.strategy.value] = by_strategy.get(decision.strategy.value, 0) + 1
            by_status[decision.status.value] = by_status.get(decision.status.value, 0) + 1
            total_confidence += decision.confidence
        
        return {
            "total_resolutions": len(self._resolution_history),
            "by_strategy": by_strategy,
            "by_status": by_status,
            "avg_confidence": total_confidence / len(self._resolution_history),
        }


# ═══════════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════════

__all__ = [
    "ResolutionStrategy",
    "ResolutionStatus",
    "ResolutionDecision",
    "ResolutionPolicy",
    "ConflictResolutionEngine",
]
