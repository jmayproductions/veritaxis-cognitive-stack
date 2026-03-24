"""
Base Component Class
All FFAP-compliant components must inherit from this class.
Enforces Section 0 axioms and provides failure-first infrastructure.
"""

from typing import Dict, Any, Optional, Callable
from abc import ABC, abstractmethod
from datetime import datetime
import logging
from functools import wraps

from .state import FailureState, FailureStateMachine
from .contract import FailureContract, ContractValidator
from .exceptions import (
    AxiomViolation,
    RecoveryExhaustedException,
    SilenceDetectedException,
)


class FailureFirstComponent(ABC):
    """
    Base class enforcing FFAP axioms.
    All components must:
    1. Declare failure contract before initialization
    2. Maintain state machine
    3. Emit health signals
    4. Follow recovery-before-escalation pattern
    """

    def __init__(self, component_name: str, contract: FailureContract):
        """
        Initialize FFAP-compliant component.

        Args:
            component_name: Unique identifier for this component
            contract: Complete failure contract (validated at init)

        Raises:
            ContractValidationError: If contract is incomplete
        """
        # Axiom: failure_is_inevitable - validate contract before proceeding
        ContractValidator.validate_or_raise(contract)

        self.component_name = component_name
        self.contract = contract
        self.state_machine = FailureStateMachine(component_name)
        self.logger = self._configure_logger()

        # Axiom: silence_is_failure - track last heartbeat
        self._last_heartbeat = datetime.utcnow()
        self._heartbeat_interval_seconds = 30  # Default

        # Recovery tracking
        self._recovery_attempts: Dict[str, int] = {}

        self.logger.info(
            f"Component initialized",
            extra={
                "component": component_name,
                "contract_version": contract.version,
                "failure_modes_count": len(contract.known_failure_modes),
            },
        )

    def _configure_logger(self) -> logging.Logger:
        """Configure structured logging for audit trail."""
        logger = logging.getLogger(f"ffap.{self.component_name}")
        logger.setLevel(logging.INFO)

        # Ensure handler exists
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                datefmt="%Y-%m-%dT%H:%M:%S",
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        return logger

    @abstractmethod
    def health_check(self) -> Dict[str, Any]:
        """
        Perform component health check.
        Must be implemented by all subclasses.

        Returns:
            Health status with metrics
        """
        pass

    def emit_heartbeat(self) -> None:
        """
        Emit health signal - enforces axiom: silence_is_failure.
        Call this periodically from your component.
        """
        health = self.health_check()
        self._last_heartbeat = datetime.utcnow()

        self.logger.debug(
            "Heartbeat",
            extra={
                "component": self.component_name,
                "state": self.state_machine.current_state.name,
                "health": health,
            },
        )

    def check_silence_violation(self) -> None:
        """
        Check if component has been silent too long.
        Raises SilenceDetectedException if violated.
        """
        time_since_heartbeat = datetime.utcnow() - self._last_heartbeat
        max_silence = self._heartbeat_interval_seconds * 3  # Allow 3x grace period

        if time_since_heartbeat.total_seconds() > max_silence:
            raise SilenceDetectedException(
                component_name=self.component_name,
                expected_interval=f"{self._heartbeat_interval_seconds}s",
                time_since_last_signal=str(time_since_heartbeat),
                context={
                    "last_heartbeat": self._last_heartbeat.isoformat(),
                    "current_state": self.state_machine.current_state.name,
                },
            )

    def detect_failure(self, signal_name: str, signal_value: Any) -> Optional[str]:
        """
        Check if signal indicates failure (axiom: detection_precedes_recovery).

        Args:
            signal_name: Name of detection signal from contract
            signal_value: Current value of the signal

        Returns:
            Failure mode name if detected, None otherwise
        """
        # Find matching detection signal in contract
        signal = next((s for s in self.contract.detection_signals if s.name == signal_name), None)

        if not signal:
            self.logger.warning(f"Unknown detection signal: {signal_name}")
            return None

        # Evaluate threshold
        threshold = signal.threshold
        operator = threshold.get("operator")
        threshold_value = threshold.get("value")

        failure_detected = False
        if operator == ">":
            failure_detected = signal_value > threshold_value
        elif operator == "<":
            failure_detected = signal_value < threshold_value
        elif operator == "==":
            failure_detected = signal_value == threshold_value
        elif operator == "!=":
            failure_detected = signal_value != threshold_value

        if failure_detected:
            # Find which failure mode this signal indicates
            # In a full implementation, signals would map to failure modes
            self.logger.warning(
                f"Failure detected via signal {signal_name}",
                extra={"signal_value": signal_value, "threshold": threshold},
            )
            return "generic_failure"  # Would map to specific failure mode

        return None

    def attempt_recovery(self, failure_mode: str, context: Optional[Dict[str, Any]] = None) -> bool:
        """
        Attempt recovery for detected failure (axiom: recovery_precedes_escalation).

        Args:
            failure_mode: Name of the failure mode to recover from
            context: Additional context for recovery

        Returns:
            True if recovery succeeded, False otherwise

        Raises:
            RecoveryExhaustedException: If all recovery attempts exhausted
        """
        # Find applicable recovery strategies
        strategies = [s for s in self.contract.recovery_strategies if failure_mode in s.applies_to_failures]

        if not strategies:
            self.logger.error(f"No recovery strategy for failure mode: {failure_mode}")
            return False

        # Track recovery attempts
        if failure_mode not in self._recovery_attempts:
            self._recovery_attempts[failure_mode] = 0

        for strategy in strategies:
            if self._recovery_attempts[failure_mode] >= strategy.max_attempts:
                continue

            self.logger.info(
                f"Attempting recovery: {strategy.name}",
                extra={
                    "failure_mode": failure_mode,
                    "attempt": self._recovery_attempts[failure_mode] + 1,
                    "max_attempts": strategy.max_attempts,
                },
            )

            # Execute recovery strategy
            success = self._execute_recovery_strategy(strategy, context)
            self._recovery_attempts[failure_mode] += 1

            if success:
                self.logger.info(f"Recovery succeeded: {strategy.name}")
                self._recovery_attempts[failure_mode] = 0  # Reset on success
                return True

        # All strategies exhausted
        raise RecoveryExhaustedException(
            failure_mode=failure_mode,
            attempts=self._recovery_attempts[failure_mode],
            context=context or {},
        )

    def _execute_recovery_strategy(self, strategy, context: Optional[Dict[str, Any]] = None) -> bool:
        """
        Execute a specific recovery strategy.
        Override in subclasses for actual recovery logic.
        """
        # This is a stub - subclasses implement actual recovery
        self.logger.info(f"Executing recovery strategy: {strategy.name} (stub)")
        return False

    def escalate(self, failure_mode: str, context: Optional[Dict[str, Any]] = None) -> None:
        """
        Escalate to human intervention (axiom: humans_are_last_resort).
        Only called after recovery is exhausted.
        """
        # Find escalation conditions
        conditions = self.contract.escalation_conditions

        for condition in conditions:
            self.logger.critical(
                f"ESCALATION: {condition.name}",
                extra={
                    "failure_mode": failure_mode,
                    "level": condition.escalation_level.value,
                    "recipient": condition.recipient,
                    "suggested_actions": condition.suggested_actions,
                    "context": context or {},
                    "state_summary": self.state_machine.get_state_summary(),
                    "transition_history": [t.to_dict() for t in self.state_machine.get_transition_history(limit=5)],
                },
            )

        # In production, this would trigger actual alerting system

    def handle_failure(self, failure_mode: str, context: Optional[Dict[str, Any]] = None) -> None:
        """
        Complete failure handling workflow following FFAP axioms:
        1. Detection (already happened - this is called after detection)
        2. State transition
        3. Recovery attempt
        4. Escalation if recovery fails
        """
        self.logger.warning(
            f"Handling failure: {failure_mode}",
            extra={"context": context},
        )

        # Transition to degraded state
        self.state_machine.transition_to(
            new_state=FailureState.DEGRADED,
            reason=f"Failure detected: {failure_mode}",
            triggered_by="failure_handler",
            context=context,
        )

        try:
            # Attempt recovery (axiom: recovery_precedes_escalation)
            success = self.attempt_recovery(failure_mode, context)

            if success:
                # Recovery succeeded - return to healthy
                self.state_machine.transition_to(
                    new_state=FailureState.HEALTHY,
                    reason=f"Recovered from {failure_mode}",
                    triggered_by="recovery_system",
                )
            else:
                # Recovery failed but didn't exhaust - stay degraded
                self.logger.warning(f"Recovery attempt failed for {failure_mode}")

        except RecoveryExhaustedException as e:
            # Recovery exhausted - transition to unstable and escalate
            self.state_machine.transition_to(
                new_state=FailureState.UNSTABLE,
                reason="Recovery attempts exhausted",
                triggered_by="recovery_system",
                context={"exception": str(e)},
            )

            # Escalate to humans (axiom: humans_are_last_resort)
            self.escalate(failure_mode, context)

    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive component status for monitoring."""
        return {
            "component": self.component_name,
            "state": self.state_machine.get_state_summary(),
            "contract": {
                "version": self.contract.version,
                "owner": self.contract.owner,
                "failure_modes": len(self.contract.known_failure_modes),
            },
            "health": self.health_check(),
            "last_heartbeat": self._last_heartbeat.isoformat(),
            "recovery_attempts": self._recovery_attempts,
        }


def enforce_detection_before_recovery(func: Callable) -> Callable:
    """
    Decorator enforcing axiom: detection_precedes_recovery.
    Use on recovery methods to ensure failure was detected first.
    """

    @wraps(func)
    def wrapper(self, failure_mode: str, *args, **kwargs):
        if not failure_mode:
            raise AxiomViolation(
                axiom_name="detection_precedes_recovery",
                violation_details="Recovery attempted without identifying failure mode",
                context={"function": func.__name__},
            )
        return func(self, failure_mode, *args, **kwargs)

    return wrapper
