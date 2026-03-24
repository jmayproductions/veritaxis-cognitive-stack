"""
Example: Testing FFAP Components
Unit tests demonstrating axiom enforcement.
"""

import unittest
from datetime import datetime, timedelta

from ffap import (
    FailureState,
    FailureStateMachine,
    FailureContract,
    ContractValidator,
    FailureMode,
    DetectionSignal,
    RecoveryStrategy,
    EscalationCondition,
    RollbackCapability,
    Probability,
    Impact,
    RecoveryType,
    EscalationLevel,
)
from ffap.exceptions import (
    InvalidStateTransition,
    ContractValidationError,
    AxiomViolation,
)


class TestFailureStateMachine(unittest.TestCase):
    """Test state machine enforcement."""

    def setUp(self):
        self.state_machine = FailureStateMachine("test_component")

    def test_initial_state_is_healthy(self):
        """Components start in HEALTHY state."""
        self.assertEqual(self.state_machine.current_state, FailureState.HEALTHY)

    def test_valid_transition_healthy_to_degraded(self):
        """Test valid state transition."""
        transition = self.state_machine.transition_to(
            new_state=FailureState.DEGRADED,
            reason="Test degradation",
            triggered_by="test",
        )

        self.assertEqual(transition.to_state, FailureState.DEGRADED)
        self.assertEqual(self.state_machine.current_state, FailureState.DEGRADED)

    def test_invalid_transition_raises_exception(self):
        """Invalid transitions are blocked."""
        with self.assertRaises(InvalidStateTransition):
            self.state_machine.transition_to(
                new_state=FailureState.ISOLATED, reason="Invalid transition", triggered_by="test"
            )

    def test_any_state_can_isolate_for_safety(self):
        """Any state can transition to ISOLATED for safety."""
        # Should not raise exception
        self.state_machine.transition_to(
            new_state=FailureState.ISOLATED,
            reason="Safety isolation",
            triggered_by="safety_system",
        )

        self.assertEqual(self.state_machine.current_state, FailureState.ISOLATED)

    def test_transition_history_is_maintained(self):
        """State transitions are recorded for audit."""
        self.state_machine.transition_to(FailureState.DEGRADED, "Test", "test")
        self.state_machine.transition_to(FailureState.UNSTABLE, "Test", "test")

        history = self.state_machine.get_transition_history()
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0].to_state, FailureState.DEGRADED)
        self.assertEqual(history[1].to_state, FailureState.UNSTABLE)


class TestContractValidation(unittest.TestCase):
    """Test failure contract validation."""

    def create_minimal_contract(self) -> FailureContract:
        """Create minimal valid contract."""
        return FailureContract(
            module_name="test_module",
            version="1.0.0",
            owner="test_team",
            dependencies=[],
            known_failure_modes=[
                FailureMode(
                    name="test_failure",
                    probability=Probability.RARE,
                    impact=Impact.MINOR,
                    triggering_conditions=["test"],
                    affected_operations=["test_op"],
                )
            ],
            detection_signals=[
                DetectionSignal(
                    name="test_signal", signal_type="metric", threshold={"operator": ">", "value": 100}, detection_latency="1s"
                )
            ],
            recovery_strategies=[
                RecoveryStrategy(
                    name="test_recovery",
                    applies_to_failures=["test_failure"],
                    recovery_type=RecoveryType.RETRY,
                    parameters={},
                    max_attempts=3,
                    timeout="10s",
                    success_criteria={},
                )
            ],
            escalation_conditions=[
                EscalationCondition(
                    name="test_escalation",
                    trigger={},
                    escalation_level=EscalationLevel.WARNING,
                    recipient="test",
                    context_included=["test"],
                    suggested_actions=["test"],
                )
            ],
            rollback_capability=RollbackCapability(
                supported=True,
                mechanism="feature_flag",
                rollback_duration="1s",
                data_loss_risk="none",
                validation_required=True,
            ),
        )

    def test_valid_contract_passes_validation(self):
        """Complete contract passes validation."""
        contract = self.create_minimal_contract()
        is_valid, errors = ContractValidator.validate(contract)

        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)

    def test_incomplete_contract_fails_validation(self):
        """Incomplete contract is rejected."""
        contract = FailureContract(
            module_name="incomplete",
            version="1.0.0",
            owner="test",
            dependencies=[],
            # Missing required fields
        )

        is_valid, errors = ContractValidator.validate(contract)
        self.assertFalse(is_valid)
        self.assertGreater(len(errors), 0)

    def test_validate_or_raise_blocks_integration(self):
        """Integration is blocked for invalid contracts."""
        contract = FailureContract(
            module_name="invalid",
            version="1.0.0",
            owner="test",
            dependencies=[],
        )

        with self.assertRaises(ContractValidationError):
            ContractValidator.validate_or_raise(contract)

    def test_uncovered_failure_modes_detected(self):
        """Failure modes without recovery strategies are detected."""
        contract = self.create_minimal_contract()

        # Add failure mode without recovery
        contract.known_failure_modes.append(
            FailureMode(
                name="uncovered_failure",
                probability=Probability.RARE,
                impact=Impact.MINOR,
                triggering_conditions=["test"],
                affected_operations=["test"],
            )
        )

        is_valid, errors = ContractValidator.validate(contract)
        self.assertFalse(is_valid)
        self.assertTrue(any("uncovered_failure" in error for error in errors))

    def test_high_risk_failure_requires_multiple_strategies(self):
        """High-risk failures must have multiple recovery strategies."""
        contract = FailureContract(
            module_name="high_risk_test",
            version="1.0.0",
            owner="test",
            dependencies=[],
            known_failure_modes=[
                FailureMode(
                    name="critical_failure",
                    probability=Probability.EXPECTED,  # High probability
                    impact=Impact.CRITICAL,  # High impact
                    triggering_conditions=["test"],
                    affected_operations=["critical_op"],
                )
            ],
            detection_signals=[DetectionSignal("sig", "metric", {"operator": ">", "value": 1}, "1s")],
            recovery_strategies=[
                RecoveryStrategy(
                    name="only_strategy",
                    applies_to_failures=["critical_failure"],
                    recovery_type=RecoveryType.RETRY,
                    parameters={},
                    max_attempts=3,
                    timeout="10s",
                    success_criteria={},
                )
            ],
            escalation_conditions=[
                EscalationCondition("esc", {}, EscalationLevel.CRITICAL, "test", ["ctx"], ["action"])
            ],
            rollback_capability=RollbackCapability(True, "flag", "1s", "none", True),
        )

        is_valid, errors = ContractValidator.validate(contract)
        self.assertFalse(is_valid)
        self.assertTrue(any("multiple recovery strategies" in error.lower() for error in errors))


class TestAxiomEnforcement(unittest.TestCase):
    """Test axiom enforcement at runtime."""

    def test_silence_detection(self):
        """Components must emit signals or be marked failed."""
        from ffap import FailureFirstComponent
        from ffap.exceptions import SilenceDetectedException

        contract = TestContractValidation().create_minimal_contract()

        class TestComponent(FailureFirstComponent):
            def health_check(self):
                return {"status": "ok"}

        component = TestComponent("test", contract)
        component._heartbeat_interval_seconds = 1
        component._last_heartbeat = datetime.utcnow() - timedelta(seconds=10)

        # Should raise SilenceDetectedException
        with self.assertRaises(SilenceDetectedException):
            component.check_silence_violation()


if __name__ == "__main__":
    unittest.main()
