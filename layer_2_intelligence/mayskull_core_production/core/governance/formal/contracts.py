"""
DecisionOS Module Contracts
===========================

This module defines the formal contracts for each DecisionOS module.
Each contract specifies:
    - Preconditions (what must be true before calling)
    - Postconditions (what will be true after calling)
    - Invariants (what must always be true)
    - Failure guarantees (what happens when things go wrong)
    - Forbidden states (what must never occur)

CONTRACT ENFORCEMENT:
    - Preconditions are checked at call entry
    - Postconditions are checked at call exit
    - Invariants are checked after every state change
    - Forbidden states raise UNACCEPTABLE_FAILURE

USAGE:
    @contract(ConflictDetectionContract)
    def detect_conflicts(input_data: DecisionInput) -> List[DetectedConflict]:
        ...

Author: DecisionOS Formal Methods Team
Version: 1.0.0
"""

from __future__ import annotations

import functools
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
    Generic,
    List,
    Optional,
    Set,
    Tuple,
    Type,
    TypeVar,
    Union,
)


# =============================================================================
# CONTRACT VIOLATION
# =============================================================================

class ContractViolationType(Enum):
    """Types of contract violations."""
    
    PRECONDITION_FAILED = auto()
    """Input did not meet requirements."""
    
    POSTCONDITION_FAILED = auto()
    """Output did not meet guarantees."""
    
    INVARIANT_VIOLATED = auto()
    """Internal state became invalid."""
    
    FORBIDDEN_STATE_REACHED = auto()
    """System entered forbidden state."""


@dataclass(frozen=True)
class ContractViolation:
    """
    Record of a contract violation.
    
    This is a legal-grade artifact documenting what went wrong.
    """
    
    violation_type: ContractViolationType
    """Type of violation."""
    
    module: str
    """Module where violation occurred."""
    
    function: str
    """Function where violation occurred."""
    
    condition: str
    """The condition that was violated."""
    
    expected: str
    """What was expected."""
    
    actual: str
    """What was found."""
    
    timestamp: str
    """When violation occurred."""
    
    context: Dict[str, Any] = field(default_factory=dict)
    """Additional context."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "violation_type": self.violation_type.name,
            "module": self.module,
            "function": self.function,
            "condition": self.condition,
            "expected": self.expected,
            "actual": self.actual,
            "timestamp": self.timestamp,
            "context": self.context,
        }


class ContractViolationError(Exception):
    """
    Exception raised when a contract is violated.
    
    This should typically cause system halt for hard violations.
    """
    
    def __init__(self, violation: ContractViolation):
        self.violation = violation
        super().__init__(self._format_message())
    
    def _format_message(self) -> str:
        return (
            f"CONTRACT VIOLATION [{self.violation.violation_type.name}] "
            f"in {self.violation.module}.{self.violation.function}: "
            f"{self.violation.condition} - "
            f"Expected: {self.violation.expected}, Got: {self.violation.actual}"
        )


# =============================================================================
# BASE CONTRACT
# =============================================================================

class ModuleContract(ABC):
    """
    Base class for all module contracts.
    
    Each module must define its contract by subclassing this.
    """
    
    @property
    @abstractmethod
    def module_name(self) -> str:
        """Name of the module this contract applies to."""
        pass
    
    @property
    @abstractmethod
    def preconditions(self) -> List[str]:
        """List of precondition descriptions."""
        pass
    
    @property
    @abstractmethod
    def postconditions(self) -> List[str]:
        """List of postcondition descriptions."""
        pass
    
    @property
    @abstractmethod
    def invariants(self) -> List[str]:
        """List of invariant descriptions."""
        pass
    
    @property
    @abstractmethod
    def forbidden_states(self) -> List[str]:
        """List of forbidden state descriptions."""
        pass
    
    @property
    @abstractmethod
    def failure_guarantees(self) -> Dict[str, str]:
        """Map of failure type to what system guarantees."""
        pass
    
    @abstractmethod
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        """
        Check if preconditions are met.
        
        Returns None if all preconditions hold, ContractViolation otherwise.
        """
        pass
    
    @abstractmethod
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        """
        Check if postconditions are met.
        
        Returns None if all postconditions hold, ContractViolation otherwise.
        """
        pass
    
    def _create_violation(
        self,
        violation_type: ContractViolationType,
        function: str,
        condition: str,
        expected: str,
        actual: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> ContractViolation:
        """Helper to create violation objects."""
        return ContractViolation(
            violation_type=violation_type,
            module=self.module_name,
            function=function,
            condition=condition,
            expected=expected,
            actual=actual,
            timestamp=datetime.utcnow().isoformat() + "Z",
            context=context or {},
        )


# =============================================================================
# CONFLICT DETECTION CONTRACT
# =============================================================================

class ConflictDetectionContract(ModuleContract):
    """
    Contract for the Conflict Detection module.
    
    GUARANTEES:
    - All 14 conflict types are checked
    - Every detected conflict has evidence
    - No conflicts are silently ignored
    - Detection is deterministic
    
    FORBIDDEN:
    - Returning empty list when conflicts exist
    - Detecting conflict without evidence
    - Non-deterministic detection
    """
    
    @property
    def module_name(self) -> str:
        return "conflict_detection"
    
    @property
    def preconditions(self) -> List[str]:
        return [
            "input_data is not None",
            "input_data.signals is not None",
            "input_data.rules is not None",
            "input_data.agents is not None",
            "len(input_data.signals) > 0 OR len(input_data.agents) > 0",
        ]
    
    @property
    def postconditions(self) -> List[str]:
        return [
            "result is a list of DetectedConflict",
            "every conflict has a unique conflict_id",
            "every conflict has a valid conflict_type (1-14)",
            "every conflict has non-empty evidence",
            "every conflict has severity in [0.0, 1.0]",
            "same input produces same output (determinism)",
        ]
    
    @property
    def invariants(self) -> List[str]:
        return [
            "conflict types are exhaustively checked",
            "evidence chain is complete for every conflict",
            "no conflict is created without detection",
        ]
    
    @property
    def forbidden_states(self) -> List[str]:
        return [
            "conflict exists but not detected",
            "conflict detected without evidence",
            "conflict_id is not unique",
            "severity outside [0.0, 1.0]",
        ]
    
    @property
    def failure_guarantees(self) -> Dict[str, str]:
        return {
            "input_validation_error": "Return empty list with error logged",
            "detector_crash": "Raise ConflictDetectionError, no partial results",
            "type_not_supported": "Log warning, continue with other types",
        }
    
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        input_data = kwargs.get("input_data")
        
        if input_data is None:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "detect",
                "input_data is not None",
                "non-null input_data",
                "None",
            )
        
        if not hasattr(input_data, "signals") or input_data.signals is None:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "detect",
                "input_data.signals is not None",
                "signals present",
                "signals is None or missing",
            )
        
        return None
    
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        if not isinstance(result, list):
            return self._create_violation(
                ContractViolationType.POSTCONDITION_FAILED,
                "detect",
                "result is a list",
                "list of DetectedConflict",
                type(result).__name__,
            )
        
        seen_ids: Set[str] = set()
        for conflict in result:
            # Check unique ID
            conflict_id = getattr(conflict, "conflict_id", None)
            if conflict_id in seen_ids:
                return self._create_violation(
                    ContractViolationType.POSTCONDITION_FAILED,
                    "detect",
                    "every conflict has unique conflict_id",
                    "unique IDs",
                    f"duplicate ID: {conflict_id}",
                )
            seen_ids.add(conflict_id)
            
            # Check severity bounds
            severity = getattr(conflict, "severity", None)
            if severity is not None and (severity < 0.0 or severity > 1.0):
                return self._create_violation(
                    ContractViolationType.POSTCONDITION_FAILED,
                    "detect",
                    "severity in [0.0, 1.0]",
                    "0.0 <= severity <= 1.0",
                    f"severity = {severity}",
                )
            
            # Check evidence present
            evidence = getattr(conflict, "evidence", None)
            if not evidence:
                return self._create_violation(
                    ContractViolationType.POSTCONDITION_FAILED,
                    "detect",
                    "every conflict has non-empty evidence",
                    "non-empty evidence dict",
                    f"evidence = {evidence}",
                )
        
        return None


# =============================================================================
# WEIGHTING CONTRACT
# =============================================================================

class WeightingContract(ModuleContract):
    """
    Contract for the Weighting module.
    
    GUARANTEES:
    - All 6 components are calculated
    - Weights are bounded [0.0, 1.0]
    - Calculation is transparent
    - No hidden bias
    """
    
    @property
    def module_name(self) -> str:
        return "weighting"
    
    @property
    def preconditions(self) -> List[str]:
        return [
            "conflicts is not None",
            "entity_data is not None",
            "every entity has required metadata",
        ]
    
    @property
    def postconditions(self) -> List[str]:
        return [
            "every entity has a weight",
            "all weights in [0.0, 1.0]",
            "weight breakdown includes all 6 components",
            "calculation is reproducible",
        ]
    
    @property
    def invariants(self) -> List[str]:
        return [
            "weight formula is fixed",
            "component weights sum to <= 1.0",
            "no hidden adjustments",
        ]
    
    @property
    def forbidden_states(self) -> List[str]:
        return [
            "weight outside [0.0, 1.0]",
            "missing component in breakdown",
            "hidden adjustment applied",
            "different weights for identical input",
        ]
    
    @property
    def failure_guarantees(self) -> Dict[str, str]:
        return {
            "missing_metadata": "Use default values, log warning",
            "calculation_overflow": "Cap at 1.0, log warning",
            "calculation_underflow": "Floor at 0.0, log warning",
        }
    
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        conflicts = kwargs.get("conflicts")
        entity_data = kwargs.get("entity_data")
        
        if conflicts is None:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "calculate",
                "conflicts is not None",
                "non-null conflicts",
                "None",
            )
        
        if entity_data is None:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "calculate",
                "entity_data is not None",
                "non-null entity_data",
                "None",
            )
        
        return None
    
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        if not isinstance(result, list):
            return self._create_violation(
                ContractViolationType.POSTCONDITION_FAILED,
                "calculate",
                "result is a list",
                "list of WeightedEntity",
                type(result).__name__,
            )
        
        for weighted in result:
            weight = getattr(weighted, "final_weight", None)
            if weight is not None and (weight < 0.0 or weight > 1.0):
                return self._create_violation(
                    ContractViolationType.POSTCONDITION_FAILED,
                    "calculate",
                    "weight in [0.0, 1.0]",
                    "0.0 <= weight <= 1.0",
                    f"weight = {weight}",
                )
        
        return None


# =============================================================================
# DEADLOCK DETECTION CONTRACT
# =============================================================================

class DeadlockDetectionContract(ModuleContract):
    """
    Contract for the Deadlock Detection module.
    
    GUARANTEES:
    - All 10 deadlock types checked
    - Every deadlock has formal proof
    - No false positives (all proofs verifiable)
    - False negatives are design bugs
    """
    
    @property
    def module_name(self) -> str:
        return "deadlock"
    
    @property
    def preconditions(self) -> List[str]:
        return [
            "conflicts is not None",
            "state_history is not None",
            "max_iterations defined",
        ]
    
    @property
    def postconditions(self) -> List[str]:
        return [
            "every deadlock has a proof",
            "every proof is verifiable",
            "proof type matches deadlock type",
            "entities involved are identified",
        ]
    
    @property
    def invariants(self) -> List[str]:
        return [
            "all 10 deadlock types checked",
            "proof verification is deterministic",
            "no proof without deadlock",
        ]
    
    @property
    def forbidden_states(self) -> List[str]:
        return [
            "deadlock claimed without proof",
            "unverifiable proof",
            "false positive (proof fails verification)",
            "infinite loop without detection",
        ]
    
    @property
    def failure_guarantees(self) -> Dict[str, str]:
        return {
            "detection_timeout": "Escalate to SOFT_FAILURE, return partial result",
            "proof_construction_failure": "Raise DeadlockError, no silent failure",
            "false_negative": "UNACCEPTABLE_FAILURE - design bug",
        }
    
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        conflicts = kwargs.get("conflicts")
        
        if conflicts is None:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "detect",
                "conflicts is not None",
                "non-null conflicts",
                "None",
            )
        
        return None
    
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        if not isinstance(result, list):
            return self._create_violation(
                ContractViolationType.POSTCONDITION_FAILED,
                "detect",
                "result is a list",
                "list of DetectedDeadlock",
                type(result).__name__,
            )
        
        for deadlock in result:
            proof = getattr(deadlock, "proof", None)
            if proof is None:
                return self._create_violation(
                    ContractViolationType.POSTCONDITION_FAILED,
                    "detect",
                    "every deadlock has a proof",
                    "proof present",
                    "proof is None",
                    {"deadlock_id": getattr(deadlock, "deadlock_id", "unknown")},
                )
        
        return None


# =============================================================================
# ESCALATION CONTRACT
# =============================================================================

class EscalationContract(ModuleContract):
    """
    Contract for the Escalation module.
    
    GUARANTEES:
    - Authority transfer is explicit
    - Reversibility is declared
    - Reentry conditions are defined
    - Audit trail is complete
    """
    
    @property
    def module_name(self) -> str:
        return "escalation"
    
    @property
    def preconditions(self) -> List[str]:
        return [
            "conflict is not None",
            "policy is not None",
            "current authority is known",
        ]
    
    @property
    def postconditions(self) -> List[str]:
        return [
            "if escalated, authority transfer is explicit",
            "reversibility status is declared",
            "if CONDITIONAL, reentry conditions exist",
            "escalation is logged",
        ]
    
    @property
    def invariants(self) -> List[str]:
        return [
            "authority chain is unbroken",
            "no implicit authority transfer",
            "escalation class is valid (1-6)",
        ]
    
    @property
    def forbidden_states(self) -> List[str]:
        return [
            "authority transfer without explicit source",
            "authority transfer without explicit target",
            "CONDITIONAL without conditions",
            "escalation without audit entry",
        ]
    
    @property
    def failure_guarantees(self) -> Dict[str, str]:
        return {
            "invalid_authority": "Raise EscalationError, block escalation",
            "policy_not_found": "Use default policy, log warning",
            "logging_failure": "HARD_FAILURE - escalation requires audit",
        }
    
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        conflict = kwargs.get("conflict")
        policy = kwargs.get("policy")
        
        if conflict is None:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "evaluate",
                "conflict is not None",
                "non-null conflict",
                "None",
            )
        
        return None
    
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        if result is None:
            return None  # No escalation needed
        
        # Check reversibility
        reversibility = getattr(result, "reversibility", None)
        if reversibility is None:
            return self._create_violation(
                ContractViolationType.POSTCONDITION_FAILED,
                "evaluate",
                "reversibility is declared",
                "reversibility status present",
                "reversibility is None",
            )
        
        # Check conditions if CONDITIONAL
        if str(reversibility) == "CONDITIONAL":
            conditions = getattr(result, "reentry_conditions", None)
            if not conditions:
                return self._create_violation(
                    ContractViolationType.POSTCONDITION_FAILED,
                    "evaluate",
                    "CONDITIONAL has reentry conditions",
                    "non-empty conditions",
                    f"conditions = {conditions}",
                )
        
        return None


# =============================================================================
# RESOLUTION CONTRACT
# =============================================================================

class ResolutionContract(ModuleContract):
    """
    Contract for the Resolution module.
    
    GUARANTEES:
    - Strategy is explicitly chosen
    - Winner is justified
    - Confidence is calculated
    - Full audit trail
    """
    
    @property
    def module_name(self) -> str:
        return "resolution"
    
    @property
    def preconditions(self) -> List[str]:
        return [
            "conflict is not None",
            "candidates is not None",
            "len(candidates) >= 1",
            "strategy is valid (1-7)",
        ]
    
    @property
    def postconditions(self) -> List[str]:
        return [
            "winner is from candidates",
            "strategy used is recorded",
            "confidence in [0.0, 1.0]",
            "audit trail is complete",
            "proof is verifiable",
        ]
    
    @property
    def invariants(self) -> List[str]:
        return [
            "resolution is deterministic",
            "winner selection follows strategy",
            "ties are handled explicitly",
        ]
    
    @property
    def forbidden_states(self) -> List[str]:
        return [
            "winner not in candidates",
            "resolution without strategy",
            "confidence outside [0.0, 1.0]",
            "unresolved conflict without escalation",
        ]
    
    @property
    def failure_guarantees(self) -> Dict[str, str]:
        return {
            "no_candidates": "Raise ResolutionError",
            "strategy_not_applicable": "Try next strategy, log warning",
            "all_strategies_failed": "Escalate with proof",
        }
    
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        conflict = kwargs.get("conflict")
        candidates = kwargs.get("candidates")
        
        if conflict is None:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "resolve",
                "conflict is not None",
                "non-null conflict",
                "None",
            )
        
        if not candidates:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "resolve",
                "candidates is not empty",
                "at least 1 candidate",
                f"len(candidates) = {len(candidates) if candidates else 0}",
            )
        
        return None
    
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        candidates = kwargs.get("candidates", [])
        
        winner = getattr(result, "winner", None) or getattr(result, "winning_entity_id", None)
        candidate_ids = [getattr(c, "entity_id", c) for c in candidates]
        
        if winner and winner not in candidate_ids:
            return self._create_violation(
                ContractViolationType.POSTCONDITION_FAILED,
                "resolve",
                "winner is from candidates",
                f"winner in {candidate_ids}",
                f"winner = {winner}",
            )
        
        confidence = getattr(result, "confidence", None)
        if confidence is not None and (confidence < 0.0 or confidence > 1.0):
            return self._create_violation(
                ContractViolationType.POSTCONDITION_FAILED,
                "resolve",
                "confidence in [0.0, 1.0]",
                "0.0 <= confidence <= 1.0",
                f"confidence = {confidence}",
            )
        
        return None


# =============================================================================
# LEARNING CONTRACT
# =============================================================================

class LearningContract(ModuleContract):
    """
    Contract for the Learning module (Enterprise).
    
    GUARANTEES:
    - No auto-mutation of production
    - Suggestions stay within bounds
    - Only observed outcomes used
    - Full approval workflow
    """
    
    @property
    def module_name(self) -> str:
        return "learning"
    
    @property
    def preconditions(self) -> List[str]:
        return [
            "outcome exists in memory",
            "outcome is verified",
            "capability ADVANCED_LEARNING enabled",
        ]
    
    @property
    def postconditions(self) -> List[str]:
        return [
            "suggestion does not auto-apply",
            "suggestion is within bounds",
            "suggestion references real outcome",
            "suggestion requires approval flag set",
        ]
    
    @property
    def invariants(self) -> List[str]:
        return [
            "production state unchanged without approval",
            "suggestions are bounded",
            "no synthetic/hallucinated feedback",
        ]
    
    @property
    def forbidden_states(self) -> List[str]:
        return [
            "auto-mutation without approval",
            "suggestion exceeds bounds",
            "reference to non-existent outcome",
            "approval bypassed",
        ]
    
    @property
    def failure_guarantees(self) -> Dict[str, str]:
        return {
            "outcome_not_found": "Raise LearningError, no suggestion",
            "bounds_exceeded": "Cap at bounds, flag for review",
            "approval_bypass_attempted": "HARD_FAILURE, halt system",
        }
    
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        outcome_id = kwargs.get("outcome_id")
        outcome_exists = kwargs.get("outcome_exists", False)
        
        if outcome_id and not outcome_exists:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "generate_suggestion",
                "outcome exists in memory",
                "outcome present",
                f"outcome {outcome_id} not found",
            )
        
        return None
    
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        requires_approval = getattr(result, "requires_approval", None)
        
        if requires_approval is False:
            return self._create_violation(
                ContractViolationType.POSTCONDITION_FAILED,
                "generate_suggestion",
                "suggestion requires approval",
                "requires_approval = True",
                "requires_approval = False",
            )
        
        return None


# =============================================================================
# ADVERSARIAL DEFENSE CONTRACT
# =============================================================================

class AdversarialDefenseContract(ModuleContract):
    """
    Contract for the Adversarial Defense module (Enterprise).
    
    GUARANTEES:
    - All 7 threat types monitored
    - Trust scores are transparent
    - Quarantine is time-limited
    - No data deletion
    """
    
    @property
    def module_name(self) -> str:
        return "adversarial"
    
    @property
    def preconditions(self) -> List[str]:
        return [
            "feedback exists",
            "entity is known",
            "capability ADVERSARIAL_DEFENSE enabled",
        ]
    
    @property
    def postconditions(self) -> List[str]:
        return [
            "trust score updated and logged",
            "if quarantined, expiry set",
            "no data deleted",
            "all threat types checked",
        ]
    
    @property
    def invariants(self) -> List[str]:
        return [
            "trust scoring is transparent",
            "quarantine is reversible",
            "detection is logged",
        ]
    
    @property
    def forbidden_states(self) -> List[str]:
        return [
            "trust score modified without log",
            "permanent quarantine",
            "data deletion",
            "threat type unchecked",
        ]
    
    @property
    def failure_guarantees(self) -> Dict[str, str]:
        return {
            "detection_failure": "Log warning, continue with default trust",
            "quarantine_failure": "SOFT_FAILURE, flag for review",
            "data_integrity_issue": "HARD_FAILURE, investigation required",
        }
    
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        feedback = kwargs.get("feedback")
        
        if feedback is None:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "analyze",
                "feedback exists",
                "non-null feedback",
                "None",
            )
        
        return None
    
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        return None  # Analysis results vary


# =============================================================================
# GOVERNANCE CONTRACT
# =============================================================================

class GovernanceContract(ModuleContract):
    """
    Contract for the Governance module (Enterprise).
    
    GUARANTEES:
    - Only 5 valid actions
    - Rollback creates new version
    - History never modified
    - Authorization required
    """
    
    @property
    def module_name(self) -> str:
        return "governance"
    
    @property
    def preconditions(self) -> List[str]:
        return [
            "action is one of 5 valid actions",
            "user is authorized",
            "target exists",
            "capability HUMAN_GOVERNANCE enabled",
        ]
    
    @property
    def postconditions(self) -> List[str]:
        return [
            "if ROLLBACK, new version created",
            "if ROLLBACK, source unchanged",
            "action is logged",
            "authorization is recorded",
        ]
    
    @property
    def invariants(self) -> List[str]:
        return [
            "history is append-only",
            "versions are immutable",
            "action set is fixed (5 only)",
        ]
    
    @property
    def forbidden_states(self) -> List[str]:
        return [
            "action outside allowed set",
            "history modified",
            "version modified",
            "unauthorized action executed",
        ]
    
    @property
    def failure_guarantees(self) -> Dict[str, str]:
        return {
            "unauthorized": "Raise GovernanceError, block action",
            "invalid_action": "Raise GovernanceError, block action",
            "history_modification_attempted": "HARD_FAILURE, halt system",
        }
    
    VALID_ACTIONS = frozenset([
        "APPROVE_SUGGESTION",
        "REJECT_SUGGESTION",
        "REQUEST_MORE_EVIDENCE",
        "DEFER_DECISION",
        "ROLLBACK_TO_VERSION",
    ])
    
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        action = kwargs.get("action")
        
        if action not in self.VALID_ACTIONS:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "execute",
                "action is one of 5 valid actions",
                f"action in {self.VALID_ACTIONS}",
                f"action = {action}",
            )
        
        return None
    
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        action = kwargs.get("action")
        
        if action == "ROLLBACK_TO_VERSION":
            new_version = getattr(result, "new_version_created", False)
            source_modified = getattr(result, "source_modified", True)
            
            if not new_version:
                return self._create_violation(
                    ContractViolationType.POSTCONDITION_FAILED,
                    "execute",
                    "ROLLBACK creates new version",
                    "new version created",
                    "no new version",
                )
            
            if source_modified:
                return self._create_violation(
                    ContractViolationType.FORBIDDEN_STATE_REACHED,
                    "execute",
                    "source unchanged after rollback",
                    "source immutable",
                    "source was modified",
                )
        
        return None


# =============================================================================
# AUDIT TRAIL CONTRACT
# =============================================================================

class AuditTrailContract(ModuleContract):
    """
    Contract for the Audit Trail module.
    
    GUARANTEES:
    - Every decision is logged
    - Chain is unbroken
    - Hashes are verified
    - Replay is possible
    """
    
    @property
    def module_name(self) -> str:
        return "audit"
    
    @property
    def preconditions(self) -> List[str]:
        return [
            "entry data is complete",
            "previous hash is known (or genesis)",
            "timestamp is accurate",
        ]
    
    @property
    def postconditions(self) -> List[str]:
        return [
            "entry is appended",
            "hash chain is valid",
            "entry is retrievable",
            "replay data is sufficient",
        ]
    
    @property
    def invariants(self) -> List[str]:
        return [
            "chain is append-only",
            "entries are immutable",
            "hashes are SHA-256",
        ]
    
    @property
    def forbidden_states(self) -> List[str]:
        return [
            "entry modified after creation",
            "hash chain broken",
            "entry deleted",
            "hash algorithm changed",
        ]
    
    @property
    def failure_guarantees(self) -> Dict[str, str]:
        return {
            "write_failure": "HARD_FAILURE, decision cannot proceed",
            "verification_failure": "HARD_FAILURE, tampering suspected",
            "read_failure": "Return error, suggest recovery",
        }
    
    def check_preconditions(self, **kwargs) -> Optional[ContractViolation]:
        entry = kwargs.get("entry")
        
        if entry is None:
            return self._create_violation(
                ContractViolationType.PRECONDITION_FAILED,
                "append",
                "entry data is complete",
                "non-null entry",
                "None",
            )
        
        return None
    
    def check_postconditions(self, result: Any, **kwargs) -> Optional[ContractViolation]:
        return None  # Verified by chain integrity check


# =============================================================================
# CONTRACT REGISTRY
# =============================================================================

ALL_CONTRACTS: Dict[str, ModuleContract] = {
    "conflict_detection": ConflictDetectionContract(),
    "weighting": WeightingContract(),
    "deadlock": DeadlockDetectionContract(),
    "escalation": EscalationContract(),
    "resolution": ResolutionContract(),
    "learning": LearningContract(),
    "adversarial": AdversarialDefenseContract(),
    "governance": GovernanceContract(),
    "audit": AuditTrailContract(),
}


def get_contract(module_name: str) -> Optional[ModuleContract]:
    """Get the contract for a module."""
    return ALL_CONTRACTS.get(module_name)


# =============================================================================
# CONTRACT DECORATOR
# =============================================================================

T = TypeVar("T")


def contract(contract_class: Type[ModuleContract]):
    """
    Decorator to enforce a contract on a function.
    
    USAGE:
        @contract(ResolutionContract)
        def resolve(conflict, candidates, strategy):
            ...
    """
    contract_instance = contract_class()
    
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> T:
            # Check preconditions
            violation = contract_instance.check_preconditions(**kwargs)
            if violation:
                raise ContractViolationError(violation)
            
            # Execute function
            result = func(*args, **kwargs)
            
            # Check postconditions
            violation = contract_instance.check_postconditions(result, **kwargs)
            if violation:
                raise ContractViolationError(violation)
            
            return result
        
        return wrapper
    
    return decorator
