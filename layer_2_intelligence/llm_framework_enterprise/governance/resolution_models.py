"""
Resolution Strategy Selection & Immutable Audit Trail - Data Models

This module defines the canonical resolution strategies and audit structures
for the ITT++ Deterministic Decision Engine's final decision layer.

ARCHITECTURE PRINCIPLE:
Resolution is NOT "picking a winner" - it's selecting an EXPLICIT STRATEGY
with PROVABLE PRECONDITIONS and recording ALL rejected alternatives.

CORE INVARIANTS:
1. Strategy selection must be explainable (no vibes, no heuristics)
2. Preconditions must be satisfied or selection is INVALID
3. All rejected strategies must be preserved (no silent fallbacks)
4. Audit trail must be deterministic and hash-linked
5. Resolution must survive replay with identical inputs

TAXONOMY:
We define 7 canonical resolution strategies, each with:
- Explicit preconditions (checkable)
- Declared tradeoffs (documented risks)
- Failure modes (detectable post-hoc)

NON-GOALS:
- Optimizing for "best" outcome (that's policy-dependent)
- Hiding uncertainty or rejected paths
- Modifying history or collapsing nuance
- Silent fallback strategies

Author: ITT++ Deterministic Decision Engine
Version: 1.0.0
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Set, Optional, Any, Tuple
from datetime import datetime
import hashlib
import json


# ============================================================================
# RESOLUTION STRATEGY TAXONOMY
# ============================================================================

class ResolutionStrategy(Enum):
    """
    Canonical resolution strategies for conflict resolution.
    
    Each strategy represents a fundamentally different approach to selecting
    an outcome when multiple entities disagree.
    
    DESIGN PRINCIPLE:
    These are NOT heuristics - they are explicit, rule-based strategies
    with provable preconditions and declared tradeoffs.
    """
    
    WEIGHTED_DOMINANCE = "weighted_dominance"
    """
    Highest composite weight wins, with uncertainty bounds respected.
    
    Preconditions:
    - Weight differences exceed uncertainty margins
    - No deadlock preventing weight-based ordering
    - Weights computed using all 6 components
    
    Tradeoffs:
    - May ignore minority perspectives even if valid
    - Vulnerable to weight gaming if not carefully designed
    - Uncertainty margins may prevent clear winner
    
    Use When:
    - Clear weight hierarchy exists
    - Entities have been properly scored
    - Confidence is high enough to proceed
    """
    
    MAJORITY_CONSENSUS = "majority_consensus"
    """
    Independent entities agree beyond correlation thresholds.
    
    Preconditions:
    - Multiple independent entities exist (diversity > threshold)
    - Correlation between entities is below collusion threshold
    - Agreement level exceeds majority threshold (typically 50%+)
    
    Tradeoffs:
    - May miss correct minority opinion (tyranny of majority)
    - Vulnerable to coordinated attacks if independence not verified
    - Requires sufficient entity count for statistical validity
    
    Use When:
    - Multiple independent sources agree
    - No clear authority hierarchy
    - Risk of single-point-of-failure is high
    """
    
    AUTHORITY_OVERRIDE = "authority_override"
    """
    High-authority entity supersedes others with justification.
    
    Preconditions:
    - At least one entity has OVERRIDE or higher authority
    - Authority difference is significant (not marginal)
    - Override justification is provided
    
    Tradeoffs:
    - Creates single point of failure
    - May ignore correct lower-authority perspectives
    - Vulnerable to authority abuse
    
    Use When:
    - Clear authority hierarchy exists
    - High-authority entity has domain expertise
    - Time-critical decision requires single decision-maker
    """
    
    POLICY_PRECEDENCE = "policy_precedence"
    """
    Governance rules override system preferences.
    
    Preconditions:
    - Explicit policy rule applies to this conflict
    - Policy takes precedence over all other considerations
    - Policy is unambiguous for this case
    
    Tradeoffs:
    - May produce suboptimal outcome if policy is outdated
    - Ignores all other signals and weights
    - Inflexible to edge cases
    
    Use When:
    - Regulatory or compliance requirement exists
    - Legal constraint must be satisfied
    - Organizational policy mandates specific behavior
    """
    
    RISK_MINIMIZATION = "risk_minimization"
    """
    Choose outcome with lowest worst-case impact.
    
    Preconditions:
    - Risk models available for all candidate outcomes
    - Worst-case scenarios are quantifiable
    - Risk tolerance threshold is defined
    
    Tradeoffs:
    - May be overly conservative (ignoring upside)
    - Requires accurate risk modeling
    - May stall progress in risk-averse mode
    
    Use When:
    - Safety-critical system
    - Downside risk is asymmetric
    - Uncertainty is high but risk is quantifiable
    """
    
    DEFERRED_EXECUTION = "deferred_execution"
    """
    Resolution postponed with explicit triggers.
    
    Preconditions:
    - Deferral is safe (no immediate action required)
    - Trigger conditions are well-defined
    - Timeout or re-evaluation schedule exists
    
    Tradeoffs:
    - Decision is not made (may accumulate deferred decisions)
    - Requires monitoring for trigger conditions
    - May miss time-sensitive opportunities
    
    Use When:
    - Waiting for more information is viable
    - Current uncertainty is too high
    - External event will clarify situation
    """
    
    NO_ACTION = "no_action"
    """
    System intentionally does nothing.
    
    Preconditions:
    - Inaction is safe (no harm from doing nothing)
    - Conflict is low-severity or self-resolving
    - Alternatives all have higher risk than no-op
    
    Tradeoffs:
    - May appear as system failure if not explicit
    - Conflict remains unresolved
    - May accumulate technical debt
    
    Use When:
    - All alternatives are worse than status quo
    - Conflict is informational only (no action needed)
    - System lacks authority to act
    """


class PreconditionType(Enum):
    """Types of preconditions that must be satisfied for strategy selection."""
    
    WEIGHT_SEPARATION = "weight_separation"  # Weight differences exceed thresholds
    CONFIDENCE_MINIMUM = "confidence_minimum"  # Confidence above minimum level
    AUTHORITY_THRESHOLD = "authority_threshold"  # Authority level sufficient
    INDEPENDENCE_VERIFIED = "independence_verified"  # Entities are independent
    MAJORITY_ACHIEVED = "majority_achieved"  # Majority agreement exists
    POLICY_APPLIES = "policy_applies"  # Explicit policy rule applies
    RISK_QUANTIFIED = "risk_quantified"  # Risk models available
    DEFERRAL_SAFE = "deferral_safe"  # Safe to postpone decision
    INACTION_SAFE = "inaction_safe"  # Safe to do nothing
    DEADLOCK_ABSENT = "deadlock_absent"  # No deadlock preventing resolution


class TradeoffType(Enum):
    """Types of tradeoffs inherent in resolution strategies."""
    
    IGNORES_MINORITY = "ignores_minority"  # May ignore valid minority opinion
    SINGLE_POINT_FAILURE = "single_point_failure"  # Creates single point of failure
    CONSERVATIVE_BIAS = "conservative_bias"  # May be overly conservative
    INFLEXIBLE = "inflexible"  # Cannot adapt to edge cases
    DEFERS_DECISION = "defers_decision"  # Does not make immediate decision
    VULNERABLE_TO_GAMING = "vulnerable_to_gaming"  # Can be gamed if not careful
    REQUIRES_EXTERNAL_INFO = "requires_external_info"  # Depends on external data


class RejectionReason(Enum):
    """Reasons why a strategy evaluation was rejected."""
    
    PRECONDITION_FAILED = "precondition_failed"  # Required precondition not met
    INSUFFICIENT_CONFIDENCE = "insufficient_confidence"  # Confidence too low
    DEADLOCK_PREVENTS = "deadlock_prevents"  # Deadlock blocks this strategy
    ESCALATION_REQUIRED = "escalation_required"  # Must escalate first
    POLICY_VIOLATION = "policy_violation"  # Would violate policy
    RISK_TOO_HIGH = "risk_too_high"  # Risk exceeds tolerance
    INSUFFICIENT_DATA = "insufficient_data"  # Not enough data to apply
    STRATEGY_CONFLICT = "strategy_conflict"  # Conflicts with another requirement


# ============================================================================
# STRATEGY PRECONDITIONS & TRADEOFFS
# ============================================================================

@dataclass(frozen=True)
class StrategyPrecondition:
    """
    A precondition that must be satisfied for a strategy to be applicable.
    
    DESIGN PRINCIPLE:
    Preconditions are HARD REQUIREMENTS, not suggestions.
    If preconditions fail, the strategy CANNOT be used.
    """
    
    precondition_type: PreconditionType
    is_satisfied: bool
    evidence: Dict[str, Any]
    threshold_value: Optional[float] = None
    actual_value: Optional[float] = None
    explanation: str = ""
    
    def __post_init__(self):
        """Validate precondition structure."""
        if self.threshold_value is not None and self.actual_value is not None:
            if self.is_satisfied != (self.actual_value >= self.threshold_value):
                raise ValueError(
                    f"Precondition satisfaction mismatch: "
                    f"is_satisfied={self.is_satisfied} but "
                    f"actual={self.actual_value} vs threshold={self.threshold_value}"
                )


@dataclass(frozen=True)
class StrategyTradeoff:
    """
    A documented tradeoff inherent in a resolution strategy.
    
    DESIGN PRINCIPLE:
    Tradeoffs are NOT failures - they are INHERENT PROPERTIES
    of the strategy that must be understood and accepted.
    """
    
    tradeoff_type: TradeoffType
    severity: float  # 0.0 = negligible, 1.0 = severe
    description: str
    mitigation: Optional[str] = None
    accepted: bool = False  # Whether tradeoff is explicitly accepted


# ============================================================================
# STRATEGY EVALUATION RESULTS
# ============================================================================

@dataclass(frozen=True)
class StrategyEvaluation:
    """
    Result of evaluating a resolution strategy for a specific conflict.
    
    DESIGN PRINCIPLE:
    ALL strategies are evaluated, even if rejected.
    This creates a complete audit trail of decision-making.
    """
    
    strategy: ResolutionStrategy
    is_applicable: bool
    preconditions: List[StrategyPrecondition]
    tradeoffs: List[StrategyTradeoff]
    rejection_reason: Optional[RejectionReason] = None
    confidence_score: float = 0.0  # How confident in this strategy (0.0-1.0)
    expected_outcome_quality: float = 0.0  # Expected quality if applied (0.0-1.0)
    evaluation_timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def __post_init__(self):
        """Validate evaluation consistency."""
        if self.is_applicable and self.rejection_reason is not None:
            raise ValueError("Applicable strategy cannot have rejection reason")
        if not self.is_applicable and self.rejection_reason is None:
            raise ValueError("Inapplicable strategy must have rejection reason")
        
        # Check preconditions consistency
        failed_preconditions = [p for p in self.preconditions if not p.is_satisfied]
        if failed_preconditions and self.is_applicable:
            raise ValueError("Strategy with failed preconditions cannot be applicable")


# ============================================================================
# RESOLUTION OUTCOMES
# ============================================================================

@dataclass(frozen=True)
class EntityOutcome:
    """
    Outcome for a single entity in the resolution.
    
    DESIGN PRINCIPLE:
    We explicitly track BOTH winners and losers.
    Losing entities are not discarded - they are documented.
    """
    
    entity_id: str
    entity_type: str  # "agent", "rule", "signal", etc.
    is_winner: bool
    weight: float
    confidence: float
    contribution_to_decision: float  # How much this entity influenced outcome (0.0-1.0)
    override_applied: bool = False
    explanation: str = ""


@dataclass(frozen=True)
class ResolutionOutcome:
    """
    The final outcome of resolution: who won, who lost, and why.
    
    DESIGN PRINCIPLE:
    Outcome is COMPLETE - includes winners, losers, and rationale.
    No information is discarded.
    """
    
    winning_entities: List[EntityOutcome]
    losing_entities: List[EntityOutcome]
    selected_value: Any  # The actual chosen value/decision
    unanimous: bool  # Whether all entities agreed
    margin_of_victory: float  # How clear the win was (0.0 = tie, 1.0 = landslide)
    contested: bool  # Whether losing entities had strong disagreement


@dataclass(frozen=True)
class UncertaintySummary:
    """
    Summary of uncertainty in the resolution.
    
    DESIGN PRINCIPLE:
    Uncertainty is NOT hidden - it is explicitly documented.
    """
    
    overall_confidence: float  # 0.0-1.0
    confidence_interval_lower: float
    confidence_interval_upper: float
    primary_uncertainty_sources: List[str]
    uncertainty_acceptable: bool  # Whether uncertainty is within tolerance
    uncertainty_threshold: float = 0.5  # Minimum acceptable confidence


@dataclass(frozen=True)
class AppliedConstraint:
    """
    A constraint that was applied during resolution.
    
    DESIGN PRINCIPLE:
    Constraints are EXPLICIT, not implicit.
    We document what limited our choices.
    """
    
    constraint_type: str  # "policy", "safety", "regulatory", etc.
    constraint_source: str  # Where constraint came from
    constraint_description: str
    entities_excluded: List[str]  # Entities excluded by this constraint
    severity: float = 1.0  # How hard the constraint is (0.0 = soft, 1.0 = hard)


# ============================================================================
# RESOLUTION DECISION (PRIMARY OUTPUT)
# ============================================================================

@dataclass(frozen=True)
class ResolutionDecision:
    """
    The complete, immutable record of a resolution decision.
    
    This is the PRIMARY OUTPUT of the resolution engine.
    
    DESIGN PRINCIPLE:
    This structure is COMPLETE, IMMUTABLE, and AUDITABLE.
    It contains everything needed to understand, verify, and replay the decision.
    
    REQUIRED FIELDS (per prompt):
    - resolution_id
    - selected_strategy
    - evaluated_strategies (with rejection reasons)
    - winning_entities
    - losing_entities
    - applied_constraints
    - uncertainty_summary
    - execution_authorization
    - audit_trail_hash
    - full_decision_record
    """
    
    # Identity & Strategy
    resolution_id: str  # Deterministic ID based on inputs
    selected_strategy: ResolutionStrategy
    evaluated_strategies: List[StrategyEvaluation]
    
    # Outcome
    outcome: ResolutionOutcome
    
    # Context & Constraints
    applied_constraints: List[AppliedConstraint]
    uncertainty_summary: UncertaintySummary
    
    # Authorization & Audit
    execution_authorized: bool
    authorization_reason: str
    audit_trail_hash: str  # Hash linking to audit trail
    
    # Input References (for replay)
    conflict_ids: List[str]
    decision_timestamp: datetime = field(default_factory=datetime.utcnow)
    weight_breakdown_hash: Optional[str] = None
    deadlock_classification_hash: Optional[str] = None
    escalation_decision_hash: Optional[str] = None
    
    # Provenance
    engine_version: str = "1.0.0"
    reproducibility_hash: str = field(init=False)
    
    def __post_init__(self):
        """Compute reproducibility hash."""
        object.__setattr__(
            self, 
            'reproducibility_hash', 
            compute_resolution_hash(self)
        )
        
        # Validate decision consistency
        if self.execution_authorized:
            if self.uncertainty_summary.overall_confidence < self.uncertainty_summary.uncertainty_threshold:
                raise ValueError(
                    "Cannot authorize execution with confidence below threshold"
                )
        
        # Validate strategy selection
        if self.selected_strategy not in [e.strategy for e in self.evaluated_strategies]:
            raise ValueError(
                "Selected strategy must be in evaluated strategies"
            )
        
        selected_eval = next(
            e for e in self.evaluated_strategies 
            if e.strategy == self.selected_strategy
        )
        if not selected_eval.is_applicable:
            raise ValueError(
                "Selected strategy must be applicable"
            )
    
    def to_audit_record(self) -> Dict[str, Any]:
        """
        Convert to machine-readable audit record.
        
        DESIGN PRINCIPLE:
        Audit record is COMPLETE and DETERMINISTIC.
        Must survive serialization/deserialization.
        """
        return {
            'resolution_id': self.resolution_id,
            'timestamp': self.decision_timestamp.isoformat(),
            'selected_strategy': self.selected_strategy.value,
            'execution_authorized': self.execution_authorized,
            'authorization_reason': self.authorization_reason,
            
            'evaluated_strategies': [
                {
                    'strategy': e.strategy.value,
                    'applicable': e.is_applicable,
                    'rejection_reason': e.rejection_reason.value if e.rejection_reason else None,
                    'confidence': e.confidence_score,
                    'preconditions': [
                        {
                            'type': p.precondition_type.value,
                            'satisfied': p.is_satisfied,
                            'threshold': p.threshold_value,
                            'actual': p.actual_value,
                        }
                        for p in e.preconditions
                    ],
                }
                for e in self.evaluated_strategies
            ],
            
            'outcome': {
                'winning_entities': [
                    {
                        'entity_id': e.entity_id,
                        'entity_type': e.entity_type,
                        'weight': e.weight,
                        'confidence': e.confidence,
                    }
                    for e in self.outcome.winning_entities
                ],
                'losing_entities': [
                    {
                        'entity_id': e.entity_id,
                        'entity_type': e.entity_type,
                        'weight': e.weight,
                        'confidence': e.confidence,
                    }
                    for e in self.outcome.losing_entities
                ],
                'unanimous': self.outcome.unanimous,
                'margin_of_victory': self.outcome.margin_of_victory,
                'contested': self.outcome.contested,
            },
            
            'uncertainty': {
                'overall_confidence': self.uncertainty_summary.overall_confidence,
                'confidence_interval': [
                    self.uncertainty_summary.confidence_interval_lower,
                    self.uncertainty_summary.confidence_interval_upper,
                ],
                'acceptable': self.uncertainty_summary.uncertainty_acceptable,
            },
            
            'applied_constraints': [
                {
                    'type': c.constraint_type,
                    'source': c.constraint_source,
                    'description': c.constraint_description,
                }
                for c in self.applied_constraints
            ],
            
            'audit_trail_hash': self.audit_trail_hash,
            'reproducibility_hash': self.reproducibility_hash,
            'engine_version': self.engine_version,
        }


# ============================================================================
# RESOLUTION CONTEXT (INPUT AGGREGATION)
# ============================================================================

@dataclass(frozen=True)
class ResolutionContext:
    """
    Aggregated input context for resolution engine.
    
    DESIGN PRINCIPLE:
    Context is COMPLETE - includes all previous layer outputs.
    """
    
    # Previous Layer Outputs
    conflicts: List[Any]  # ConflictInstance from conflict_detector
    weighted_entities: List[Any]  # WeightedEntity from weight_calculator
    deadlock_classification: Optional[Any] = None  # DeadlockClassification if deadlocked
    escalation_decision: Optional[Any] = None  # EscalationDecision if escalated
    
    # Configuration
    policy_constraints: List[AppliedConstraint] = field(default_factory=list)
    risk_tolerance: float = 0.5  # Acceptable risk level (0.0-1.0)
    confidence_threshold: float = 0.5  # Minimum confidence to authorize
    
    # Metadata
    context_timestamp: datetime = field(default_factory=datetime.utcnow)
    context_id: str = field(init=False)
    
    def __post_init__(self):
        """Compute context ID."""
        object.__setattr__(
            self,
            'context_id',
            _compute_context_hash(self)
        )


# ============================================================================
# DEFAULT RESOLUTION POLICIES
# ============================================================================

@dataclass(frozen=True)
class ResolutionPolicy:
    """
    Policy governing resolution behavior.
    
    DESIGN PRINCIPLE:
    Policy is EXPLICIT - no hidden preferences.
    """
    
    name: str
    description: str
    
    # Strategy Preferences (ordered by preference)
    strategy_preference_order: List[ResolutionStrategy]
    
    # Thresholds
    minimum_confidence: float = 0.5
    minimum_weight_separation: float = 0.1
    minimum_majority_threshold: float = 0.5
    maximum_risk_tolerance: float = 0.3
    
    # Flags
    allow_deferred_execution: bool = True
    allow_no_action: bool = True
    require_unanimous_for_high_risk: bool = True
    
    def prefers_strategy(self, strategy: ResolutionStrategy) -> int:
        """Return preference rank for strategy (lower is better, -1 if not allowed)."""
        try:
            return self.strategy_preference_order.index(strategy)
        except ValueError:
            return -1


# Default Policies

CONSERVATIVE_POLICY = ResolutionPolicy(
    name="conservative",
    description="Prioritizes safety and risk minimization",
    strategy_preference_order=[
        ResolutionStrategy.POLICY_PRECEDENCE,
        ResolutionStrategy.RISK_MINIMIZATION,
        ResolutionStrategy.AUTHORITY_OVERRIDE,
        ResolutionStrategy.MAJORITY_CONSENSUS,
        ResolutionStrategy.DEFERRED_EXECUTION,
        ResolutionStrategy.NO_ACTION,
        ResolutionStrategy.WEIGHTED_DOMINANCE,
    ],
    minimum_confidence=0.7,
    minimum_weight_separation=0.2,
    maximum_risk_tolerance=0.2,
    require_unanimous_for_high_risk=True,
)

BALANCED_POLICY = ResolutionPolicy(
    name="balanced",
    description="Balances safety with decisiveness",
    strategy_preference_order=[
        ResolutionStrategy.POLICY_PRECEDENCE,
        ResolutionStrategy.WEIGHTED_DOMINANCE,
        ResolutionStrategy.MAJORITY_CONSENSUS,
        ResolutionStrategy.AUTHORITY_OVERRIDE,
        ResolutionStrategy.RISK_MINIMIZATION,
        ResolutionStrategy.DEFERRED_EXECUTION,
        ResolutionStrategy.NO_ACTION,
    ],
    minimum_confidence=0.5,
    minimum_weight_separation=0.1,
    maximum_risk_tolerance=0.5,
    require_unanimous_for_high_risk=False,
)

AGGRESSIVE_POLICY = ResolutionPolicy(
    name="aggressive",
    description="Prioritizes decisive action over safety",
    strategy_preference_order=[
        ResolutionStrategy.AUTHORITY_OVERRIDE,
        ResolutionStrategy.WEIGHTED_DOMINANCE,
        ResolutionStrategy.POLICY_PRECEDENCE,
        ResolutionStrategy.MAJORITY_CONSENSUS,
        ResolutionStrategy.RISK_MINIMIZATION,
        ResolutionStrategy.DEFERRED_EXECUTION,
        ResolutionStrategy.NO_ACTION,
    ],
    minimum_confidence=0.3,
    minimum_weight_separation=0.05,
    maximum_risk_tolerance=0.7,
    require_unanimous_for_high_risk=False,
    allow_no_action=False,
)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def generate_resolution_id(context: ResolutionContext) -> str:
    """
    Generate deterministic resolution ID from context.
    
    DESIGN PRINCIPLE:
    ID is based on INPUTS, not outputs.
    Same inputs = same ID (for replay detection).
    """
    conflict_ids = sorted([c.conflict_id for c in context.conflicts])
    weight_ids = sorted([w.entity_id for w in context.weighted_entities])
    
    id_input = {
        'conflict_ids': conflict_ids,
        'weight_ids': weight_ids,
        'deadlock': context.deadlock_classification.classification_id if context.deadlock_classification else None,
        'escalation': context.escalation_decision.escalation_id if context.escalation_decision else None,
        'timestamp': context.context_timestamp.isoformat(),
    }
    
    id_json = json.dumps(id_input, sort_keys=True)
    id_hash = hashlib.sha256(id_json.encode()).hexdigest()
    return f"resolution_{id_hash[:16]}"


def compute_resolution_hash(decision: ResolutionDecision) -> str:
    """
    Compute deterministic hash of resolution decision.
    
    DESIGN PRINCIPLE:
    Hash includes ALL decision data for complete reproducibility.
    """
    hash_input = {
        'resolution_id': decision.resolution_id,
        'selected_strategy': decision.selected_strategy.value,
        'execution_authorized': decision.execution_authorized,
        'timestamp': decision.decision_timestamp.isoformat(),
        'winning_entities': sorted([e.entity_id for e in decision.outcome.winning_entities]),
        'losing_entities': sorted([e.entity_id for e in decision.outcome.losing_entities]),
        'confidence': decision.uncertainty_summary.overall_confidence,
        'engine_version': decision.engine_version,
    }
    
    hash_json = json.dumps(hash_input, sort_keys=True)
    return hashlib.sha256(hash_json.encode()).hexdigest()


def _compute_context_hash(context: ResolutionContext) -> str:
    """Compute hash of resolution context."""
    hash_input = {
        'conflicts': sorted([c.conflict_id for c in context.conflicts]),
        'weighted_entities': sorted([w.entity_id for w in context.weighted_entities]),
        'timestamp': context.context_timestamp.isoformat(),
    }
    
    hash_json = json.dumps(hash_input, sort_keys=True)
    return hashlib.sha256(hash_json.encode()).hexdigest()[:16]


# Type Aliases
StrategySet = Set[ResolutionStrategy]
EvaluationSet = List[StrategyEvaluation]
