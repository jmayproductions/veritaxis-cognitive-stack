"""
DecisionOS Visual Debugger Models
=================================

Data models for read-only visual debugging.

DESIGN PRINCIPLES:
    1. ALL models are frozen (immutable) dataclasses
    2. ALL models have to_dict() and to_json() methods
    3. NO mutation methods exist
    4. Every view links to source audit artifacts

SCHEMA VERSION: 1.0.0

Author: DecisionOS Debugger Team
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# =============================================================================
# SCHEMA VERSION
# =============================================================================

DEBUGGER_SCHEMA_VERSION = "1.0.0"


# =============================================================================
# ENUMS
# =============================================================================

class ViewType(Enum):
    """Supported visualization types."""
    CONFLICT_GRAPH = "CONFLICT_GRAPH"
    DECISION_TIMELINE = "DECISION_TIMELINE"
    WEIGHT_INSPECTOR = "WEIGHT_INSPECTOR"
    DEADLOCK_PROOF = "DEADLOCK_PROOF"
    RESOLUTION_DIFF = "RESOLUTION_DIFF"
    LEARNING_SUGGESTION = "LEARNING_SUGGESTION"
    POLICY_VERSION_GRAPH = "POLICY_VERSION_GRAPH"


class RenderFormat(Enum):
    """Supported output formats."""
    JSON = "JSON"
    DOT = "DOT"  # GraphViz
    MERMAID = "MERMAID"
    ASCII = "ASCII"
    MARKDOWN = "MARKDOWN"


class NodeType(Enum):
    """Types of nodes in conflict graphs."""
    SIGNAL = "SIGNAL"
    RULE = "RULE"
    AGENT = "AGENT"
    CONSTRAINT = "CONSTRAINT"
    POLICY = "POLICY"
    RESOLUTION = "RESOLUTION"
    UNKNOWN = "UNKNOWN"


class EdgeType(Enum):
    """Types of edges in conflict graphs."""
    CONFLICTS_WITH = "CONFLICTS_WITH"
    OVERRIDES = "OVERRIDES"
    DEPENDS_ON = "DEPENDS_ON"
    BLOCKS = "BLOCKS"
    TRIGGERS = "TRIGGERS"
    ESCALATES_TO = "ESCALATES_TO"
    SUPERSEDES = "SUPERSEDES"


class TimelineEventType(Enum):
    """Types of events in decision timelines."""
    DECISION_START = "DECISION_START"
    DECISION_END = "DECISION_END"
    SIGNAL_RECEIVED = "SIGNAL_RECEIVED"
    CONFLICT_DETECTED = "CONFLICT_DETECTED"
    CONFLICT_RESOLVED = "CONFLICT_RESOLVED"
    WEIGHT_UPDATED = "WEIGHT_UPDATED"
    DEADLOCK_DETECTED = "DEADLOCK_DETECTED"
    ESCALATION_TRIGGERED = "ESCALATION_TRIGGERED"
    RESOLUTION_APPLIED = "RESOLUTION_APPLIED"
    POLICY_ACTIVATED = "POLICY_ACTIVATED"
    ROLLBACK_TRIGGERED = "ROLLBACK_TRIGGERED"
    STATE_CHANGE = "STATE_CHANGE"


# =============================================================================
# METADATA
# =============================================================================

@dataclass(frozen=True)
class VisualizationMetadata:
    """
    Metadata for all visualizations.
    
    Every visualization includes this metadata to enable:
    - Schema version checking
    - Audit trail linkage
    - Time range identification
    - Deterministic verification
    """
    
    schema_version: str
    """Schema version for compatibility checking."""
    
    view_type: ViewType
    """Type of visualization."""
    
    generated_at: str
    """ISO timestamp when generated."""
    
    source_audit_ids: Tuple[str, ...]
    """Audit record IDs used to generate this view."""
    
    time_range_start: Optional[str] = None
    """Start of time range (if applicable)."""
    
    time_range_end: Optional[str] = None
    """End of time range (if applicable)."""
    
    decision_id: Optional[str] = None
    """Decision ID (if specific to one decision)."""
    
    is_partial: bool = False
    """Whether this is a partial view (truncated)."""
    
    redacted_count: int = 0
    """Number of redacted entities."""
    
    deterministic_hash: str = ""
    """Hash for deterministic verification."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "schema_version": self.schema_version,
            "view_type": self.view_type.name,
            "generated_at": self.generated_at,
            "source_audit_ids": list(self.source_audit_ids),
            "time_range_start": self.time_range_start,
            "time_range_end": self.time_range_end,
            "decision_id": self.decision_id,
            "is_partial": self.is_partial,
            "redacted_count": self.redacted_count,
            "deterministic_hash": self.deterministic_hash,
        }


# =============================================================================
# GRAPH MODELS
# =============================================================================

@dataclass(frozen=True)
class GraphNode:
    """A node in a conflict graph."""
    
    node_id: str
    """Unique identifier for the node."""
    
    node_type: NodeType
    """Type of entity this node represents."""
    
    label: str
    """Display label for the node."""
    
    source_audit_id: Optional[str] = None
    """Link to source audit record."""
    
    state: str = "ACTIVE"
    """Current state (ACTIVE, RESOLVED, BLOCKED, REDACTED)."""
    
    weight: float = 1.0
    """Current weight value."""
    
    highlight: bool = False
    """Whether this node should be highlighted."""
    
    properties: Dict[str, Any] = field(default_factory=dict)
    """Additional properties from source."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "node_id": self.node_id,
            "node_type": self.node_type.name,
            "label": self.label,
            "source_audit_id": self.source_audit_id,
            "state": self.state,
            "weight": self.weight,
            "highlight": self.highlight,
            "properties": self.properties,
        }


@dataclass(frozen=True)
class GraphEdge:
    """An edge in a conflict graph."""
    
    edge_id: str
    """Unique identifier for the edge."""
    
    source_node_id: str
    """ID of source node."""
    
    target_node_id: str
    """ID of target node."""
    
    edge_type: EdgeType
    """Type of relationship."""
    
    source_audit_id: Optional[str] = None
    """Link to source audit record."""
    
    label: str = ""
    """Display label for the edge."""
    
    strength: float = 1.0
    """Relationship strength (0.0 to 1.0)."""
    
    resolved: bool = False
    """Whether this conflict/relationship is resolved."""
    
    properties: Dict[str, Any] = field(default_factory=dict)
    """Additional properties from source."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "edge_id": self.edge_id,
            "source_node_id": self.source_node_id,
            "target_node_id": self.target_node_id,
            "edge_type": self.edge_type.name,
            "source_audit_id": self.source_audit_id,
            "label": self.label,
            "strength": self.strength,
            "resolved": self.resolved,
            "properties": self.properties,
        }


@dataclass(frozen=True)
class ConflictGraphView:
    """
    Complete conflict graph visualization.
    
    Shows all entities and their relationships for a decision context.
    """
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    nodes: Tuple[GraphNode, ...]
    """All nodes in the graph."""
    
    edges: Tuple[GraphEdge, ...]
    """All edges in the graph."""
    
    is_cyclic: bool
    """Whether the graph contains cycles."""
    
    connected_components: int
    """Number of connected components."""
    
    max_depth: int
    """Maximum depth from any root."""
    
    total_conflicts: int
    """Total number of conflicts."""
    
    resolved_conflicts: int
    """Number of resolved conflicts."""
    
    unresolved_conflicts: int
    """Number of unresolved conflicts."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
            "is_cyclic": self.is_cyclic,
            "connected_components": self.connected_components,
            "max_depth": self.max_depth,
            "total_conflicts": self.total_conflicts,
            "resolved_conflicts": self.resolved_conflicts,
            "unresolved_conflicts": self.unresolved_conflicts,
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# TIMELINE MODELS
# =============================================================================

@dataclass(frozen=True)
class TimelineEvent:
    """A single event in a decision timeline."""
    
    event_id: str
    """Unique identifier for the event."""
    
    event_type: TimelineEventType
    """Type of event."""
    
    timestamp: str
    """ISO timestamp when event occurred."""
    
    sequence_number: int
    """Sequence number for ordering."""
    
    entity_id: str
    """ID of related entity."""
    
    entity_type: str
    """Type of related entity."""
    
    source_audit_id: Optional[str] = None
    """Link to source audit record."""
    
    state_hash: str = ""
    """Cumulative state hash at this point."""
    
    parent_event_id: Optional[str] = None
    """Parent event (for branching)."""
    
    decision_phase: str = "PROCESSING"
    """Current decision phase."""
    
    is_milestone: bool = False
    """Whether this is a milestone event."""
    
    event_data: Dict[str, Any] = field(default_factory=dict)
    """Additional event data."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.name,
            "timestamp": self.timestamp,
            "sequence_number": self.sequence_number,
            "entity_id": self.entity_id,
            "entity_type": self.entity_type,
            "source_audit_id": self.source_audit_id,
            "state_hash": self.state_hash,
            "parent_event_id": self.parent_event_id,
            "decision_phase": self.decision_phase,
            "is_milestone": self.is_milestone,
            "event_data": self.event_data,
        }


@dataclass(frozen=True)
class DecisionTimelineView:
    """
    Complete decision timeline visualization.
    
    Shows ordered events with state hashes for time-travel debugging.
    """
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    decision_id: str
    """Decision being visualized."""
    
    events: Tuple[TimelineEvent, ...]
    """Ordered events."""
    
    start_time: str
    """First event timestamp."""
    
    end_time: str
    """Last event timestamp."""
    
    total_events: int
    """Total number of events."""
    
    milestones: Tuple[TimelineEvent, ...]
    """Milestone events."""
    
    deadlock_markers: Tuple[str, ...]
    """Event IDs where deadlocks detected."""
    
    escalation_markers: Tuple[str, ...]
    """Event IDs where escalations triggered."""
    
    resolution_markers: Tuple[str, ...]
    """Event IDs where resolutions applied."""
    
    state_hashes: Tuple[str, ...]
    """State hash chain."""
    
    is_complete: bool
    """Whether timeline is complete (not truncated)."""
    
    final_state_hash: str
    """Final state hash."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "decision_id": self.decision_id,
            "events": [e.to_dict() for e in self.events],
            "start_time": self.start_time,
            "end_time": self.end_time,
            "total_events": self.total_events,
            "milestones": [m.to_dict() for m in self.milestones],
            "deadlock_markers": list(self.deadlock_markers),
            "escalation_markers": list(self.escalation_markers),
            "resolution_markers": list(self.resolution_markers),
            "state_hashes": list(self.state_hashes),
            "is_complete": self.is_complete,
            "final_state_hash": self.final_state_hash,
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# WEIGHT MODELS
# =============================================================================

@dataclass(frozen=True)
class WeightComponent:
    """A component contributing to an entity's weight."""
    
    component_name: str
    """Name of the weight component."""
    
    component_value: float
    """Value of this component."""
    
    contribution: float
    """Net contribution to final weight."""
    
    is_penalty: bool = False
    """Whether this is a penalty."""
    
    is_anomaly: bool = False
    """Whether this value is anomalous."""
    
    source_audit_id: Optional[str] = None
    """Link to source audit record."""
    
    explanation: str = ""
    """Human-readable explanation."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "component_name": self.component_name,
            "component_value": self.component_value,
            "contribution": self.contribution,
            "is_penalty": self.is_penalty,
            "is_anomaly": self.is_anomaly,
            "source_audit_id": self.source_audit_id,
            "explanation": self.explanation,
        }


@dataclass(frozen=True)
class EntityWeightBreakdown:
    """Complete weight breakdown for an entity."""
    
    entity_id: str
    """Entity being analyzed."""
    
    entity_type: str
    """Type of entity."""
    
    components: Tuple[WeightComponent, ...]
    """All weight components."""
    
    base_weight: float
    """Initial base weight."""
    
    final_weight: float
    """Final computed weight."""
    
    effective_multiplier: float
    """Effective multiplier (final/base)."""
    
    is_penalized: bool
    """Whether any penalties applied."""
    
    primary_penalty_source: str = ""
    """Primary source of penalty (if any)."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "entity_id": self.entity_id,
            "entity_type": self.entity_type,
            "components": [c.to_dict() for c in self.components],
            "base_weight": self.base_weight,
            "final_weight": self.final_weight,
            "effective_multiplier": self.effective_multiplier,
            "is_penalized": self.is_penalized,
            "primary_penalty_source": self.primary_penalty_source,
        }


@dataclass(frozen=True)
class WeightInspectorView:
    """
    Weight inspector visualization.
    
    Shows per-entity weight breakdown with anomaly detection.
    """
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    decision_id: str
    """Decision being analyzed."""
    
    entities: Tuple[EntityWeightBreakdown, ...]
    """Entity weight breakdowns."""
    
    total_entities: int
    """Total number of entities."""
    
    min_weight: float
    """Minimum weight in set."""
    
    max_weight: float
    """Maximum weight in set."""
    
    anomaly_entity_ids: Tuple[str, ...]
    """Entities with weight anomalies."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "decision_id": self.decision_id,
            "entities": [e.to_dict() for e in self.entities],
            "total_entities": self.total_entities,
            "min_weight": self.min_weight,
            "max_weight": self.max_weight,
            "anomaly_entity_ids": list(self.anomaly_entity_ids),
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# DEADLOCK MODELS
# =============================================================================

@dataclass(frozen=True)
class DeadlockCycle:
    """A detected deadlock cycle."""
    
    cycle_id: str
    """Unique identifier for this cycle."""
    
    nodes: Tuple[str, ...]
    """Node IDs in the cycle."""
    
    edges: Tuple[str, ...]
    """Edge IDs forming the cycle."""
    
    cycle_type: str
    """Type of cycle (CIRCULAR_WAIT, RESOURCE_DEADLOCK, etc.)."""
    
    detected_at: str
    """When the cycle was detected."""
    
    resolved: bool = False
    """Whether the cycle was resolved."""
    
    resolution_method: str = ""
    """How the cycle was resolved (if applicable)."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "cycle_id": self.cycle_id,
            "nodes": list(self.nodes),
            "edges": list(self.edges),
            "cycle_type": self.cycle_type,
            "detected_at": self.detected_at,
            "resolved": self.resolved,
            "resolution_method": self.resolution_method,
        }


@dataclass(frozen=True)
class ConstraintBlock:
    """A constraint blocking progress."""
    
    constraint_id: str
    """Unique identifier for the constraint."""
    
    constraint_type: str
    """Type of constraint."""
    
    description: str
    """Human-readable description."""
    
    blocking_entities: Tuple[str, ...]
    """Entities being blocked."""
    
    blocked_by: Tuple[str, ...]
    """Entities causing the block."""
    
    is_resolvable: bool = True
    """Whether this block can be resolved."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "constraint_id": self.constraint_id,
            "constraint_type": self.constraint_type,
            "description": self.description,
            "blocking_entities": list(self.blocking_entities),
            "blocked_by": list(self.blocked_by),
            "is_resolvable": self.is_resolvable,
        }


@dataclass(frozen=True)
class DeadlockProofView:
    """
    Deadlock proof visualization.
    
    Shows cycles, constraint blocks, and fixed-point detection.
    """
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    decision_id: str
    """Decision being analyzed."""
    
    cycles: Tuple[DeadlockCycle, ...]
    """Detected cycles."""
    
    constraint_blocks: Tuple[ConstraintBlock, ...]
    """Active constraint blocks."""
    
    fixed_point_detected: bool
    """Whether a fixed point was detected."""
    
    fixed_point_hash: str
    """Hash of the fixed-point state."""
    
    iterations_to_fixed_point: int
    """Iterations to reach fixed point."""
    
    proof_hash: str
    """Hash of the proof."""
    
    proof_valid: bool
    """Whether the proof is valid."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "decision_id": self.decision_id,
            "cycles": [c.to_dict() for c in self.cycles],
            "constraint_blocks": [b.to_dict() for b in self.constraint_blocks],
            "fixed_point_detected": self.fixed_point_detected,
            "fixed_point_hash": self.fixed_point_hash,
            "iterations_to_fixed_point": self.iterations_to_fixed_point,
            "proof_hash": self.proof_hash,
            "proof_valid": self.proof_valid,
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# RESOLUTION MODELS
# =============================================================================

@dataclass(frozen=True)
class StrategyEvaluation:
    """Evaluation of a resolution strategy."""
    
    strategy_id: str
    """Unique identifier for the strategy."""
    
    strategy_type: str
    """Type of strategy."""
    
    description: str = ""
    """Human-readable description."""
    
    base_score: float = 0.0
    """Initial score before adjustments."""
    
    adjusted_score: float = 0.0
    """Score after adjustments."""
    
    final_score: float = 0.0
    """Final computed score."""
    
    score_components: Tuple[str, ...] = tuple()
    """Components contributing to score."""
    
    penalties_applied: Tuple[str, ...] = tuple()
    """Penalties applied."""
    
    bonuses_applied: Tuple[str, ...] = tuple()
    """Bonuses applied."""
    
    is_winner: bool = False
    """Whether this strategy was selected."""
    
    is_eligible: bool = True
    """Whether this strategy was eligible."""
    
    rejection_reason: str = ""
    """Reason for rejection (if not winner)."""
    
    selection_reason: str = ""
    """Reason for selection (if winner)."""
    
    constraints_satisfied: Tuple[str, ...] = tuple()
    """Constraints satisfied."""
    
    constraints_violated: Tuple[str, ...] = tuple()
    """Constraints violated."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "strategy_id": self.strategy_id,
            "strategy_type": self.strategy_type,
            "description": self.description,
            "base_score": self.base_score,
            "adjusted_score": self.adjusted_score,
            "final_score": self.final_score,
            "score_components": list(self.score_components),
            "penalties_applied": list(self.penalties_applied),
            "bonuses_applied": list(self.bonuses_applied),
            "is_winner": self.is_winner,
            "is_eligible": self.is_eligible,
            "rejection_reason": self.rejection_reason,
            "selection_reason": self.selection_reason,
            "constraints_satisfied": list(self.constraints_satisfied),
            "constraints_violated": list(self.constraints_violated),
        }


@dataclass(frozen=True)
class ResolutionDiffView:
    """
    Resolution diff visualization.
    
    Compares evaluated strategies and explains winner selection.
    """
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    decision_id: str
    """Decision being analyzed."""
    
    resolution_id: str
    """Resolution being analyzed."""
    
    winning_strategy_id: str
    """ID of winning strategy."""
    
    strategies: Tuple[StrategyEvaluation, ...]
    """All evaluated strategies."""
    
    total_evaluated: int
    """Total strategies evaluated."""
    
    rejection_reasons: Dict[str, int]
    """Count of rejections by reason."""
    
    winning_justification: str
    """Justification for winner."""
    
    resolution_timestamp: str
    """When resolution was applied."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "decision_id": self.decision_id,
            "resolution_id": self.resolution_id,
            "winning_strategy_id": self.winning_strategy_id,
            "strategies": [s.to_dict() for s in self.strategies],
            "total_evaluated": self.total_evaluated,
            "rejection_reasons": self.rejection_reasons,
            "winning_justification": self.winning_justification,
            "resolution_timestamp": self.resolution_timestamp,
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# LEARNING MODELS
# =============================================================================

@dataclass(frozen=True)
class OutcomeComparison:
    """Comparison of expected vs observed outcomes."""
    
    outcome_type: str
    """Type of outcome being compared."""
    
    expected_value: str
    """Expected value/outcome."""
    
    observed_value: str
    """Observed value/outcome."""
    
    deviation: float = 0.0
    """Magnitude of deviation."""
    
    significance: str = "LOW"
    """Significance level (LOW, MEDIUM, HIGH, CRITICAL)."""
    
    contributing_factors: Tuple[str, ...] = tuple()
    """Factors contributing to deviation."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "outcome_type": self.outcome_type,
            "expected_value": self.expected_value,
            "observed_value": self.observed_value,
            "deviation": self.deviation,
            "significance": self.significance,
            "contributing_factors": list(self.contributing_factors),
        }


@dataclass(frozen=True)
class LearningSuggestion:
    """
    A learning-based suggestion for improvement.
    
    IMPORTANT: auto_apply_blocked is ALWAYS True.
    This is a read-only visualization - no auto-apply.
    """
    
    suggestion_id: str
    """Unique identifier for the suggestion."""
    
    suggestion_type: str
    """Type of suggestion."""
    
    target_entity_id: str
    """Entity to potentially modify."""
    
    target_entity_type: str
    """Type of target entity."""
    
    outcome_comparison: OutcomeComparison
    """Observed vs expected comparison."""
    
    suggested_change: str
    """Description of suggested change."""
    
    confidence: float = 0.5
    """Confidence in suggestion (0.0 to 1.0)."""
    
    supporting_evidence: Tuple[str, ...] = tuple()
    """Evidence supporting suggestion."""
    
    counter_evidence: Tuple[str, ...] = tuple()
    """Evidence against suggestion."""
    
    poisoning_flagged: bool = False
    """Whether flagged for potential poisoning."""
    
    poisoning_reason: str = ""
    """Reason for poisoning flag."""
    
    auto_apply_blocked: bool = True  # ALWAYS TRUE
    """Whether auto-apply is blocked (always True)."""
    
    requires_human_review: bool = True  # ALWAYS TRUE
    """Whether human review is required (always True)."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "suggestion_id": self.suggestion_id,
            "suggestion_type": self.suggestion_type,
            "target_entity_id": self.target_entity_id,
            "target_entity_type": self.target_entity_type,
            "outcome_comparison": self.outcome_comparison.to_dict(),
            "suggested_change": self.suggested_change,
            "confidence": self.confidence,
            "supporting_evidence": list(self.supporting_evidence),
            "counter_evidence": list(self.counter_evidence),
            "poisoning_flagged": self.poisoning_flagged,
            "poisoning_reason": self.poisoning_reason,
            "auto_apply_blocked": True,  # Always True
            "requires_human_review": True,  # Always True
        }


@dataclass(frozen=True)
class LearningSuggestionView:
    """
    Learning suggestion visualization.
    
    Shows observed vs expected with suggestions for improvement.
    IMPORTANT: auto_apply_blocked is ALWAYS True.
    """
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    suggestions: Tuple[LearningSuggestion, ...]
    """All suggestions."""
    
    total_suggestions: int
    """Total number of suggestions."""
    
    actionable_count: int
    """Number of actionable suggestions."""
    
    poisoning_flagged_count: int
    """Number flagged for poisoning."""
    
    auto_apply_blocked: bool = True  # ALWAYS TRUE
    """Whether auto-apply is blocked (always True)."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "suggestions": [s.to_dict() for s in self.suggestions],
            "total_suggestions": self.total_suggestions,
            "actionable_count": self.actionable_count,
            "poisoning_flagged_count": self.poisoning_flagged_count,
            "auto_apply_blocked": True,  # Always True
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# POLICY VERSION MODELS
# =============================================================================

@dataclass(frozen=True)
class PolicyVersion:
    """A version of a policy."""
    
    version_id: str
    """Unique identifier for this version."""
    
    policy_id: str
    """ID of the policy."""
    
    version_number: int
    """Version number."""
    
    created_at: str
    """When this version was created."""
    
    effective_from: str
    """When this version became effective."""
    
    effective_until: Optional[str] = None
    """When this version stopped being effective."""
    
    is_active: bool = False
    """Whether this is the active version."""
    
    is_rollback: bool = False
    """Whether this version is a rollback."""
    
    rolled_back_from: Optional[str] = None
    """Version ID rolled back from (if rollback)."""
    
    content_hash: str = ""
    """Hash of policy content."""
    
    change_reason: str = ""
    """Reason for this version."""
    
    changed_by: str = ""
    """Who made this change."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "version_id": self.version_id,
            "policy_id": self.policy_id,
            "version_number": self.version_number,
            "created_at": self.created_at,
            "effective_from": self.effective_from,
            "effective_until": self.effective_until,
            "is_active": self.is_active,
            "is_rollback": self.is_rollback,
            "rolled_back_from": self.rolled_back_from,
            "content_hash": self.content_hash,
            "change_reason": self.change_reason,
            "changed_by": self.changed_by,
        }


@dataclass(frozen=True)
class PolicyVersionEdge:
    """An edge in policy version graph."""
    
    from_version_id: str
    """Source version ID."""
    
    to_version_id: str
    """Target version ID."""
    
    edge_type: str
    """Type of edge (SUPERSEDES, ROLLBACK_TO)."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "from_version_id": self.from_version_id,
            "to_version_id": self.to_version_id,
            "edge_type": self.edge_type,
        }


@dataclass(frozen=True)
class PolicyVersionGraphView:
    """
    Policy version graph visualization.
    
    Shows version lineage, rollbacks, and active version proof.
    """
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    policy_id: str
    """Policy being visualized."""
    
    policy_name: str
    """Human-readable policy name."""
    
    versions: Tuple[PolicyVersion, ...]
    """All versions."""
    
    edges: Tuple[PolicyVersionEdge, ...]
    """Version relationships."""
    
    active_version_id: Optional[str]
    """ID of active version."""
    
    total_versions: int
    """Total number of versions."""
    
    rollback_count: int
    """Number of rollbacks."""
    
    active_version_proof_hash: str
    """Hash proving active version."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "policy_id": self.policy_id,
            "policy_name": self.policy_name,
            "versions": [v.to_dict() for v in self.versions],
            "edges": [e.to_dict() for e in self.edges],
            "active_version_id": self.active_version_id,
            "total_versions": self.total_versions,
            "rollback_count": self.rollback_count,
            "active_version_proof_hash": self.active_version_proof_hash,
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# REPLAY MODELS
# =============================================================================

@dataclass(frozen=True)
class ReplayState:
    """State at a point in the timeline for replay."""
    
    step_index: int
    """Index in the timeline."""
    
    event_at_step: TimelineEvent
    """Event at this step."""
    
    cumulative_state_hash: str
    """Hash of state at this point."""
    
    active_conflicts: Tuple[str, ...]
    """IDs of active conflicts."""
    
    pending_resolutions: Tuple[str, ...]
    """IDs of pending resolutions."""
    
    current_weights: Dict[str, float]
    """Entity weights at this point."""
    
    is_deadlocked: bool = False
    """Whether system is deadlocked."""
    
    is_escalated: bool = False
    """Whether decision is escalated."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "step_index": self.step_index,
            "event_at_step": self.event_at_step.to_dict(),
            "cumulative_state_hash": self.cumulative_state_hash,
            "active_conflicts": list(self.active_conflicts),
            "pending_resolutions": list(self.pending_resolutions),
            "current_weights": self.current_weights,
            "is_deadlocked": self.is_deadlocked,
            "is_escalated": self.is_escalated,
        }


@dataclass(frozen=True)
class ReplaySession:
    """A replay session for time-travel debugging."""
    
    session_id: str
    """Unique identifier for this session."""
    
    decision_id: str
    """Decision being replayed."""
    
    total_steps: int
    """Total steps in timeline."""
    
    current_step: int
    """Current step index."""
    
    current_state: Optional[ReplayState]
    """State at current step."""
    
    first_event_time: str
    """First event timestamp."""
    
    last_event_time: str
    """Last event timestamp."""
    
    can_step_forward: bool
    """Whether can step forward."""
    
    can_step_backward: bool
    """Whether can step backward."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "session_id": self.session_id,
            "decision_id": self.decision_id,
            "total_steps": self.total_steps,
            "current_step": self.current_step,
            "current_state": self.current_state.to_dict() if self.current_state else None,
            "first_event_time": self.first_event_time,
            "last_event_time": self.last_event_time,
            "can_step_forward": self.can_step_forward,
            "can_step_backward": self.can_step_backward,
        }


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def compute_visualization_hash(data: Dict[str, Any]) -> str:
    """
    Compute deterministic hash for visualization data.
    
    Uses SHA-256 of JSON-serialized data with sorted keys.
    """
    json_str = json.dumps(data, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(json_str.encode()).hexdigest()


def create_metadata(
    view_type: ViewType,
    source_audit_ids: Tuple[str, ...],
    decision_id: Optional[str] = None,
    time_range: Optional[Tuple[str, str]] = None,
    is_partial: bool = False,
    redacted_count: int = 0,
) -> VisualizationMetadata:
    """
    Create metadata for a visualization.
    
    Helper function to create consistent metadata.
    """
    return VisualizationMetadata(
        schema_version=DEBUGGER_SCHEMA_VERSION,
        view_type=view_type,
        generated_at=datetime.utcnow().isoformat() + "Z",
        source_audit_ids=source_audit_ids,
        time_range_start=time_range[0] if time_range else None,
        time_range_end=time_range[1] if time_range else None,
        decision_id=decision_id,
        is_partial=is_partial,
        redacted_count=redacted_count,
    )
