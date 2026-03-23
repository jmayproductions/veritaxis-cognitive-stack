"""
Conflict Resolution Module - Data Models
=========================================
Production-grade conflict taxonomy and data structures.
Migrated from llm_framework/enterprise/governance/

This module defines:
- Conflict type enumeration (canonical, immutable)
- Conflict data structures (machine-readable, auditable)
- Entity representations (signals, rules, agents, overrides)
- Severity classification

Design Principles:
- Zero ambiguity in conflict representation
- Deterministic hashing for reproducibility
- Full traceability for audit/litigation
- No silent failures

Module: S_TIER_LLM_CORE.governance.advanced.conflict_models
"""

from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, FrozenSet, Optional, Tuple


# ═══════════════════════════════════════════════════════════════════════════════
# CONFLICT TYPE ENUMERATION (CANONICAL - DO NOT MODIFY ORDER)
# ═══════════════════════════════════════════════════════════════════════════════

class ConflictType(Enum):
    """
    Canonical conflict taxonomy.
    Each type represents a distinct failure mode in the decision engine.
    
    INVARIANT: These values are used in hashing. Never reorder or remove.
    """
    
    # Two or more signals assert incompatible facts
    SIGNAL_CONFLICT = "SIGNAL_CONFLICT"
    
    # Two rules both fire successfully but produce mutually exclusive decisions
    RULE_CONTRADICTION = "RULE_CONTRADICTION"
    
    # Two rules with equal priority demand different outcomes
    PRIORITY_COLLISION = "PRIORITY_COLLISION"
    
    # Multiple agents produce incompatible decisions for the same context
    AGENT_DISAGREEMENT = "AGENT_DISAGREEMENT"
    
    # Overrides trigger cyclically (A overrides B, B overrides A)
    OVERRIDE_LOOP = "OVERRIDE_LOOP"
    
    # No resolution path exists without violating a constraint
    DEADLOCK = "DEADLOCK"
    
    # Insufficient or probabilistic data prevents confident decision
    AMBIGUOUS_STATE = "AMBIGUOUS_STATE"
    
    # --- EXTENDED TAXONOMY (Edge Cases) ---
    
    # Conflict emerges only after applying overrides
    POST_OVERRIDE_CONFLICT = "POST_OVERRIDE_CONFLICT"
    
    # State at time T conflicts with state at time T+1
    TEMPORAL_CONFLICT = "TEMPORAL_CONFLICT"
    
    # Resolving conflict A creates conflict B
    NESTED_CONFLICT = "NESTED_CONFLICT"
    
    # Agent failed to respond or produced invalid output
    AGENT_FAILURE = "AGENT_FAILURE"
    
    # Required data missing, preventing decision
    DATA_ABSENCE = "DATA_ABSENCE"
    
    # More than 2 entities in mutual conflict (n-way)
    MULTI_PARTY_CONFLICT = "MULTI_PARTY_CONFLICT"
    
    # Constraint violation detected
    CONSTRAINT_VIOLATION = "CONSTRAINT_VIOLATION"


class SeverityLevel(Enum):
    """
    Severity classification for triage and escalation.
    Maps to severity_score ranges.
    """
    CRITICAL = "CRITICAL"      # 0.9 - 1.0: System halt required
    HIGH = "HIGH"              # 0.7 - 0.89: Immediate attention
    MEDIUM = "MEDIUM"          # 0.4 - 0.69: Scheduled resolution
    LOW = "LOW"                # 0.1 - 0.39: Advisory only
    INFORMATIONAL = "INFO"     # 0.0 - 0.09: Logging purposes


class ResolutionClass(Enum):
    """
    Recommended resolution strategy class.
    NOT the resolution itself - just the category of approach.
    """
    PRIORITY_BASED = "PRIORITY_BASED"           # Use priority weights
    VOTING = "VOTING"                           # Multi-agent voting
    ESCALATION = "ESCALATION"                   # Human/higher authority
    TEMPORAL_ORDERING = "TEMPORAL_ORDERING"     # Most recent wins
    CONSTRAINT_RELAXATION = "CONSTRAINT_RELAXATION"  # Loosen constraints
    DATA_ACQUISITION = "DATA_ACQUISITION"       # Get more data
    CYCLE_BREAKING = "CYCLE_BREAKING"           # Break dependency cycle
    AGENT_RETRY = "AGENT_RETRY"                 # Retry failed agent
    MANUAL_OVERRIDE = "MANUAL_OVERRIDE"         # Explicit human decision
    SYSTEM_HALT = "SYSTEM_HALT"                 # Stop processing


class EntityType(Enum):
    """Types of entities that can be involved in conflicts."""
    SIGNAL = "SIGNAL"
    RULE = "RULE"
    AGENT = "AGENT"
    OVERRIDE = "OVERRIDE"
    CONSTRAINT = "CONSTRAINT"
    STATE = "STATE"
    DATA_SOURCE = "DATA_SOURCE"


# ═══════════════════════════════════════════════════════════════════════════════
# ENTITY DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass(frozen=True)
class EntityReference:
    """
    Immutable reference to any entity in the system.
    Used for traceability and conflict attribution.
    """
    entity_type: EntityType
    entity_id: str
    version: Optional[str] = None
    timestamp: Optional[datetime] = None
    source: Optional[str] = None  # Origin system/module
    
    def __hash__(self) -> int:
        return hash((self.entity_type, self.entity_id, self.version))
    
    def to_dict(self) -> dict:
        return {
            "entity_type": self.entity_type.value,
            "entity_id": self.entity_id,
            "version": self.version,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "source": self.source
        }


@dataclass(frozen=True)
class SignalValue:
    """
    Represents a signal assertion.
    Signals are facts asserted by the system or external sources.
    """
    signal_name: str
    value: Any
    confidence: float  # 0.0 - 1.0
    source: EntityReference
    timestamp: datetime
    
    def __hash__(self) -> int:
        # Use JSON serialization for complex values
        value_str = json.dumps(self.value, sort_keys=True, default=str)
        return hash((self.signal_name, value_str, self.source))
    
    def conflicts_with(self, other: SignalValue) -> bool:
        """Check if this signal directly contradicts another."""
        if self.signal_name != other.signal_name:
            return False
        return self.value != other.value


@dataclass(frozen=True)
class RuleDecision:
    """
    Represents a decision produced by a rule.
    """
    rule_id: str
    decision: str  # The actual decision/action
    priority: int
    conditions_met: FrozenSet[str]
    timestamp: datetime
    context_hash: str  # Hash of input context
    
    def __hash__(self) -> int:
        return hash((self.rule_id, self.decision, self.priority, self.context_hash))
    
    def contradicts(self, other: RuleDecision) -> bool:
        """Check if this rule decision contradicts another."""
        # Same context, different decision
        return (self.context_hash == other.context_hash and 
                self.decision != other.decision)


@dataclass(frozen=True)
class AgentOutput:
    """
    Represents output from an agent in the system.
    """
    agent_id: str
    decision: str
    confidence: float
    reasoning: Optional[str]
    timestamp: datetime
    execution_time_ms: int
    success: bool
    error: Optional[str] = None
    
    def __hash__(self) -> int:
        return hash((self.agent_id, self.decision, self.timestamp))


@dataclass(frozen=True)
class Override:
    """
    Represents an override directive.
    """
    override_id: str
    source_entity: EntityReference
    target_entity: EntityReference
    override_value: Any
    priority: int
    valid_from: datetime
    valid_until: Optional[datetime]
    
    def __hash__(self) -> int:
        return hash((self.override_id, self.source_entity, self.target_entity))
    
    def overrides(self, other: Override) -> bool:
        """Check if this override targets the other override."""
        return self.target_entity == EntityReference(
            entity_type=EntityType.OVERRIDE,
            entity_id=other.override_id
        )


# ═══════════════════════════════════════════════════════════════════════════════
# CONFLICT DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ConflictEvidence:
    """
    Evidence supporting the detection of a conflict.
    Machine-readable proof of conflict existence.
    """
    description: str
    data_points: Tuple[Any, ...]
    detection_rule: str  # Which detection algorithm found this
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    def to_dict(self) -> dict:
        return {
            "description": self.description,
            "data_points": [str(dp) for dp in self.data_points],
            "detection_rule": self.detection_rule,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class ConflictContext:
    """
    Full context in which the conflict occurred.
    Used for reproducibility and debugging.
    """
    input_state: dict
    active_rules: Tuple[str, ...]
    active_agents: Tuple[str, ...]
    active_overrides: Tuple[str, ...]
    timestamp: datetime
    trace_id: str  # Correlation ID for distributed tracing
    
    def to_dict(self) -> dict:
        return {
            "input_state": self.input_state,
            "active_rules": list(self.active_rules),
            "active_agents": list(self.active_agents),
            "active_overrides": list(self.active_overrides),
            "timestamp": self.timestamp.isoformat(),
            "trace_id": self.trace_id
        }


@dataclass
class DetectedConflict:
    """
    Primary conflict data structure.
    This is the canonical representation of a detected conflict.
    
    INVARIANTS:
    - conflict_id is globally unique
    - reproducibility_hash is deterministic given same inputs
    - All fields must be populated (no None for required fields)
    """
    
    # Unique identifier for this conflict instance
    conflict_id: str
    
    # Type classification from canonical taxonomy
    conflict_type: ConflictType
    
    # All entities involved in this conflict
    involved_entities: Tuple[EntityReference, ...]
    
    # Severity score: 0.0 (informational) to 1.0 (critical)
    severity_score: float
    
    # Deterministic hash: same inputs MUST produce same hash
    reproducibility_hash: str
    
    # Does this conflict block further processing?
    blocking: bool
    
    # Recommended approach (NOT the resolution)
    recommended_resolution_class: ResolutionClass
    
    # Supporting evidence
    evidence: Tuple[ConflictEvidence, ...]
    
    # Full context for reproducibility
    context: ConflictContext
    
    # Timestamp of detection
    detected_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Parent conflict if this is a nested conflict
    parent_conflict_id: Optional[str] = None
    
    # Child conflicts spawned by attempting to resolve this
    child_conflict_ids: Tuple[str, ...] = field(default_factory=tuple)
    
    def __post_init__(self):
        """Validate invariants after initialization."""
        self._validate()
    
    def _validate(self) -> None:
        """Enforce data invariants."""
        if not self.conflict_id:
            raise ValueError("conflict_id cannot be empty")
        
        if not isinstance(self.conflict_type, ConflictType):
            raise ValueError(f"conflict_type must be ConflictType, got {type(self.conflict_type)}")
        
        if not self.involved_entities:
            raise ValueError("involved_entities cannot be empty")
        
        if not 0.0 <= self.severity_score <= 1.0:
            raise ValueError(f"severity_score must be 0.0-1.0, got {self.severity_score}")
        
        if not self.reproducibility_hash:
            raise ValueError("reproducibility_hash cannot be empty")
        
        if not self.evidence:
            raise ValueError("evidence cannot be empty - conflicts must be provable")
    
    @property
    def severity_level(self) -> SeverityLevel:
        """Derive severity level from score."""
        if self.severity_score >= 0.9:
            return SeverityLevel.CRITICAL
        elif self.severity_score >= 0.7:
            return SeverityLevel.HIGH
        elif self.severity_score >= 0.4:
            return SeverityLevel.MEDIUM
        elif self.severity_score >= 0.1:
            return SeverityLevel.LOW
        else:
            return SeverityLevel.INFORMATIONAL
    
    @property
    def entity_count(self) -> int:
        """Number of entities involved."""
        return len(self.involved_entities)
    
    @property
    def is_multi_party(self) -> bool:
        """True if more than 2 entities are in conflict."""
        return self.entity_count > 2
    
    @property
    def is_nested(self) -> bool:
        """True if this conflict was caused by resolving another."""
        return self.parent_conflict_id is not None
    
    def to_dict(self) -> dict:
        """
        Convert to dictionary for serialization.
        Machine-readable, JSON-compatible output.
        """
        return {
            "conflict_id": self.conflict_id,
            "conflict_type": self.conflict_type.value,
            "involved_entities": [e.to_dict() for e in self.involved_entities],
            "severity_score": self.severity_score,
            "severity_level": self.severity_level.value,
            "reproducibility_hash": self.reproducibility_hash,
            "blocking": self.blocking,
            "recommended_resolution_class": self.recommended_resolution_class.value,
            "evidence": [e.to_dict() for e in self.evidence],
            "context": self.context.to_dict(),
            "detected_at": self.detected_at.isoformat(),
            "parent_conflict_id": self.parent_conflict_id,
            "child_conflict_ids": list(self.child_conflict_ids),
            "is_multi_party": self.is_multi_party,
            "is_nested": self.is_nested,
            "entity_count": self.entity_count
        }
    
    def to_json(self) -> str:
        """Serialize to JSON string."""
        return json.dumps(self.to_dict(), indent=2, default=str)


@dataclass
class ConflictBatch:
    """
    Collection of conflicts detected in a single detection pass.
    Used for batch processing and reporting.
    """
    batch_id: str
    conflicts: Tuple[DetectedConflict, ...]
    detection_timestamp: datetime
    detection_duration_ms: int
    input_hash: str  # Hash of all inputs to detection
    
    @property
    def total_conflicts(self) -> int:
        return len(self.conflicts)
    
    @property
    def blocking_conflicts(self) -> Tuple[DetectedConflict, ...]:
        return tuple(c for c in self.conflicts if c.blocking)
    
    @property
    def critical_conflicts(self) -> Tuple[DetectedConflict, ...]:
        return tuple(c for c in self.conflicts if c.severity_level == SeverityLevel.CRITICAL)
    
    @property
    def has_blocking(self) -> bool:
        return len(self.blocking_conflicts) > 0
    
    def by_type(self, conflict_type: ConflictType) -> Tuple[DetectedConflict, ...]:
        return tuple(c for c in self.conflicts if c.conflict_type == conflict_type)
    
    def by_severity(self, min_score: float) -> Tuple[DetectedConflict, ...]:
        return tuple(c for c in self.conflicts if c.severity_score >= min_score)
    
    def to_dict(self) -> dict:
        return {
            "batch_id": self.batch_id,
            "total_conflicts": self.total_conflicts,
            "blocking_count": len(self.blocking_conflicts),
            "critical_count": len(self.critical_conflicts),
            "conflicts": [c.to_dict() for c in self.conflicts],
            "detection_timestamp": self.detection_timestamp.isoformat(),
            "detection_duration_ms": self.detection_duration_ms,
            "input_hash": self.input_hash
        }


# ═══════════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def generate_conflict_id() -> str:
    """Generate a unique conflict identifier."""
    return f"CONF-{uuid.uuid4().hex[:16].upper()}"


def compute_reproducibility_hash(*args: Any) -> str:
    """
    Compute a deterministic hash from inputs.
    Same inputs MUST always produce the same hash.
    
    Uses SHA-256 for cryptographic stability.
    """
    hasher = hashlib.sha256()
    
    for arg in args:
        if isinstance(arg, (dict, list)):
            serialized = json.dumps(arg, sort_keys=True, default=str)
        else:
            serialized = str(arg)
        hasher.update(serialized.encode('utf-8'))
    
    return hasher.hexdigest()


def compute_severity_score(
    conflict_type: ConflictType,
    entity_count: int,
    has_blocking_entities: bool,
    confidence: float = 1.0
) -> float:
    """
    Compute severity score based on conflict characteristics.
    
    Base scores by type, modified by factors:
    - Entity count (more entities = more severe)
    - Blocking status
    - Detection confidence
    """
    # Base severity by conflict type
    base_scores = {
        ConflictType.SIGNAL_CONFLICT: 0.5,
        ConflictType.RULE_CONTRADICTION: 0.6,
        ConflictType.PRIORITY_COLLISION: 0.5,
        ConflictType.AGENT_DISAGREEMENT: 0.55,
        ConflictType.OVERRIDE_LOOP: 0.85,
        ConflictType.DEADLOCK: 0.95,
        ConflictType.AMBIGUOUS_STATE: 0.4,
        ConflictType.POST_OVERRIDE_CONFLICT: 0.65,
        ConflictType.TEMPORAL_CONFLICT: 0.6,
        ConflictType.NESTED_CONFLICT: 0.75,
        ConflictType.AGENT_FAILURE: 0.7,
        ConflictType.DATA_ABSENCE: 0.5,
        ConflictType.MULTI_PARTY_CONFLICT: 0.7,
        ConflictType.CONSTRAINT_VIOLATION: 0.8,
    }
    
    base = base_scores.get(conflict_type, 0.5)
    
    # Multi-party modifier: +0.1 for each entity beyond 2
    multi_party_modifier = min(0.2, (entity_count - 2) * 0.05) if entity_count > 2 else 0
    
    # Blocking modifier
    blocking_modifier = 0.15 if has_blocking_entities else 0
    
    # Calculate final score
    score = (base + multi_party_modifier + blocking_modifier) * confidence
    
    # Clamp to valid range
    return max(0.0, min(1.0, score))


def determine_resolution_class(conflict_type: ConflictType) -> ResolutionClass:
    """
    Determine the recommended resolution class based on conflict type.
    This is the DEFAULT recommendation - actual resolution may differ.
    """
    resolution_map = {
        ConflictType.SIGNAL_CONFLICT: ResolutionClass.TEMPORAL_ORDERING,
        ConflictType.RULE_CONTRADICTION: ResolutionClass.PRIORITY_BASED,
        ConflictType.PRIORITY_COLLISION: ResolutionClass.VOTING,
        ConflictType.AGENT_DISAGREEMENT: ResolutionClass.VOTING,
        ConflictType.OVERRIDE_LOOP: ResolutionClass.CYCLE_BREAKING,
        ConflictType.DEADLOCK: ResolutionClass.SYSTEM_HALT,
        ConflictType.AMBIGUOUS_STATE: ResolutionClass.DATA_ACQUISITION,
        ConflictType.POST_OVERRIDE_CONFLICT: ResolutionClass.PRIORITY_BASED,
        ConflictType.TEMPORAL_CONFLICT: ResolutionClass.TEMPORAL_ORDERING,
        ConflictType.NESTED_CONFLICT: ResolutionClass.ESCALATION,
        ConflictType.AGENT_FAILURE: ResolutionClass.AGENT_RETRY,
        ConflictType.DATA_ABSENCE: ResolutionClass.DATA_ACQUISITION,
        ConflictType.MULTI_PARTY_CONFLICT: ResolutionClass.VOTING,
        ConflictType.CONSTRAINT_VIOLATION: ResolutionClass.CONSTRAINT_RELAXATION,
    }
    
    return resolution_map.get(conflict_type, ResolutionClass.ESCALATION)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPE ALIASES
# ═══════════════════════════════════════════════════════════════════════════════

SignalSet = Tuple[SignalValue, ...]
RuleSet = Tuple[RuleDecision, ...]
AgentSet = Tuple[AgentOutput, ...]
OverrideSet = Tuple[Override, ...]
ConflictSet = Tuple[DetectedConflict, ...]


__all__ = [
    # Enums
    "ConflictType",
    "SeverityLevel",
    "ResolutionClass",
    "EntityType",
    
    # Entity structures
    "EntityReference",
    "SignalValue",
    "RuleDecision",
    "AgentOutput",
    "Override",
    
    # Conflict structures
    "ConflictEvidence",
    "ConflictContext",
    "DetectedConflict",
    "ConflictBatch",
    
    # Utility functions
    "generate_conflict_id",
    "compute_reproducibility_hash",
    "compute_severity_score",
    "determine_resolution_class",
    
    # Type aliases
    "SignalSet",
    "RuleSet",
    "AgentSet",
    "OverrideSet",
    "ConflictSet",
]
