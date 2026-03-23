"""
Escalation Pathways & Authority Transfer - Data Models
======================================================
Production-grade escalation governance for ITT++ Decision Engine.

This module defines:
- Escalation class enumeration (6 canonical pathways)
- Authority transfer structures
- Escalation triggers (provable conditions)
- Reentry conditions (reversibility)
- Audit trail structures

Design Principles:
- Escalation is LAST RESORT, not fallback
- Authority transfer must be EXPLICIT and LOGGED
- Escalation must be REVERSIBLE when conditions change
- Escalation CANNOT HIDE unresolved conflicts
- Escalation scope must be MINIMAL

CRITICAL: This module governs WHO DECIDES, not WHAT IS DECIDED.

Author: Escalation & Authority Transfer Engine v1.0
"""

from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from enum import Enum
from typing import Any, Dict, FrozenSet, List, Optional, Set, Tuple


# =============================================================================
# ESCALATION CLASS ENUMERATION (CANONICAL)
# =============================================================================

class EscalationClass(Enum):
    """
    Canonical escalation pathways.
    Each represents a distinct authority transfer mechanism.
    
    INVARIANT: Every escalation must map to exactly one class.
    """
    
    # Higher-trust internal subsystem or meta-agent decides
    INTERNAL_ARBITER = "INTERNAL_ARBITER"
    
    # Codified governance rules (compliance, safety, legal) decide
    POLICY_ENGINE = "POLICY_ENGINE"
    
    # Human-in-the-loop with bounded scope
    HUMAN_REVIEW = "HUMAN_REVIEW"
    
    # No decision now; wait with explicit re-evaluation triggers
    DEFER_AND_MONITOR = "DEFER_AND_MONITOR"
    
    # System refuses to act (safe default)
    FAIL_CLOSED = "FAIL_CLOSED"
    
    # System acts with documented risk acceptance
    FAIL_OPEN = "FAIL_OPEN"


class EscalationTriggerType(Enum):
    """
    Provable conditions that justify escalation.
    INVARIANT: Triggers must be evidence-based, not heuristic.
    """
    
    # Hard deadlock detected with proof
    HARD_DEADLOCK = "HARD_DEADLOCK"
    
    # High severity conflict detected
    HIGH_SEVERITY_CONFLICT = "HIGH_SEVERITY_CONFLICT"
    
    # Unresolvable conflict detected
    UNRESOLVABLE_CONFLICT = "UNRESOLVABLE_CONFLICT"
    
    # Conflict severity exceeds configured threshold
    SEVERITY_THRESHOLD_EXCEEDED = "SEVERITY_THRESHOLD_EXCEEDED"
    
    # Confidence collapse across all entities
    CONFIDENCE_COLLAPSE = "CONFIDENCE_COLLAPSE"
    
    # Policy constraint violated or at risk
    POLICY_CONSTRAINT_VIOLATION = "POLICY_CONSTRAINT_VIOLATION"
    POLICY_VIOLATION = "POLICY_CONSTRAINT_VIOLATION"  # Alias for compatibility
    
    # System integrity threatened
    SYSTEM_INTEGRITY_THREAT = "SYSTEM_INTEGRITY_THREAT"
    
    # Circular escalation detected
    ESCALATION_LOOP = "ESCALATION_LOOP"
    
    # Authority conflict between entities
    AUTHORITY_CONFLICT = "AUTHORITY_CONFLICT"
    
    # Timeout after explicit defer
    DEFER_TIMEOUT = "DEFER_TIMEOUT"


class AuthorityLevel(Enum):
    """
    Levels of decision-making authority.
    Used to define transfer scope.
    """
    AUTOMATED_SYSTEM = "AUTOMATED_SYSTEM"
    INTERNAL_ARBITER = "INTERNAL_ARBITER"
    POLICY_ENGINE = "POLICY_ENGINE"
    HUMAN_OPERATOR = "HUMAN_OPERATOR"
    HUMAN_MANAGER = "HUMAN_MANAGER"
    HUMAN_EXECUTIVE = "HUMAN_EXECUTIVE"
    EXTERNAL_AUTHORITY = "EXTERNAL_AUTHORITY"


class ReversibilityStatus(Enum):
    """
    Whether escalation can be reversed if conditions change.
    """
    FULLY_REVERSIBLE = "FULLY_REVERSIBLE"
    CONDITIONALLY_REVERSIBLE = "CONDITIONALLY_REVERSIBLE"
    IRREVERSIBLE = "IRREVERSIBLE"


# =============================================================================
# TRIGGER EVIDENCE STRUCTURES
# =============================================================================

@dataclass(frozen=True)
class EscalationTrigger:
    """
    Provable condition that justifies escalation.
    Must include evidence, not just assertion.
    """
    trigger_type: EscalationTriggerType
    trigger_timestamp: datetime
    
    # Evidence (REQUIRED - no triggers without proof)
    evidence_summary: str
    evidence_hash: str  # Hash of evidence for verification
    
    # Context
    severity_score: float  # 0.0-1.0
    confidence_level: float  # 0.0-1.0
    
    # References
    conflict_ids: FrozenSet[str]
    deadlock_ids: FrozenSet[str]
    constraint_ids: FrozenSet[str]
    
    # Thresholds (for threshold-based triggers)
    threshold_value: Optional[float] = None
    actual_value: Optional[float] = None
    
    def __post_init__(self):
        """Validate trigger."""
        if not 0.0 <= self.severity_score <= 1.0:
            raise ValueError(f"severity_score must be 0.0-1.0, got {self.severity_score}")
        if not 0.0 <= self.confidence_level <= 1.0:
            raise ValueError(f"confidence_level must be 0.0-1.0, got {self.confidence_level}")
        if not self.evidence_summary:
            raise ValueError("evidence_summary cannot be empty")
    
    @property
    def is_critical(self) -> bool:
        """True if trigger is critical severity."""
        return self.severity_score >= 0.9
    
    @property
    def threshold_exceeded(self) -> bool:
        """True if threshold was exceeded (for threshold triggers)."""
        if self.threshold_value is not None and self.actual_value is not None:
            return self.actual_value > self.threshold_value
        return False
    
    def to_dict(self) -> dict:
        return {
            "trigger_type": self.trigger_type.value,
            "trigger_timestamp": self.trigger_timestamp.isoformat(),
            "evidence_summary": self.evidence_summary,
            "evidence_hash": self.evidence_hash,
            "severity_score": self.severity_score,
            "confidence_level": self.confidence_level,
            "conflict_ids": list(self.conflict_ids),
            "deadlock_ids": list(self.deadlock_ids),
            "constraint_ids": list(self.constraint_ids),
            "threshold_value": self.threshold_value,
            "actual_value": self.actual_value,
            "flags": {
                "is_critical": self.is_critical,
                "threshold_exceeded": self.threshold_exceeded,
            }
        }


# =============================================================================
# AUTHORITY TRANSFER STRUCTURES
# =============================================================================

@dataclass(frozen=True)
class AuthorityTransfer:
    """
    Explicit specification of authority transfer.
    Defines WHO gets authority and WHAT scope they have.
    """
    transfer_id: str
    transfer_timestamp: datetime
    
    # Authority levels
    from_authority: AuthorityLevel
    to_authority: AuthorityLevel
    
    # Scope of transferred authority
    scope_description: str
    decision_boundaries: FrozenSet[str]  # What can be decided
    constraints: FrozenSet[str]  # Constraints that must be respected
    
    # Reversibility
    reversible: bool
    reentry_conditions: Tuple[str, ...]  # Conditions for reversal
    
    # Timeouts (for bounded transfers)
    timeout_duration: Optional[timedelta] = None
    timeout_action: Optional[str] = None  # What happens on timeout
    
    # Audit
    justification: str = ""
    risk_acceptance: str = ""  # For FAIL_OPEN
    
    def __post_init__(self):
        """Validate transfer."""
        if not self.scope_description:
            raise ValueError("scope_description cannot be empty")
        if self.reversible and not self.reentry_conditions:
            raise ValueError("Reversible transfer must have reentry_conditions")
        if self.timeout_duration and self.timeout_duration.total_seconds() <= 0:
            raise ValueError("timeout_duration must be positive")
    
    @property
    def is_upward_transfer(self) -> bool:
        """True if authority moves to higher level."""
        levels = list(AuthorityLevel)
        from_idx = levels.index(self.from_authority)
        to_idx = levels.index(self.to_authority)
        return to_idx > from_idx
    
    @property
    def has_timeout(self) -> bool:
        """True if transfer has time limit."""
        return self.timeout_duration is not None
    
    def to_dict(self) -> dict:
        return {
            "transfer_id": self.transfer_id,
            "transfer_timestamp": self.transfer_timestamp.isoformat(),
            "from_authority": self.from_authority.value,
            "to_authority": self.to_authority.value,
            "scope_description": self.scope_description,
            "decision_boundaries": list(self.decision_boundaries),
            "constraints": list(self.constraints),
            "reversible": self.reversible,
            "reentry_conditions": list(self.reentry_conditions),
            "timeout_duration": str(self.timeout_duration) if self.timeout_duration else None,
            "timeout_action": self.timeout_action,
            "justification": self.justification,
            "risk_acceptance": self.risk_acceptance,
            "flags": {
                "is_upward": self.is_upward_transfer,
                "has_timeout": self.has_timeout,
            }
        }


# =============================================================================
# REENTRY CONDITIONS (REVERSIBILITY)
# =============================================================================

@dataclass(frozen=True)
class ReentryCondition:
    """
    Condition that allows escalation reversal.
    System can reclaim authority when conditions met.
    """
    condition_id: str
    condition_type: str  # "deadlock_resolved", "confidence_restored", etc.
    description: str
    
    # Evaluation criteria
    check_function: str  # Name of function to evaluate condition
    check_parameters: Dict[str, Any]
    
    # Thresholds for reversal
    confidence_threshold: Optional[float] = None
    severity_threshold: Optional[float] = None
    
    # Temporal constraints
    minimum_wait_time: Optional[timedelta] = None
    reevaluation_interval: Optional[timedelta] = None
    
    def to_dict(self) -> dict:
        return {
            "condition_id": self.condition_id,
            "condition_type": self.condition_type,
            "description": self.description,
            "check_function": self.check_function,
            "check_parameters": self.check_parameters,
            "confidence_threshold": self.confidence_threshold,
            "severity_threshold": self.severity_threshold,
            "minimum_wait_time": str(self.minimum_wait_time) if self.minimum_wait_time else None,
            "reevaluation_interval": str(self.reevaluation_interval) if self.reevaluation_interval else None,
        }


# =============================================================================
# ESCALATION DECISION (PRIMARY OUTPUT)
# =============================================================================

@dataclass
class EscalationDecision:
    """
    Primary escalation decision output.
    Represents a complete authority transfer specification.
    
    INVARIANTS:
    - escalation_id is globally unique
    - triggers is non-empty (no escalation without cause)
    - authority_transfer is explicit
    - audit_log_entry is complete
    """
    
    # Identification
    escalation_id: str
    escalation_class: EscalationClass
    decision_timestamp: datetime
    
    # Triggers (REQUIRED - must have at least one)
    triggers: Tuple[EscalationTrigger, ...]
    
    # Authority transfer (REQUIRED)
    authority_transfer: AuthorityTransfer
    
    # Scope
    scope_of_decision: str
    affected_conflicts: FrozenSet[str]
    affected_entities: FrozenSet[str]
    
    # Reversibility
    reversibility_status: ReversibilityStatus
    reentry_conditions: Tuple[ReentryCondition, ...]
    
    # Risk and compliance
    risk_level: float  # 0.0-1.0
    compliance_notes: str
    
    # Audit trail (REQUIRED)
    audit_log_entry: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    decision_duration_ms: int = 0
    reproducibility_hash: str = ""
    
    def __post_init__(self):
        """Validate and compute hash."""
        self._validate()
        if not self.reproducibility_hash:
            self.reproducibility_hash = self._compute_hash()
        if not self.audit_log_entry:
            self.audit_log_entry = self._build_audit_entry()
    
    def _validate(self) -> None:
        """Enforce invariants."""
        if not self.escalation_id:
            raise ValueError("escalation_id cannot be empty")
        
        if not self.triggers:
            raise ValueError("Must have at least one trigger")
        
        if not self.scope_of_decision:
            raise ValueError("scope_of_decision cannot be empty")
        
        if not 0.0 <= self.risk_level <= 1.0:
            raise ValueError(f"risk_level must be 0.0-1.0, got {self.risk_level}")
        
        # Reversible escalations must have reentry conditions
        if self.reversibility_status == ReversibilityStatus.FULLY_REVERSIBLE:
            if not self.reentry_conditions:
                raise ValueError("Fully reversible escalation must have reentry conditions")
    
    def _compute_hash(self) -> str:
        """Compute reproducibility hash."""
        hasher = hashlib.sha256()
        
        data = (
            self.escalation_class.value,
            tuple(t.trigger_type.value for t in self.triggers),
            self.authority_transfer.from_authority.value,
            self.authority_transfer.to_authority.value,
            tuple(sorted(self.affected_conflicts)),
        )
        
        for item in data:
            hasher.update(str(item).encode('utf-8'))
        
        return hasher.hexdigest()
    
    def _build_audit_entry(self) -> Dict[str, Any]:
        """Build complete audit log entry."""
        return {
            "escalation_id": self.escalation_id,
            "escalation_class": self.escalation_class.value,
            "decision_timestamp": self.decision_timestamp.isoformat(),
            "trigger_summary": [t.trigger_type.value for t in self.triggers],
            "authority_transfer": {
                "from": self.authority_transfer.from_authority.value,
                "to": self.authority_transfer.to_authority.value,
                "scope": self.scope_of_decision,
            },
            "affected_conflicts": list(self.affected_conflicts),
            "reversible": self.reversibility_status.value,
            "risk_level": self.risk_level,
            "compliance_notes": self.compliance_notes,
            "reproducibility_hash": self.reproducibility_hash,
        }
    
    @property
    def requires_human(self) -> bool:
        """True if human involvement required."""
        return self.escalation_class == EscalationClass.HUMAN_REVIEW
    
    @property
    def is_critical(self) -> bool:
        """True if any trigger is critical."""
        return any(t.is_critical for t in self.triggers)
    
    @property
    def is_reversible(self) -> bool:
        """True if escalation can be reversed."""
        return self.reversibility_status != ReversibilityStatus.IRREVERSIBLE
    
    @property
    def max_trigger_severity(self) -> float:
        """Maximum severity across all triggers."""
        return max(t.severity_score for t in self.triggers) if self.triggers else 0.0
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "escalation_id": self.escalation_id,
            "escalation_class": self.escalation_class.value,
            "decision_timestamp": self.decision_timestamp.isoformat(),
            "triggers": [t.to_dict() for t in self.triggers],
            "authority_transfer": self.authority_transfer.to_dict(),
            "scope_of_decision": self.scope_of_decision,
            "affected_conflicts": list(self.affected_conflicts),
            "affected_entities": list(self.affected_entities),
            "reversibility_status": self.reversibility_status.value,
            "reentry_conditions": [rc.to_dict() for rc in self.reentry_conditions],
            "risk_level": self.risk_level,
            "compliance_notes": self.compliance_notes,
            "audit_log_entry": self.audit_log_entry,
            "decision_duration_ms": self.decision_duration_ms,
            "reproducibility_hash": self.reproducibility_hash,
            "flags": {
                "requires_human": self.requires_human,
                "is_critical": self.is_critical,
                "is_reversible": self.is_reversible,
                "max_severity": self.max_trigger_severity,
            }
        }
    
    def to_json(self) -> str:
        """Serialize to JSON."""
        return json.dumps(self.to_dict(), indent=2, default=str)


# =============================================================================
# ESCALATION POLICY STRUCTURES
# =============================================================================

@dataclass(frozen=True)
class EscalationPolicy:
    """
    Policy that governs when and how escalation occurs.
    Codifies organizational rules for authority transfer.
    """
    policy_id: str
    policy_name: str
    description: str
    
    # Trigger thresholds
    severity_threshold: float  # Escalate if conflict severity > this
    confidence_threshold: float  # Escalate if confidence < this
    
    # Escalation preferences (ordered by preference)
    preferred_escalation_classes: Tuple[EscalationClass, ...]
    
    # Constraints
    allowed_authorities: FrozenSet[AuthorityLevel]
    forbidden_authorities: FrozenSet[AuthorityLevel]
    
    # Timeouts
    max_defer_duration: Optional[timedelta] = None
    max_human_response_time: Optional[timedelta] = None
    
    # Risk tolerance
    risk_tolerance: float = 0.5  # 0.0-1.0
    
    # Compliance
    compliance_requirements: FrozenSet[str] = field(default_factory=frozenset)
    
    def __post_init__(self):
        """Validate policy."""
        if not 0.0 <= self.severity_threshold <= 1.0:
            raise ValueError("severity_threshold must be 0.0-1.0")
        if not 0.0 <= self.confidence_threshold <= 1.0:
            raise ValueError("confidence_threshold must be 0.0-1.0")
        if not 0.0 <= self.risk_tolerance <= 1.0:
            raise ValueError("risk_tolerance must be 0.0-1.0")
        if not self.preferred_escalation_classes:
            raise ValueError("Must have at least one preferred escalation class")
    
    def allows_escalation_class(self, escalation_class: EscalationClass) -> bool:
        """Check if escalation class is allowed by policy."""
        return escalation_class in self.preferred_escalation_classes
    
    def allows_authority_level(self, authority: AuthorityLevel) -> bool:
        """Check if authority level is allowed by policy."""
        if authority in self.forbidden_authorities:
            return False
        if self.allowed_authorities:
            return authority in self.allowed_authorities
        return True
    
    @property
    def hard_deadlock_threshold(self) -> float:
        """Alias for severity_threshold (for backward compatibility)."""
        return self.severity_threshold
    
    @property
    def high_severity_threshold(self) -> float:
        """Alias for severity_threshold (for backward compatibility)."""
        return self.severity_threshold
    
    def to_dict(self) -> dict:
        return {
            "policy_id": self.policy_id,
            "policy_name": self.policy_name,
            "description": self.description,
            "severity_threshold": self.severity_threshold,
            "confidence_threshold": self.confidence_threshold,
            "preferred_escalation_classes": [ec.value for ec in self.preferred_escalation_classes],
            "allowed_authorities": [a.value for a in self.allowed_authorities],
            "forbidden_authorities": [a.value for a in self.forbidden_authorities],
            "max_defer_duration": str(self.max_defer_duration) if self.max_defer_duration else None,
            "max_human_response_time": str(self.max_human_response_time) if self.max_human_response_time else None,
            "risk_tolerance": self.risk_tolerance,
            "compliance_requirements": list(self.compliance_requirements),
        }


# =============================================================================
# ESCALATION CONTEXT (INPUT)
# =============================================================================

@dataclass
class EscalationContext:
    """
    Input context for escalation decision.
    Aggregates all information needed to make escalation decision.
    Supports both new and legacy parameter styles for backward compatibility.
    """
    
    # Request tracking (for traceability and test compatibility)
    request_id: Optional[str] = None
    timestamp: Optional[datetime] = None
    
    # Conflict information
    conflict_ids: FrozenSet[str] = field(default_factory=frozenset)
    conflict_severity_scores: Dict[str, float] = field(default_factory=dict)
    conflict_types: Optional[Dict[str, str]] = None  # Legacy field
    
    # Legacy parameter for backward compatibility
    severity_scores: Optional[Dict[str, float]] = None
    
    # Deadlock information
    deadlock_ids: FrozenSet[str] = field(default_factory=frozenset)
    deadlock_types: Dict[str, str] = field(default_factory=dict)
    
    # Weight/confidence information
    entity_confidence_scores: Dict[str, float] = field(default_factory=dict)
    weight_spread: float = 0.0
    
    # Constraint information
    active_constraints: FrozenSet[str] = field(default_factory=frozenset)
    violated_constraints: FrozenSet[str] = field(default_factory=frozenset)
    
    # System state (support both old and new names)
    current_authority: AuthorityLevel = AuthorityLevel.AUTOMATED_SYSTEM
    current_authority_level: Optional[AuthorityLevel] = None  # Legacy name
    resolution_attempts: int = 0
    system_uptime: timedelta = field(default_factory=lambda: timedelta(seconds=0))
    
    # Policy
    active_policy: Optional[EscalationPolicy] = None
    
    # History (support both tuple and int for backward compat)
    previous_escalations: Any = field(default_factory=tuple)
    available_authority_levels: Optional[FrozenSet[AuthorityLevel]] = None  # Legacy field
    
    # Legacy field for indicating hard deadlock in test setup
    has_hard_deadlock: Optional[bool] = None
    
    def __post_init__(self):
        """Post-initialization processing."""
        # Migrate legacy parameter names
        if self.current_authority_level and self.current_authority_level != AuthorityLevel.AUTOMATED_SYSTEM:
            object.__setattr__(self, 'current_authority', self.current_authority_level)
        
        # Migrate severity_scores to conflict_severity_scores if provided
        if self.severity_scores and not self.conflict_severity_scores:
            object.__setattr__(self, 'conflict_severity_scores', self.severity_scores)
        
        # Convert previous_escalations to tuple if it's not an int (preserve ints for backward compat)
        if not isinstance(self.previous_escalations, (int, tuple)):
            object.__setattr__(self, 'previous_escalations', tuple(self.previous_escalations) if self.previous_escalations else tuple())
        
        # Ensure active_policy is set
        if not self.active_policy:
            from S_TIER_LLM_CORE.governance.escalation_models import BALANCED_POLICY
            object.__setattr__(self, 'active_policy', BALANCED_POLICY)
    
    def get_has_hard_deadlock(self) -> bool:
        """Check if any hard deadlock exists."""
        # Check if override was set (for tests)
        if self.has_hard_deadlock is not None:
            return self.has_hard_deadlock
        # Otherwise check deadlock types
        return any(
            "HARD_DEADLOCK" in dt.upper()
            for dt in self.deadlock_types.values()
        )
    
    @property
    def max_conflict_severity(self) -> float:
        """Maximum conflict severity."""
        return max(self.conflict_severity_scores.values()) if self.conflict_severity_scores else 0.0
    
    @property
    def min_entity_confidence(self) -> float:
        """Minimum entity confidence."""
        return min(self.entity_confidence_scores.values()) if self.entity_confidence_scores else 1.0
    
    @property
    def has_policy_violations(self) -> bool:
        """Check if policy constraints violated."""
        return len(self.violated_constraints) > 0
    
    def to_dict(self) -> dict:
        return {
            "conflict_ids": list(self.conflict_ids),
            "conflict_severity_scores": self.conflict_severity_scores,
            "deadlock_ids": list(self.deadlock_ids),
            "deadlock_types": self.deadlock_types,
            "entity_confidence_scores": self.entity_confidence_scores,
            "weight_spread": self.weight_spread,
            "active_constraints": list(self.active_constraints),
            "violated_constraints": list(self.violated_constraints),
            "current_authority": self.current_authority.value,
            "resolution_attempts": self.resolution_attempts,
            "system_uptime": str(self.system_uptime),
            "active_policy": self.active_policy.to_dict(),
            "previous_escalations": list(self.previous_escalations),
            "flags": {
                "has_hard_deadlock": self.has_hard_deadlock,
                "max_severity": self.max_conflict_severity,
                "min_confidence": self.min_entity_confidence,
                "has_policy_violations": self.has_policy_violations,
            }
        }


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def generate_escalation_id() -> str:
    """Generate unique escalation identifier."""
    return f"ESC-{uuid.uuid4().hex[:16].upper()}"


def generate_transfer_id() -> str:
    """Generate unique transfer identifier."""
    return f"XFER-{uuid.uuid4().hex[:16].upper()}"


def compute_escalation_risk(
    escalation_class: Optional[EscalationClass] = None,
    trigger_severity: Optional[float] = None,
    authority_level: Optional[AuthorityLevel] = None,
    severity_scores: Optional[Dict[str, float]] = None,
    has_deadlock: Optional[bool] = None,
    previous_escalations: Optional[Any] = None,
) -> float:
    """
    Compute risk level for escalation.
    
    Args:
        escalation_class: Class of escalation
        trigger_severity: Severity of triggering condition (0.0-1.0)
        authority_level: Authority level being escalated to
        severity_scores: Dict of severity scores (for compatibility)
        has_deadlock: Whether a deadlock exists (increases risk)
        previous_escalations: Number of previous escalations (increases risk)
    
    Returns:
        Risk score 0.0-1.0
    """
    # Start with base risk
    risk = 0.5
    
    # Handle legacy severity_scores parameter
    if severity_scores:
        trigger_severity = max(severity_scores.values()) if severity_scores else 0.5
    elif not trigger_severity:
        trigger_severity = 0.5
    
    # Handle escalation class
    if escalation_class:
        class_risk = {
            EscalationClass.INTERNAL_ARBITER: 0.2,
            EscalationClass.POLICY_ENGINE: 0.3,
            EscalationClass.HUMAN_REVIEW: 0.4,
            EscalationClass.DEFER_AND_MONITOR: 0.5,
            EscalationClass.FAIL_CLOSED: 0.1,
            EscalationClass.FAIL_OPEN: 0.9,
        }
        risk = class_risk.get(escalation_class, 0.5)
    
    # Adjust for trigger severity
    risk = risk * 0.7 + trigger_severity * 0.3
    
    # Adjust for authority level
    if authority_level:
        authority_risk = {
            AuthorityLevel.AUTOMATED_SYSTEM: 0.0,
            AuthorityLevel.INTERNAL_ARBITER: 0.1,
            AuthorityLevel.POLICY_ENGINE: 0.2,
            AuthorityLevel.HUMAN_OPERATOR: 0.3,
            AuthorityLevel.HUMAN_MANAGER: 0.4,
            AuthorityLevel.HUMAN_EXECUTIVE: 0.5,
            AuthorityLevel.EXTERNAL_AUTHORITY: 0.6,
        }
        auth_risk = authority_risk.get(authority_level, 0.3)
        risk = risk * 0.8 + auth_risk * 0.2
    
    # Increase risk if deadlock exists
    if has_deadlock:
        risk = risk * 1.2
    
    # Increase risk based on previous escalations
    if previous_escalations:
        # Convert to int if needed
        try:
            num_escalations = int(previous_escalations) if not isinstance(previous_escalations, int) else previous_escalations
        except (TypeError, ValueError):
            num_escalations = 0
        risk = risk + (0.1 * num_escalations)
    
    return min(1.0, max(0.0, risk))




def determine_reversibility(
    escalation_class: EscalationClass,
    has_reentry_conditions: Optional[bool] = None,
    has_side_effects: Optional[bool] = None,
) -> ReversibilityStatus:
    """
    Determine reversibility status for escalation.
    
    Args:
        escalation_class: Class of escalation
        has_reentry_conditions: Whether reentry conditions exist
        has_side_effects: Whether escalation has side effects (for compatibility)
    """
    # Legacy parameter: if has_side_effects is provided, use it
    if has_side_effects is not None:
        has_reentry_conditions = not has_side_effects
    elif has_reentry_conditions is None:
        has_reentry_conditions = False
    if escalation_class == EscalationClass.FAIL_OPEN:
        # FAIL_OPEN is usually irreversible (action taken)
        return ReversibilityStatus.IRREVERSIBLE
    
    if escalation_class == EscalationClass.FAIL_CLOSED:
        # FAIL_CLOSED is fully reversible (no action taken)
        return ReversibilityStatus.FULLY_REVERSIBLE
    
    if escalation_class == EscalationClass.DEFER_AND_MONITOR:
        # Defer is fully reversible
        return ReversibilityStatus.FULLY_REVERSIBLE
    
    if has_reentry_conditions:
        return ReversibilityStatus.CONDITIONALLY_REVERSIBLE
    
    return ReversibilityStatus.CONDITIONALLY_REVERSIBLE


# =============================================================================
# DEFAULT POLICIES
# =============================================================================

# Conservative policy - prefer safe escalation
CONSERVATIVE_POLICY = EscalationPolicy(
    policy_id="POLICY_CONSERVATIVE",
    policy_name="CONSERVATIVE",
    description="Prefer human review and fail-closed over automated decisions",
    severity_threshold=0.5,
    confidence_threshold=0.7,
    preferred_escalation_classes=(
        EscalationClass.HUMAN_REVIEW,
        EscalationClass.FAIL_CLOSED,
        EscalationClass.POLICY_ENGINE,
        EscalationClass.DEFER_AND_MONITOR,
        EscalationClass.INTERNAL_ARBITER,
    ),
    allowed_authorities=frozenset([
        AuthorityLevel.HUMAN_OPERATOR,
        AuthorityLevel.HUMAN_MANAGER,
        AuthorityLevel.POLICY_ENGINE,
    ]),
    forbidden_authorities=frozenset([AuthorityLevel.AUTOMATED_SYSTEM]),
    max_defer_duration=timedelta(hours=24),
    max_human_response_time=timedelta(hours=4),
    risk_tolerance=0.2,
    compliance_requirements=frozenset(["audit_trail", "human_approval"]),
)

# Balanced policy - mix of automated and human
BALANCED_POLICY = EscalationPolicy(
    policy_id="POLICY_BALANCED",
    policy_name="BALANCED",
    description="Balance automated and human decision-making",
    severity_threshold=0.7,
    confidence_threshold=0.5,
    preferred_escalation_classes=(
        EscalationClass.INTERNAL_ARBITER,
        EscalationClass.POLICY_ENGINE,
        EscalationClass.DEFER_AND_MONITOR,
        EscalationClass.HUMAN_REVIEW,
        EscalationClass.FAIL_CLOSED,
    ),
    allowed_authorities=frozenset([
        AuthorityLevel.INTERNAL_ARBITER,
        AuthorityLevel.POLICY_ENGINE,
        AuthorityLevel.HUMAN_OPERATOR,
    ]),
    forbidden_authorities=frozenset(),
    max_defer_duration=timedelta(hours=12),
    max_human_response_time=timedelta(hours=2),
    risk_tolerance=0.5,
    compliance_requirements=frozenset(["audit_trail"]),
)

# Aggressive policy - prefer automated action
AGGRESSIVE_POLICY = EscalationPolicy(
    policy_id="POLICY_AGGRESSIVE",
    policy_name="AGGRESSIVE",
    description="Prefer automated decisions and action over waiting",
    severity_threshold=0.8,
    confidence_threshold=0.3,
    preferred_escalation_classes=(
        EscalationClass.INTERNAL_ARBITER,
        EscalationClass.FAIL_OPEN,
        EscalationClass.POLICY_ENGINE,
        EscalationClass.DEFER_AND_MONITOR,
        EscalationClass.HUMAN_REVIEW,
    ),
    allowed_authorities=frozenset([
        AuthorityLevel.AUTOMATED_SYSTEM,
        AuthorityLevel.INTERNAL_ARBITER,
        AuthorityLevel.POLICY_ENGINE,
    ]),
    forbidden_authorities=frozenset([AuthorityLevel.EXTERNAL_AUTHORITY]),
    max_defer_duration=timedelta(hours=2),
    max_human_response_time=timedelta(hours=1),
    risk_tolerance=0.7,
    compliance_requirements=frozenset(["audit_trail"]),
)


# =============================================================================
# TYPE ALIASES
# =============================================================================

EscalationSet = Tuple[EscalationDecision, ...]
TriggerSet = Tuple[EscalationTrigger, ...]
ReentryConditionSet = Tuple[ReentryCondition, ...]
