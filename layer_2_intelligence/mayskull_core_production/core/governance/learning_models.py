"""
Truth-Preserving Learning Hook System - Data Models

This module defines the data structures for outcome observation and learning
WITHOUT prediction, inference, or automatic mutation.

CORE PHILOSOPHY:
- Observation ≠ Explanation (we record what happened, not why)
- Memory ≠ Intelligence (we store, we don't infer)
- Correlation ≠ Causation (we note patterns, we don't claim causality)
- Learning must be reversible (all changes can be undone)
- Past decisions must remain immutable (no retroactive changes)

WHAT THIS SYSTEM REFUSES TO DO:
1. Predict outcomes (we observe, we don't forecast)
2. Infer intent (we record actions, not motivations)
3. Modify rules automatically (humans approve changes)
4. Generalize beyond recorded evidence (no extrapolation)
5. Smooth contradictory data (conflicts coexist)

WHAT THIS SYSTEM DOES:
1. Record observed outcomes after execution
2. Compare observed vs expected outcomes
3. Suggest confidence adjustments (not apply them)
4. Track historical accuracy per entity
5. Signal when prior decisions should be reconsidered

Author: ITT++ Deterministic Decision Engine
Version: 1.0.0
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Set, Optional, Any
from datetime import datetime
import hashlib
import json


# ============================================================================
# LEARNING HOOK TYPES
# ============================================================================

class LearningHookType(Enum):
    """
    Types of learning observations that can be recorded.
    
    DESIGN PRINCIPLE:
    These are OBSERVATIONS, not PREDICTIONS or INFERENCES.
    We record what happened, not what we think will happen.
    """
    
    OUTCOME_RECORD = "outcome_record"
    """
    Record what actually happened after execution.
    
    Purpose: Build a factual history of outcomes
    Does NOT: Predict future outcomes or infer causality
    
    Example: "Resolution abc123 executed → system state changed to X"
    """
    
    EXPECTATION_COMPARISON = "expectation_comparison"
    """
    Compare expected vs observed outcome (delta only).
    
    Purpose: Identify where predictions were wrong
    Does NOT: Explain why prediction failed or auto-correct
    
    Example: "Expected confidence=0.8, observed success rate=0.6 (delta: -0.2)"
    """
    
    CONFIDENCE_ADJUSTMENT_SUGGESTION = "confidence_adjustment_suggestion"
    """
    Suggest weight/confidence nudges (NOT apply them).
    
    Purpose: Propose adjustments based on observed data
    Does NOT: Auto-apply changes or modify weights directly
    
    Example: "Entity A over-predicted by 0.15 consistently → suggest -0.1 confidence"
    """
    
    RELIABILITY_UPDATE = "reliability_update"
    """
    Track historical accuracy per entity.
    
    Purpose: Maintain accuracy statistics for each entity
    Does NOT: Modify entity weights or exclude entities
    
    Example: "Agent A: 15/20 correct predictions (75% accuracy)"
    """
    
    ESCALATION_FEEDBACK = "escalation_feedback"
    """
    Whether escalation helped or harmed outcome.
    
    Purpose: Learn which escalation strategies work
    Does NOT: Auto-disable escalation or change thresholds
    
    Example: "Escalation to HUMAN_REVIEW → outcome improved by 0.3"
    """
    
    REVERSAL_SIGNAL = "reversal_signal"
    """
    Signal that a prior decision should be reconsidered in future similar cases.
    
    Purpose: Flag decisions that led to poor outcomes
    Does NOT: Retroactively change past decisions or auto-reverse
    
    Example: "Resolution xyz789 led to failure → reconsider in similar contexts"
    """


class LearningScopeType(Enum):
    """
    Scope of learning observation.
    
    DESIGN PRINCIPLE:
    Scope determines how broadly a learning event applies.
    """
    
    LOCAL = "local"
    """
    Learning applies ONLY to this specific entity in this specific context.
    
    Example: "Agent A was wrong in fraud detection case #123"
    """
    
    CONTEXTUAL = "contextual"
    """
    Learning applies to this entity type in similar contexts.
    
    Example: "Fraud agents tend to over-predict in low-value transactions"
    """
    
    GLOBAL = "global"
    """
    Learning applies system-wide across all contexts.
    
    Example: "Confidence scores above 0.95 are consistently overconfident"
    """


class ApprovalStatus(Enum):
    """Status of a learning suggestion."""
    
    PENDING = "pending"  # Awaiting review
    APPROVED = "approved"  # Accepted and applied
    REJECTED = "rejected"  # Rejected, not applied
    EXPIRED = "expired"  # Timed out without decision


class OutcomeType(Enum):
    """Type of observed outcome."""
    
    SUCCESS = "success"  # Execution succeeded as intended
    FAILURE = "failure"  # Execution failed
    PARTIAL = "partial"  # Partial success/failure
    UNKNOWN = "unknown"  # Outcome not yet observed
    CONTRADICTORY = "contradictory"  # Multiple conflicting observations


# ============================================================================
# OUTCOME OBSERVATION STRUCTURES
# ============================================================================

@dataclass(frozen=True)
class ObservedOutcome:
    """
    A single observation of what actually happened.
    
    DESIGN PRINCIPLE:
    This is a FACT, not an interpretation.
    We record what was observed, not what we think it means.
    """
    
    observation_id: str
    observation_timestamp: datetime
    
    # What was observed
    outcome_type: OutcomeType
    outcome_data: Dict[str, Any]  # Raw outcome data
    
    # Context
    resolution_id: str  # Which resolution led to this outcome
    observer_id: str  # Who/what observed this (human, system, metric)
    
    # Verification
    verified: bool = False  # Whether observation has been verified
    verification_source: Optional[str] = None
    
    # Metadata
    observation_notes: Optional[str] = None
    confidence_in_observation: float = 1.0  # How confident are we in this observation?


@dataclass(frozen=True)
class ExpectedOutcome:
    """
    What we expected to happen (for comparison).
    
    DESIGN PRINCIPLE:
    This is a PREDICTION, which we'll compare against observed reality.
    """
    
    expectation_id: str
    expectation_timestamp: datetime
    
    # What we expected
    expected_outcome_type: OutcomeType
    expected_outcome_data: Dict[str, Any]
    
    # Basis for expectation
    resolution_id: str
    expectation_source: str  # "confidence_score", "historical_pattern", etc.
    expectation_confidence: float  # How confident was the expectation?


@dataclass(frozen=True)
class OutcomeComparison:
    """
    Comparison between expected and observed outcomes.
    
    DESIGN PRINCIPLE:
    We record the DELTA, not the interpretation.
    We don't explain WHY they differ, just THAT they differ.
    """
    
    comparison_id: str
    comparison_timestamp: datetime
    
    # What we're comparing
    expected: ExpectedOutcome
    observed: ObservedOutcome
    
    # The delta
    deviation_score: float  # 0.0 = perfect match, 1.0 = complete mismatch
    deviation_breakdown: Dict[str, float]  # Per-metric deviations
    
    # Analysis (factual only)
    outcome_matched: bool  # Did observed match expected?
    deviation_direction: str  # "over_predicted", "under_predicted", "different_type"
    
    # No inference - just facts
    deviation_explanation: Optional[str] = None  # If known (e.g., "system crashed")


# ============================================================================
# LEARNING EVENT STRUCTURES
# ============================================================================

@dataclass(frozen=True)
class LearningEvent:
    """
    A single learning observation event.
    
    This is the PRIMARY OUTPUT of the learning system.
    
    DESIGN PRINCIPLE:
    Learning events are OBSERVATIONS + SUGGESTIONS, not ACTIONS.
    They propose changes but never apply them.
    """
    
    # Identity
    learning_event_id: str
    event_timestamp: datetime
    hook_type: LearningHookType
    
    # Source
    source_resolution_id: str
    affected_entities: List[str]
    
    # Observation
    observed_outcome: Optional[ObservedOutcome] = None
    expected_outcome: Optional[ExpectedOutcome] = None
    outcome_comparison: Optional[OutcomeComparison] = None
    
    # Deviation
    deviation_score: float = 0.0  # 0.0 = no deviation, 1.0 = complete deviation
    
    # Suggestion (NOT application)
    confidence_change_suggestion: Optional[float] = None  # Suggested adjustment
    reliability_update: Optional[Dict[str, float]] = None  # Accuracy statistics
    
    # Scope
    learning_scope: LearningScopeType = LearningScopeType.LOCAL
    reversible: bool = True  # Can this learning be undone?
    
    # Audit
    audit_link: str = ""  # Link to audit trail entry
    
    # Metadata
    learning_notes: Optional[str] = None
    reproducibility_hash: str = field(init=False)
    
    def __post_init__(self):
        """Compute reproducibility hash."""
        object.__setattr__(
            self,
            'reproducibility_hash',
            self._compute_hash()
        )
    
    def _compute_hash(self) -> str:
        """Compute deterministic hash of learning event."""
        hash_input = {
            'learning_event_id': self.learning_event_id,
            'timestamp': self.event_timestamp.isoformat(),
            'hook_type': self.hook_type.value,
            'source_resolution_id': self.source_resolution_id,
            'deviation_score': self.deviation_score,
            'affected_entities': sorted(self.affected_entities),
        }
        
        hash_json = json.dumps(hash_input, sort_keys=True)
        return hashlib.sha256(hash_json.encode()).hexdigest()


@dataclass(frozen=True)
class LearningSuggestion:
    """
    A proposed change based on learning.
    
    DESIGN PRINCIPLE:
    Suggestions are PROPOSALS, not ACTIONS.
    They require explicit approval before application.
    """
    
    # Identity
    suggestion_id: str
    suggestion_timestamp: datetime
    
    # Source
    source_learning_event_id: str
    
    # Proposed Change
    change_type: str  # "confidence_adjustment", "weight_adjustment", "threshold_change"
    target_entity_id: str
    current_value: float
    suggested_value: float
    change_magnitude: float  # How big is the change?
    
    # Justification
    justification: str  # Why this change is suggested
    supporting_evidence: List[str]  # Learning event IDs supporting this
    
    # Bounds
    bounded: bool = True  # Whether change is bounded
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    
    # Approval
    approval_status: ApprovalStatus = ApprovalStatus.PENDING
    approval_timestamp: Optional[datetime] = None
    approval_source: Optional[str] = None  # Who/what approved
    rejection_reason: Optional[str] = None
    
    # Versioning
    version: int = 1  # Version of this suggestion
    supersedes: Optional[str] = None  # Previous suggestion ID
    
    # Metadata
    explainability_score: float = 0.0  # How well can we explain this? (0.0-1.0)


@dataclass(frozen=True)
class AppliedLearning:
    """
    Record of an approved learning change that was applied.
    
    DESIGN PRINCIPLE:
    Applied changes are VERSIONED and REVERSIBLE.
    We can always roll back to previous state.
    """
    
    # Identity
    applied_learning_id: str
    application_timestamp: datetime
    
    # Source
    source_suggestion_id: str
    source_learning_events: List[str]  # All events that led to this
    
    # Change Applied
    change_type: str
    target_entity_id: str
    previous_value: float
    new_value: float
    
    # Versioning
    version: int
    
    # Audit
    approved_by: str
    approval_justification: str
    
    # Optional fields (must come after required fields)
    previous_version_id: Optional[str] = None
    
    # Rollback
    rollback_possible: bool = True
    rollback_data: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# RELIABILITY TRACKING
# ============================================================================

@dataclass(frozen=True)
class EntityReliabilityRecord:
    """
    Historical accuracy tracking for an entity.
    
    DESIGN PRINCIPLE:
    This is DESCRIPTIVE statistics, not PREDICTIVE modeling.
    We count what happened, we don't forecast what will happen.
    """
    
    entity_id: str
    entity_type: str
    
    # Observation window
    observation_start: datetime
    observation_end: datetime
    observation_count: int
    
    # Accuracy statistics
    correct_predictions: int
    incorrect_predictions: int
    accuracy_rate: float  # correct / total
    
    # Deviation statistics
    mean_deviation: float  # Average deviation from observed outcomes
    median_deviation: float
    deviation_std: float  # Standard deviation of deviations
    
    # Confidence calibration
    mean_predicted_confidence: float  # What entity claims
    mean_actual_accuracy: float  # What actually happened
    calibration_error: float  # Difference between claimed and actual
    
    # Context breakdown (if applicable)
    accuracy_by_context: Dict[str, float] = field(default_factory=dict)
    
    # Metadata
    last_updated: datetime = field(default_factory=datetime.utcnow)
    record_id: str = field(init=False)
    
    def __post_init__(self):
        """Compute record ID."""
        object.__setattr__(
            self,
            'record_id',
            f"reliability_{self.entity_id}_{self.observation_start.isoformat()}"
        )


# ============================================================================
# ESCALATION FEEDBACK
# ============================================================================

@dataclass(frozen=True)
class EscalationFeedbackRecord:
    """
    Feedback on whether escalation helped or harmed outcome.
    
    DESIGN PRINCIPLE:
    We record correlation, NOT causation.
    "Escalation happened, then outcome X" ≠ "Escalation caused X"
    """
    
    feedback_id: str
    feedback_timestamp: datetime
    
    # Escalation context
    escalation_decision_id: str
    escalation_class: str  # Which escalation pathway was used
    resolution_id: str  # MOVED: Required field must come before optional fields
    
    # Outcome
    outcome_before_escalation: Optional[str] = None
    outcome_after_escalation: str = ""
    
    # Comparison
    outcome_improved: Optional[bool] = None  # True/False/None (unknown)
    improvement_score: float = 0.0  # -1.0 (harmed) to 1.0 (helped)
    
    # Context
    context_similarity_score: float = 1.0  # How similar to other cases?
    
    # Metadata
    feedback_notes: Optional[str] = None


# ============================================================================
# REVERSAL SIGNALS
# ============================================================================

@dataclass(frozen=True)
class ReversalSignal:
    """
    Signal that a prior decision should be reconsidered in future similar cases.
    
    DESIGN PRINCIPLE:
    This is a FLAG, not a REVERSAL.
    We mark decisions for reconsideration, we DON'T change past decisions.
    """
    
    signal_id: str
    signal_timestamp: datetime
    
    # Which decision to reconsider
    original_resolution_id: str
    original_strategy: str
    
    # Why reconsider
    reversal_reason: str
    observed_negative_outcome: ObservedOutcome
    
    # Scope
    applies_to_similar_cases: bool = True
    similarity_criteria: Dict[str, Any] = field(default_factory=dict)
    
    # Severity
    severity: float = 0.5  # How important is this signal? (0.0-1.0)
    
    # Status
    acknowledged: bool = False
    action_taken: Optional[str] = None


# ============================================================================
# LEARNING CONFIGURATION
# ============================================================================

@dataclass(frozen=True)
class LearningConfig:
    """
    Configuration for learning system behavior.
    
    DESIGN PRINCIPLE:
    Configuration is EXPLICIT and VERSIONED.
    No hidden parameters.
    """
    
    config_name: str
    config_version: int
    
    # What to observe
    enabled_hook_types: Set[LearningHookType]
    
    # Suggestion bounds
    max_confidence_adjustment: float = 0.2  # Maximum adjustment per suggestion
    min_observation_count: int = 5  # Minimum observations before suggestion
    
    # Approval requirements
    require_human_approval: bool = True
    auto_approve_threshold: Optional[float] = None  # Auto-approve if explainability > threshold
    
    # Scope limits
    allow_global_learning: bool = False  # Whether to allow global scope
    
    # Safety
    max_learning_rate: float = 0.1  # Maximum rate of change per time period
    enable_rollback: bool = True
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


# Default Configurations

CONSERVATIVE_LEARNING = LearningConfig(
    config_name="conservative",
    config_version=1,
    enabled_hook_types={
        LearningHookType.OUTCOME_RECORD,
        LearningHookType.RELIABILITY_UPDATE,
    },
    max_confidence_adjustment=0.05,
    min_observation_count=20,
    require_human_approval=True,
    auto_approve_threshold=None,  # Never auto-approve
    allow_global_learning=False,
    max_learning_rate=0.02,
)

BALANCED_LEARNING = LearningConfig(
    config_name="balanced",
    config_version=1,
    enabled_hook_types={
        LearningHookType.OUTCOME_RECORD,
        LearningHookType.EXPECTATION_COMPARISON,
        LearningHookType.CONFIDENCE_ADJUSTMENT_SUGGESTION,
        LearningHookType.RELIABILITY_UPDATE,
        LearningHookType.ESCALATION_FEEDBACK,
    },
    max_confidence_adjustment=0.15,
    min_observation_count=10,
    require_human_approval=True,
    auto_approve_threshold=0.9,  # Auto-approve if explainability > 0.9
    allow_global_learning=False,
    max_learning_rate=0.1,
)

AGGRESSIVE_LEARNING = LearningConfig(
    config_name="aggressive",
    config_version=1,
    enabled_hook_types=set(LearningHookType),  # All hooks enabled
    max_confidence_adjustment=0.3,
    min_observation_count=5,
    require_human_approval=False,
    auto_approve_threshold=0.7,
    allow_global_learning=True,
    max_learning_rate=0.2,
)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def generate_learning_event_id(
    resolution_id: str,
    hook_type: LearningHookType,
    timestamp: datetime
) -> str:
    """Generate deterministic learning event ID."""
    id_input = {
        'resolution_id': resolution_id,
        'hook_type': hook_type.value,
        'timestamp': timestamp.isoformat(),
    }
    
    id_json = json.dumps(id_input, sort_keys=True)
    id_hash = hashlib.sha256(id_json.encode()).hexdigest()
    return f"learning_{id_hash[:16]}"


def generate_suggestion_id(
    learning_event_id: str,
    target_entity_id: str
) -> str:
    """Generate deterministic suggestion ID."""
    id_input = {
        'learning_event_id': learning_event_id,
        'target_entity_id': target_entity_id,
    }
    
    id_json = json.dumps(id_input, sort_keys=True)
    id_hash = hashlib.sha256(id_json.encode()).hexdigest()
    return f"suggestion_{id_hash[:16]}"


def compute_deviation_score(
    expected: ExpectedOutcome,
    observed: ObservedOutcome
) -> float:
    """
    Compute deviation between expected and observed outcomes.
    
    DESIGN PRINCIPLE:
    Deviation is MAGNITUDE only, not interpretation.
    """
    # Type mismatch = maximum deviation
    if expected.expected_outcome_type != observed.outcome_type:
        return 1.0
    
    # Same type - compute data deviation
    # (simplified - real implementation would be type-specific)
    return 0.0  # Placeholder


def bound_adjustment(
    current_value: float,
    suggested_adjustment: float,
    max_adjustment: float,
    min_value: float = 0.0,
    max_value: float = 1.0
) -> float:
    """
    Bound a suggested adjustment to safe limits.
    
    DESIGN PRINCIPLE:
    All adjustments are BOUNDED to prevent runaway learning.
    """
    # Clip adjustment magnitude
    bounded_adjustment = max(-max_adjustment, min(max_adjustment, suggested_adjustment))
    
    # Compute new value
    new_value = current_value + bounded_adjustment
    
    # Clip to valid range
    return max(min_value, min(max_value, new_value))


# Type Aliases
LearningEventSet = List[LearningEvent]
SuggestionSet = List[LearningSuggestion]
ReliabilityMap = Dict[str, EntityReliabilityRecord]
