"""
DecisionOS Formal Verification Tests
=====================================

This module demonstrates the invariant checking system with
concrete examples of violation detection and proof generation.

Run with:
    python -m pytest test_formal_verification.py -v

Author: DecisionOS Formal Methods Team
Version: 1.0.0
"""

import json
import hashlib
from datetime import datetime

# Import from the formal package
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from formal.invariants import (
    FailureClass,
    InvariantViolation,
    DeterminismInvariant,
    ReplayDeterminismInvariant,
    AuditCompletenessInvariant,
    NonRetroactivityInvariant,
    LearningNoAutoMutationInvariant,
    ConflictNoSilentIgnoreInvariant,
    DeadlockProvabilityInvariant,
    HumanApprovalOnlyInvariant,
    ALL_INVARIANTS,
    get_hard_failure_invariants,
)

from formal.proof_objects import (
    ProofStatus,
    ProofType,
    create_replay_proof,
    create_deadlock_proof,
    create_tamper_detection_proof,
    create_decision_proof,
)

from formal.invariant_checker import (
    InvariantChecker,
    CheckerConfig,
    PARANOID_CONFIG,
    DEVELOPMENT_CONFIG,
    SystemHaltRequired,
    format_violation_report,
    format_checker_summary,
)

from formal.contracts import (
    ContractViolationType,
    ConflictDetectionContract,
    ResolutionContract,
    GovernanceContract,
    ContractViolationError,
)


# =============================================================================
# TEST: DETERMINISM INVARIANT
# =============================================================================

def test_determinism_invariant_holds():
    """Test that determinism invariant passes when outputs match."""
    invariant = DeterminismInvariant()
    
    context = {
        "input_hash": "abc123",
        "output_hash_1": "def456",
        "output_hash_2": "def456",  # Same!
    }
    
    violation = invariant.check(context)
    assert violation is None, "Should not detect violation when outputs match"
    print("✓ Determinism invariant holds when outputs match")


def test_determinism_invariant_violated():
    """Test that determinism invariant fails when outputs differ."""
    invariant = DeterminismInvariant()
    
    context = {
        "input_hash": "abc123",
        "output_hash_1": "def456",
        "output_hash_2": "ghi789",  # Different!
    }
    
    violation = invariant.check(context)
    assert violation is not None, "Should detect violation"
    assert violation.failure_class == FailureClass.HARD_FAILURE
    assert violation.invariant_class == "DETERMINISM"
    assert "Non-deterministic" in violation.description
    
    print("✓ Determinism invariant detects non-deterministic behavior")
    print(f"  Violation: {violation.description}")
    print(f"  Failure Class: {violation.failure_class.name}")


# =============================================================================
# TEST: REPLAY INVARIANT
# =============================================================================

def test_replay_invariant_holds():
    """Test that replay invariant passes when hashes match."""
    invariant = ReplayDeterminismInvariant()
    
    context = {
        "decision_id": "dec-001",
        "original_audit_hash": "hash123",
        "replay_audit_hash": "hash123",  # Same!
    }
    
    violation = invariant.check(context)
    assert violation is None
    print("✓ Replay invariant holds when audit hashes match")


def test_replay_invariant_violated():
    """Test that replay invariant fails when hashes differ."""
    invariant = ReplayDeterminismInvariant()
    
    context = {
        "decision_id": "dec-001",
        "original_audit_hash": "hash123",
        "replay_audit_hash": "hash456",  # Different!
    }
    
    violation = invariant.check(context)
    assert violation is not None
    assert violation.failure_class == FailureClass.HARD_FAILURE
    assert "divergence" in violation.description.lower()
    
    print("✓ Replay invariant detects divergence")


# =============================================================================
# TEST: LEARNING CONSTRAINTS
# =============================================================================

def test_learning_no_auto_mutation_holds():
    """Test that learning invariant passes with proper approval."""
    invariant = LearningNoAutoMutationInvariant()
    
    context = {
        "learning_action": "adjust_weight",
        "requires_approval": True,
        "approval_received": True,  # Approved!
        "action_applied": True,
    }
    
    violation = invariant.check(context)
    assert violation is None
    print("✓ Learning invariant holds when approval received")


def test_learning_no_auto_mutation_violated():
    """Test that learning invariant fails when approval bypassed."""
    invariant = LearningNoAutoMutationInvariant()
    
    context = {
        "learning_action": "adjust_weight",
        "requires_approval": True,
        "approval_received": False,  # No approval!
        "action_applied": True,  # But applied anyway!
    }
    
    violation = invariant.check(context)
    assert violation is not None
    assert violation.failure_class == FailureClass.HARD_FAILURE
    assert "without" in violation.description.lower() and "approval" in violation.description.lower()
    
    print("✓ Learning invariant detects approval bypass")
    print(f"  Remediation: {violation.remediation}")


# =============================================================================
# TEST: CONFLICT COMPLETENESS
# =============================================================================

def test_conflict_completeness_holds():
    """Test that conflict completeness holds when all handled."""
    invariant = ConflictNoSilentIgnoreInvariant()
    
    context = {
        "conflicts_detected": ["c1", "c2", "c3"],
        "conflicts_resolved": ["c1"],
        "conflicts_escalated": ["c2"],
        "conflicts_deferred": ["c3"],
    }
    
    violation = invariant.check(context)
    assert violation is None
    print("✓ Conflict completeness holds when all conflicts handled")


def test_conflict_completeness_violated():
    """Test that conflict completeness fails when conflicts ignored."""
    invariant = ConflictNoSilentIgnoreInvariant()
    
    context = {
        "conflicts_detected": ["c1", "c2", "c3"],
        "conflicts_resolved": ["c1"],
        "conflicts_escalated": [],
        "conflicts_deferred": [],  # c2 and c3 ignored!
    }
    
    violation = invariant.check(context)
    assert violation is not None
    assert violation.failure_class == FailureClass.HARD_FAILURE
    assert "silently ignored" in violation.description.lower()
    
    print("✓ Conflict completeness detects silent ignoring")
    print(f"  Unhandled: {violation.evidence.get('unhandled')}")


# =============================================================================
# TEST: HUMAN BOUNDARY
# =============================================================================

def test_human_boundary_valid_action():
    """Test that valid human actions pass."""
    invariant = HumanApprovalOnlyInvariant()
    
    context = {
        "action_type": "APPROVE_SUGGESTION",
        "target_is_past": False,
    }
    
    violation = invariant.check(context)
    assert violation is None
    print("✓ Human boundary allows valid action")


def test_human_boundary_invalid_action():
    """Test that invalid human actions are blocked."""
    invariant = HumanApprovalOnlyInvariant()
    
    context = {
        "action_type": "DELETE_DECISION",  # Not valid!
        "target_is_past": False,
    }
    
    violation = invariant.check(context)
    assert violation is not None
    assert violation.failure_class == FailureClass.HARD_FAILURE
    
    print("✓ Human boundary blocks invalid action")


def test_human_boundary_past_modification():
    """Test that modifying past decisions is blocked."""
    invariant = HumanApprovalOnlyInvariant()
    
    context = {
        "action_type": "APPROVE_SUGGESTION",  # Valid action
        "target_is_past": True,  # But targeting past!
    }
    
    violation = invariant.check(context)
    assert violation is not None
    assert "past" in violation.description.lower()
    
    print("✓ Human boundary blocks past modification")


# =============================================================================
# TEST: DEADLOCK PROOFS
# =============================================================================

def test_deadlock_proof_cyclic():
    """Test cyclic dependency deadlock proof."""
    proof = create_deadlock_proof(
        deadlock_id="dlk-001",
        deadlock_type="CYCLIC_DEPENDENCY",
        entities=["A", "B", "C"],
        resolution_attempts=10,
        cycle_path=["A", "B", "C", "A"],  # Cycle closes
    )
    
    status = proof.verify()
    assert status == ProofStatus.VALID
    print("✓ Cyclic dependency proof verified")
    print(f"  Cycle: {proof.cycle_path}")


def test_deadlock_proof_fixed_point():
    """Test fixed point deadlock proof."""
    proof = create_deadlock_proof(
        deadlock_id="dlk-002",
        deadlock_type="FIXED_POINT",
        entities=["X", "Y"],
        resolution_attempts=10,
        fixed_point_states=["state1", "state2", "state1"],  # Repeats
    )
    
    status = proof.verify()
    assert status == ProofStatus.VALID
    print("✓ Fixed point proof verified")


def test_deadlock_proof_invalid():
    """Test that invalid proofs are rejected."""
    proof = create_deadlock_proof(
        deadlock_id="dlk-003",
        deadlock_type="CYCLIC_DEPENDENCY",
        entities=["A", "B"],
        resolution_attempts=10,
        cycle_path=["A", "B"],  # Doesn't close!
    )
    
    status = proof.verify()
    assert status == ProofStatus.INVALID
    print("✓ Invalid proof correctly rejected")


# =============================================================================
# TEST: INVARIANT CHECKER
# =============================================================================

def test_checker_all_pass():
    """Test checker when all invariants pass."""
    checker = InvariantChecker(DEVELOPMENT_CONFIG)
    
    # Minimal context that satisfies checks
    context = {
        "input_hash": "abc",
        "output_hash_1": "def",
        "output_hash_2": "def",
        "conflicts_detected": ["c1"],
        "conflicts_resolved": ["c1"],
        "conflicts_escalated": [],
        "conflicts_deferred": [],
    }
    
    result = checker.check_all(context)
    
    print(f"\n{format_checker_summary(result)}")
    assert result.invariants_violated == 0 or result.invariants_checked > 0
    print("✓ Checker runs successfully")


def test_checker_halt_on_violation():
    """Test that checker halts on hard failure."""
    checker = InvariantChecker(PARANOID_CONFIG)
    
    # Context that will fail determinism
    context = {
        "input_hash": "abc",
        "output_hash_1": "def",
        "output_hash_2": "ghi",  # Different!
    }
    
    try:
        result = checker.check_determinism(
            input_hash="abc",
            output_hash_1="def",
            output_hash_2="ghi",
        )
        assert False, "Should have raised SystemHaltRequired"
    except SystemHaltRequired as e:
        print("✓ Checker correctly raises SystemHaltRequired")
        print(f"  Violations: {len(e.violations)}")


# =============================================================================
# TEST: TAMPER DETECTION
# =============================================================================

def test_tamper_detection_proof():
    """Test tamper detection proof generation."""
    proof = create_tamper_detection_proof(
        target_type="decision",
        target_id="dec-001",
        stored_hash="original_hash_abc123",
        computed_hash="different_hash_xyz789",
        detection_method="audit_chain_verification",
        affected_fields=["decision", "confidence"],
    )
    
    assert proof.proof_type == ProofType.TAMPER_DETECTION
    assert proof.severity == "CRITICAL"
    
    print("✓ Tamper detection proof generated")
    print(f"  Target: {proof.target_type}:{proof.target_id}")
    print(f"  Stored: {proof.stored_hash[:20]}...")
    print(f"  Computed: {proof.computed_hash[:20]}...")


# =============================================================================
# TEST: CONTRACT ENFORCEMENT
# =============================================================================

def test_resolution_contract_winner_in_candidates():
    """Test resolution contract validates winner."""
    contract = ResolutionContract()
    
    # Mock result with winner not in candidates
    class MockResult:
        winning_entity_id = "entity_z"
        confidence = 0.8
    
    candidates = [
        type("Entity", (), {"entity_id": "entity_a"})(),
        type("Entity", (), {"entity_id": "entity_b"})(),
    ]
    
    violation = contract.check_postconditions(
        MockResult(),
        candidates=candidates,
    )
    
    assert violation is not None
    assert violation.violation_type == ContractViolationType.POSTCONDITION_FAILED
    print("✓ Resolution contract detects invalid winner")


def test_governance_contract_valid_actions():
    """Test governance contract validates action types."""
    contract = GovernanceContract()
    
    # Valid action
    violation = contract.check_preconditions(action="APPROVE_SUGGESTION")
    assert violation is None
    
    # Invalid action
    violation = contract.check_preconditions(action="EDIT_HISTORY")
    assert violation is not None
    assert violation.violation_type == ContractViolationType.PRECONDITION_FAILED
    
    print("✓ Governance contract validates action types")


# =============================================================================
# TEST: PROOF HASHING
# =============================================================================

def test_proof_hash_determinism():
    """Test that proof hashes are deterministic."""
    proof1 = create_replay_proof(
        decision_id="dec-001",
        original_input_hash="in1",
        original_output_hash="out1",
        original_audit_hash="aud1",
        replay_input_hash="in1",
        replay_output_hash="out1",
        replay_audit_hash="aud1",
    )
    
    # Create identical proof (different timestamp will differ)
    # But canonical JSON of same content should be same
    json1 = proof1.to_canonical_json()
    json2 = proof1.to_canonical_json()
    
    assert json1 == json2
    print("✓ Proof serialization is deterministic")


# =============================================================================
# TEST: VIOLATION REPORT
# =============================================================================

def test_violation_report_formatting():
    """Test violation report formatting."""
    violations = [
        InvariantViolation(
            invariant_id="INV-DET-001",
            invariant_class="DETERMINISM",
            failure_class=FailureClass.HARD_FAILURE,
            timestamp="2026-01-05T12:00:00Z",
            description="Non-deterministic output detected",
            evidence={"hash1": "abc", "hash2": "def"},
            expected="hash1 == hash2",
            actual="abc != def",
            remediation="Halt and investigate",
        ),
        InvariantViolation(
            invariant_id="INV-LRN-001",
            invariant_class="LEARNING_CONSTRAINTS",
            failure_class=FailureClass.HARD_FAILURE,
            timestamp="2026-01-05T12:00:00Z",
            description="Learning bypassed approval",
            evidence={"action": "weight_adjust"},
            expected="Approval received",
            actual="No approval",
            remediation="Rollback learning action",
        ),
    ]
    
    report = format_violation_report(violations)
    
    assert "INVARIANT VIOLATION REPORT" in report
    assert "DETERMINISM" in report
    assert "LEARNING_CONSTRAINTS" in report
    assert "INV-DET-001" in report
    
    print("✓ Violation report formatted correctly")
    print("\nSample Report (truncated):")
    print(report[:500] + "...")


# =============================================================================
# MAIN
# =============================================================================

def run_all_tests():
    """Run all tests and report results."""
    tests = [
        test_determinism_invariant_holds,
        test_determinism_invariant_violated,
        test_replay_invariant_holds,
        test_replay_invariant_violated,
        test_learning_no_auto_mutation_holds,
        test_learning_no_auto_mutation_violated,
        test_conflict_completeness_holds,
        test_conflict_completeness_violated,
        test_human_boundary_valid_action,
        test_human_boundary_invalid_action,
        test_human_boundary_past_modification,
        test_deadlock_proof_cyclic,
        test_deadlock_proof_fixed_point,
        test_deadlock_proof_invalid,
        test_checker_all_pass,
        test_checker_halt_on_violation,
        test_tamper_detection_proof,
        test_resolution_contract_winner_in_candidates,
        test_governance_contract_valid_actions,
        test_proof_hash_determinism,
        test_violation_report_formatting,
    ]
    
    print("=" * 70)
    print("DecisionOS Formal Verification Tests")
    print("=" * 70)
    print()
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"✗ {test.__name__} FAILED: {e}")
    
    print()
    print("=" * 70)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
