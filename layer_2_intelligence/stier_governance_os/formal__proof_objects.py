"""
S_TIER_LLM_CORE Formal Verification - Proof Objects
==================================================

This module defines the proof artifacts that the governance system produces
to enable verification, replay, and tamper detection.

PROOF TYPES:
    1. StateTransitionProof - Proves valid state transition
    2. InvariantHoldProof - Proves invariant was checked and held
    3. AuditChainProof - Proves audit chain integrity
    4. ReplayProof - Proves replay matches original
    5. TamperDetectionProof - Proves tampering was detected
    6. DecisionProof - Complete proof bundle for a decision
    7. DeadlockProof - Formal proof of deadlock condition

DESIGN PRINCIPLES:
    - All proofs are immutable (frozen dataclasses)
    - All proofs are hashable
    - All proofs contain sufficient information for independent verification
    - All proofs are serializable to canonical JSON
    - No proof relies on external state

Migrated from: llm_framework/enterprise/decision_system/formal/proof_objects.py
Author: S_TIER_LLM_CORE Integration Team
Version: 2.0.0
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, FrozenSet, List, Optional, Tuple, Union


# =============================================================================
# PROOF STATUS
# =============================================================================

class ProofStatus(Enum):
    """Status of a proof verification."""
    
    VALID = auto()
    """Proof is valid and verification passed."""
    
    INVALID = auto()
    """Proof is invalid; verification failed."""
    
    INCONCLUSIVE = auto()
    """Proof could not be verified (missing data, etc.)."""
    
    TAMPERED = auto()
    """Proof shows evidence of tampering."""


class ProofType(Enum):
    """Types of proofs the system can produce."""
    
    STATE_TRANSITION = auto()
    INVARIANT_HOLD = auto()
    INVARIANT_VIOLATION = auto()
    AUDIT_CHAIN = auto()
    REPLAY_MATCH = auto()
    REPLAY_DIVERGENCE = auto()
    TAMPER_DETECTION = auto()
    DEADLOCK = auto()
    RESOLUTION = auto()
    DECISION_COMPLETE = auto()


# =============================================================================
# BASE PROOF CLASS
# =============================================================================

@dataclass(frozen=True)
class ProofObject:
    """
    Base class for all proof objects.
    
    All proofs share:
    - Unique proof ID
    - Proof type
    - Timestamp of generation
    - Hash of proof contents
    - Verifier signature slot
    """
    
    proof_id: str
    """Unique identifier for this proof."""
    
    proof_type: ProofType
    """Type of proof."""
    
    timestamp: str
    """ISO 8601 timestamp when proof was generated."""
    
    @property
    def proof_hash(self) -> str:
        """Compute SHA-256 hash of proof contents."""
        return hashlib.sha256(self.to_canonical_json().encode()).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "proof_id": self.proof_id,
            "proof_type": self.proof_type.name,
            "timestamp": self.timestamp,
        }
    
    def to_canonical_json(self) -> str:
        """Serialize to deterministic JSON."""
        return json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":"))


# =============================================================================
# STATE TRANSITION PROOF
# =============================================================================

@dataclass(frozen=True)
class StateTransitionProof(ProofObject):
    """
    Proves that a state transition was valid.
    
    Contains:
    - Previous state hash
    - New state hash
    - Transition function identifier
    - Input that caused transition
    - Proof that transition follows rules
    """
    
    previous_state_hash: str
    """SHA-256 hash of state before transition."""
    
    new_state_hash: str
    """SHA-256 hash of state after transition."""
    
    transition_function: str
    """Identifier of function that performed transition."""
    
    transition_input_hash: str
    """Hash of input that triggered transition."""
    
    transition_rules_satisfied: Tuple[str, ...]
    """List of rule IDs that were checked and satisfied."""
    
    def to_dict(self) -> Dict[str, Any]:
        base = super().to_dict()
        base.update({
            "previous_state_hash": self.previous_state_hash,
            "new_state_hash": self.new_state_hash,
            "transition_function": self.transition_function,
            "transition_input_hash": self.transition_input_hash,
            "transition_rules_satisfied": list(self.transition_rules_satisfied),
        })
        return base
    
    def verify_chain(self, expected_previous: str) -> ProofStatus:
        """Verify this transition follows expected previous state."""
        if self.previous_state_hash == expected_previous:
            return ProofStatus.VALID
        return ProofStatus.INVALID


# =============================================================================
# INVARIANT PROOFS
# =============================================================================

@dataclass(frozen=True)
class InvariantHoldProof(ProofObject):
    """
    Proves that an invariant was checked and held.
    
    Generated when invariant check passes.
    """
    
    invariant_id: str
    """ID of invariant that was checked."""
    
    invariant_class: str
    """Class of invariant (DETERMINISM, AUDITABILITY, etc.)."""
    
    context_hash: str
    """Hash of context used for verification."""
    
    check_duration_ms: float
    """How long the check took in milliseconds."""
    
    def to_dict(self) -> Dict[str, Any]:
        base = super().to_dict()
        base.update({
            "invariant_id": self.invariant_id,
            "invariant_class": self.invariant_class,
            "context_hash": self.context_hash,
            "check_duration_ms": self.check_duration_ms,
            "result": "HOLD",
        })
        return base


@dataclass(frozen=True)
class InvariantViolationProof(ProofObject):
    """
    Proves that an invariant was violated.
    
    Generated when invariant check fails.
    This is a legal-grade artifact.
    """
    
    invariant_id: str
    """ID of invariant that was violated."""
    
    invariant_class: str
    """Class of invariant (DETERMINISM, AUDITABILITY, etc.)."""
    
    failure_class: str
    """HARD_FAILURE, SOFT_FAILURE, OBSERVABLE_FAILURE, or UNACCEPTABLE_FAILURE."""
    
    description: str
    """Human-readable description of violation."""
    
    expected: str
    """What should have happened."""
    
    actual: str
    """What actually happened."""
    
    evidence_hash: str
    """Hash of full evidence (stored separately)."""
    
    context_hash: str
    """Hash of context used for verification."""
    
    remediation: str
    """Recommended action to address violation."""
    
    def to_dict(self) -> Dict[str, Any]:
        base = super().to_dict()
        base.update({
            "invariant_id": self.invariant_id,
            "invariant_class": self.invariant_class,
            "failure_class": self.failure_class,
            "description": self.description,
            "expected": self.expected,
            "actual": self.actual,
            "evidence_hash": self.evidence_hash,
            "context_hash": self.context_hash,
            "remediation": self.remediation,
            "result": "VIOLATION",
        })
        return base


# =============================================================================
# AUDIT CHAIN PROOF
# =============================================================================

@dataclass(frozen=True)
class AuditChainProof(ProofObject):
    """
    Proves integrity of an audit chain.
    
    Contains:
    - First entry hash
    - Last entry hash
    - Total entries
    - Chain verification result
    """
    
    chain_id: str
    """Identifier for this audit chain."""
    
    first_entry_hash: str
    """Hash of first entry in chain."""
    
    last_entry_hash: str
    """Hash of last entry in chain."""
    
    total_entries: int
    """Number of entries in chain."""
    
    computed_root_hash: str
    """Merkle root or sequential hash of entire chain."""
    
    stored_root_hash: str
    """Previously stored root hash to compare against."""
    
    entries_verified: int
    """Number of entries that were verified."""
    
    chain_unbroken: bool
    """Whether the hash chain is unbroken."""
    
    def to_dict(self) -> Dict[str, Any]:
        base = super().to_dict()
        base.update({
            "chain_id": self.chain_id,
            "first_entry_hash": self.first_entry_hash,
            "last_entry_hash": self.last_entry_hash,
            "total_entries": self.total_entries,
            "computed_root_hash": self.computed_root_hash,
            "stored_root_hash": self.stored_root_hash,
            "entries_verified": self.entries_verified,
            "chain_unbroken": self.chain_unbroken,
        })
        return base
    
    def get_status(self) -> ProofStatus:
        """Get verification status of this chain."""
        if not self.chain_unbroken:
            return ProofStatus.TAMPERED
        if self.computed_root_hash != self.stored_root_hash:
            return ProofStatus.TAMPERED
        if self.entries_verified != self.total_entries:
            return ProofStatus.INCONCLUSIVE
        return ProofStatus.VALID


# =============================================================================
# REPLAY PROOFS
# =============================================================================

@dataclass(frozen=True)
class ReplayProof(ProofObject):
    """
    Proves that a decision replay was performed.
    
    Can prove either:
    - REPLAY_MATCH: Replay produced identical output
    - REPLAY_DIVERGENCE: Replay produced different output
    """
    
    decision_id: str
    """ID of decision being replayed."""
    
    original_input_hash: str
    """Hash of original input."""
    
    original_output_hash: str
    """Hash of original output."""
    
    replay_input_hash: str
    """Hash of input used for replay."""
    
    replay_output_hash: str
    """Hash of replay output."""
    
    original_audit_hash: str
    """Audit hash from original decision."""
    
    replay_audit_hash: str
    """Audit hash from replay."""
    
    inputs_match: bool
    """Whether inputs were identical."""
    
    outputs_match: bool
    """Whether outputs were identical."""
    
    audit_hashes_match: bool
    """Whether audit hashes match."""
    
    divergence_point: Optional[str] = None
    """If diverged, which step diverged first."""
    
    def to_dict(self) -> Dict[str, Any]:
        base = super().to_dict()
        base.update({
            "decision_id": self.decision_id,
            "original_input_hash": self.original_input_hash,
            "original_output_hash": self.original_output_hash,
            "replay_input_hash": self.replay_input_hash,
            "replay_output_hash": self.replay_output_hash,
            "original_audit_hash": self.original_audit_hash,
            "replay_audit_hash": self.replay_audit_hash,
            "inputs_match": self.inputs_match,
            "outputs_match": self.outputs_match,
            "audit_hashes_match": self.audit_hashes_match,
            "divergence_point": self.divergence_point,
        })
        return base
    
    def get_status(self) -> ProofStatus:
        """Get status of replay verification."""
        if not self.inputs_match:
            return ProofStatus.INCONCLUSIVE  # Can't compare if inputs differ
        if self.outputs_match and self.audit_hashes_match:
            return ProofStatus.VALID
        return ProofStatus.INVALID


# =============================================================================
# DEADLOCK PROOF
# =============================================================================

@dataclass(frozen=True)
class DeadlockProof(ProofObject):
    """
    Formal proof that a deadlock condition exists.
    
    This proof is machine-verifiable and contains all information
    needed to independently confirm the deadlock.
    
    DEADLOCK TYPES:
    - CYCLIC_DEPENDENCY: A → B → C → A
    - FIXED_POINT: System reaches same state repeatedly
    - CONSTRAINT_CONTRADICTION: Constraints are mutually exclusive
    - PRIORITY_LOCK: Equal priorities create tie
    - MUTUAL_EXCLUSION: Resources claimed exclusively
    """
    
    deadlock_id: str
    """Unique identifier for this deadlock."""
    
    deadlock_type: str
    """Type of deadlock (CYCLIC_DEPENDENCY, FIXED_POINT, etc.)."""
    
    entities_involved: Tuple[str, ...]
    """IDs of entities involved in deadlock."""
    
    # For CYCLIC_DEPENDENCY
    cycle_path: Optional[Tuple[str, ...]] = None
    """If cyclic, the path of the cycle."""
    
    # For FIXED_POINT
    fixed_point_states: Optional[Tuple[str, ...]] = None
    """If fixed point, hashes of repeating states."""
    
    iteration_count: Optional[int] = None
    """Number of iterations observed."""
    
    # For CONSTRAINT_CONTRADICTION
    contradicting_constraints: Optional[Tuple[str, ...]] = None
    """If contradiction, the constraint IDs."""
    
    contradiction_proof: Optional[str] = None
    """Logical proof of contradiction."""
    
    # For PRIORITY_LOCK
    tied_priorities: Optional[Dict[str, float]] = None
    """If tie, the tied priority values."""
    
    # General
    resolution_attempts: int = 0
    """How many resolution attempts were made."""
    
    max_attempts: int = 10
    """Maximum attempts before declaring deadlock."""
    
    def to_dict(self) -> Dict[str, Any]:
        base = super().to_dict()
        base.update({
            "deadlock_id": self.deadlock_id,
            "deadlock_type": self.deadlock_type,
            "entities_involved": list(self.entities_involved),
            "resolution_attempts": self.resolution_attempts,
            "max_attempts": self.max_attempts,
        })
        
        if self.cycle_path:
            base["cycle_path"] = list(self.cycle_path)
        if self.fixed_point_states:
            base["fixed_point_states"] = list(self.fixed_point_states)
        if self.iteration_count is not None:
            base["iteration_count"] = self.iteration_count
        if self.contradicting_constraints:
            base["contradicting_constraints"] = list(self.contradicting_constraints)
        if self.contradiction_proof:
            base["contradiction_proof"] = self.contradiction_proof
        if self.tied_priorities:
            base["tied_priorities"] = self.tied_priorities
            
        return base
    
    def verify(self) -> ProofStatus:
        """Verify this deadlock proof is valid."""
        # Check that proof type matches evidence
        if self.deadlock_type == "CYCLIC_DEPENDENCY":
            if not self.cycle_path or len(self.cycle_path) < 2:
                return ProofStatus.INVALID
            # Verify cycle closes
            if self.cycle_path[0] != self.cycle_path[-1]:
                # Cycle doesn't close, check if first entity appears later
                if self.cycle_path[0] not in self.cycle_path[1:]:
                    return ProofStatus.INVALID
                    
        elif self.deadlock_type == "FIXED_POINT":
            if not self.fixed_point_states or len(self.fixed_point_states) < 2:
                return ProofStatus.INVALID
            # Verify states repeat
            if len(set(self.fixed_point_states)) == len(self.fixed_point_states):
                return ProofStatus.INVALID  # No repeats
                
        elif self.deadlock_type == "CONSTRAINT_CONTRADICTION":
            if not self.contradicting_constraints or len(self.contradicting_constraints) < 2:
                return ProofStatus.INVALID
                
        elif self.deadlock_type == "PRIORITY_LOCK":
            if not self.tied_priorities or len(self.tied_priorities) < 2:
                return ProofStatus.INVALID
            # Verify priorities are actually tied
            values = list(self.tied_priorities.values())
            if len(set(values)) > 1:
                return ProofStatus.INVALID  # Not tied
        
        return ProofStatus.VALID


# =============================================================================
# RESOLUTION PROOF
# =============================================================================

@dataclass(frozen=True)
class ResolutionProof(ProofObject):
    """
    Proof that a resolution was correctly computed.
    
    Contains all information needed to verify the resolution
    was the correct choice given the inputs.
    """
    
    resolution_id: str
    """ID of the resolution."""
    
    conflict_id: str
    """ID of conflict being resolved."""
    
    strategy_used: str
    """Resolution strategy applied."""
    
    candidates: Tuple[str, ...]
    """Entity IDs that were candidates."""
    
    candidate_scores: Dict[str, float]
    """Final scores for each candidate."""
    
    winner: str
    """ID of winning entity."""
    
    winning_score: float
    """Score of winner."""
    
    margin: float
    """Score difference from second place."""
    
    tiebreaker_used: bool
    """Whether a tiebreaker was needed."""
    
    tiebreaker_method: Optional[str] = None
    """If tiebreaker used, which method."""
    
    confidence: float = 0.0
    """Confidence in resolution (0.0-1.0)."""
    
    def to_dict(self) -> Dict[str, Any]:
        base = super().to_dict()
        base.update({
            "resolution_id": self.resolution_id,
            "conflict_id": self.conflict_id,
            "strategy_used": self.strategy_used,
            "candidates": list(self.candidates),
            "candidate_scores": self.candidate_scores,
            "winner": self.winner,
            "winning_score": self.winning_score,
            "margin": self.margin,
            "tiebreaker_used": self.tiebreaker_used,
            "tiebreaker_method": self.tiebreaker_method,
            "confidence": self.confidence,
        })
        return base
    
    def verify(self) -> ProofStatus:
        """Verify resolution proof is internally consistent."""
        # Winner must be in candidates
        if self.winner not in self.candidates:
            return ProofStatus.INVALID
        
        # Winner must have highest score (unless tiebreaker)
        if self.winner in self.candidate_scores:
            winner_score = self.candidate_scores[self.winner]
            for entity, score in self.candidate_scores.items():
                if entity != self.winner and score > winner_score:
                    if not self.tiebreaker_used:
                        return ProofStatus.INVALID
        
        return ProofStatus.VALID


# =============================================================================
# DECISION PROOF (COMPLETE BUNDLE)
# =============================================================================

@dataclass(frozen=True)
class DecisionProof(ProofObject):
    """
    Complete proof bundle for a decision.
    
    This is the master proof that ties together all sub-proofs
    for a single decision. It is the artifact used for audit,
    litigation, and regulatory compliance.
    """
    
    decision_id: str
    """ID of the decision."""
    
    input_hash: str
    """Hash of DecisionInput."""
    
    output_hash: str
    """Hash of DecisionOutput."""
    
    audit_hash: str
    """Hash of complete audit trail."""
    
    # Sub-proofs (stored by hash, full proofs stored separately)
    state_transition_proof_hashes: Tuple[str, ...]
    """Hashes of all state transition proofs."""
    
    invariant_proofs_checked: int
    """Number of invariants checked."""
    
    invariant_proofs_held: int
    """Number of invariants that held."""
    
    invariant_violations: Tuple[str, ...]
    """IDs of any violated invariants."""
    
    conflict_detection_proof_hash: Optional[str] = None
    """Hash of conflict detection proof."""
    
    resolution_proof_hash: Optional[str] = None
    """Hash of resolution proof."""
    
    deadlock_proof_hash: Optional[str] = None
    """Hash of deadlock proof (if deadlock occurred)."""
    
    escalation_proof_hash: Optional[str] = None
    """Hash of escalation proof (if escalated)."""
    
    # Metadata
    engine_version: str = "2.0.0"
    """Version of governance system that produced this proof."""
    
    config_hash: str = ""
    """Hash of configuration used."""
    
    total_duration_ms: float = 0.0
    """Total time to produce decision in milliseconds."""
    
    def to_dict(self) -> Dict[str, Any]:
        base = super().to_dict()
        base.update({
            "decision_id": self.decision_id,
            "input_hash": self.input_hash,
            "output_hash": self.output_hash,
            "audit_hash": self.audit_hash,
            "state_transition_proof_hashes": list(self.state_transition_proof_hashes),
            "invariant_proofs_checked": self.invariant_proofs_checked,
            "invariant_proofs_held": self.invariant_proofs_held,
            "invariant_violations": list(self.invariant_violations),
            "conflict_detection_proof_hash": self.conflict_detection_proof_hash,
            "resolution_proof_hash": self.resolution_proof_hash,
            "deadlock_proof_hash": self.deadlock_proof_hash,
            "escalation_proof_hash": self.escalation_proof_hash,
            "engine_version": self.engine_version,
            "config_hash": self.config_hash,
            "total_duration_ms": self.total_duration_ms,
        })
        return base
    
    def is_clean(self) -> bool:
        """Check if decision completed without violations."""
        return len(self.invariant_violations) == 0
    
    def get_status(self) -> ProofStatus:
        """Get overall status of decision."""
        if len(self.invariant_violations) > 0:
            return ProofStatus.INVALID
        if self.invariant_proofs_held != self.invariant_proofs_checked:
            return ProofStatus.INCONCLUSIVE
        return ProofStatus.VALID


# =============================================================================
# TAMPER DETECTION PROOF
# =============================================================================

@dataclass(frozen=True)
class TamperDetectionProof(ProofObject):
    """
    Proof that tampering was detected.
    
    Generated when hash verification fails, indicating
    data was modified after recording.
    """
    
    target_type: str
    """What was tampered with (decision, audit, config, etc.)."""
    
    target_id: str
    """ID of tampered object."""
    
    stored_hash: str
    """Hash that was stored originally."""
    
    computed_hash: str
    """Hash computed now."""
    
    detection_method: str
    """How tampering was detected."""
    
    affected_fields: Tuple[str, ...] = ()
    """If known, which fields were affected."""
    
    severity: str = "CRITICAL"
    """Severity of tampering."""
    
    def to_dict(self) -> Dict[str, Any]:
        base = super().to_dict()
        base.update({
            "target_type": self.target_type,
            "target_id": self.target_id,
            "stored_hash": self.stored_hash,
            "computed_hash": self.computed_hash,
            "detection_method": self.detection_method,
            "affected_fields": list(self.affected_fields),
            "severity": self.severity,
        })
        return base


# =============================================================================
# PROOF FACTORIES
# =============================================================================

def create_state_transition_proof(
    previous_state_hash: str,
    new_state_hash: str,
    transition_function: str,
    transition_input_hash: str,
    rules_satisfied: List[str],
) -> StateTransitionProof:
    """Create a state transition proof."""
    import uuid
    return StateTransitionProof(
        proof_id=f"STP-{uuid.uuid4().hex[:12]}",
        proof_type=ProofType.STATE_TRANSITION,
        timestamp=datetime.utcnow().isoformat() + "Z",
        previous_state_hash=previous_state_hash,
        new_state_hash=new_state_hash,
        transition_function=transition_function,
        transition_input_hash=transition_input_hash,
        transition_rules_satisfied=tuple(rules_satisfied),
    )


def create_invariant_hold_proof(
    invariant_id: str,
    invariant_class: str,
    context_hash: str,
    duration_ms: float,
) -> InvariantHoldProof:
    """Create proof that invariant held."""
    import uuid
    return InvariantHoldProof(
        proof_id=f"IHP-{uuid.uuid4().hex[:12]}",
        proof_type=ProofType.INVARIANT_HOLD,
        timestamp=datetime.utcnow().isoformat() + "Z",
        invariant_id=invariant_id,
        invariant_class=invariant_class,
        context_hash=context_hash,
        check_duration_ms=duration_ms,
    )


def create_invariant_violation_proof(
    invariant_id: str,
    invariant_class: str,
    failure_class: str,
    description: str,
    expected: str,
    actual: str,
    evidence: Dict[str, Any],
    context: Dict[str, Any],
    remediation: str,
) -> InvariantViolationProof:
    """Create proof that invariant was violated."""
    import uuid
    evidence_json = json.dumps(evidence, sort_keys=True, separators=(",", ":"))
    context_json = json.dumps(context, sort_keys=True, separators=(",", ":"))
    
    return InvariantViolationProof(
        proof_id=f"IVP-{uuid.uuid4().hex[:12]}",
        proof_type=ProofType.INVARIANT_VIOLATION,
        timestamp=datetime.utcnow().isoformat() + "Z",
        invariant_id=invariant_id,
        invariant_class=invariant_class,
        failure_class=failure_class,
        description=description,
        expected=expected,
        actual=actual,
        evidence_hash=hashlib.sha256(evidence_json.encode()).hexdigest(),
        context_hash=hashlib.sha256(context_json.encode()).hexdigest(),
        remediation=remediation,
    )


def create_replay_proof(
    decision_id: str,
    original_input_hash: str,
    original_output_hash: str,
    original_audit_hash: str,
    replay_input_hash: str,
    replay_output_hash: str,
    replay_audit_hash: str,
    divergence_point: Optional[str] = None,
) -> ReplayProof:
    """Create a replay verification proof."""
    import uuid
    
    inputs_match = original_input_hash == replay_input_hash
    outputs_match = original_output_hash == replay_output_hash
    audit_match = original_audit_hash == replay_audit_hash
    
    proof_type = ProofType.REPLAY_MATCH if (outputs_match and audit_match) else ProofType.REPLAY_DIVERGENCE
    
    return ReplayProof(
        proof_id=f"RPP-{uuid.uuid4().hex[:12]}",
        proof_type=proof_type,
        timestamp=datetime.utcnow().isoformat() + "Z",
        decision_id=decision_id,
        original_input_hash=original_input_hash,
        original_output_hash=original_output_hash,
        replay_input_hash=replay_input_hash,
        replay_output_hash=replay_output_hash,
        original_audit_hash=original_audit_hash,
        replay_audit_hash=replay_audit_hash,
        inputs_match=inputs_match,
        outputs_match=outputs_match,
        audit_hashes_match=audit_match,
        divergence_point=divergence_point,
    )


def create_deadlock_proof(
    deadlock_id: str,
    deadlock_type: str,
    entities: List[str],
    resolution_attempts: int,
    max_attempts: int = 10,
    cycle_path: Optional[List[str]] = None,
    fixed_point_states: Optional[List[str]] = None,
    contradicting_constraints: Optional[List[str]] = None,
    tied_priorities: Optional[Dict[str, float]] = None,
) -> DeadlockProof:
    """Create a deadlock proof."""
    import uuid
    return DeadlockProof(
        proof_id=f"DLP-{uuid.uuid4().hex[:12]}",
        proof_type=ProofType.DEADLOCK,
        timestamp=datetime.utcnow().isoformat() + "Z",
        deadlock_id=deadlock_id,
        deadlock_type=deadlock_type,
        entities_involved=tuple(entities),
        resolution_attempts=resolution_attempts,
        max_attempts=max_attempts,
        cycle_path=tuple(cycle_path) if cycle_path else None,
        fixed_point_states=tuple(fixed_point_states) if fixed_point_states else None,
        contradicting_constraints=tuple(contradicting_constraints) if contradicting_constraints else None,
        tied_priorities=tied_priorities,
    )


def create_tamper_detection_proof(
    target_type: str,
    target_id: str,
    stored_hash: str,
    computed_hash: str,
    detection_method: str,
    affected_fields: Optional[List[str]] = None,
) -> TamperDetectionProof:
    """Create a tamper detection proof."""
    import uuid
    return TamperDetectionProof(
        proof_id=f"TDP-{uuid.uuid4().hex[:12]}",
        proof_type=ProofType.TAMPER_DETECTION,
        timestamp=datetime.utcnow().isoformat() + "Z",
        target_type=target_type,
        target_id=target_id,
        stored_hash=stored_hash,
        computed_hash=computed_hash,
        detection_method=detection_method,
        affected_fields=tuple(affected_fields) if affected_fields else (),
        severity="CRITICAL",
    )


def create_decision_proof(
    decision_id: str,
    input_hash: str,
    output_hash: str,
    audit_hash: str,
    state_transition_hashes: List[str],
    invariants_checked: int,
    invariants_held: int,
    violations: List[str],
    config_hash: str,
    duration_ms: float,
    conflict_proof_hash: Optional[str] = None,
    resolution_proof_hash: Optional[str] = None,
    deadlock_proof_hash: Optional[str] = None,
    escalation_proof_hash: Optional[str] = None,
) -> DecisionProof:
    """Create a complete decision proof bundle."""
    import uuid
    return DecisionProof(
        proof_id=f"DCP-{uuid.uuid4().hex[:12]}",
        proof_type=ProofType.DECISION_COMPLETE,
        timestamp=datetime.utcnow().isoformat() + "Z",
        decision_id=decision_id,
        input_hash=input_hash,
        output_hash=output_hash,
        audit_hash=audit_hash,
        state_transition_proof_hashes=tuple(state_transition_hashes),
        invariant_proofs_checked=invariants_checked,
        invariant_proofs_held=invariants_held,
        invariant_violations=tuple(violations),
        conflict_detection_proof_hash=conflict_proof_hash,
        resolution_proof_hash=resolution_proof_hash,
        deadlock_proof_hash=deadlock_proof_hash,
        escalation_proof_hash=escalation_proof_hash,
        config_hash=config_hash,
        total_duration_ms=duration_ms,
    )
