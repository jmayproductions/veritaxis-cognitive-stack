"""
Deadlock Detection & Stalemate Analysis - Data Models
======================================================
Production-grade deadlock detection for S_TIER_LLM_CORE governance.

This module defines:
- Deadlock type enumeration (10 canonical types)
- State representation (hashable, comparable)
- Proof trace structures (audit trail)
- Deadlock detection results

Design Principles:
- State must be hashable and comparable across time
- Every deadlock requires explicit proof
- No timeouts as logic substitutes
- Deterministic detection only
- Prevent system from lying to itself

Migrated from: llm_framework/enterprise/governance/deadlock_models.py
"""

from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, FrozenSet, List, Optional, Tuple


# =============================================================================
# DEADLOCK TYPE ENUMERATION (CANONICAL)
# =============================================================================

class DeadlockType(Enum):
    """
    Canonical deadlock taxonomy.
    Each type represents a distinct impossibility condition.
    
    INVARIANT: These represent PROVABLE impossibilities, not heuristics.
    """
    
    # No resolution path exists without violating a hard constraint
    HARD_DEADLOCK = "HARD_DEADLOCK"
    
    # Resolution possible only by violating soft preferences/heuristics
    SOFT_DEADLOCK = "SOFT_DEADLOCK"
    
    # Equal-priority entities block each other permanently
    PRIORITY_LOCK = "PRIORITY_LOCK"
    
    # Conflict escalates but re-enters the same state
    ESCALATION_LOOP = "ESCALATION_LOOP"
    
    # Overrides create a closed loop (A→B→C→A)
    OVERRIDE_CYCLE = "OVERRIDE_CYCLE"
    
    # Waiting for time-based decay that never meaningfully changes weights
    TEMPORAL_STALEMATE = "TEMPORAL_STALEMATE"
    
    # System appears to advance but state hash is unchanged
    FALSE_PROGRESS = "FALSE_PROGRESS"
    
    # Multiple conflicts create circular dependency
    CROSS_CONFLICT_DEADLOCK = "CROSS_CONFLICT_DEADLOCK"
    
    # Constraint set is internally inconsistent
    CONSTRAINT_CONTRADICTION = "CONSTRAINT_CONTRADICTION"
    
    # All resolution attempts have been exhausted
    EXHAUSTION_DEADLOCK = "EXHAUSTION_DEADLOCK"


class EscalationClass(Enum):
    """
    Recommended escalation approach for each deadlock type.
    This is NOT the escalation itself, just the category.
    """
    CONSTRAINT_RELAXATION = "CONSTRAINT_RELAXATION"
    HUMAN_JUDGMENT = "HUMAN_JUDGMENT"
    PRIORITY_OVERRIDE = "PRIORITY_OVERRIDE"
    TIMEOUT_FORCED_DECISION = "TIMEOUT_FORCED_DECISION"
    CYCLE_BREAKER = "CYCLE_BREAKER"
    SYSTEM_HALT = "SYSTEM_HALT"
    EXTERNAL_INPUT_REQUIRED = "EXTERNAL_INPUT_REQUIRED"
    POLICY_CHANGE_REQUIRED = "POLICY_CHANGE_REQUIRED"


class StateTransitionType(Enum):
    """Types of state transitions that can occur."""
    INITIAL = "INITIAL"
    WEIGHT_CALCULATION = "WEIGHT_CALCULATION"
    RESOLUTION_ATTEMPT = "RESOLUTION_ATTEMPT"
    OVERRIDE_APPLICATION = "OVERRIDE_APPLICATION"
    CONSTRAINT_CHECK = "CONSTRAINT_CHECK"
    ESCALATION = "ESCALATION"
    TEMPORAL_DECAY = "TEMPORAL_DECAY"
    EXTERNAL_UPDATE = "EXTERNAL_UPDATE"


# =============================================================================
# STATE REPRESENTATION
# =============================================================================

@dataclass(frozen=True)
class ConflictState:
    """
    Immutable snapshot of conflict state at a point in time.
    Must be hashable and comparable for deadlock detection.
    
    CRITICAL: Two states with same hash MUST be truly identical.
    """
    
    # Conflict identification
    conflict_id: str
    state_timestamp: datetime
    
    # Entity weights (frozen for immutability)
    entity_weights: FrozenSet[Tuple[str, float]]  # (entity_id, composite_weight)
    
    # Active constraints
    active_constraints: FrozenSet[str]  # constraint IDs that must be satisfied
    
    # Active overrides
    active_overrides: FrozenSet[str]  # override IDs currently applied
    
    # Resolution attempts made
    resolution_attempts_count: int
    last_resolution_strategy: Optional[str]
    
    # Metadata for analysis
    highest_weight_entity: str
    weight_spread: float  # difference between highest and lowest
    average_confidence: float
    
    # State hash (deterministic)
    state_hash: str = field(default="")
    
    def __post_init__(self):
        """Compute state hash if not provided."""
        if not self.state_hash:
            # Use object.__setattr__ for frozen dataclass
            object.__setattr__(self, 'state_hash', self._compute_hash())
    
    def _compute_hash(self) -> str:
        """
        Compute deterministic hash of state.
        Same state MUST produce same hash.
        """
        hasher = hashlib.sha256()
        
        # Hash in deterministic order
        data = [
            self.conflict_id,
            # Sort entity weights for consistency
            tuple(sorted(self.entity_weights)),
            tuple(sorted(self.active_constraints)),
            tuple(sorted(self.active_overrides)),
            self.resolution_attempts_count,
            self.last_resolution_strategy or "none",
            self.highest_weight_entity,
            f"{self.weight_spread:.6f}",
            f"{self.average_confidence:.6f}",
        ]
        
        for item in data:
            hasher.update(str(item).encode('utf-8'))
        
        return hasher.hexdigest()
    
    def __hash__(self) -> int:
        """Hash based on state_hash."""
        return hash(self.state_hash)
    
    def __eq__(self, other) -> bool:
        """Equality based on state_hash."""
        if not isinstance(other, ConflictState):
            return False
        return self.state_hash == other.state_hash
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "conflict_id": self.conflict_id,
            "state_timestamp": self.state_timestamp.isoformat(),
            "entity_weights": dict(self.entity_weights),
            "active_constraints": list(self.active_constraints),
            "active_overrides": list(self.active_overrides),
            "resolution_attempts_count": self.resolution_attempts_count,
            "last_resolution_strategy": self.last_resolution_strategy,
            "highest_weight_entity": self.highest_weight_entity,
            "weight_spread": self.weight_spread,
            "average_confidence": self.average_confidence,
            "state_hash": self.state_hash
        }


@dataclass(frozen=True)
class SystemState:
    """
    Global system state across all conflicts.
    Used for detecting cross-conflict deadlocks.
    """
    
    state_timestamp: datetime
    conflict_states: FrozenSet[ConflictState]
    global_constraints: FrozenSet[str]
    resolution_history_length: int
    
    # System-level metrics
    total_conflicts: int
    unresolved_conflicts: int
    blocked_conflicts: int
    
    system_state_hash: str = field(default="")
    
    def __post_init__(self):
        """Compute system state hash."""
        if not self.system_state_hash:
            object.__setattr__(self, 'system_state_hash', self._compute_hash())
    
    def _compute_hash(self) -> str:
        """Compute deterministic hash of entire system state."""
        hasher = hashlib.sha256()
        
        # Hash all conflict states
        conflict_hashes = sorted(cs.state_hash for cs in self.conflict_states)
        
        data = [
            tuple(conflict_hashes),
            tuple(sorted(self.global_constraints)),
            self.resolution_history_length,
            self.total_conflicts,
            self.unresolved_conflicts,
            self.blocked_conflicts,
        ]
        
        for item in data:
            hasher.update(str(item).encode('utf-8'))
        
        return hasher.hexdigest()
    
    def __hash__(self) -> int:
        return hash(self.system_state_hash)
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, SystemState):
            return False
        return self.system_state_hash == other.system_state_hash


# =============================================================================
# PROOF TRACE STRUCTURES
# =============================================================================

@dataclass
class StateTransition:
    """
    A single state transition in the proof trace.
    Shows how system moved from one state to another.
    """
    from_state: ConflictState
    to_state: ConflictState
    transition_type: StateTransitionType
    action_taken: str  # Human-readable description
    timestamp: datetime
    
    # Analysis
    is_progress: bool  # Did this actually advance resolution?
    state_changed: bool  # Did state hash change?
    
    def to_dict(self) -> dict:
        return {
            "from_state_hash": self.from_state.state_hash,
            "to_state_hash": self.to_state.state_hash,
            "transition_type": self.transition_type.value,
            "action_taken": self.action_taken,
            "timestamp": self.timestamp.isoformat(),
            "is_progress": self.is_progress,
            "state_changed": self.state_changed
        }


@dataclass
class DeadlockProof:
    """
    Explicit proof that a deadlock exists.
    This is NOT a heuristic - it's mathematical proof.
    """
    proof_type: str  # "cycle_detected", "constraint_impossible", "fixed_point", etc.
    proof_steps: Tuple[str, ...]  # Step-by-step logical proof
    state_trace: Tuple[StateTransition, ...]  # Actual state transitions
    involved_entities: FrozenSet[str]
    blocking_constraints: FrozenSet[str]
    
    # Evidence
    cycle_path: Optional[Tuple[str, ...]] = None  # For cycle-based deadlocks
    constraint_violations: Optional[Dict[str, str]] = None  # For constraint deadlocks
    fixed_point_state: Optional[str] = None  # For stalemate deadlocks
    
    def to_dict(self) -> dict:
        return {
            "proof_type": self.proof_type,
            "proof_steps": list(self.proof_steps),
            "state_trace": [st.to_dict() for st in self.state_trace],
            "involved_entities": list(self.involved_entities),
            "blocking_constraints": list(self.blocking_constraints),
            "cycle_path": list(self.cycle_path) if self.cycle_path else None,
            "constraint_violations": self.constraint_violations,
            "fixed_point_state": self.fixed_point_state
        }


# =============================================================================
# DEADLOCK DETECTION RESULT (PRIMARY OUTPUT)
# =============================================================================

@dataclass
class DetectedDeadlock:
    """
    Primary deadlock detection result.
    Represents a PROVEN deadlock with full audit trail.
    
    INVARIANTS:
    - deadlock_id is globally unique
    - proof is non-empty (no deadlock without proof)
    - escape_hatch_required is explicitly set
    """
    
    # Identification
    deadlock_id: str
    deadlock_type: DeadlockType
    detected_at: datetime
    
    # Scope
    involved_conflicts: Tuple[str, ...]  # conflict_ids
    involved_entities: FrozenSet[str]  # entity_ids
    
    # Proof (REQUIRED - no deadlock without proof)
    proof: DeadlockProof
    
    # Constraints
    blocking_constraints: FrozenSet[str]  # Which constraints block resolution
    violated_constraints: FrozenSet[str]  # Which would be violated by any resolution
    
    # Analysis
    escape_hatch_required: bool  # True = needs external intervention
    severity: float  # 0.0-1.0, how severe is this deadlock
    is_permanent: bool  # True = will never resolve without intervention
    
    # Recommendation
    recommended_escalation_class: EscalationClass
    
    # Context
    current_state: ConflictState
    state_history: Tuple[ConflictState, ...]
    
    # Metadata
    detection_duration_ms: int
    reproducibility_hash: str = field(default="")
    
    def __post_init__(self):
        """Validate and compute hash."""
        self._validate()
        if not self.reproducibility_hash:
            object.__setattr__(self, 'reproducibility_hash', self._compute_hash())
    
    def _validate(self) -> None:
        """Enforce invariants."""
        if not self.deadlock_id:
            raise ValueError("deadlock_id cannot be empty")
        
        if not self.involved_conflicts:
            raise ValueError("Must involve at least one conflict")
        
        if not self.proof.proof_steps:
            raise ValueError("Deadlock requires explicit proof")
        
        if not 0.0 <= self.severity <= 1.0:
            raise ValueError(f"Severity must be 0.0-1.0, got {self.severity}")
    
    def _compute_hash(self) -> str:
        """Compute reproducibility hash."""
        hasher = hashlib.sha256()
        
        data = (
            self.deadlock_type.value,
            tuple(sorted(self.involved_conflicts)),
            tuple(sorted(self.involved_entities)),
            self.current_state.state_hash,
            self.proof.proof_type,
        )
        
        for item in data:
            hasher.update(str(item).encode('utf-8'))
        
        return hasher.hexdigest()
    
    @property
    def requires_human_intervention(self) -> bool:
        """True if human judgment is required."""
        return self.recommended_escalation_class == EscalationClass.HUMAN_JUDGMENT
    
    @property
    def is_critical(self) -> bool:
        """True if severity is critical (>0.8)."""
        return self.severity > 0.8
    
    @property
    def cycle_length(self) -> Optional[int]:
        """Length of cycle if this is a cycle-based deadlock."""
        if self.proof.cycle_path:
            return len(self.proof.cycle_path)
        return None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "deadlock_id": self.deadlock_id,
            "deadlock_type": self.deadlock_type.value,
            "detected_at": self.detected_at.isoformat(),
            "involved_conflicts": list(self.involved_conflicts),
            "involved_entities": list(self.involved_entities),
            "proof": self.proof.to_dict(),
            "blocking_constraints": list(self.blocking_constraints),
            "violated_constraints": list(self.violated_constraints),
            "escape_hatch_required": self.escape_hatch_required,
            "severity": self.severity,
            "is_permanent": self.is_permanent,
            "recommended_escalation_class": self.recommended_escalation_class.value,
            "current_state": self.current_state.to_dict(),
            "state_history_length": len(self.state_history),
            "detection_duration_ms": self.detection_duration_ms,
            "reproducibility_hash": self.reproducibility_hash,
            "flags": {
                "requires_human": self.requires_human_intervention,
                "is_critical": self.is_critical,
                "cycle_length": self.cycle_length,
            }
        }
    
    def to_json(self) -> str:
        """Serialize to JSON."""
        return json.dumps(self.to_dict(), indent=2, default=str)


# =============================================================================
# DEADLOCK ANALYSIS RESULT (BATCH)
# =============================================================================

@dataclass
class DeadlockAnalysisResult:
    """
    Result of analyzing one or more conflicts for deadlocks.
    """
    analysis_id: str
    analysis_timestamp: datetime
    conflicts_analyzed: int
    deadlocks_detected: Tuple[DetectedDeadlock, ...]
    
    # Analysis metrics
    hard_deadlocks: int
    soft_deadlocks: int
    cycles_detected: int
    false_progress_instances: int
    
    # System-level analysis
    system_is_deadlocked: bool
    total_escape_hatches_required: int
    
    analysis_duration_ms: int
    
    @property
    def has_deadlocks(self) -> bool:
        """True if any deadlocks detected."""
        return len(self.deadlocks_detected) > 0
    
    @property
    def has_hard_deadlocks(self) -> bool:
        """True if any hard deadlocks exist."""
        return self.hard_deadlocks > 0
    
    @property
    def critical_deadlocks(self) -> Tuple[DetectedDeadlock, ...]:
        """Return only critical deadlocks."""
        return tuple(d for d in self.deadlocks_detected if d.is_critical)
    
    @property
    def permanent_deadlocks(self) -> Tuple[DetectedDeadlock, ...]:
        """Return only permanent deadlocks."""
        return tuple(d for d in self.deadlocks_detected if d.is_permanent)
    
    def deadlocks_by_type(self, deadlock_type: DeadlockType) -> Tuple[DetectedDeadlock, ...]:
        """Filter deadlocks by type."""
        return tuple(d for d in self.deadlocks_detected if d.deadlock_type == deadlock_type)
    
    def to_dict(self) -> dict:
        return {
            "analysis_id": self.analysis_id,
            "analysis_timestamp": self.analysis_timestamp.isoformat(),
            "conflicts_analyzed": self.conflicts_analyzed,
            "deadlocks_count": len(self.deadlocks_detected),
            "deadlocks": [d.to_dict() for d in self.deadlocks_detected],
            "metrics": {
                "hard_deadlocks": self.hard_deadlocks,
                "soft_deadlocks": self.soft_deadlocks,
                "cycles_detected": self.cycles_detected,
                "false_progress_instances": self.false_progress_instances,
            },
            "system_status": {
                "is_deadlocked": self.system_is_deadlocked,
                "escape_hatches_required": self.total_escape_hatches_required,
            },
            "analysis_duration_ms": self.analysis_duration_ms,
            "flags": {
                "has_deadlocks": self.has_deadlocks,
                "has_hard_deadlocks": self.has_hard_deadlocks,
                "critical_count": len(self.critical_deadlocks),
                "permanent_count": len(self.permanent_deadlocks),
            }
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, default=str)


# =============================================================================
# CONSTRAINT REPRESENTATION
# =============================================================================

@dataclass(frozen=True)
class Constraint:
    """
    Representation of a constraint that must be satisfied.
    """
    constraint_id: str
    constraint_type: str  # "hard", "soft", "preference"
    description: str
    priority: int  # Higher = more important
    
    # For deadlock analysis
    can_be_relaxed: bool
    relaxation_cost: float  # 0.0-1.0, cost of violating this
    
    def __hash__(self) -> int:
        return hash(self.constraint_id)
    
    def to_dict(self) -> dict:
        return {
            "constraint_id": self.constraint_id,
            "constraint_type": self.constraint_type,
            "description": self.description,
            "priority": self.priority,
            "can_be_relaxed": self.can_be_relaxed,
            "relaxation_cost": self.relaxation_cost
        }


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def generate_deadlock_id() -> str:
    """Generate unique deadlock identifier."""
    return f"DEAD-{uuid.uuid4().hex[:16].upper()}"


def generate_analysis_id() -> str:
    """Generate unique analysis identifier."""
    return f"ANLZ-{uuid.uuid4().hex[:16].upper()}"


def compute_deadlock_severity(
    deadlock_type: DeadlockType,
    escape_hatch_required: bool,
    constraint_count: int,
    cycle_length: Optional[int] = None
) -> float:
    """
    Compute severity score for a deadlock.
    
    Base severity by type, modified by characteristics.
    """
    base_severity = {
        DeadlockType.HARD_DEADLOCK: 0.95,
        DeadlockType.SOFT_DEADLOCK: 0.6,
        DeadlockType.PRIORITY_LOCK: 0.7,
        DeadlockType.ESCALATION_LOOP: 0.85,
        DeadlockType.OVERRIDE_CYCLE: 0.8,
        DeadlockType.TEMPORAL_STALEMATE: 0.5,
        DeadlockType.FALSE_PROGRESS: 0.75,
        DeadlockType.CROSS_CONFLICT_DEADLOCK: 0.9,
        DeadlockType.CONSTRAINT_CONTRADICTION: 0.95,
        DeadlockType.EXHAUSTION_DEADLOCK: 0.65,
    }
    
    severity = base_severity.get(deadlock_type, 0.7)
    
    # Modifiers
    if escape_hatch_required:
        severity = min(1.0, severity + 0.1)
    
    if constraint_count > 3:
        severity = min(1.0, severity + 0.05)
    
    if cycle_length and cycle_length <= 2:
        # Tight cycles are worse
        severity = min(1.0, severity + 0.05)
    
    return severity


def determine_escalation_class(deadlock_type: DeadlockType) -> EscalationClass:
    """
    Determine recommended escalation class for deadlock type.
    """
    escalation_map = {
        DeadlockType.HARD_DEADLOCK: EscalationClass.CONSTRAINT_RELAXATION,
        DeadlockType.SOFT_DEADLOCK: EscalationClass.PRIORITY_OVERRIDE,
        DeadlockType.PRIORITY_LOCK: EscalationClass.HUMAN_JUDGMENT,
        DeadlockType.ESCALATION_LOOP: EscalationClass.SYSTEM_HALT,
        DeadlockType.OVERRIDE_CYCLE: EscalationClass.CYCLE_BREAKER,
        DeadlockType.TEMPORAL_STALEMATE: EscalationClass.TIMEOUT_FORCED_DECISION,
        DeadlockType.FALSE_PROGRESS: EscalationClass.SYSTEM_HALT,
        DeadlockType.CROSS_CONFLICT_DEADLOCK: EscalationClass.POLICY_CHANGE_REQUIRED,
        DeadlockType.CONSTRAINT_CONTRADICTION: EscalationClass.CONSTRAINT_RELAXATION,
        DeadlockType.EXHAUSTION_DEADLOCK: EscalationClass.EXTERNAL_INPUT_REQUIRED,
    }
    
    return escalation_map.get(deadlock_type, EscalationClass.HUMAN_JUDGMENT)


# =============================================================================
# TYPE ALIASES
# =============================================================================

DeadlockSet = Tuple[DetectedDeadlock, ...]
StateHistory = Tuple[ConflictState, ...]
ConstraintSet = FrozenSet[Constraint]
