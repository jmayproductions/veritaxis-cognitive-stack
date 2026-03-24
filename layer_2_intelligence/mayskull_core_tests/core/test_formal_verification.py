"""
Test Suite for Formal Verification System
==========================================

Tests for proof objects, invariant checker, and contracts.

Note: This is a basic test suite. Full test coverage requires complete
implementation of invariants.py (17 invariants) and contracts.py (9 contracts).
"""

import pytest
from datetime import datetime

from mayskull.core.governance.formal import (
    ProofStatus,
    ProofType,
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
    create_state_transition_proof,
    create_invariant_hold_proof,
    create_invariant_violation_proof,
    create_replay_proof,
    create_deadlock_proof,
    create_tamper_detection_proof,
    create_decision_proof,
    FailureClass,
    Invariant,
    InvariantViolation,
    InvariantChecker,
    CheckerConfig,
    CheckerResult,
    SystemHaltRequired,
    PARANOID_CONFIG,
    BALANCED_CONFIG,
    DEVELOPMENT_CONFIG,
    format_violation_report,
    format_checker_summary,
)


class TestProofStatus:
    """Test ProofStatus enum."""
    
    def test_proof_status_values(self):
        """Test all proof status values are defined."""
        assert ProofStatus.VALID
        assert ProofStatus.INVALID
        assert ProofStatus.INCONCLUSIVE
        assert ProofStatus.TAMPERED
        assert len([s for s in ProofStatus]) == 4


class TestProofType:
    """Test ProofType enum."""
    
    def test_proof_type_values(self):
        """Test all 10 proof types are defined."""
        assert ProofType.STATE_TRANSITION
        assert ProofType.INVARIANT_HOLD
        assert ProofType.INVARIANT_VIOLATION
        assert ProofType.AUDIT_CHAIN
        assert ProofType.REPLAY_MATCH
        assert ProofType.REPLAY_DIVERGENCE
        assert ProofType.TAMPER_DETECTION
        assert ProofType.DEADLOCK
        assert ProofType.RESOLUTION
        assert ProofType.DECISION_COMPLETE
        assert len([t for t in ProofType]) == 10


class TestStateTransitionProof:
    """Test StateTransitionProof."""
    
    def test_create_state_transition_proof(self):
        """Test creating state transition proof."""
        proof = create_state_transition_proof(
            previous_state_hash="prev_hash",
            new_state_hash="new_hash",
            transition_function="apply_decision",
            transition_input_hash="input_hash",
            rules_satisfied=["rule1", "rule2"],
        )
        
        assert proof.proof_type == ProofType.STATE_TRANSITION
        assert proof.previous_state_hash == "prev_hash"
        assert proof.new_state_hash == "new_hash"
        assert proof.transition_function == "apply_decision"
        assert proof.transition_rules_satisfied == ("rule1", "rule2")
        assert proof.proof_id.startswith("STP-")
        assert len(proof.proof_hash) == 64  # SHA-256
    
    def test_verify_chain(self):
        """Test chain verification."""
        proof = create_state_transition_proof(
            previous_state_hash="prev_hash",
            new_state_hash="new_hash",
            transition_function="apply_decision",
            transition_input_hash="input_hash",
            rules_satisfied=[],
        )
        
        assert proof.verify_chain("prev_hash") == ProofStatus.VALID
        assert proof.verify_chain("wrong_hash") == ProofStatus.INVALID


class TestInvariantProofs:
    """Test invariant proof objects."""
    
    def test_create_invariant_hold_proof(self):
        """Test creating invariant hold proof."""
        proof = create_invariant_hold_proof(
            invariant_id="INV-DET-001",
            invariant_class="DETERMINISM",
            context_hash="ctx_hash",
            duration_ms=12.5,
        )
        
        assert proof.proof_type == ProofType.INVARIANT_HOLD
        assert proof.invariant_id == "INV-DET-001"
        assert proof.invariant_class == "DETERMINISM"
        assert proof.check_duration_ms == 12.5
        assert proof.proof_id.startswith("IHP-")  # InvariantHoldProof prefix
    
    def test_create_invariant_violation_proof(self):
        """Test creating invariant violation proof."""
        proof = create_invariant_violation_proof(
            invariant_id="INV-DET-001",
            invariant_class="DETERMINISM",
            failure_class="HARD_FAILURE",
            description="Output hash mismatch",
            expected="hash_a",
            actual="hash_b",
            evidence={"key": "value"},
            context={"test": "data"},
            remediation="Investigate non-determinism",
        )
        
        assert proof.proof_type == ProofType.INVARIANT_VIOLATION
        assert proof.invariant_id == "INV-DET-001"
        assert proof.failure_class == "HARD_FAILURE"
        assert proof.description == "Output hash mismatch"
        assert proof.expected == "hash_a"
        assert proof.actual == "hash_b"
        assert proof.proof_id.startswith("IVP-")


class TestAuditChainProof:
    """Test AuditChainProof."""
    
    def test_create_audit_chain_proof(self):
        """Test audit chain proof with matching hashes."""
        proof = AuditChainProof(
            proof_id="AUDIT-test",
            proof_type=ProofType.AUDIT_CHAIN,
            timestamp=datetime.utcnow().isoformat() + "Z",
            chain_id="chain_001",
            first_entry_hash="first_hash",
            last_entry_hash="last_hash",
            total_entries=10,
            computed_root_hash="root_hash_123",
            stored_root_hash="root_hash_123",
            entries_verified=10,
            chain_unbroken=True,
        )
        
        assert proof.chain_unbroken == True
        assert proof.get_status() == ProofStatus.VALID
    
    def test_audit_chain_broken(self):
        """Test audit chain proof with mismatched hashes."""
        proof = AuditChainProof(
            proof_id="AUDIT-test",
            proof_type=ProofType.AUDIT_CHAIN,
            timestamp=datetime.utcnow().isoformat() + "Z",
            chain_id="chain_001",
            first_entry_hash="first_hash",
            last_entry_hash="last_hash",
            total_entries=10,
            computed_root_hash="root_hash_123",
            stored_root_hash="root_hash_456",
            entries_verified=10,
            chain_unbroken=False,
        )
        
        assert proof.chain_unbroken == False
        assert proof.get_status() == ProofStatus.TAMPERED


class TestReplayProof:
    """Test ReplayProof."""
    
    def test_replay_match(self):
        """Test replay proof with matching execution."""
        proof = create_replay_proof(
            decision_id="dec_001",
            original_input_hash="input_hash",
            original_output_hash="output_hash_a",
            replay_input_hash="input_hash",
            replay_output_hash="output_hash_a",
            original_audit_hash="audit_hash_x",
            replay_audit_hash="audit_hash_x",
            divergence_point=None,
        )
        
        assert proof.inputs_match == True
        assert proof.outputs_match == True
        assert proof.audit_hashes_match == True
        assert proof.get_status() == ProofStatus.VALID
    
    def test_replay_divergence(self):
        """Test replay proof with divergence."""
        proof = create_replay_proof(
            decision_id="dec_001",
            original_input_hash="input_hash",
            original_output_hash="output_hash_a",
            replay_input_hash="input_hash",
            replay_output_hash="output_hash_b",
            original_audit_hash="audit_hash_x",
            replay_audit_hash="audit_hash_y",
            divergence_point="step_3",
        )
        
        assert proof.inputs_match == True
        assert proof.outputs_match == False
        assert proof.audit_hashes_match == False
        assert proof.divergence_point == "step_3"
        assert proof.get_status() == ProofStatus.INVALID


class TestDeadlockProof:
    """Test DeadlockProof."""
    
    def test_cyclic_dependency_proof(self):
        """Test deadlock proof for cyclic dependency."""
        proof = create_deadlock_proof(
            deadlock_id="dead_001",
            deadlock_type="CYCLIC_DEPENDENCY",
            entities=["A", "B", "C"],
            resolution_attempts=5,
            cycle_path=["A", "B", "C", "A"],
        )
        
        assert proof.deadlock_type == "CYCLIC_DEPENDENCY"
        assert len(proof.entities_involved) == 3
        assert proof.cycle_path == ("A", "B", "C", "A")
        assert proof.verify() == ProofStatus.VALID


class TestFailureClass:
    """Test FailureClass enum."""
    
    def test_failure_class_values(self):
        """Test all failure class values are defined."""
        assert FailureClass.HARD_FAILURE
        assert FailureClass.SOFT_FAILURE
        assert FailureClass.OBSERVABLE_FAILURE
        assert FailureClass.UNACCEPTABLE_FAILURE
        assert len([f for f in FailureClass]) == 4


class TestInvariantViolation:
    """Test InvariantViolation dataclass."""
    
    def test_create_violation(self):
        """Test creating invariant violation."""
        violation = InvariantViolation(
            invariant_id="INV-TEST-001",
            invariant_class="TEST",
            failure_class=FailureClass.HARD_FAILURE,
            timestamp=datetime.utcnow().isoformat() + "Z",
            description="Test violation",
            evidence={"key": "value"},
            expected="expected_value",
            actual="actual_value",
            remediation="Fix the test",
        )
        
        assert violation.invariant_id == "INV-TEST-001"
        assert violation.failure_class == FailureClass.HARD_FAILURE
        assert len(violation.compute_hash()) == 64  # SHA-256
    
    def test_canonical_json(self):
        """Test canonical JSON serialization."""
        violation = InvariantViolation(
            invariant_id="INV-TEST-001",
            invariant_class="TEST",
            failure_class=FailureClass.HARD_FAILURE,
            timestamp="2026-01-26T00:00:00Z",
            description="Test",
            evidence={},
            expected="A",
            actual="B",
            remediation="Fix",
        )
        
        json_str = violation.to_canonical_json()
        assert "INV-TEST-001" in json_str
        assert "HARD_FAILURE" in json_str


class TestCheckerConfig:
    """Test CheckerConfig."""
    
    def test_paranoid_config(self):
        """Test paranoid configuration."""
        assert PARANOID_CONFIG.halt_on_hard_failure == True
        assert PARANOID_CONFIG.halt_on_unacceptable_failure == True
        assert PARANOID_CONFIG.generate_hold_proofs == True
    
    def test_balanced_config(self):
        """Test balanced configuration."""
        assert BALANCED_CONFIG.halt_on_hard_failure == True
        assert BALANCED_CONFIG.generate_hold_proofs == False
    
    def test_development_config(self):
        """Test development configuration."""
        assert DEVELOPMENT_CONFIG.halt_on_hard_failure == False


class TestInvariantChecker:
    """Test InvariantChecker."""
    
    def test_create_checker(self):
        """Test creating invariant checker."""
        checker = InvariantChecker(PARANOID_CONFIG)
        assert checker.config == PARANOID_CONFIG
        assert len(checker._config_hash) == 64  # SHA-256
    
    def test_check_all_empty(self):
        """Test checking all invariants with empty context."""
        checker = InvariantChecker(DEVELOPMENT_CONFIG)
        try:
            result = checker.check_all({})
            # With dev config, should not halt even on failures
            assert isinstance(result, CheckerResult)
        except SystemHaltRequired:
            # Should not happen with DEVELOPMENT_CONFIG
            assert False, "Should not halt with DEVELOPMENT_CONFIG"
    
    def test_format_checker_summary(self):
        """Test formatting checker summary."""
        checker = InvariantChecker(DEVELOPMENT_CONFIG)
        try:
            result = checker.check_all({})
            summary = format_checker_summary(result)
            assert "✓ PASSED" in summary or "✗ FAILED" in summary
            assert "Checked:" in summary
        except SystemHaltRequired as e:
            # Should not happen with dev config, but handle it
            summary = format_checker_summary(e.result)
            assert "✗ FAILED" in summary


class TestDecisionProof:
    """Test DecisionProof."""
    
    def test_create_decision_proof(self):
        """Test creating comprehensive decision proof."""
        proof = create_decision_proof(
            decision_id="dec_001",
            input_hash="input_hash",
            output_hash="output_hash",
            audit_hash="audit_hash",
            state_transition_hashes=["st_proof_1"],
            invariants_checked=2,
            invariants_held=2,
            violations=[],
            config_hash="config_hash",
            duration_ms=125.5,
        )
        
        assert proof.proof_type == ProofType.DECISION_COMPLETE
        assert proof.decision_id == "dec_001"
        assert proof.is_clean() == True
        assert proof.get_status() == ProofStatus.VALID
        assert proof.invariant_proofs_checked == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
