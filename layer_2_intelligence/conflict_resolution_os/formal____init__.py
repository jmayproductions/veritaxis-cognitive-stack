"""
DecisionOS Formal Verification Package
======================================

This package provides the formal specification layer for DecisionOS.
It defines provable invariants, contracts, and guarantees that are
machine-checkable and legally defensible.

COMPONENTS:
    - invariants: The 8 invariant classes and 17 specific invariants
    - proof_objects: Proof artifacts for verification
    - contracts: Module contracts with pre/post conditions
    - invariant_checker: Verification engine

USAGE:
    from decisionos.formal import (
        InvariantChecker,
        PARANOID_CONFIG,
        SystemHaltRequired,
        format_violation_report,
    )
    
    checker = InvariantChecker(PARANOID_CONFIG)
    result = checker.check_all(context)
    
    if result.requires_halt:
        raise SystemHaltRequired(result)

Author: DecisionOS Formal Methods Team
Version: 1.0.0
"""

# Invariant classes and types
from .invariants import (
    # Base types
    FailureClass,
    Invariant,
    InvariantViolation,
    
    # Invariant classes
    DeterminismInvariant,
    ReplayDeterminismInvariant,
    AuditCompletenessInvariant,
    AuditReconstructionInvariant,
    NonRetroactivityInvariant,
    VersionMonotonicityInvariant,
    EscalationAuthorityInvariant,
    EscalationReversibilityInvariant,
    LearningNoAutoMutationInvariant,
    LearningSuggestionBoundsInvariant,
    LearningNoHallucinationInvariant,
    ConflictNoSilentIgnoreInvariant,
    ConflictDeferralReasonInvariant,
    DeadlockProvabilityInvariant,
    DeadlockNoFalseNegativeInvariant,
    HumanApprovalOnlyInvariant,
    HumanRollbackCreatesVersionInvariant,
    
    # Registry
    ALL_INVARIANTS,
    INVARIANTS_BY_CLASS,
    INVARIANTS_BY_ID,
    get_invariant,
    get_invariants_by_class,
    get_hard_failure_invariants,
    get_unacceptable_failure_invariants,
)

# Proof objects
from .proof_objects import (
    # Status types
    ProofStatus,
    ProofType,
    
    # Proof classes
    ProofObject,
    StateTransitionProof,
    InvariantHoldProof,
    InvariantViolationProof,
    AuditChainProof,
    ReplayProof,
    DeadlockProof,
    ResolutionProof,
    DecisionProof,
    TamperDetectionProof,
    
    # Factories
    create_state_transition_proof,
    create_invariant_hold_proof,
    create_invariant_violation_proof,
    create_replay_proof,
    create_deadlock_proof,
    create_tamper_detection_proof,
    create_decision_proof,
)

# Contracts
from .contracts import (
    # Types
    ContractViolationType,
    ContractViolation,
    ContractViolationError,
    ModuleContract,
    
    # Module contracts
    ConflictDetectionContract,
    WeightingContract,
    DeadlockDetectionContract,
    EscalationContract,
    ResolutionContract,
    LearningContract,
    AdversarialDefenseContract,
    GovernanceContract,
    AuditTrailContract,
    
    # Registry
    ALL_CONTRACTS,
    get_contract,
    
    # Decorator
    contract,
)

# Invariant checker
from .invariant_checker import (
    # Config
    CheckerConfig,
    PARANOID_CONFIG,
    BALANCED_CONFIG,
    DEVELOPMENT_CONFIG,
    
    # Results
    InvariantCheckResult,
    CheckerResult,
    
    # Exception
    SystemHaltRequired,
    
    # Checker
    InvariantChecker,
    create_paranoid_checker,
    create_balanced_checker,
    create_development_checker,
    
    # Reporters
    format_violation_report,
    format_checker_summary,
)


__all__ = [
    # Failure classes
    "FailureClass",
    
    # Invariants
    "Invariant",
    "InvariantViolation",
    "ALL_INVARIANTS",
    "INVARIANTS_BY_CLASS",
    "INVARIANTS_BY_ID",
    "get_invariant",
    "get_invariants_by_class",
    "get_hard_failure_invariants",
    "get_unacceptable_failure_invariants",
    
    # Proofs
    "ProofStatus",
    "ProofType",
    "ProofObject",
    "StateTransitionProof",
    "InvariantHoldProof",
    "InvariantViolationProof",
    "AuditChainProof",
    "ReplayProof",
    "DeadlockProof",
    "ResolutionProof",
    "DecisionProof",
    "TamperDetectionProof",
    "create_state_transition_proof",
    "create_invariant_hold_proof",
    "create_invariant_violation_proof",
    "create_replay_proof",
    "create_deadlock_proof",
    "create_tamper_detection_proof",
    "create_decision_proof",
    
    # Contracts
    "ContractViolationType",
    "ContractViolation",
    "ContractViolationError",
    "ModuleContract",
    "ConflictDetectionContract",
    "WeightingContract",
    "DeadlockDetectionContract",
    "EscalationContract",
    "ResolutionContract",
    "LearningContract",
    "AdversarialDefenseContract",
    "GovernanceContract",
    "AuditTrailContract",
    "ALL_CONTRACTS",
    "get_contract",
    "contract",
    
    # Checker
    "CheckerConfig",
    "PARANOID_CONFIG",
    "BALANCED_CONFIG",
    "DEVELOPMENT_CONFIG",
    "InvariantCheckResult",
    "CheckerResult",
    "SystemHaltRequired",
    "InvariantChecker",
    "create_paranoid_checker",
    "create_balanced_checker",
    "create_development_checker",
    "format_violation_report",
    "format_checker_summary",
]
