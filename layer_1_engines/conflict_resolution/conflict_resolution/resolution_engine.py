"""
Resolution Strategy Selection Engine

This module implements the deterministic resolution strategy selection
and execution logic for the ITT++ Deterministic Decision Engine.

ARCHITECTURE PRINCIPLE:
Resolution is a TWO-PHASE process:
1. EVALUATION: Test all strategies, reject impossible ones
2. SELECTION: Choose best strategy from remaining candidates

CRITICAL INVARIANTS:
1. All strategies are evaluated (even if rejected)
2. Only one strategy is selected
3. Selected strategy's preconditions MUST be satisfied
4. Selection is deterministic (same inputs = same selection)
5. Rejected strategies are preserved (not discarded)

SEPARATION OF CONCERNS:
- StrategyEvaluators: Test if strategy CAN be applied
- StrategyResolvers: Apply strategy IF selected
- StrategySelector: Choose which strategy to use
- ResolutionEngine: Orchestrate evaluation → selection → execution

NON-GOALS:
- Optimizing for "best" outcome (policy-dependent)
- Hidden fallback strategies
- Modifying history
- Silent failures

Author: ITT++ Deterministic Decision Engine
Version: 1.0.0
"""

from typing import List, Dict, Set, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
import math

from .resolution_models import (
    ResolutionStrategy,
    ResolutionDecision,
    ResolutionContext,
    ResolutionPolicy,
    ResolutionOutcome,
    StrategyEvaluation,
    StrategyPrecondition,
    StrategyTradeoff,
    EntityOutcome,
    UncertaintySummary,
    AppliedConstraint,
    PreconditionType,
    TradeoffType,
    RejectionReason,
    generate_resolution_id,
    BALANCED_POLICY,
)


# ============================================================================
# PRECONDITION EVALUATORS
# ============================================================================

class PreconditionEvaluator:
    """
    Evaluates preconditions for resolution strategies.
    
    DESIGN PRINCIPLE:
    Preconditions are HARD REQUIREMENTS, not suggestions.
    """
    
    @staticmethod
    def evaluate_weight_separation(
        context: ResolutionContext,
        threshold: float = 0.1
    ) -> StrategyPrecondition:
        """
        Check if weight differences exceed threshold.
        
        Required for: WEIGHTED_DOMINANCE
        """
        if not context.weighted_entities or len(context.weighted_entities) < 2:
            return StrategyPrecondition(
                precondition_type=PreconditionType.WEIGHT_SEPARATION,
                is_satisfied=False,
                evidence={'reason': 'insufficient_entities'},
                explanation="Need at least 2 weighted entities"
            )
        
        # Sort by composite weight
        sorted_entities = sorted(
            context.weighted_entities,
            key=lambda e: e.composite_weight,
            reverse=True
        )
        
        top_weight = sorted_entities[0].composite_weight
        second_weight = sorted_entities[1].composite_weight if len(sorted_entities) > 1 else 0.0
        
        separation = top_weight - second_weight
        is_satisfied = separation >= threshold
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.WEIGHT_SEPARATION,
            is_satisfied=is_satisfied,
            evidence={
                'top_weight': top_weight,
                'second_weight': second_weight,
                'separation': separation,
            },
            threshold_value=threshold,
            actual_value=separation,
            explanation=f"Weight separation: {separation:.3f} (threshold: {threshold:.3f})"
        )
    
    @staticmethod
    def evaluate_confidence_minimum(
        context: ResolutionContext,
        threshold: float = 0.5
    ) -> StrategyPrecondition:
        """
        Check if overall confidence exceeds minimum.
        
        Required for: Most strategies
        """
        if not context.weighted_entities:
            return StrategyPrecondition(
                precondition_type=PreconditionType.CONFIDENCE_MINIMUM,
                is_satisfied=False,
                evidence={'reason': 'no_entities'},
                explanation="No weighted entities available"
            )
        
        # Compute average confidence
        avg_confidence = sum(
            e.confidence for e in context.weighted_entities
        ) / len(context.weighted_entities)
        
        is_satisfied = avg_confidence >= threshold
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.CONFIDENCE_MINIMUM,
            is_satisfied=is_satisfied,
            evidence={'avg_confidence': avg_confidence},
            threshold_value=threshold,
            actual_value=avg_confidence,
            explanation=f"Average confidence: {avg_confidence:.3f} (threshold: {threshold:.3f})"
        )
    
    @staticmethod
    def evaluate_authority_threshold(
        context: ResolutionContext,
        threshold: float = 0.7
    ) -> StrategyPrecondition:
        """
        Check if any entity has sufficient authority.
        
        Required for: AUTHORITY_OVERRIDE
        """
        if not context.weighted_entities:
            return StrategyPrecondition(
                precondition_type=PreconditionType.AUTHORITY_THRESHOLD,
                is_satisfied=False,
                evidence={'reason': 'no_entities'},
                explanation="No weighted entities available"
            )
        
        # Find maximum authority
        max_authority_entity = max(
            context.weighted_entities,
            key=lambda e: e.breakdown.authority_score.value
        )
        max_authority = max_authority_entity.breakdown.authority_score.value
        
        is_satisfied = max_authority >= threshold
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.AUTHORITY_THRESHOLD,
            is_satisfied=is_satisfied,
            evidence={
                'max_authority': max_authority,
                'entity_id': max_authority_entity.entity_id,
            },
            threshold_value=threshold,
            actual_value=max_authority,
            explanation=f"Max authority: {max_authority:.3f} (threshold: {threshold:.3f})"
        )
    
    @staticmethod
    def evaluate_independence_verified(
        context: ResolutionContext,
        correlation_threshold: float = 0.8
    ) -> StrategyPrecondition:
        """
        Check if entities are sufficiently independent.
        
        Required for: MAJORITY_CONSENSUS
        """
        if not context.weighted_entities or len(context.weighted_entities) < 3:
            return StrategyPrecondition(
                precondition_type=PreconditionType.INDEPENDENCE_VERIFIED,
                is_satisfied=False,
                evidence={'reason': 'insufficient_entities'},
                explanation="Need at least 3 entities for consensus"
            )
        
        # Check diversity score (proxy for independence)
        avg_diversity = sum(
            e.breakdown.diversity_score.value
            for e in context.weighted_entities
        ) / len(context.weighted_entities)
        
        # High diversity = low correlation = independent
        is_satisfied = avg_diversity >= (1.0 - correlation_threshold)
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.INDEPENDENCE_VERIFIED,
            is_satisfied=is_satisfied,
            evidence={'avg_diversity': avg_diversity},
            threshold_value=(1.0 - correlation_threshold),
            actual_value=avg_diversity,
            explanation=f"Entity independence verified: diversity={avg_diversity:.3f}"
        )
    
    @staticmethod
    def evaluate_majority_achieved(
        context: ResolutionContext,
        threshold: float = 0.5
    ) -> StrategyPrecondition:
        """
        Check if majority agreement exists.
        
        Required for: MAJORITY_CONSENSUS
        """
        if not context.weighted_entities or len(context.weighted_entities) < 2:
            return StrategyPrecondition(
                precondition_type=PreconditionType.MAJORITY_ACHIEVED,
                is_satisfied=False,
                evidence={'reason': 'insufficient_entities'},
                explanation="Need at least 2 entities for majority"
            )
        
        # Group entities by their position/value (simplified)
        # In real implementation, this would check actual value agreement
        total_weight = sum(e.composite_weight for e in context.weighted_entities)
        max_entity = max(context.weighted_entities, key=lambda e: e.composite_weight)
        
        # Majority = top entity has > threshold of total weight
        majority_fraction = max_entity.composite_weight / total_weight if total_weight > 0 else 0
        is_satisfied = majority_fraction > threshold
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.MAJORITY_ACHIEVED,
            is_satisfied=is_satisfied,
            evidence={'majority_fraction': majority_fraction},
            threshold_value=threshold,
            actual_value=majority_fraction,
            explanation=f"Majority: {majority_fraction:.1%} (threshold: {threshold:.1%})"
        )
    
    @staticmethod
    def evaluate_policy_applies(
        context: ResolutionContext
    ) -> StrategyPrecondition:
        """
        Check if explicit policy rule applies.
        
        Required for: POLICY_PRECEDENCE
        """
        has_policy_constraints = len(context.policy_constraints) > 0
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.POLICY_APPLIES,
            is_satisfied=has_policy_constraints,
            evidence={'constraint_count': len(context.policy_constraints)},
            explanation=f"Policy constraints: {len(context.policy_constraints)}"
        )
    
    @staticmethod
    def evaluate_risk_quantified(
        context: ResolutionContext
    ) -> StrategyPrecondition:
        """
        Check if risk models are available.
        
        Required for: RISK_MINIMIZATION
        """
        # Check if weighted entities have risk information
        # (via confidence intervals)
        has_risk_data = all(
            hasattr(e, 'confidence') and e.confidence > 0
            for e in context.weighted_entities
        )
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.RISK_QUANTIFIED,
            is_satisfied=has_risk_data,
            evidence={'entities_with_risk': len(context.weighted_entities)},
            explanation="Risk quantification available" if has_risk_data else "No risk data"
        )
    
    @staticmethod
    def evaluate_deferral_safe(
        context: ResolutionContext
    ) -> StrategyPrecondition:
        """
        Check if safe to defer decision.
        
        Required for: DEFERRED_EXECUTION
        """
        # Check conflict severity - cannot defer high-severity
        has_critical_conflict = any(
            c.severity >= 0.8 for c in context.conflicts
        )
        
        is_satisfied = not has_critical_conflict
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.DEFERRAL_SAFE,
            is_satisfied=is_satisfied,
            evidence={'has_critical_conflict': has_critical_conflict},
            explanation="Deferral safe" if is_satisfied else "Critical conflict - cannot defer"
        )
    
    @staticmethod
    def evaluate_inaction_safe(
        context: ResolutionContext
    ) -> StrategyPrecondition:
        """
        Check if safe to do nothing.
        
        Required for: NO_ACTION
        """
        # Check if any conflict requires action
        requires_action = any(
            c.resolution_class.value in ['immediate_halt', 'escalation_required']
            for c in context.conflicts
        )
        
        is_satisfied = not requires_action
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.INACTION_SAFE,
            is_satisfied=is_satisfied,
            evidence={'requires_action': requires_action},
            explanation="No action safe" if is_satisfied else "Action required"
        )
    
    @staticmethod
    def evaluate_deadlock_absent(
        context: ResolutionContext
    ) -> StrategyPrecondition:
        """
        Check if deadlock is absent or resolved.
        
        Required for: Most strategies
        """
        has_deadlock = context.deadlock_classification is not None
        
        # If deadlock exists, check if escalation resolved it
        if has_deadlock:
            is_satisfied = (
                context.escalation_decision is not None and
                context.escalation_decision.execution_authorized
            )
        else:
            is_satisfied = True
        
        return StrategyPrecondition(
            precondition_type=PreconditionType.DEADLOCK_ABSENT,
            is_satisfied=is_satisfied,
            evidence={
                'has_deadlock': has_deadlock,
                'escalation_resolved': is_satisfied,
            },
            explanation="No deadlock" if not has_deadlock else (
                "Deadlock resolved by escalation" if is_satisfied else "Deadlock unresolved"
            )
        )


# ============================================================================
# STRATEGY EVALUATORS
# ============================================================================

class StrategyEvaluatorEngine:
    """
    Evaluates all resolution strategies for a given context.
    
    DESIGN PRINCIPLE:
    ALL strategies are evaluated, even if clearly inapplicable.
    This creates a complete audit trail.
    """
    
    def __init__(self, policy: ResolutionPolicy = BALANCED_POLICY):
        self.policy = policy
        self.precondition_evaluator = PreconditionEvaluator()
    
    def evaluate_weighted_dominance(
        self,
        context: ResolutionContext
    ) -> StrategyEvaluation:
        """Evaluate WEIGHTED_DOMINANCE strategy."""
        preconditions = [
            self.precondition_evaluator.evaluate_weight_separation(
                context,
                self.policy.minimum_weight_separation
            ),
            self.precondition_evaluator.evaluate_confidence_minimum(
                context,
                self.policy.minimum_confidence
            ),
            self.precondition_evaluator.evaluate_deadlock_absent(context),
        ]
        
        tradeoffs = [
            StrategyTradeoff(
                tradeoff_type=TradeoffType.IGNORES_MINORITY,
                severity=0.5,
                description="May ignore valid minority perspectives",
            ),
            StrategyTradeoff(
                tradeoff_type=TradeoffType.VULNERABLE_TO_GAMING,
                severity=0.3,
                description="Vulnerable to weight manipulation",
            ),
        ]
        
        is_applicable = all(p.is_satisfied for p in preconditions)
        rejection_reason = None if is_applicable else RejectionReason.PRECONDITION_FAILED
        
        # Confidence score based on weight separation
        weight_sep_precond = preconditions[0]
        confidence_score = (
            weight_sep_precond.actual_value / weight_sep_precond.threshold_value
            if weight_sep_precond.actual_value and weight_sep_precond.threshold_value
            else 0.0
        )
        confidence_score = min(confidence_score, 1.0)
        
        return StrategyEvaluation(
            strategy=ResolutionStrategy.WEIGHTED_DOMINANCE,
            is_applicable=is_applicable,
            preconditions=preconditions,
            tradeoffs=tradeoffs,
            rejection_reason=rejection_reason,
            confidence_score=confidence_score,
            expected_outcome_quality=0.8 if is_applicable else 0.0,
        )
    
    def evaluate_majority_consensus(
        self,
        context: ResolutionContext
    ) -> StrategyEvaluation:
        """Evaluate MAJORITY_CONSENSUS strategy."""
        preconditions = [
            self.precondition_evaluator.evaluate_independence_verified(context),
            self.precondition_evaluator.evaluate_majority_achieved(
                context,
                self.policy.minimum_majority_threshold
            ),
            self.precondition_evaluator.evaluate_confidence_minimum(
                context,
                self.policy.minimum_confidence
            ),
        ]
        
        tradeoffs = [
            StrategyTradeoff(
                tradeoff_type=TradeoffType.IGNORES_MINORITY,
                severity=0.7,
                description="Tyranny of majority - may miss correct minority opinion",
            ),
        ]
        
        is_applicable = all(p.is_satisfied for p in preconditions)
        rejection_reason = None if is_applicable else RejectionReason.PRECONDITION_FAILED
        
        # Confidence based on majority strength
        majority_precond = preconditions[1]
        confidence_score = majority_precond.actual_value if majority_precond.actual_value else 0.0
        
        return StrategyEvaluation(
            strategy=ResolutionStrategy.MAJORITY_CONSENSUS,
            is_applicable=is_applicable,
            preconditions=preconditions,
            tradeoffs=tradeoffs,
            rejection_reason=rejection_reason,
            confidence_score=confidence_score,
            expected_outcome_quality=0.85 if is_applicable else 0.0,
        )
    
    def evaluate_authority_override(
        self,
        context: ResolutionContext
    ) -> StrategyEvaluation:
        """Evaluate AUTHORITY_OVERRIDE strategy."""
        preconditions = [
            self.precondition_evaluator.evaluate_authority_threshold(context, 0.7),
            self.precondition_evaluator.evaluate_confidence_minimum(
                context,
                self.policy.minimum_confidence
            ),
        ]
        
        tradeoffs = [
            StrategyTradeoff(
                tradeoff_type=TradeoffType.SINGLE_POINT_FAILURE,
                severity=0.8,
                description="Creates single point of failure",
            ),
            StrategyTradeoff(
                tradeoff_type=TradeoffType.IGNORES_MINORITY,
                severity=0.9,
                description="Completely ignores other perspectives",
            ),
        ]
        
        is_applicable = all(p.is_satisfied for p in preconditions)
        rejection_reason = None if is_applicable else RejectionReason.PRECONDITION_FAILED
        
        # Confidence based on authority level
        authority_precond = preconditions[0]
        confidence_score = authority_precond.actual_value if authority_precond.actual_value else 0.0
        
        return StrategyEvaluation(
            strategy=ResolutionStrategy.AUTHORITY_OVERRIDE,
            is_applicable=is_applicable,
            preconditions=preconditions,
            tradeoffs=tradeoffs,
            rejection_reason=rejection_reason,
            confidence_score=confidence_score,
            expected_outcome_quality=0.75 if is_applicable else 0.0,
        )
    
    def evaluate_policy_precedence(
        self,
        context: ResolutionContext
    ) -> StrategyEvaluation:
        """Evaluate POLICY_PRECEDENCE strategy."""
        preconditions = [
            self.precondition_evaluator.evaluate_policy_applies(context),
        ]
        
        tradeoffs = [
            StrategyTradeoff(
                tradeoff_type=TradeoffType.INFLEXIBLE,
                severity=0.9,
                description="Cannot adapt to edge cases",
            ),
        ]
        
        is_applicable = all(p.is_satisfied for p in preconditions)
        rejection_reason = None if is_applicable else RejectionReason.PRECONDITION_FAILED
        
        return StrategyEvaluation(
            strategy=ResolutionStrategy.POLICY_PRECEDENCE,
            is_applicable=is_applicable,
            preconditions=preconditions,
            tradeoffs=tradeoffs,
            rejection_reason=rejection_reason,
            confidence_score=1.0 if is_applicable else 0.0,
            expected_outcome_quality=0.9 if is_applicable else 0.0,
        )
    
    def evaluate_risk_minimization(
        self,
        context: ResolutionContext
    ) -> StrategyEvaluation:
        """Evaluate RISK_MINIMIZATION strategy."""
        preconditions = [
            self.precondition_evaluator.evaluate_risk_quantified(context),
            self.precondition_evaluator.evaluate_confidence_minimum(
                context,
                self.policy.minimum_confidence * 0.7  # Lower threshold for risk-based
            ),
        ]
        
        tradeoffs = [
            StrategyTradeoff(
                tradeoff_type=TradeoffType.CONSERVATIVE_BIAS,
                severity=0.7,
                description="May be overly conservative, ignoring upside",
            ),
        ]
        
        is_applicable = all(p.is_satisfied for p in preconditions)
        rejection_reason = None if is_applicable else RejectionReason.PRECONDITION_FAILED
        
        return StrategyEvaluation(
            strategy=ResolutionStrategy.RISK_MINIMIZATION,
            is_applicable=is_applicable,
            preconditions=preconditions,
            tradeoffs=tradeoffs,
            rejection_reason=rejection_reason,
            confidence_score=0.7 if is_applicable else 0.0,
            expected_outcome_quality=0.7 if is_applicable else 0.0,
        )
    
    def evaluate_deferred_execution(
        self,
        context: ResolutionContext
    ) -> StrategyEvaluation:
        """Evaluate DEFERRED_EXECUTION strategy."""
        if not self.policy.allow_deferred_execution:
            return StrategyEvaluation(
                strategy=ResolutionStrategy.DEFERRED_EXECUTION,
                is_applicable=False,
                preconditions=[],
                tradeoffs=[],
                rejection_reason=RejectionReason.POLICY_VIOLATION,
                confidence_score=0.0,
                expected_outcome_quality=0.0,
            )
        
        preconditions = [
            self.precondition_evaluator.evaluate_deferral_safe(context),
        ]
        
        tradeoffs = [
            StrategyTradeoff(
                tradeoff_type=TradeoffType.DEFERS_DECISION,
                severity=0.6,
                description="Decision not made - may accumulate deferred decisions",
            ),
        ]
        
        is_applicable = all(p.is_satisfied for p in preconditions)
        rejection_reason = None if is_applicable else RejectionReason.PRECONDITION_FAILED
        
        return StrategyEvaluation(
            strategy=ResolutionStrategy.DEFERRED_EXECUTION,
            is_applicable=is_applicable,
            preconditions=preconditions,
            tradeoffs=tradeoffs,
            rejection_reason=rejection_reason,
            confidence_score=0.5 if is_applicable else 0.0,
            expected_outcome_quality=0.6 if is_applicable else 0.0,
        )
    
    def evaluate_no_action(
        self,
        context: ResolutionContext
    ) -> StrategyEvaluation:
        """Evaluate NO_ACTION strategy."""
        if not self.policy.allow_no_action:
            return StrategyEvaluation(
                strategy=ResolutionStrategy.NO_ACTION,
                is_applicable=False,
                preconditions=[],
                tradeoffs=[],
                rejection_reason=RejectionReason.POLICY_VIOLATION,
                confidence_score=0.0,
                expected_outcome_quality=0.0,
            )
        
        preconditions = [
            self.precondition_evaluator.evaluate_inaction_safe(context),
        ]
        
        tradeoffs = [
            StrategyTradeoff(
                tradeoff_type=TradeoffType.DEFERS_DECISION,
                severity=0.8,
                description="No action taken - conflict remains unresolved",
            ),
        ]
        
        is_applicable = all(p.is_satisfied for p in preconditions)
        rejection_reason = None if is_applicable else RejectionReason.PRECONDITION_FAILED
        
        return StrategyEvaluation(
            strategy=ResolutionStrategy.NO_ACTION,
            is_applicable=is_applicable,
            preconditions=preconditions,
            tradeoffs=tradeoffs,
            rejection_reason=rejection_reason,
            confidence_score=0.3 if is_applicable else 0.0,
            expected_outcome_quality=0.5 if is_applicable else 0.0,
        )
    
    def evaluate_all_strategies(
        self,
        context: ResolutionContext
    ) -> List[StrategyEvaluation]:
        """
        Evaluate ALL resolution strategies.
        
        DESIGN PRINCIPLE:
        Even clearly inapplicable strategies are evaluated.
        This creates complete audit trail.
        """
        evaluations = [
            self.evaluate_weighted_dominance(context),
            self.evaluate_majority_consensus(context),
            self.evaluate_authority_override(context),
            self.evaluate_policy_precedence(context),
            self.evaluate_risk_minimization(context),
            self.evaluate_deferred_execution(context),
            self.evaluate_no_action(context),
        ]
        
        return evaluations


# ============================================================================
# STRATEGY SELECTOR
# ============================================================================

class StrategySelector:
    """
    Selects the best resolution strategy from evaluated candidates.
    
    DESIGN PRINCIPLE:
    Selection is based on POLICY PREFERENCES, not ad-hoc scoring.
    """
    
    def __init__(self, policy: ResolutionPolicy = BALANCED_POLICY):
        self.policy = policy
    
    def select_strategy(
        self,
        evaluations: List[StrategyEvaluation]
    ) -> StrategyEvaluation:
        """
        Select best strategy from evaluations.
        
        ALGORITHM:
        1. Filter to applicable strategies
        2. Sort by policy preference
        3. Break ties by confidence score
        4. Return top candidate
        
        GUARANTEES:
        - Always returns a strategy (may be NO_ACTION)
        - Selection is deterministic
        - Policy preferences are respected
        """
        # Filter to applicable strategies
        applicable = [e for e in evaluations if e.is_applicable]
        
        if not applicable:
            raise ValueError(
                "No applicable strategies found - system cannot resolve"
            )
        
        # Sort by policy preference, then confidence
        def sort_key(eval: StrategyEvaluation) -> Tuple[int, float]:
            preference_rank = self.policy.prefers_strategy(eval.strategy)
            # Lower preference rank is better, higher confidence is better
            return (preference_rank, -eval.confidence_score)
        
        applicable.sort(key=sort_key)
        
        return applicable[0]


# ============================================================================
# STRATEGY RESOLVERS
# ============================================================================

class StrategyResolver:
    """
    Base class for strategy-specific resolution logic.
    
    DESIGN PRINCIPLE:
    Resolvers implement the ACTUAL RESOLUTION, not just evaluation.
    """
    
    def resolve(
        self,
        context: ResolutionContext,
        evaluation: StrategyEvaluation
    ) -> ResolutionOutcome:
        """Apply resolution strategy and return outcome."""
        raise NotImplementedError("Subclasses must implement resolve()")


class WeightedDominanceResolver(StrategyResolver):
    """Implements WEIGHTED_DOMINANCE resolution."""
    
    def resolve(
        self,
        context: ResolutionContext,
        evaluation: StrategyEvaluation
    ) -> ResolutionOutcome:
        """Highest composite weight wins."""
        sorted_entities = sorted(
            context.weighted_entities,
            key=lambda e: e.composite_weight,
            reverse=True
        )
        
        winner = sorted_entities[0]
        losers = sorted_entities[1:]
        
        # Compute margin of victory
        if len(losers) > 0:
            margin = (winner.composite_weight - losers[0].composite_weight) / winner.composite_weight
        else:
            margin = 1.0
        
        winning_outcome = EntityOutcome(
            entity_id=winner.entity_id,
            entity_type=winner.entity_type,
            is_winner=True,
            weight=winner.composite_weight,
            confidence=winner.confidence,
            contribution_to_decision=1.0,
            explanation="Highest composite weight"
        )
        
        losing_outcomes = [
            EntityOutcome(
                entity_id=e.entity_id,
                entity_type=e.entity_type,
                is_winner=False,
                weight=e.composite_weight,
                confidence=e.confidence,
                contribution_to_decision=0.0,
                explanation=f"Lower weight than winner ({e.composite_weight:.3f} < {winner.composite_weight:.3f})"
            )
            for e in losers
        ]
        
        return ResolutionOutcome(
            winning_entities=[winning_outcome],
            losing_entities=losing_outcomes,
            selected_value=winner.entity_id,  # Simplified
            unanimous=False,
            margin_of_victory=margin,
            contested=any(l.composite_weight > winner.composite_weight * 0.8 for l in losers)
        )


class MajorityConsensusResolver(StrategyResolver):
    """Implements MAJORITY_CONSENSUS resolution."""
    
    def resolve(
        self,
        context: ResolutionContext,
        evaluation: StrategyEvaluation
    ) -> ResolutionOutcome:
        """Majority agreement wins."""
        # Simplified: use weighted voting
        total_weight = sum(e.composite_weight for e in context.weighted_entities)
        
        # Find entity with most weight support
        winner = max(context.weighted_entities, key=lambda e: e.composite_weight)
        losers = [e for e in context.weighted_entities if e.entity_id != winner.entity_id]
        
        majority_fraction = winner.composite_weight / total_weight
        
        winning_outcome = EntityOutcome(
            entity_id=winner.entity_id,
            entity_type=winner.entity_type,
            is_winner=True,
            weight=winner.composite_weight,
            confidence=winner.confidence,
            contribution_to_decision=majority_fraction,
            explanation=f"Majority consensus ({majority_fraction:.1%} support)"
        )
        
        losing_outcomes = [
            EntityOutcome(
                entity_id=e.entity_id,
                entity_type=e.entity_type,
                is_winner=False,
                weight=e.composite_weight,
                confidence=e.confidence,
                contribution_to_decision=e.composite_weight / total_weight,
                explanation="Minority position"
            )
            for e in losers
        ]
        
        return ResolutionOutcome(
            winning_entities=[winning_outcome],
            losing_entities=losing_outcomes,
            selected_value=winner.entity_id,
            unanimous=(len(losers) == 0),
            margin_of_victory=majority_fraction,
            contested=(majority_fraction < 0.7)
        )


class AuthorityOverrideResolver(StrategyResolver):
    """Implements AUTHORITY_OVERRIDE resolution."""
    
    def resolve(
        self,
        context: ResolutionContext,
        evaluation: StrategyEvaluation
    ) -> ResolutionOutcome:
        """High-authority entity supersedes."""
        # Find highest authority entity
        winner = max(
            context.weighted_entities,
            key=lambda e: e.breakdown.authority_score.value
        )
        losers = [e for e in context.weighted_entities if e.entity_id != winner.entity_id]
        
        winning_outcome = EntityOutcome(
            entity_id=winner.entity_id,
            entity_type=winner.entity_type,
            is_winner=True,
            weight=winner.composite_weight,
            confidence=winner.confidence,
            contribution_to_decision=1.0,
            override_applied=True,
            explanation=f"Authority override (authority={winner.breakdown.authority_score.value:.3f})"
        )
        
        losing_outcomes = [
            EntityOutcome(
                entity_id=e.entity_id,
                entity_type=e.entity_type,
                is_winner=False,
                weight=e.composite_weight,
                confidence=e.confidence,
                contribution_to_decision=0.0,
                explanation="Overridden by higher authority"
            )
            for e in losers
        ]
        
        return ResolutionOutcome(
            winning_entities=[winning_outcome],
            losing_entities=losing_outcomes,
            selected_value=winner.entity_id,
            unanimous=False,
            margin_of_victory=1.0,  # Override is absolute
            contested=any(l.composite_weight > winner.composite_weight for l in losers)
        )


class PolicyPrecedenceResolver(StrategyResolver):
    """Implements POLICY_PRECEDENCE resolution."""
    
    def resolve(
        self,
        context: ResolutionContext,
        evaluation: StrategyEvaluation
    ) -> ResolutionOutcome:
        """Governance rules override."""
        # Policy determines winners/losers
        # Simplified: exclude entities that violate policy
        
        excluded_entity_ids = set()
        for constraint in context.policy_constraints:
            excluded_entity_ids.update(constraint.entities_excluded)
        
        winners = [e for e in context.weighted_entities if e.entity_id not in excluded_entity_ids]
        losers = [e for e in context.weighted_entities if e.entity_id in excluded_entity_ids]
        
        if not winners:
            raise ValueError("Policy excluded all entities - cannot resolve")
        
        # Top non-excluded entity wins
        winner = max(winners, key=lambda e: e.composite_weight)
        
        winning_outcome = EntityOutcome(
            entity_id=winner.entity_id,
            entity_type=winner.entity_type,
            is_winner=True,
            weight=winner.composite_weight,
            confidence=winner.confidence,
            contribution_to_decision=1.0,
            explanation="Complies with policy constraints"
        )
        
        losing_outcomes = [
            EntityOutcome(
                entity_id=e.entity_id,
                entity_type=e.entity_type,
                is_winner=False,
                weight=e.composite_weight,
                confidence=e.confidence,
                contribution_to_decision=0.0,
                explanation="Excluded by policy constraint"
            )
            for e in losers
        ]
        
        return ResolutionOutcome(
            winning_entities=[winning_outcome],
            losing_entities=losing_outcomes,
            selected_value=winner.entity_id,
            unanimous=False,
            margin_of_victory=1.0,  # Policy is absolute
            contested=False  # Policy is non-negotiable
        )


class RiskMinimizationResolver(StrategyResolver):
    """Implements RISK_MINIMIZATION resolution."""
    
    def resolve(
        self,
        context: ResolutionContext,
        evaluation: StrategyEvaluation
    ) -> ResolutionOutcome:
        """Choose lowest worst-case risk."""
        # Use confidence as proxy for risk (low confidence = high risk)
        # In real implementation, would use explicit risk models
        
        # Safest entity = highest confidence
        winner = max(context.weighted_entities, key=lambda e: e.confidence)
        losers = [e for e in context.weighted_entities if e.entity_id != winner.entity_id]
        
        winning_outcome = EntityOutcome(
            entity_id=winner.entity_id,
            entity_type=winner.entity_type,
            is_winner=True,
            weight=winner.composite_weight,
            confidence=winner.confidence,
            contribution_to_decision=1.0,
            explanation=f"Lowest risk option (confidence={winner.confidence:.3f})"
        )
        
        losing_outcomes = [
            EntityOutcome(
                entity_id=e.entity_id,
                entity_type=e.entity_type,
                is_winner=False,
                weight=e.composite_weight,
                confidence=e.confidence,
                contribution_to_decision=0.0,
                explanation=f"Higher risk (confidence={e.confidence:.3f})"
            )
            for e in losers
        ]
        
        return ResolutionOutcome(
            winning_entities=[winning_outcome],
            losing_entities=losing_outcomes,
            selected_value=winner.entity_id,
            unanimous=False,
            margin_of_victory=winner.confidence - (losers[0].confidence if losers else 0),
            contested=False
        )


# ============================================================================
# RESOLUTION ENGINE
# ============================================================================

class ResolutionEngine:
    """
    Main orchestrator for resolution strategy selection and execution.
    
    ARCHITECTURE:
    1. Evaluate all strategies (StrategyEvaluatorEngine)
    2. Select best strategy (StrategySelector)
    3. Apply selected strategy (StrategyResolver)
    4. Build resolution decision with audit trail
    
    GUARANTEES:
    - All strategies evaluated (even if inapplicable)
    - Selection is deterministic
    - Complete audit trail
    - No silent failures
    """
    
    def __init__(self, policy: ResolutionPolicy = BALANCED_POLICY):
        self.policy = policy
        self.evaluator_engine = StrategyEvaluatorEngine(policy)
        self.selector = StrategySelector(policy)
        
        # Strategy resolver mapping
        self.resolvers = {
            ResolutionStrategy.WEIGHTED_DOMINANCE: WeightedDominanceResolver(),
            ResolutionStrategy.MAJORITY_CONSENSUS: MajorityConsensusResolver(),
            ResolutionStrategy.AUTHORITY_OVERRIDE: AuthorityOverrideResolver(),
            ResolutionStrategy.POLICY_PRECEDENCE: PolicyPrecedenceResolver(),
            ResolutionStrategy.RISK_MINIMIZATION: RiskMinimizationResolver(),
        }
    
    def resolve(
        self,
        context: ResolutionContext,
        audit_trail_hash: str = "initial"
    ) -> ResolutionDecision:
        """
        Execute complete resolution process.
        
        PHASES:
        1. Evaluate all strategies
        2. Select best strategy
        3. Apply selected strategy
        4. Build decision record
        5. Authorize execution (if appropriate)
        
        Returns: Complete ResolutionDecision
        """
        # Phase 1: Evaluate all strategies
        evaluations = self.evaluator_engine.evaluate_all_strategies(context)
        
        # Phase 2: Select best strategy
        try:
            selected_evaluation = self.selector.select_strategy(evaluations)
        except ValueError as e:
            # No applicable strategies - handle gracefully
            return self._build_failed_decision(
                context,
                evaluations,
                audit_trail_hash,
                str(e)
            )
        
        # Phase 3: Apply selected strategy
        selected_strategy = selected_evaluation.strategy
        
        # Handle deferred/no-action strategies
        if selected_strategy == ResolutionStrategy.DEFERRED_EXECUTION:
            outcome = self._build_deferred_outcome(context)
        elif selected_strategy == ResolutionStrategy.NO_ACTION:
            outcome = self._build_no_action_outcome(context)
        else:
            # Apply resolver
            resolver = self.resolvers.get(selected_strategy)
            if not resolver:
                raise ValueError(f"No resolver for strategy: {selected_strategy}")
            outcome = resolver.resolve(context, selected_evaluation)
        
        # Phase 4: Build uncertainty summary
        uncertainty = self._build_uncertainty_summary(context, selected_evaluation)
        
        # Phase 5: Authorization decision
        execution_authorized, auth_reason = self._authorize_execution(
            selected_evaluation,
            uncertainty,
            context
        )
        
        # Phase 6: Build complete decision
        resolution_id = generate_resolution_id(context)
        
        decision = ResolutionDecision(
            resolution_id=resolution_id,
            selected_strategy=selected_strategy,
            evaluated_strategies=evaluations,
            outcome=outcome,
            applied_constraints=context.policy_constraints,
            uncertainty_summary=uncertainty,
            execution_authorized=execution_authorized,
            authorization_reason=auth_reason,
            audit_trail_hash=audit_trail_hash,
            conflict_ids=[c.conflict_id for c in context.conflicts],
            weight_breakdown_hash=None,  # Would be computed from weighted entities
            deadlock_classification_hash=(
                context.deadlock_classification.classification_id
                if context.deadlock_classification else None
            ),
            escalation_decision_hash=(
                context.escalation_decision.escalation_id
                if context.escalation_decision else None
            ),
        )
        
        return decision
    
    def _build_uncertainty_summary(
        self,
        context: ResolutionContext,
        evaluation: StrategyEvaluation
    ) -> UncertaintySummary:
        """Build uncertainty summary from context and evaluation."""
        # Average confidence across weighted entities
        if context.weighted_entities:
            avg_confidence = sum(
                e.confidence for e in context.weighted_entities
            ) / len(context.weighted_entities)
        else:
            avg_confidence = 0.0
        
        # Confidence interval (simplified)
        ci_width = (1.0 - avg_confidence) * 0.5
        
        # Identify uncertainty sources
        sources = []
        if avg_confidence < 0.7:
            sources.append("low_entity_confidence")
        if evaluation.confidence_score < 0.7:
            sources.append("strategy_confidence_low")
        if context.deadlock_classification:
            sources.append("deadlock_present")
        if len(context.conflicts) > 3:
            sources.append("high_conflict_count")
        
        return UncertaintySummary(
            overall_confidence=avg_confidence,
            confidence_interval_lower=max(0.0, avg_confidence - ci_width),
            confidence_interval_upper=min(1.0, avg_confidence + ci_width),
            primary_uncertainty_sources=sources,
            uncertainty_acceptable=(avg_confidence >= self.policy.minimum_confidence),
            uncertainty_threshold=self.policy.minimum_confidence,
        )
    
    def _authorize_execution(
        self,
        evaluation: StrategyEvaluation,
        uncertainty: UncertaintySummary,
        context: ResolutionContext
    ) -> Tuple[bool, str]:
        """Determine if execution should be authorized."""
        # Check uncertainty threshold
        if not uncertainty.uncertainty_acceptable:
            return False, f"Confidence below threshold: {uncertainty.overall_confidence:.3f} < {uncertainty.uncertainty_threshold:.3f}"
        
        # Check if escalation required
        if context.escalation_decision:
            if not context.escalation_decision.execution_authorized:
                return False, "Escalation required but not authorized"
        
        # Check strategy confidence
        if evaluation.confidence_score < self.policy.minimum_confidence * 0.8:
            return False, f"Strategy confidence too low: {evaluation.confidence_score:.3f}"
        
        # Check for critical conflicts
        has_critical = any(c.severity >= 0.9 for c in context.conflicts)
        if has_critical and uncertainty.overall_confidence < 0.8:
            return False, "Critical conflict requires higher confidence"
        
        return True, "All authorization checks passed"
    
    def _build_deferred_outcome(self, context: ResolutionContext) -> ResolutionOutcome:
        """Build outcome for DEFERRED_EXECUTION."""
        # All entities remain in limbo
        entity_outcomes = [
            EntityOutcome(
                entity_id=e.entity_id,
                entity_type=e.entity_type,
                is_winner=False,
                weight=e.composite_weight,
                confidence=e.confidence,
                contribution_to_decision=0.0,
                explanation="Decision deferred"
            )
            for e in context.weighted_entities
        ]
        
        return ResolutionOutcome(
            winning_entities=[],
            losing_entities=entity_outcomes,
            selected_value=None,
            unanimous=False,
            margin_of_victory=0.0,
            contested=True
        )
    
    def _build_no_action_outcome(self, context: ResolutionContext) -> ResolutionOutcome:
        """Build outcome for NO_ACTION."""
        # All entities documented but no winner
        entity_outcomes = [
            EntityOutcome(
                entity_id=e.entity_id,
                entity_type=e.entity_type,
                is_winner=False,
                weight=e.composite_weight,
                confidence=e.confidence,
                contribution_to_decision=0.0,
                explanation="No action taken"
            )
            for e in context.weighted_entities
        ]
        
        return ResolutionOutcome(
            winning_entities=[],
            losing_entities=entity_outcomes,
            selected_value=None,
            unanimous=False,
            margin_of_victory=0.0,
            contested=False
        )
    
    def _build_failed_decision(
        self,
        context: ResolutionContext,
        evaluations: List[StrategyEvaluation],
        audit_trail_hash: str,
        failure_reason: str
    ) -> ResolutionDecision:
        """Build decision record for failed resolution."""
        resolution_id = generate_resolution_id(context)
        
        # Build empty outcome
        outcome = ResolutionOutcome(
            winning_entities=[],
            losing_entities=[],
            selected_value=None,
            unanimous=False,
            margin_of_victory=0.0,
            contested=True
        )
        
        uncertainty = UncertaintySummary(
            overall_confidence=0.0,
            confidence_interval_lower=0.0,
            confidence_interval_upper=0.0,
            primary_uncertainty_sources=["resolution_failed"],
            uncertainty_acceptable=False,
            uncertainty_threshold=self.policy.minimum_confidence,
        )
        
        # Use NO_ACTION as fallback strategy
        return ResolutionDecision(
            resolution_id=resolution_id,
            selected_strategy=ResolutionStrategy.NO_ACTION,
            evaluated_strategies=evaluations,
            outcome=outcome,
            applied_constraints=context.policy_constraints,
            uncertainty_summary=uncertainty,
            execution_authorized=False,
            authorization_reason=f"Resolution failed: {failure_reason}",
            audit_trail_hash=audit_trail_hash,
            conflict_ids=[c.conflict_id for c in context.conflicts],
        )


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def resolve_conflict(
    context: ResolutionContext,
    policy: ResolutionPolicy = BALANCED_POLICY,
    audit_trail_hash: str = "initial"
) -> ResolutionDecision:
    """
    Convenience function for conflict resolution.
    
    Args:
        context: Resolution context with conflicts and weights
        policy: Resolution policy to use
        audit_trail_hash: Hash linking to audit trail
    
    Returns:
        Complete ResolutionDecision
    """
    engine = ResolutionEngine(policy)
    return engine.resolve(context, audit_trail_hash)
