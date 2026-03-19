"""
Conflict Resolution Module
==========================

Production-grade ITT++ Deterministic Decision Engine.

This module provides a complete 8-layer decision system:

Layer 1: Conflict Detection
- 14 canonical conflict types with precise taxonomy
- Deterministic detection algorithms
- Machine-readable diagnostics

Layer 2: Weight Calculation
- 6 weight components (authority, confidence, reliability, context, temporal, diversity)
- Bias detection and mitigation
- Transparent scoring breakdowns

Layer 3: Deadlock Detection
- 10 deadlock types with formal proofs
- State graph analysis
- Cycle and fixed-point detection

Layer 4: Escalation Pathways
- 6 escalation classes with authority transfers
- Reversibility tracking
- Reentry condition management

Layer 5: Resolution & Audit Trail
- 7 resolution strategies with tradeoff analysis
- Immutable audit chains
- Cryptographic verification

Layer 6: Truth-Preserving Learning
- 6 learning hook types
- Outcome memory with replay protection
- Confidence adjustment without hallucination

Layer 7: Adversarial Defense
- 7 threat types (poisoning, Sybil, selective reporting, etc.)
- Dynamic trust scoring with decay
- Quarantine and influence capping

Layer 8: Human Approval & Versioning (FINAL LOCK)
- 5 constitutional approval actions
- Immutable version graph with rollback
- Explainability diffs showing before/after

Usage:
    # Full pipeline example
    from conflict_resolution import (
        detect_conflicts, calculate_weights, detect_deadlocks,
        resolve_conflict, record_and_learn, DefenseOrchestrator,
        ApprovalEngine
    )
    
    # 1. Detect conflicts
    batch = detect_conflicts(signals, rules, agents, state)
    
    # 2. Calculate weights
    weighted = calculate_weights(batch, entity_data)
    
    # 3. Check for deadlocks
    deadlocks = detect_deadlocks(weighted)
    
    # 4. Resolve (with escalation if needed)
    outcome = resolve_conflict(weighted[0], context, policy)
    
    # 5. Learn from outcome
    suggestions = record_and_learn(outcome, observed_outcome)
    
    # 6. Defend against adversarial feedback
    defense = DefenseOrchestrator()
    analysis = defense.process_feedback(feedback, defense_config)
    
    # 7. Human approval for high-risk changes
    approval_engine = ApprovalEngine(version_manager, diff_generator)
    request = approval_engine.submit_suggestion_for_approval(suggestion)
    decision = approval_engine.review_request(request_id, reviewer, action)

Design Principles:
- Zero ambiguity: Every decision is precisely classified
- Determinism: Same inputs always produce same outputs
- Auditability: Full evidence and context for every action
- Immutability: History never mutates, rollback creates new versions
- Constitutional governance: Only 5 approval actions permitted
- Defense in depth: Learn from adversaries without surrendering

Author: ITT++ Deterministic Decision Engine v1.0
"""

from .conflict_models import (
    # Enums
    ConflictType,
    EntityType,
    ResolutionClass,
    SeverityLevel,
    
    # Data structures
    AgentOutput,
    ConflictBatch,
    ConflictContext,
    ConflictEvidence,
    DetectedConflict,
    EntityReference,
    Override,
    RuleDecision,
    SignalValue,
    
    # Utilities
    compute_reproducibility_hash,
    compute_severity_score,
    determine_resolution_class,
    generate_conflict_id,
    
    # Type aliases
    AgentSet,
    ConflictSet,
    OverrideSet,
    RuleSet,
    SignalSet,
)

from .conflict_detector import (
    # Main engine
    ConflictDetectionEngine,
    DetectionInput,
    DetectionResult,
    
    # Individual detectors
    AgentDisagreementDetector,
    AgentFailureDetector,
    AmbiguousStateDetector,
    DeadlockDetector,
    NestedConflictDetector,
    OverrideLoopDetector,
    PriorityCollisionDetector,
    RuleContradictionDetector,
    SignalConflictDetector,
    TemporalConflictDetector,
    
    # Convenience function
    detect_conflicts,
)

from .weight_models import (
    # Weight components
    WeightComponent,
    WeightingStrategy,
    BiasType,
    
    # Weight data structures
    ComponentScore,
    WeightBreakdown,
    WeightedEntity,
    WeightedConflict,
    EntityInputData,
    ScoringConfig,
    
    # Type aliases
    WeightedEntitySet,
    EntityInputSet,
)

from .weight_calculator import (
    # Main engine
    WeightCalculationEngine,
    
    # Individual calculators
    AuthorityCalculator,
    ConfidenceCalculator,
    ReliabilityCalculator,
    ContextFitCalculator,
    TemporalDecayCalculator,
    DiversityCalculator,
    BiasDetector,
    CompositeWeightCalculator,
    
    # Utility functions
    normalize_to_unit_interval,
    apply_missing_data_penalty,
    
    # Convenience function
    calculate_weights,
)

from .deadlock_models import (
    # Deadlock enums
    DeadlockType,
    EscalationClass,
    StateTransitionType,
    
    # State structures
    ConflictState,
    SystemState,
    StateTransition,
    
    # Proof structures
    DeadlockProof,
    DetectedDeadlock,
    DeadlockAnalysisResult,
    
    # Constraint structures
    Constraint,
    
    # Utility functions
    generate_deadlock_id,
    generate_analysis_id,
    compute_deadlock_severity,
    determine_escalation_class,
    
    # Type aliases
    DeadlockSet,
    StateHistory,
    ConstraintSet,
)

from .deadlock_detector import (
    # Main engine
    DeadlockDetectionEngine,
    
    # State graph
    StateGraph,
    
    # Individual detectors
    CycleDetector,
    FixedPointDetector,
    ConstraintContradictionDetector,
    PriorityLockDetector,
    ExhaustionDetector,
    
    # Convenience functions
    detect_deadlocks,
    analyze_system_deadlocks,
)

from .escalation_models import (
    # Escalation enums
    EscalationClass as EscalationClassModel,  # Renamed to avoid conflict with deadlock_models
    EscalationTriggerType,
    AuthorityLevel,
    ReversibilityStatus,
    
    # Trigger structures
    EscalationTrigger,
    
    # Transfer structures
    AuthorityTransfer,
    
    # Decision structures
    EscalationDecision,
    
    # Policy structures
    EscalationPolicy,
    EscalationContext,
    
    # Reentry structures
    ReentryCondition,
    
    # Utility functions
    generate_escalation_id,
    generate_transfer_id,
    compute_escalation_risk,
    determine_reversibility,
    
    # Default policies
    CONSERVATIVE_POLICY as ESCALATION_CONSERVATIVE_POLICY,
    BALANCED_POLICY as ESCALATION_BALANCED_POLICY,
    AGGRESSIVE_POLICY as ESCALATION_AGGRESSIVE_POLICY,
    
    # Type aliases
    EscalationSet,
    TriggerSet,
    ReentryConditionSet,
)

from .escalation_engine import (
    # Main engine
    EscalationEngine,
    
    # Evaluators and builders
    TriggerEvaluator,
    EscalationClassSelector,
    AuthorityTransferBuilder,
    ReentryConditionBuilder,
    
    # Convenience functions
    evaluate_escalation,
    check_escalation_triggers,
)

from .resolution_models import (
    # Resolution strategy enums
    ResolutionStrategy,
    PreconditionType,
    TradeoffType,
    RejectionReason,
    
    # Resolution structures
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
    
    # Utility functions
    generate_resolution_id,
    compute_resolution_hash,
    
    # Default policies
    CONSERVATIVE_POLICY as RESOLUTION_CONSERVATIVE_POLICY,
    BALANCED_POLICY as RESOLUTION_BALANCED_POLICY,
    AGGRESSIVE_POLICY as RESOLUTION_AGGRESSIVE_POLICY,
    
    # Type aliases
    StrategySet,
    EvaluationSet,
)

from .resolution_engine import (
    # Main engine
    ResolutionEngine,
    
    # Evaluators and selectors
    StrategyEvaluatorEngine,
    StrategySelector,
    PreconditionEvaluator,
    
    # Strategy resolvers
    WeightedDominanceResolver,
    MajorityConsensusResolver,
    AuthorityOverrideResolver,
    PolicyPrecedenceResolver,
    RiskMinimizationResolver,
    
    # Convenience functions
    resolve_conflict,
)

from .audit_trail import (
    # Audit structures
    AuditTrail,
    AuditEntry,
    AuditTrailMetadata,
    AuditTrailValidator,
    
    # Utility functions
    create_audit_entry,
    verify_audit_chain,
)

from .learning_models import (
    # Learning hook enums
    LearningHookType,
    LearningScopeType,
    ApprovalStatus,
    OutcomeType,
    
    # Outcome structures
    ObservedOutcome,
    ExpectedOutcome,
    OutcomeComparison,
    
    # Learning structures
    LearningEvent,
    LearningSuggestion,
    AppliedLearning,
    EntityReliabilityRecord,
    EscalationFeedbackRecord,
    ReversalSignal,
    
    # Configuration
    LearningConfig,
    CONSERVATIVE_LEARNING,
    BALANCED_LEARNING,
    AGGRESSIVE_LEARNING,
    
    # Utility functions
    generate_learning_event_id,
    generate_suggestion_id,
    compute_deviation_score,
    bound_adjustment,
)

from .outcome_memory import (
    # Memory structures
    OutcomeMemory,
    OutcomeMemoryValidator,
    
    # Utility functions
    create_outcome_memory,
    validate_outcome_memory,
)

from .learning_hooks import (
    # Hook processors
    OutcomeRecordHook,
    ExpectationComparisonHook,
    ConfidenceAdjustmentHook,
    ReliabilityUpdateHook,
    EscalationFeedbackHook,
    ReversalSignalHook,
    
    # Main engine
    LearningHookEngine,
    
    # Convenience functions
    create_learning_engine,
    record_and_learn,
)

from .adversarial_models import (
    # Adversarial enums
    ThreatType,
    QuarantineStatus,
    AnomalyType,
    
    # Feedback structures
    FeedbackSource,
    TrustScore,
    CorrelationCluster,
    AnomalyFlag,
    FeedbackAnalysis,
    QuarantinedFeedback,
    DetectedAttack,
    AttackMitigation,
    
    # Defense configuration
    DefenseConfig,
    PARANOID_DEFENSE,
    BALANCED_DEFENSE,
    PERMISSIVE_DEFENSE,
    
    # Utility functions
    compute_influence_cap,
    apply_trust_decay,
    compute_correlation_score,
)

from .feedback_analyzer import (
    # Tracking and detection
    SourceTracker,
    AnomalyDetector,
    CorrelationAnalyzer,
    ThreatDetector,
    
    # Main analyzer
    FeedbackAnalyzer,
)

from .influence_limiter import (
    # Management systems
    QuarantineManager,
    InfluenceLimiter,
    AttackMitigator,
    
    # Main orchestrator
    DefenseOrchestrator,
)

from .approval_models import (
    # Approval enums
    ApprovalAction,
    RiskLevel,
    VersionStatus,
    ChangeDirection,
    
    # Approval structures
    ReviewerIdentity,
    ApprovalRequest,
    ApprovalDecision,
    
    # Version structures
    PolicyVersion,
    PolicyChange,
    VersionGraph,
    
    # Diff structures
    ValueDiff,
    ScopeDiff,
    RiskDiff,
    ExplainabilityDiff,
    
    # Approval event
    ApprovalEvent,
    
    # Approval policy
    ApprovalPolicy,
    
    # Utility functions
    assess_risk_level,
    verify_reviewer_authorization,
    compute_change_direction,
)

from .diff_engine import (
    # Diff computation
    DiffComputer,
    DiffGenerator,
    
    # Diff rendering
    DiffRenderer,
    
    # Diff validation
    DiffValidator,
    DiffComparator,
)

from .policy_versions import (
    # Version management
    VersionManager,
    VersionDiffer,
    VersionValidator,
)

from .approval_engine import (
    # Request and decision processing
    ApprovalRequestGenerator,
    ApprovalDecisionProcessor,
    
    # Main approval engine
    ApprovalEngine,
    
    # Convenience functions
    create_admin_reviewer,
)

__version__ = "1.0.0"
__all__ = [
    # === CONFLICT DETECTION ===
    
    # Enums
    "ConflictType",
    "EntityType",
    "ResolutionClass",
    "SeverityLevel",
    
    # Data structures
    "AgentOutput",
    "ConflictBatch",
    "ConflictContext",
    "ConflictEvidence",
    "DetectedConflict",
    "EntityReference",
    "Override",
    "RuleDecision",
    "SignalValue",
    
    # Engine
    "ConflictDetectionEngine",
    "DetectionInput",
    "DetectionResult",
    
    # Detectors
    "AgentDisagreementDetector",
    "AgentFailureDetector",
    "AmbiguousStateDetector",
    "DeadlockDetector",
    "NestedConflictDetector",
    "OverrideLoopDetector",
    "PriorityCollisionDetector",
    "RuleContradictionDetector",
    "SignalConflictDetector",
    "TemporalConflictDetector",
    
    # Functions
    "detect_conflicts",
    "compute_reproducibility_hash",
    "compute_severity_score",
    "determine_resolution_class",
    "generate_conflict_id",
    
    # Type aliases
    "AgentSet",
    "ConflictSet",
    "OverrideSet",
    "RuleSet",
    "SignalSet",
    
    # === WEIGHT CALCULATION ===
    
    # Weight enums
    "WeightComponent",
    "WeightingStrategy",
    "BiasType",
    
    # Weight data structures
    "ComponentScore",
    "WeightBreakdown",
    "WeightedEntity",
    "WeightedConflict",
    "EntityInputData",
    "ScoringConfig",
    
    # Weight engine
    "WeightCalculationEngine",
    
    # Weight calculators
    "AuthorityCalculator",
    "ConfidenceCalculator",
    "ReliabilityCalculator",
    "ContextFitCalculator",
    "TemporalDecayCalculator",
    "DiversityCalculator",
    "BiasDetector",
    "CompositeWeightCalculator",
    
    # Weight functions
    "calculate_weights",
    "normalize_to_unit_interval",
    "apply_missing_data_penalty",
    
    # Weight type aliases
    "WeightedEntitySet",
    "EntityInputSet",
    
    # === DEADLOCK DETECTION ===
    
    # Deadlock enums
    "DeadlockType",
    "EscalationClass",
    "StateTransitionType",
    
    # State structures
    "ConflictState",
    "SystemState",
    "StateTransition",
    
    # Proof structures
    "DeadlockProof",
    "DetectedDeadlock",
    "DeadlockAnalysisResult",
    
    # Constraint structures
    "Constraint",
    
    # Deadlock engine
    "DeadlockDetectionEngine",
    "StateGraph",
    
    # Deadlock detectors
    "CycleDetector",
    "FixedPointDetector",
    "ConstraintContradictionDetector",
    "PriorityLockDetector",
    "ExhaustionDetector",
    
    # Deadlock functions
    "detect_deadlocks",
    "analyze_system_deadlocks",
    "generate_deadlock_id",
    "generate_analysis_id",
    "compute_deadlock_severity",
    "determine_escalation_class",
    
    # Deadlock type aliases
    "DeadlockSet",
    "StateHistory",
    "ConstraintSet",
    
    # === ESCALATION PATHWAYS ===
    
    # Escalation enums
    "EscalationClassModel",  # Renamed to avoid conflict with deadlock_models.EscalationClass
    "EscalationTriggerType",
    "AuthorityLevel",
    "ReversibilityStatus",
    
    # Escalation structures
    "EscalationTrigger",
    "AuthorityTransfer",
    "EscalationDecision",
    "EscalationPolicy",
    "EscalationContext",
    "ReentryCondition",
    
    # Escalation policies
    "ESCALATION_CONSERVATIVE_POLICY",
    "ESCALATION_BALANCED_POLICY",
    "ESCALATION_AGGRESSIVE_POLICY",
    
    # Escalation engine
    "EscalationEngine",
    "TriggerEvaluator",
    "EscalationClassSelector",
    "AuthorityTransferBuilder",
    "ReentryConditionBuilder",
    
    # Escalation functions
    "evaluate_escalation",
    "check_escalation_triggers",
    "generate_escalation_id",
    "generate_transfer_id",
    "compute_escalation_risk",
    "determine_reversibility",
    
    # Escalation type aliases
    "EscalationSet",
    "TriggerSet",
    "ReentryConditionSet",
    
    # === RESOLUTION & AUDIT TRAIL ===
    
    # Resolution strategy enums
    "ResolutionStrategy",
    "PreconditionType",
    "TradeoffType",
    "RejectionReason",
    
    # Resolution structures
    "ResolutionDecision",
    "ResolutionContext",
    "ResolutionPolicy",
    "ResolutionOutcome",
    "StrategyEvaluation",
    "StrategyPrecondition",
    "StrategyTradeoff",
    "EntityOutcome",
    "UncertaintySummary",
    "AppliedConstraint",
    
    # Resolution policies
    "RESOLUTION_CONSERVATIVE_POLICY",
    "RESOLUTION_BALANCED_POLICY",
    "RESOLUTION_AGGRESSIVE_POLICY",
    
    # Resolution engine
    "ResolutionEngine",
    "StrategyEvaluatorEngine",
    "StrategySelector",
    "PreconditionEvaluator",
    
    # Strategy resolvers
    "WeightedDominanceResolver",
    "MajorityConsensusResolver",
    "AuthorityOverrideResolver",
    "PolicyPrecedenceResolver",
    "RiskMinimizationResolver",
    
    # Audit trail structures
    "AuditTrail",
    "AuditEntry",
    "AuditTrailMetadata",
    "AuditTrailValidator",
    
    # Resolution functions
    "resolve_conflict",
    "generate_resolution_id",
    "compute_resolution_hash",
    "create_audit_entry",
    "verify_audit_chain",
    
    # Resolution type aliases
    "StrategySet",
    "EvaluationSet",
    
    # === LEARNING HOOKS ===
    
    # Learning hook enums
    "LearningHookType",
    "LearningScopeType",
    "ApprovalStatus",
    "OutcomeType",
    
    # Outcome structures
    "ObservedOutcome",
    "ExpectedOutcome",
    "OutcomeComparison",
    
    # Learning structures
    "LearningEvent",
    "LearningSuggestion",
    "AppliedLearning",
    "EntityReliabilityRecord",
    "EscalationFeedbackRecord",
    "ReversalSignal",
    
    # Learning configuration
    "LearningConfig",
    "CONSERVATIVE_LEARNING",
    "BALANCED_LEARNING",
    "AGGRESSIVE_LEARNING",
    
    # Outcome memory
    "OutcomeMemory",
    "OutcomeMemoryValidator",
    
    # Hook processors
    "OutcomeRecordHook",
    "ExpectationComparisonHook",
    "ConfidenceAdjustmentHook",
    "ReliabilityUpdateHook",
    "EscalationFeedbackHook",
    "ReversalSignalHook",
    
    # Learning engine
    "LearningHookEngine",
    
    # Learning functions
    "create_learning_engine",
    "record_and_learn",
    "create_outcome_memory",
    "validate_outcome_memory",
    "generate_learning_event_id",
    "generate_suggestion_id",
    "compute_deviation_score",
    "bound_adjustment",
    
    # === ADVERSARIAL DEFENSE ===
    
    # Adversarial enums
    "ThreatType",
    "QuarantineStatus",
    "AnomalyType",
    
    # Feedback structures
    "FeedbackSource",
    "TrustScore",
    "CorrelationCluster",
    "AnomalyFlag",
    "FeedbackAnalysis",
    "QuarantinedFeedback",
    "DetectedAttack",
    "AttackMitigation",
    
    # Defense configuration
    "DefenseConfig",
    "PARANOID_DEFENSE",
    "BALANCED_DEFENSE",
    "PERMISSIVE_DEFENSE",
    
    # Feedback analysis
    "SourceTracker",
    "AnomalyDetector",
    "CorrelationAnalyzer",
    "ThreatDetector",
    "FeedbackAnalyzer",
    
    # Attack mitigation
    "QuarantineManager",
    "InfluenceLimiter",
    "AttackMitigator",
    "DefenseOrchestrator",
    
    # Defense functions
    "compute_influence_cap",
    "apply_trust_decay",
    "compute_correlation_score",
    
    # === HUMAN APPROVAL & VERSIONING ===
    
    # Approval enums
    "ApprovalAction",
    "RiskLevel",
    "VersionStatus",
    "ChangeDirection",
    
    # Approval structures
    "ReviewerIdentity",
    "ApprovalRequest",
    "ApprovalDecision",
    
    # Version structures
    "PolicyVersion",
    "PolicyChange",
    "VersionGraph",
    
    # Diff structures
    "ValueDiff",
    "ScopeDiff",
    "RiskDiff",
    "ExplainabilityDiff",
    
    # Approval event and policy
    "ApprovalEvent",
    "ApprovalPolicy",
    
    # Diff computation
    "DiffComputer",
    "DiffGenerator",
    "DiffRenderer",
    "DiffValidator",
    "DiffComparator",
    
    # Version management
    "VersionManager",
    "VersionDiffer",
    "VersionValidator",
    
    # Approval engine
    "ApprovalRequestGenerator",
    "ApprovalDecisionProcessor",
    "ApprovalEngine",
    
    # Approval functions
    "create_admin_reviewer",
    "assess_risk_level",
    "verify_reviewer_authorization",
    "compute_change_direction",
]
