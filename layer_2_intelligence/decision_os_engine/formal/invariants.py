"""
DecisionOS Formal Invariants
============================

This module defines the provable invariants that DecisionOS guarantees.
These are NOT suggestions. They are machine-checkable contracts that,
if violated, constitute a system failure.

INVARIANT CLASSES:
    1. DETERMINISM - Identical inputs always produce identical outputs
    2. AUDITABILITY - Every decision must be reconstructable
    3. NON_RETROACTIVITY - Past decisions may never be modified
    4. ESCALATION_INTEGRITY - Authority transfer must be explicit and logged
    5. LEARNING_CONSTRAINTS - Learning may never auto-mutate production logic
    6. CONFLICT_COMPLETENESS - Conflicts must never be silently ignored
    7. DEADLOCK_VISIBILITY - Deadlocks must be provable when they exist
    8. HUMAN_BOUNDARY - Humans may approve changes, not rewrite outcomes

FAILURE CLASSIFICATION:
    - HARD_FAILURE: System MUST halt. No recovery. Requires investigation.
    - SOFT_FAILURE: System MAY defer. Explicit escalation required.
    - OBSERVABLE_FAILURE: System continues but MUST flag and log.
    - UNACCEPTABLE_FAILURE: Design bug. Should be impossible. If seen, halt.

Author: DecisionOS Formal Methods Team
Version: 1.0.0
"""

from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import (
    Any,
    Callable,
    Dict,
    FrozenSet,
    Generic,
    List,
    Optional,
    Set,
    Tuple,
    TypeVar,
)


# =============================================================================
# FAILURE CLASSIFICATION
# =============================================================================

class FailureClass(Enum):
    """
    Classification of invariant violations.
    
    Each invariant violation MUST map to exactly one failure class.
    There is no "unknown" or "other" category by design.
    """
    
    HARD_FAILURE = auto()
    """
    System MUST halt immediately.
    - No further decisions allowed
    - Full audit dump required
    - Human investigation mandatory
    - Examples: Determinism violation, audit hash mismatch
    """
    
    SOFT_FAILURE = auto()
    """
    System MAY defer to escalation.
    - Current decision blocked
    - Escalation path required
    - System may continue with other decisions
    - Examples: Deadlock detected, conflict unresolvable
    """
    
    OBSERVABLE_FAILURE = auto()
    """
    System continues but MUST flag.
    - Decision proceeds with warning
    - Audit trail marked
    - Monitoring alert required
    - Examples: Low confidence resolution, learning suggestion rejected
    """
    
    UNACCEPTABLE_FAILURE = auto()
    """
    Design bug - should be impossible.
    - Indicates logic error in DecisionOS itself
    - System MUST halt
    - Requires code fix, not operational response
    - Examples: Enum exhaustion, type invariant violation
    """


# =============================================================================
# INVARIANT BASE CLASS
# =============================================================================

@dataclass(frozen=True)
class InvariantViolation:
    """
    Proof that an invariant was violated.
    
    This is a legal-grade artifact. It contains all information needed
    to reproduce, verify, and explain the violation.
    """
    
    invariant_id: str
    """Unique identifier for the invariant that was violated."""
    
    invariant_class: str
    """Category: DETERMINISM, AUDITABILITY, etc."""
    
    failure_class: FailureClass
    """How severe is this violation."""
    
    timestamp: str
    """ISO 8601 timestamp of detection."""
    
    description: str
    """Human-readable explanation of what went wrong."""
    
    evidence: Dict[str, Any]
    """
    Machine-readable proof of violation.
    Must contain sufficient information to reproduce.
    """
    
    expected: Any
    """What should have happened."""
    
    actual: Any
    """What actually happened."""
    
    context: Dict[str, Any] = field(default_factory=dict)
    """Additional context for investigation."""
    
    remediation: str = ""
    """Recommended action to address violation."""
    
    def to_canonical_json(self) -> str:
        """Serialize to deterministic JSON for hashing."""
        data = {
            "invariant_id": self.invariant_id,
            "invariant_class": self.invariant_class,
            "failure_class": self.failure_class.name,
            "timestamp": self.timestamp,
            "description": self.description,
            "evidence": self.evidence,
            "expected": str(self.expected),
            "actual": str(self.actual),
            "context": self.context,
            "remediation": self.remediation,
        }
        return json.dumps(data, sort_keys=True, separators=(",", ":"))
    
    def compute_hash(self) -> str:
        """Compute SHA-256 hash of violation for integrity."""
        return hashlib.sha256(self.to_canonical_json().encode()).hexdigest()


class Invariant(ABC):
    """
    Abstract base class for all system invariants.
    
    Every invariant MUST:
    - Have a unique identifier
    - Belong to an invariant class
    - Map to a failure class when violated
    - Be machine-checkable
    - Produce a proof object when violated
    """
    
    @property
    @abstractmethod
    def invariant_id(self) -> str:
        """Unique identifier for this invariant."""
        pass
    
    @property
    @abstractmethod
    def invariant_class(self) -> str:
        """Category this invariant belongs to."""
        pass
    
    @property
    @abstractmethod
    def failure_class(self) -> FailureClass:
        """Failure classification when violated."""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Human-readable description of what this invariant guarantees."""
        pass
    
    @abstractmethod
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Check if invariant holds.
        
        Args:
            context: All data needed to verify invariant
            
        Returns:
            None if invariant holds, InvariantViolation if violated
        """
        pass
    
    def _create_violation(
        self,
        description: str,
        evidence: Dict[str, Any],
        expected: Any,
        actual: Any,
        context: Dict[str, Any] = None,
        remediation: str = "",
    ) -> InvariantViolation:
        """Helper to create violation proof objects."""
        return InvariantViolation(
            invariant_id=self.invariant_id,
            invariant_class=self.invariant_class,
            failure_class=self.failure_class,
            timestamp=datetime.utcnow().isoformat() + "Z",
            description=description,
            evidence=evidence,
            expected=expected,
            actual=actual,
            context=context or {},
            remediation=remediation,
        )


# =============================================================================
# INVARIANT CLASS 1: DETERMINISM
# =============================================================================

class DeterminismInvariant(Invariant):
    """
    GUARANTEE: Identical inputs ALWAYS produce identical outputs.
    
    This is the foundational invariant. If violated, the system cannot
    be trusted for audit, replay, or legal defense.
    
    CHECKS:
    - Same DecisionInput → Same DecisionOutput
    - Same random seed → Same internal state transitions
    - Replay produces bit-identical results
    
    FAILURE CLASS: HARD_FAILURE
    - System MUST halt
    - All decisions since last known-good state are suspect
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-DET-001"
    
    @property
    def invariant_class(self) -> str:
        return "DETERMINISM"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Identical inputs must always produce identical outputs"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Verify determinism by comparing two executions with same input.
        
        Expected context:
        - input_hash: Hash of the input
        - output_hash_1: Hash of first execution output
        - output_hash_2: Hash of second execution output
        """
        input_hash = context.get("input_hash")
        output_hash_1 = context.get("output_hash_1")
        output_hash_2 = context.get("output_hash_2")
        
        if output_hash_1 != output_hash_2:
            return self._create_violation(
                description=(
                    f"Non-deterministic behavior detected: same input "
                    f"(hash={input_hash}) produced different outputs"
                ),
                evidence={
                    "input_hash": input_hash,
                    "output_hash_1": output_hash_1,
                    "output_hash_2": output_hash_2,
                    "divergence_detected": True,
                },
                expected=f"output_hash_1 == output_hash_2",
                actual=f"{output_hash_1} != {output_hash_2}",
                remediation=(
                    "HALT SYSTEM. Investigate source of non-determinism. "
                    "Check for: hidden random state, external I/O, time-dependent logic, "
                    "unordered data structures."
                ),
            )
        return None


class ReplayDeterminismInvariant(Invariant):
    """
    GUARANTEE: Replaying a decision with recorded inputs produces
    bit-identical output.
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-DET-002"
    
    @property
    def invariant_class(self) -> str:
        return "DETERMINISM"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Replay with recorded inputs must produce identical output hash"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - original_audit_hash: Hash from original decision
        - replay_audit_hash: Hash from replay execution
        - decision_id: ID of decision being replayed
        """
        original = context.get("original_audit_hash")
        replay = context.get("replay_audit_hash")
        decision_id = context.get("decision_id")
        
        if original != replay:
            return self._create_violation(
                description=f"Replay divergence for decision {decision_id}",
                evidence={
                    "decision_id": decision_id,
                    "original_hash": original,
                    "replay_hash": replay,
                },
                expected=f"original_hash == replay_hash",
                actual=f"{original} != {replay}",
                remediation=(
                    "HALT SYSTEM. Decision history may be corrupted. "
                    "Compare original and replay audit trails step by step."
                ),
            )
        return None


# =============================================================================
# INVARIANT CLASS 2: AUDITABILITY
# =============================================================================

class AuditCompletenessInvariant(Invariant):
    """
    GUARANTEE: Every decision has a complete, verifiable audit trail.
    
    CHECKS:
    - Audit trail exists for every decision
    - All steps in pipeline are recorded
    - Hash chain is unbroken
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-AUD-001"
    
    @property
    def invariant_class(self) -> str:
        return "AUDITABILITY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Every decision must have a complete audit trail with valid hash chain"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - decision_id: ID of decision to verify
        - audit_trail: The audit trail object
        - expected_steps: List of required pipeline steps
        - computed_hash: Hash computed from audit trail
        - recorded_hash: Hash stored with decision
        """
        decision_id = context.get("decision_id")
        audit_trail = context.get("audit_trail", {})
        expected_steps = context.get("expected_steps", [])
        computed_hash = context.get("computed_hash")
        recorded_hash = context.get("recorded_hash")
        
        # Check all steps present
        actual_steps = [step.get("name") for step in audit_trail.get("steps", [])]
        missing_steps = set(expected_steps) - set(actual_steps)
        
        if missing_steps:
            return self._create_violation(
                description=f"Audit trail incomplete for decision {decision_id}",
                evidence={
                    "decision_id": decision_id,
                    "expected_steps": expected_steps,
                    "actual_steps": actual_steps,
                    "missing_steps": list(missing_steps),
                },
                expected=f"All steps present: {expected_steps}",
                actual=f"Missing: {missing_steps}",
                remediation=(
                    "HALT SYSTEM. Audit trail corruption detected. "
                    "Decision cannot be verified or replayed."
                ),
            )
        
        # Check hash integrity
        if computed_hash != recorded_hash:
            return self._create_violation(
                description=f"Audit hash mismatch for decision {decision_id}",
                evidence={
                    "decision_id": decision_id,
                    "computed_hash": computed_hash,
                    "recorded_hash": recorded_hash,
                },
                expected=f"computed_hash == recorded_hash",
                actual=f"{computed_hash} != {recorded_hash}",
                remediation=(
                    "HALT SYSTEM. Possible tampering detected. "
                    "Audit trail may have been modified."
                ),
            )
        
        return None


class AuditReconstructionInvariant(Invariant):
    """
    GUARANTEE: Any decision can be reconstructed from its audit trail.
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-AUD-002"
    
    @property
    def invariant_class(self) -> str:
        return "AUDITABILITY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Decisions must be fully reconstructable from audit trail"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - decision_id: ID of decision
        - original_decision: The decision that was made
        - reconstructed_decision: Decision rebuilt from audit trail
        """
        decision_id = context.get("decision_id")
        original = context.get("original_decision")
        reconstructed = context.get("reconstructed_decision")
        
        if original != reconstructed:
            return self._create_violation(
                description=f"Cannot reconstruct decision {decision_id} from audit",
                evidence={
                    "decision_id": decision_id,
                    "original": original,
                    "reconstructed": reconstructed,
                },
                expected="original == reconstructed",
                actual="Decisions differ",
                remediation=(
                    "HALT SYSTEM. Audit trail does not contain sufficient "
                    "information to reconstruct decision. Data loss detected."
                ),
            )
        return None


# =============================================================================
# INVARIANT CLASS 3: NON-RETROACTIVITY
# =============================================================================

class NonRetroactivityInvariant(Invariant):
    """
    GUARANTEE: Past decisions may NEVER be modified.
    
    Once a decision is made and recorded, it is immutable.
    The only valid operation is creating a NEW decision that references
    the old one (e.g., rollback creates version N+1, not modifying version N).
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-NRO-001"
    
    @property
    def invariant_class(self) -> str:
        return "NON_RETROACTIVITY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Past decisions may never be modified; history is append-only"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - decision_id: ID being checked
        - stored_hash: Previously recorded hash
        - current_hash: Current hash of decision record
        - version: Version number of decision
        """
        decision_id = context.get("decision_id")
        stored_hash = context.get("stored_hash")
        current_hash = context.get("current_hash")
        version = context.get("version")
        
        if stored_hash != current_hash:
            return self._create_violation(
                description=f"Decision {decision_id} v{version} was modified retroactively",
                evidence={
                    "decision_id": decision_id,
                    "version": version,
                    "stored_hash": stored_hash,
                    "current_hash": current_hash,
                    "modification_detected": True,
                },
                expected="stored_hash == current_hash (immutable)",
                actual=f"Hash changed from {stored_hash} to {current_hash}",
                remediation=(
                    "CRITICAL: History tampering detected. "
                    "HALT SYSTEM. Forensic investigation required. "
                    "All decisions since this version are suspect."
                ),
            )
        return None


class VersionMonotonicityInvariant(Invariant):
    """
    GUARANTEE: Version numbers are strictly monotonically increasing.
    
    No gaps, no duplicates, no reordering.
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-NRO-002"
    
    @property
    def invariant_class(self) -> str:
        return "NON_RETROACTIVITY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Version numbers must be strictly monotonically increasing"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - versions: List of version numbers in order
        """
        versions = context.get("versions", [])
        
        for i in range(1, len(versions)):
            if versions[i] != versions[i-1] + 1:
                return self._create_violation(
                    description="Version sequence is not monotonically increasing",
                    evidence={
                        "versions": versions,
                        "gap_at_index": i,
                        "previous": versions[i-1],
                        "current": versions[i],
                    },
                    expected=f"version[{i}] == version[{i-1}] + 1",
                    actual=f"{versions[i]} != {versions[i-1]} + 1",
                    remediation=(
                        "HALT SYSTEM. Version integrity compromised. "
                        "Possible deletion or insertion of versions."
                    ),
                )
        return None


# =============================================================================
# INVARIANT CLASS 4: ESCALATION INTEGRITY
# =============================================================================

class EscalationAuthorityInvariant(Invariant):
    """
    GUARANTEE: Authority transfer during escalation is explicit and logged.
    
    When a decision is escalated:
    - The original authority must be recorded
    - The new authority must be recorded
    - The transfer must be authorized
    - The transfer must be logged in audit trail
    
    FAILURE CLASS: SOFT_FAILURE (escalation blocks, but system continues)
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-ESC-001"
    
    @property
    def invariant_class(self) -> str:
        return "ESCALATION_INTEGRITY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.SOFT_FAILURE
    
    @property
    def description(self) -> str:
        return "Authority transfer must be explicit, authorized, and logged"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - escalation_id: ID of escalation
        - original_authority: Who had authority
        - new_authority: Who is receiving authority
        - authorization_proof: Evidence of authorization
        - audit_logged: Whether transfer is in audit trail
        """
        escalation_id = context.get("escalation_id")
        original = context.get("original_authority")
        new = context.get("new_authority")
        auth_proof = context.get("authorization_proof")
        audit_logged = context.get("audit_logged", False)
        
        if not original or not new:
            return self._create_violation(
                description=f"Escalation {escalation_id} has unclear authority transfer",
                evidence={
                    "escalation_id": escalation_id,
                    "original_authority": original,
                    "new_authority": new,
                },
                expected="Both authorities explicitly specified",
                actual=f"original={original}, new={new}",
                remediation=(
                    "Block escalation. Authority must be explicit. "
                    "Cannot transfer authority to undefined entity."
                ),
            )
        
        if not auth_proof:
            return self._create_violation(
                description=f"Escalation {escalation_id} lacks authorization proof",
                evidence={
                    "escalation_id": escalation_id,
                    "original_authority": original,
                    "new_authority": new,
                    "authorization_proof": None,
                },
                expected="Authorization proof present",
                actual="No authorization proof",
                remediation=(
                    "Block escalation. Cannot transfer authority without "
                    "proof that transfer is authorized."
                ),
            )
        
        if not audit_logged:
            return self._create_violation(
                description=f"Escalation {escalation_id} not logged in audit trail",
                evidence={
                    "escalation_id": escalation_id,
                    "audit_logged": False,
                },
                expected="Escalation logged in audit trail",
                actual="Not logged",
                remediation=(
                    "Block escalation. All authority transfers must be auditable."
                ),
            )
        
        return None


class EscalationReversibilityInvariant(Invariant):
    """
    GUARANTEE: Escalation reversibility status is always explicit.
    
    Every escalation must declare whether it is reversible and under what conditions.
    
    FAILURE CLASS: OBSERVABLE_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-ESC-002"
    
    @property
    def invariant_class(self) -> str:
        return "ESCALATION_INTEGRITY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.OBSERVABLE_FAILURE
    
    @property
    def description(self) -> str:
        return "Escalation reversibility must be explicitly declared"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - escalation_id: ID of escalation
        - reversibility_status: REVERSIBLE, IRREVERSIBLE, or CONDITIONAL
        - reentry_conditions: If CONDITIONAL, what conditions
        """
        escalation_id = context.get("escalation_id")
        reversibility = context.get("reversibility_status")
        conditions = context.get("reentry_conditions")
        
        valid_statuses = {"REVERSIBLE", "IRREVERSIBLE", "CONDITIONAL"}
        
        if reversibility not in valid_statuses:
            return self._create_violation(
                description=f"Escalation {escalation_id} has invalid reversibility",
                evidence={
                    "escalation_id": escalation_id,
                    "reversibility_status": reversibility,
                    "valid_statuses": list(valid_statuses),
                },
                expected=f"reversibility in {valid_statuses}",
                actual=f"reversibility = {reversibility}",
                remediation=(
                    "Flag escalation. Reversibility must be explicit."
                ),
            )
        
        if reversibility == "CONDITIONAL" and not conditions:
            return self._create_violation(
                description=f"Escalation {escalation_id} is CONDITIONAL but has no conditions",
                evidence={
                    "escalation_id": escalation_id,
                    "reversibility_status": "CONDITIONAL",
                    "reentry_conditions": conditions,
                },
                expected="Conditions specified when CONDITIONAL",
                actual="No conditions specified",
                remediation=(
                    "Flag escalation. Conditional reversibility requires conditions."
                ),
            )
        
        return None


# =============================================================================
# INVARIANT CLASS 5: LEARNING CONSTRAINTS
# =============================================================================

class LearningNoAutoMutationInvariant(Invariant):
    """
    GUARANTEE: Learning may NEVER auto-mutate production logic.
    
    The learning system may:
    - Observe outcomes
    - Generate suggestions
    - Compute adjustments
    
    The learning system may NOT:
    - Apply changes without approval
    - Modify weights in production directly
    - Alter decision logic
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-LRN-001"
    
    @property
    def invariant_class(self) -> str:
        return "LEARNING_CONSTRAINTS"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Learning may never auto-mutate production logic without approval"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - learning_action: What learning tried to do
        - requires_approval: Whether action needs approval
        - approval_received: Whether approval was given
        - action_applied: Whether action was applied
        """
        action = context.get("learning_action")
        requires_approval = context.get("requires_approval", True)
        approval = context.get("approval_received", False)
        applied = context.get("action_applied", False)
        
        if applied and requires_approval and not approval:
            return self._create_violation(
                description="Learning action applied without required approval",
                evidence={
                    "learning_action": action,
                    "requires_approval": requires_approval,
                    "approval_received": approval,
                    "action_applied": applied,
                },
                expected="action_applied implies approval_received",
                actual="Action applied without approval",
                remediation=(
                    "CRITICAL: Learning bypassed approval gate. "
                    "HALT SYSTEM. Review all recent learning actions. "
                    "Rollback to last known-good state."
                ),
            )
        return None


class LearningSuggestionBoundsInvariant(Invariant):
    """
    GUARANTEE: Learning suggestions must stay within defined bounds.
    
    Suggested adjustments may not exceed configured limits.
    This prevents runaway learning even with malicious feedback.
    
    FAILURE CLASS: OBSERVABLE_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-LRN-002"
    
    @property
    def invariant_class(self) -> str:
        return "LEARNING_CONSTRAINTS"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.OBSERVABLE_FAILURE
    
    @property
    def description(self) -> str:
        return "Learning suggestions must stay within configured bounds"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - suggestion_type: Type of suggestion (e.g., "weight_adjustment")
        - suggested_value: The value being suggested
        - min_bound: Minimum allowed value
        - max_bound: Maximum allowed value
        """
        suggestion_type = context.get("suggestion_type")
        value = context.get("suggested_value")
        min_bound = context.get("min_bound")
        max_bound = context.get("max_bound")
        
        if value is not None and min_bound is not None and max_bound is not None:
            if value < min_bound or value > max_bound:
                return self._create_violation(
                    description=f"Learning suggestion {suggestion_type} exceeds bounds",
                    evidence={
                        "suggestion_type": suggestion_type,
                        "suggested_value": value,
                        "min_bound": min_bound,
                        "max_bound": max_bound,
                    },
                    expected=f"{min_bound} <= value <= {max_bound}",
                    actual=f"value = {value}",
                    remediation=(
                        "Reject suggestion. Cap at bounds. "
                        "Investigate why learning produced out-of-bounds suggestion."
                    ),
                )
        return None


class LearningNoHallucinationInvariant(Invariant):
    """
    GUARANTEE: Learning may only reference observed outcomes.
    
    Learning cannot invent feedback, extrapolate beyond data,
    or create synthetic training signals.
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-LRN-003"
    
    @property
    def invariant_class(self) -> str:
        return "LEARNING_CONSTRAINTS"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Learning may only use actually observed outcomes"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - outcome_id: ID of outcome being used
        - outcome_exists: Whether outcome is in outcome memory
        - outcome_hash: Hash of outcome for verification
        """
        outcome_id = context.get("outcome_id")
        exists = context.get("outcome_exists", False)
        
        if not exists:
            return self._create_violation(
                description=f"Learning referenced non-existent outcome {outcome_id}",
                evidence={
                    "outcome_id": outcome_id,
                    "outcome_exists": exists,
                },
                expected="Outcome exists in memory",
                actual="Outcome not found",
                remediation=(
                    "HALT SYSTEM. Learning attempted to use fabricated data. "
                    "Possible corruption or attack."
                ),
            )
        return None


# =============================================================================
# INVARIANT CLASS 6: CONFLICT COMPLETENESS
# =============================================================================

class ConflictNoSilentIgnoreInvariant(Invariant):
    """
    GUARANTEE: Conflicts may NEVER be silently ignored.
    
    Every detected conflict must be:
    - Resolved, OR
    - Escalated, OR
    - Explicitly deferred with reason
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-CON-001"
    
    @property
    def invariant_class(self) -> str:
        return "CONFLICT_COMPLETENESS"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Every detected conflict must be resolved, escalated, or explicitly deferred"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - conflicts_detected: List of detected conflict IDs
        - conflicts_resolved: List of resolved conflict IDs
        - conflicts_escalated: List of escalated conflict IDs
        - conflicts_deferred: List of deferred conflict IDs with reasons
        """
        detected = set(context.get("conflicts_detected", []))
        resolved = set(context.get("conflicts_resolved", []))
        escalated = set(context.get("conflicts_escalated", []))
        deferred = set(context.get("conflicts_deferred", []))
        
        handled = resolved | escalated | deferred
        unhandled = detected - handled
        
        if unhandled:
            return self._create_violation(
                description="Conflicts were silently ignored",
                evidence={
                    "detected": list(detected),
                    "resolved": list(resolved),
                    "escalated": list(escalated),
                    "deferred": list(deferred),
                    "unhandled": list(unhandled),
                },
                expected="All detected conflicts handled",
                actual=f"{len(unhandled)} conflicts unhandled: {unhandled}",
                remediation=(
                    "HALT SYSTEM. Silent conflict ignoring detected. "
                    "This is a fundamental violation of system integrity."
                ),
            )
        return None


class ConflictDeferralReasonInvariant(Invariant):
    """
    GUARANTEE: Deferred conflicts must have explicit reasons.
    
    FAILURE CLASS: OBSERVABLE_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-CON-002"
    
    @property
    def invariant_class(self) -> str:
        return "CONFLICT_COMPLETENESS"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.OBSERVABLE_FAILURE
    
    @property
    def description(self) -> str:
        return "Deferred conflicts must have explicit deferral reasons"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - conflict_id: ID of deferred conflict
        - deferral_reason: Reason for deferral
        """
        conflict_id = context.get("conflict_id")
        reason = context.get("deferral_reason")
        
        if not reason or reason.strip() == "":
            return self._create_violation(
                description=f"Conflict {conflict_id} deferred without reason",
                evidence={
                    "conflict_id": conflict_id,
                    "deferral_reason": reason,
                },
                expected="Non-empty deferral reason",
                actual=f"reason = '{reason}'",
                remediation=(
                    "Flag for review. Deferrals must be justified."
                ),
            )
        return None


# =============================================================================
# INVARIANT CLASS 7: DEADLOCK VISIBILITY
# =============================================================================

class DeadlockProvabilityInvariant(Invariant):
    """
    GUARANTEE: When a deadlock exists, it MUST be provable.
    
    The system cannot claim deadlock without proof.
    Proof must be machine-verifiable.
    
    FAILURE CLASS: SOFT_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-DLK-001"
    
    @property
    def invariant_class(self) -> str:
        return "DEADLOCK_VISIBILITY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.SOFT_FAILURE
    
    @property
    def description(self) -> str:
        return "Deadlock claims must have verifiable proofs"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - deadlock_id: ID of claimed deadlock
        - deadlock_claimed: Whether deadlock was claimed
        - proof_provided: Whether proof was provided
        - proof_verifiable: Whether proof can be verified
        """
        deadlock_id = context.get("deadlock_id")
        claimed = context.get("deadlock_claimed", False)
        proof_provided = context.get("proof_provided", False)
        proof_verifiable = context.get("proof_verifiable", False)
        
        if claimed and not proof_provided:
            return self._create_violation(
                description=f"Deadlock {deadlock_id} claimed without proof",
                evidence={
                    "deadlock_id": deadlock_id,
                    "deadlock_claimed": claimed,
                    "proof_provided": proof_provided,
                },
                expected="Proof provided when deadlock claimed",
                actual="No proof provided",
                remediation=(
                    "Block deadlock claim. Cannot escalate without proof."
                ),
            )
        
        if claimed and proof_provided and not proof_verifiable:
            return self._create_violation(
                description=f"Deadlock {deadlock_id} proof is not verifiable",
                evidence={
                    "deadlock_id": deadlock_id,
                    "proof_provided": proof_provided,
                    "proof_verifiable": proof_verifiable,
                },
                expected="Proof is machine-verifiable",
                actual="Proof cannot be verified",
                remediation=(
                    "Block deadlock claim. Proof must be machine-checkable."
                ),
            )
        
        return None


class DeadlockNoFalseNegativeInvariant(Invariant):
    """
    GUARANTEE: Real deadlocks may not be missed.
    
    This is verified by checking that resolution attempts on actual
    deadlocks do not succeed (infinite loop detection).
    
    FAILURE CLASS: UNACCEPTABLE_FAILURE (design bug if missed)
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-DLK-002"
    
    @property
    def invariant_class(self) -> str:
        return "DEADLOCK_VISIBILITY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.UNACCEPTABLE_FAILURE
    
    @property
    def description(self) -> str:
        return "Actual deadlocks must be detected; false negatives are design bugs"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - resolution_attempt_count: How many times resolution was attempted
        - max_attempts: Maximum allowed attempts
        - resolution_succeeded: Whether resolution eventually succeeded
        - deadlock_detected: Whether deadlock was flagged
        """
        attempts = context.get("resolution_attempt_count", 0)
        max_attempts = context.get("max_attempts", 10)
        succeeded = context.get("resolution_succeeded", False)
        detected = context.get("deadlock_detected", False)
        
        if attempts >= max_attempts and not succeeded and not detected:
            return self._create_violation(
                description="Possible deadlock missed: resolution exhausted attempts",
                evidence={
                    "resolution_attempt_count": attempts,
                    "max_attempts": max_attempts,
                    "resolution_succeeded": succeeded,
                    "deadlock_detected": detected,
                },
                expected="Deadlock detected when resolution exhausts attempts",
                actual="Resolution failed but no deadlock detected",
                remediation=(
                    "DESIGN BUG: Deadlock detection logic is incomplete. "
                    "This should be impossible. Fix the detection algorithm."
                ),
            )
        return None


# =============================================================================
# INVARIANT CLASS 8: HUMAN BOUNDARY
# =============================================================================

class HumanApprovalOnlyInvariant(Invariant):
    """
    GUARANTEE: Humans may approve changes, NOT rewrite outcomes.
    
    Humans can:
    - Approve/reject suggestions
    - Request more evidence
    - Defer decisions
    - Rollback to previous versions
    
    Humans may NOT:
    - Edit past decisions
    - Modify audit trails
    - Bypass the decision engine
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-HUM-001"
    
    @property
    def invariant_class(self) -> str:
        return "HUMAN_BOUNDARY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Humans may approve changes but not rewrite past outcomes"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - action_type: What action was attempted
        - valid_actions: List of allowed human actions
        - target_is_past: Whether action targets past decision
        """
        action = context.get("action_type")
        valid_actions = context.get("valid_actions", [
            "APPROVE_SUGGESTION",
            "REJECT_SUGGESTION", 
            "REQUEST_MORE_EVIDENCE",
            "DEFER_DECISION",
            "ROLLBACK_TO_VERSION",
        ])
        target_is_past = context.get("target_is_past", False)
        
        if action not in valid_actions:
            return self._create_violation(
                description=f"Invalid human action attempted: {action}",
                evidence={
                    "action_type": action,
                    "valid_actions": valid_actions,
                },
                expected=f"action in {valid_actions}",
                actual=f"action = {action}",
                remediation=(
                    "HALT. Human attempted unauthorized action. "
                    "This may indicate UI bypass or API misuse."
                ),
            )
        
        if action not in ["ROLLBACK_TO_VERSION"] and target_is_past:
            return self._create_violation(
                description=f"Human attempted to modify past decision",
                evidence={
                    "action_type": action,
                    "target_is_past": target_is_past,
                },
                expected="Past decisions are immutable",
                actual="Action targeted past decision",
                remediation=(
                    "HALT. Attempt to modify history detected. "
                    "Use ROLLBACK_TO_VERSION to create new version instead."
                ),
            )
        
        return None


class HumanRollbackCreatesVersionInvariant(Invariant):
    """
    GUARANTEE: Rollback creates a new version, not modifies old one.
    
    When a human rolls back to version N:
    - Version N remains unchanged
    - New version N+1 is created
    - N+1 references N as its source
    
    FAILURE CLASS: HARD_FAILURE
    """
    
    @property
    def invariant_id(self) -> str:
        return "INV-HUM-002"
    
    @property
    def invariant_class(self) -> str:
        return "HUMAN_BOUNDARY"
    
    @property
    def failure_class(self) -> FailureClass:
        return FailureClass.HARD_FAILURE
    
    @property
    def description(self) -> str:
        return "Rollback creates new version, not modifying old"
    
    def check(self, context: Dict[str, Any]) -> Optional[InvariantViolation]:
        """
        Expected context:
        - rollback_from_version: Source version
        - rollback_to_version: Target version
        - new_version_created: Whether new version was created
        - source_modified: Whether source was modified
        """
        from_version = context.get("rollback_from_version")
        to_version = context.get("rollback_to_version")
        new_created = context.get("new_version_created", False)
        source_modified = context.get("source_modified", False)
        
        if source_modified:
            return self._create_violation(
                description="Rollback modified source version instead of creating new",
                evidence={
                    "rollback_from_version": from_version,
                    "rollback_to_version": to_version,
                    "source_modified": source_modified,
                },
                expected="Source version unchanged",
                actual="Source version was modified",
                remediation=(
                    "CRITICAL: Version immutability violated. "
                    "HALT SYSTEM. History has been corrupted."
                ),
            )
        
        if not new_created:
            return self._create_violation(
                description="Rollback did not create new version",
                evidence={
                    "rollback_from_version": from_version,
                    "rollback_to_version": to_version,
                    "new_version_created": new_created,
                },
                expected="New version created",
                actual="No new version",
                remediation=(
                    "Rollback failed. New version must be created."
                ),
            )
        
        return None


# =============================================================================
# INVARIANT REGISTRY
# =============================================================================

# All invariants in the system
ALL_INVARIANTS: List[Invariant] = [
    # DETERMINISM
    DeterminismInvariant(),
    ReplayDeterminismInvariant(),
    
    # AUDITABILITY
    AuditCompletenessInvariant(),
    AuditReconstructionInvariant(),
    
    # NON_RETROACTIVITY
    NonRetroactivityInvariant(),
    VersionMonotonicityInvariant(),
    
    # ESCALATION_INTEGRITY
    EscalationAuthorityInvariant(),
    EscalationReversibilityInvariant(),
    
    # LEARNING_CONSTRAINTS
    LearningNoAutoMutationInvariant(),
    LearningSuggestionBoundsInvariant(),
    LearningNoHallucinationInvariant(),
    
    # CONFLICT_COMPLETENESS
    ConflictNoSilentIgnoreInvariant(),
    ConflictDeferralReasonInvariant(),
    
    # DEADLOCK_VISIBILITY
    DeadlockProvabilityInvariant(),
    DeadlockNoFalseNegativeInvariant(),
    
    # HUMAN_BOUNDARY
    HumanApprovalOnlyInvariant(),
    HumanRollbackCreatesVersionInvariant(),
]

INVARIANTS_BY_CLASS: Dict[str, List[Invariant]] = {}
for inv in ALL_INVARIANTS:
    if inv.invariant_class not in INVARIANTS_BY_CLASS:
        INVARIANTS_BY_CLASS[inv.invariant_class] = []
    INVARIANTS_BY_CLASS[inv.invariant_class].append(inv)

INVARIANTS_BY_ID: Dict[str, Invariant] = {
    inv.invariant_id: inv for inv in ALL_INVARIANTS
}


def get_invariant(invariant_id: str) -> Optional[Invariant]:
    """Get invariant by ID."""
    return INVARIANTS_BY_ID.get(invariant_id)


def get_invariants_by_class(invariant_class: str) -> List[Invariant]:
    """Get all invariants in a class."""
    return INVARIANTS_BY_CLASS.get(invariant_class, [])


def get_hard_failure_invariants() -> List[Invariant]:
    """Get all invariants that cause HARD_FAILURE when violated."""
    return [inv for inv in ALL_INVARIANTS if inv.failure_class == FailureClass.HARD_FAILURE]


def get_unacceptable_failure_invariants() -> List[Invariant]:
    """Get all invariants that indicate design bugs when violated."""
    return [inv for inv in ALL_INVARIANTS if inv.failure_class == FailureClass.UNACCEPTABLE_FAILURE]
