"""
Failure Contract System
Section 0.6 - Mandatory declaration for all modules.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum

from .exceptions import ContractValidationError


class Probability(Enum):
    """Failure probability classification."""

    RARE = "rare"
    OCCASIONAL = "occasional"
    FREQUENT = "frequent"
    EXPECTED = "expected"


class Impact(Enum):
    """Failure impact classification."""

    NEGLIGIBLE = "negligible"
    MINOR = "minor"
    MAJOR = "major"
    CRITICAL = "critical"


class RecoveryType(Enum):
    """Types of recovery strategies."""

    RETRY = "retry"
    FALLBACK = "fallback"
    CIRCUIT_BREAKER = "circuit_breaker"
    RESTART = "restart"
    ISOLATE = "isolate"
    NONE = "none"


class EscalationLevel(Enum):
    """Human escalation severity levels."""

    INFO = "info"
    WARNING = "warning"
    URGENT = "urgent"
    CRITICAL = "critical"


@dataclass
class FailureMode:
    """Definition of a known way a component can fail."""

    name: str
    probability: Probability
    impact: Impact
    triggering_conditions: List[str]
    affected_operations: List[str]

    def risk_score(self) -> int:
        """Calculate risk score (1-16) based on probability and impact."""
        prob_scores = {Probability.RARE: 1, Probability.OCCASIONAL: 2, Probability.FREQUENT: 3, Probability.EXPECTED: 4}
        impact_scores = {Impact.NEGLIGIBLE: 1, Impact.MINOR: 2, Impact.MAJOR: 3, Impact.CRITICAL: 4}
        return prob_scores[self.probability] * impact_scores[self.impact]


@dataclass
class DetectionSignal:
    """Observable signal indicating failure occurrence."""

    name: str
    signal_type: str
    threshold: Dict[str, Any]
    detection_latency: str
    false_positive_rate: Optional[str] = None


@dataclass
class RecoveryStrategy:
    """Deterministic action to recover from failure."""

    name: str
    applies_to_failures: List[str]
    recovery_type: RecoveryType
    parameters: Dict[str, Any]
    max_attempts: int
    timeout: str
    success_criteria: Dict[str, Any]


@dataclass
class EscalationCondition:
    """When to escalate to human intervention."""

    name: str
    trigger: Dict[str, Any]
    escalation_level: EscalationLevel
    recipient: str
    context_included: List[str]
    suggested_actions: List[str]


@dataclass
class RollbackCapability:
    """Ability to revert to previous stable state."""

    supported: bool
    mechanism: str
    rollback_duration: str
    data_loss_risk: str
    validation_required: bool


@dataclass
class FailureContract:
    """
    Complete failure handling contract for a component.
    Section 0.6 - If any required field is missing, integration is blocked.
    """

    module_name: str
    version: str
    owner: str
    dependencies: List[str]
    known_failure_modes: List[FailureMode] = field(default_factory=list)
    detection_signals: List[DetectionSignal] = field(default_factory=list)
    recovery_strategies: List[RecoveryStrategy] = field(default_factory=list)
    escalation_conditions: List[EscalationCondition] = field(default_factory=list)
    rollback_capability: Optional[RollbackCapability] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert contract to dictionary format."""
        return {
            "metadata": {
                "module_name": self.module_name,
                "version": self.version,
                "owner": self.owner,
                "dependencies": self.dependencies,
            },
            "known_failure_modes": [
                {
                    "name": fm.name,
                    "probability": fm.probability.value,
                    "impact": fm.impact.value,
                    "triggering_conditions": fm.triggering_conditions,
                    "affected_operations": fm.affected_operations,
                    "risk_score": fm.risk_score(),
                }
                for fm in self.known_failure_modes
            ],
            "detection_signals": [
                {
                    "name": ds.name,
                    "signal_type": ds.signal_type,
                    "threshold": ds.threshold,
                    "detection_latency": ds.detection_latency,
                    "false_positive_rate": ds.false_positive_rate,
                }
                for ds in self.detection_signals
            ],
            "recovery_strategies": [
                {
                    "name": rs.name,
                    "applies_to_failures": rs.applies_to_failures,
                    "recovery_type": rs.recovery_type.value,
                    "parameters": rs.parameters,
                    "max_attempts": rs.max_attempts,
                    "timeout": rs.timeout,
                    "success_criteria": rs.success_criteria,
                }
                for rs in self.recovery_strategies
            ],
            "escalation_conditions": [
                {
                    "name": ec.name,
                    "trigger": ec.trigger,
                    "escalation_level": ec.escalation_level.value,
                    "recipient": ec.recipient,
                    "context_included": ec.context_included,
                    "suggested_actions": ec.suggested_actions,
                }
                for ec in self.escalation_conditions
            ],
            "rollback_capability": (
                {
                    "supported": self.rollback_capability.supported,
                    "mechanism": self.rollback_capability.mechanism,
                    "rollback_duration": self.rollback_capability.rollback_duration,
                    "data_loss_risk": self.rollback_capability.data_loss_risk,
                    "validation_required": self.rollback_capability.validation_required,
                }
                if self.rollback_capability
                else None
            ),
        }


class ContractValidator:
    """
    Validates failure contracts against schema requirements.
    Integration gate: blocks deployment if contract is incomplete.
    """

    @staticmethod
    def validate(contract: FailureContract) -> tuple[bool, List[str]]:
        """
        Validate contract completeness and consistency.

        Returns:
            (is_valid, list_of_errors)
        """
        errors: List[str] = []

        # Completeness checks
        if not contract.module_name:
            errors.append("module_name is required")
        if not contract.version:
            errors.append("version is required")
        if not contract.owner:
            errors.append("owner is required")

        if len(contract.known_failure_modes) == 0:
            errors.append("At least one failure mode must be declared")
        if len(contract.detection_signals) == 0:
            errors.append("At least one detection signal must be declared")
        if len(contract.recovery_strategies) == 0:
            errors.append("At least one recovery strategy must be declared")
        if len(contract.escalation_conditions) == 0:
            errors.append("At least one escalation condition must be declared")
        if contract.rollback_capability is None:
            errors.append("rollback_capability must be declared")

        # Consistency checks
        if contract.known_failure_modes and contract.recovery_strategies:
            failure_names = {fm.name for fm in contract.known_failure_modes}
            covered_failures = set()
            for strategy in contract.recovery_strategies:
                covered_failures.update(strategy.applies_to_failures)

            uncovered = failure_names - covered_failures
            if uncovered:
                errors.append(f"Failure modes without recovery strategy: {', '.join(uncovered)}")

        # Quality checks
        for failure_mode in contract.known_failure_modes:
            if failure_mode.risk_score() >= 12:  # High risk (frequent/critical or expected/major)
                # High-risk failures must have multiple recovery strategies
                strategies_for_failure = [
                    s for s in contract.recovery_strategies if failure_mode.name in s.applies_to_failures
                ]
                if len(strategies_for_failure) < 2:
                    errors.append(
                        f"High-risk failure mode '{failure_mode.name}' (risk={failure_mode.risk_score()}) "
                        f"requires multiple recovery strategies"
                    )

        is_valid = len(errors) == 0
        return is_valid, errors

    @staticmethod
    def validate_or_raise(contract: FailureContract) -> None:
        """
        Validate contract and raise exception if invalid.
        Use this at integration gates.
        """
        is_valid, errors = ContractValidator.validate(contract)
        if not is_valid:
            raise ContractValidationError(
                component_name=contract.module_name, missing_fields=errors, context={"contract": contract.to_dict()}
            )
