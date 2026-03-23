"""
DecisionOS Visual Debugger Models
=================================

Data models for the read-only visual debugging layer.

DESIGN PHILOSOPHY:
    This module provides INSIGHT, not CONTROL.
    Every model is immutable and maps directly to audit artifacts.
    No model can trigger execution or mutation.

CORE PRINCIPLES:
    1. READ-ONLY: No write paths exist
    2. DETERMINISTIC: Same input → same visualization
    3. TRACEABLE: Every element links to source artifacts
    4. FRONTEND-AGNOSTIC: Output is structured data, not UI
    5. TIME-TRAVEL: Any historical state is reconstructable

SCHEMA VERSION: 1.0.0

Author: DecisionOS Debugger Team
"""

from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, FrozenSet, List, Optional, Tuple, Union


# =============================================================================
# SCHEMA VERSION
# =============================================================================

DEBUGGER_SCHEMA_VERSION = "1.0.0"


# =============================================================================
# VIEW TYPES
# =============================================================================

class ViewType(Enum):
    """Types of debug views available."""
    
    CONFLICT_GRAPH = auto()
    """Graph showing conflicts, overrides, and dependencies."""
    
    DECISION_TIMELINE = auto()
    """State-by-state progression of a decision."""
    
    WEIGHT_INSPECTOR = auto()
    """Breakdown of weights for entities."""
    
    DEADLOCK_PROOF = auto()
    """Visualization of deadlock cycles and constraints."""
    
    RESOLUTION_DIFF = auto()
    """Comparison of resolution strategies."""
    
    LEARNING_SUGGESTION = auto()
    """Observed vs expected outcomes."""
    
    POLICY_VERSION_GRAPH = auto()
    """Policy version lineage."""


class RenderFormat(Enum):
    """Output formats for visualization."""
    
    JSON = auto()
    """Structured JSON for web/API consumption."""
    
    DOT = auto()
    """GraphViz DOT format for graph tools."""
    
    MERMAID = auto()
    """Mermaid diagram syntax."""
    
    ASCII = auto()
    """Plain text ASCII art for CLI."""
    
    MARKDOWN = auto()
    """Markdown tables and formatting."""


# =============================================================================
# BASE VISUALIZATION
# =============================================================================

@dataclass(frozen=True)
class VisualizationMetadata:
    """Metadata attached to every visualization."""
    
    schema_version: str = DEBUGGER_SCHEMA_VERSION
    """Schema version for forward compatibility."""
    
    view_type: ViewType = ViewType.CONFLICT_GRAPH
    """Type of visualization."""
    
    generated_at: str = ""
    """When visualization was generated (ISO 8601)."""
    
    source_audit_ids: Tuple[str, ...] = ()
    """Audit record IDs this visualization is derived from."""
    
    time_range_start: Optional[str] = None
    """Start of time range covered."""
    
    time_range_end: Optional[str] = None
    """End of time range covered."""
    
    decision_id: Optional[str] = None
    """Decision ID if visualization is decision-specific."""
    
    is_partial: bool = False
    """Whether data was partially available."""
    
    redacted_count: int = 0
    """Number of entities redacted."""
    
    deterministic_hash: str = ""
    """Hash of visualization content for verification."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "view_type": self.view_type.name,
            "generated_at": self.generated_at,
            "source_audit_ids": list(self.source_audit_ids),
            "time_range": {
                "start": self.time_range_start,
                "end": self.time_range_end,
            },
            "decision_id": self.decision_id,
            "data_quality": {
                "is_partial": self.is_partial,
                "redacted_count": self.redacted_count,
            },
            "deterministic_hash": self.deterministic_hash,
        }


# =============================================================================
# CONFLICT GRAPH VIEW
# =============================================================================

class NodeType(Enum):
    """Types of nodes in a conflict graph."""
    
    SIGNAL = auto()
    """An input signal."""
    
    RULE = auto()
    """A decision rule."""
    
    AGENT = auto()
    """An agent/actor."""
    
    CONSTRAINT = auto()
    """A constraint."""
    
    POLICY = auto()
    """A policy."""
    
    RESOLUTION = auto()
    """A resolution outcome."""
    
    UNKNOWN = auto()
    """Unknown or redacted type."""


class EdgeType(Enum):
    """Types of edges in a conflict graph."""
    
    CONFLICTS_WITH = auto()
    """Direct conflict between nodes."""
    
    OVERRIDES = auto()
    """One node overrides another."""
    
    DEPENDS_ON = auto()
    """Dependency relationship."""
    
    BLOCKS = auto()
    """One node blocks another."""
    
    TRIGGERS = auto()
    """One node triggers another."""
    
    ESCALATES_TO = auto()
    """Escalation relationship."""
    
    SUPERSEDES = auto()
    """Version supersession."""


@dataclass(frozen=True)
class GraphNode:
    """A node in the conflict graph."""
    
    node_id: str
    """Unique identifier for the node."""
    
    node_type: NodeType
    """Type of node."""
    
    label: str
    """Human-readable label."""
    
    # Source tracing
    source_audit_id: Optional[str] = None
    """Audit record this node derives from."""
    
    # State at visualization time
    state: str = "ACTIVE"
    """Current state (ACTIVE, RESOLVED, BLOCKED, REDACTED)."""
    
    # Visual hints (for renderers)
    weight: float = 1.0
    """Visual weight/importance (0.0-1.0)."""
    
    highlight: bool = False
    """Whether to highlight this node."""
    
    # Additional data
    properties: Dict[str, Any] = field(default_factory=dict)
    """Additional properties for inspection."""
    
    def to_dict(self) -> Dict[str, Any]:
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
    """An edge in the conflict graph."""
    
    edge_id: str
    """Unique identifier for the edge."""
    
    source_node_id: str
    """Source node ID."""
    
    target_node_id: str
    """Target node ID."""
    
    edge_type: EdgeType
    """Type of relationship."""
    
    # Source tracing
    source_audit_id: Optional[str] = None
    """Audit record this edge derives from."""
    
    # Edge properties
    label: str = ""
    """Edge label for display."""
    
    strength: float = 1.0
    """Edge strength (0.0-1.0)."""
    
    resolved: bool = False
    """Whether this conflict/relationship is resolved."""
    
    # Additional data
    properties: Dict[str, Any] = field(default_factory=dict)
    """Additional properties."""
    
    def to_dict(self) -> Dict[str, Any]:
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
    """Complete conflict graph visualization."""
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    nodes: Tuple[GraphNode, ...]
    """All nodes in the graph."""
    
    edges: Tuple[GraphEdge, ...]
    """All edges in the graph."""
    
    # Graph-level properties
    is_cyclic: bool = False
    """Whether the graph contains cycles."""
    
    connected_components: int = 1
    """Number of connected components."""
    
    max_depth: int = 0
    """Maximum depth from any root."""
    
    # Conflict summary
    total_conflicts: int = 0
    """Total number of conflicts."""
    
    resolved_conflicts: int = 0
    """Number of resolved conflicts."""
    
    unresolved_conflicts: int = 0
    """Number of unresolved conflicts."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata.to_dict(),
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
            "graph_properties": {
                "is_cyclic": self.is_cyclic,
                "connected_components": self.connected_components,
                "max_depth": self.max_depth,
            },
            "conflict_summary": {
                "total": self.total_conflicts,
                "resolved": self.resolved_conflicts,
                "unresolved": self.unresolved_conflicts,
            },
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Serialize to JSON."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# DECISION TIMELINE VIEW
# =============================================================================

class TimelineEventType(Enum):
    """Types of events in a decision timeline."""
    
    DECISION_START = auto()
    """Decision process started."""
    
    SIGNAL_RECEIVED = auto()
    """Input signal received."""
    
    CONFLICT_DETECTED = auto()
    """Conflict was detected."""
    
    WEIGHT_COMPUTED = auto()
    """Weights were computed."""
    
    DEADLOCK_DETECTED = auto()
    """Deadlock was detected."""
    
    ESCALATION_TRIGGERED = auto()
    """Escalation was triggered."""
    
    RESOLUTION_ATTEMPTED = auto()
    """Resolution was attempted."""
    
    RESOLUTION_SUCCEEDED = auto()
    """Resolution succeeded."""
    
    RESOLUTION_FAILED = auto()
    """Resolution failed."""
    
    LEARNING_SUGGESTED = auto()
    """Learning suggestion generated."""
    
    DECISION_COMPLETE = auto()
    """Decision process completed."""
    
    STATE_SNAPSHOT = auto()
    """State snapshot taken."""

    STATE_CHANGE = auto()
    """State change occurred."""

    CONFLICT_RESOLVED = auto()
    """Conflict was resolved."""

    RESOLUTION_APPLIED = auto()
    """Resolution was applied."""

    DECISION_END = auto()
    """Decision process ended."""

    WEIGHT_UPDATED = auto()
    """Weights were updated."""

    POLICY_ACTIVATED = auto()
    """Policy was activated."""

    ROLLBACK_TRIGGERED = auto()
    """Rollback was triggered."""


@dataclass(frozen=True)
class TimelineEvent:
    """A single event in the decision timeline."""
    
    event_id: str
    """Unique event identifier."""
    
    event_type: TimelineEventType
    """Type of event."""
    
    timestamp: str
    """When event occurred (ISO 8601)."""
    
    sequence_number: int
    """Deterministic sequence number."""
    
    # Source tracing
    source_audit_id: str = ""
    """Audit record this event derives from."""

    # State at this point
    state_hash: str = ""
    """Hash of system state at this event."""

    # Event details
    description: str = ""
    """Human-readable description."""

    entities_involved: Tuple[str, ...] = ()
    """Entity IDs involved in this event."""

    # Entity linkage (used by timeline builder)
    entity_id: str = ""
    """Primary entity this event concerns."""

    entity_type: str = ""
    """Type of the primary entity."""

    parent_event_id: str = ""
    """Parent event for hierarchical timelines."""

    decision_phase: str = ""
    """Phase of the decision process."""

    # Milestone flag
    is_milestone: bool = False
    """Whether this event is a significant milestone."""

    # Markers
    is_deadlock_marker: bool = False
    """Whether this marks a deadlock."""

    is_escalation_marker: bool = False
    """Whether this marks an escalation."""

    is_resolution_marker: bool = False
    """Whether this marks a resolution."""

    # Additional data
    data: Dict[str, Any] = field(default_factory=dict)
    """Additional event data."""

    event_data: Dict[str, Any] = field(default_factory=dict)
    """Alias for data (used by timeline builder)."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.name,
            "timestamp": self.timestamp,
            "sequence_number": self.sequence_number,
            "source_audit_id": self.source_audit_id,
            "state_hash": self.state_hash,
            "description": self.description,
            "entities_involved": list(self.entities_involved),
            "markers": {
                "deadlock": self.is_deadlock_marker,
                "escalation": self.is_escalation_marker,
                "resolution": self.is_resolution_marker,
            },
            "data": self.data,
        }


@dataclass(frozen=True)
class DecisionTimelineView:
    """Complete decision timeline visualization."""
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    decision_id: str
    """The decision being visualized."""
    
    events: Tuple[TimelineEvent, ...]
    """All events in chronological order."""
    
    # Time range
    start_time: str = ""
    """ISO 8601 timestamp of first event."""

    end_time: str = ""
    """ISO 8601 timestamp of last event."""

    # Summary
    total_duration_ms: int = 0
    """Total decision duration in milliseconds."""

    total_events: int = 0
    """Total number of events."""

    event_count: int = 0
    """Alias for total_events."""

    deadlock_count: int = 0
    """Number of deadlocks encountered."""

    escalation_count: int = 0
    """Number of escalations."""

    # Markers (event IDs)
    milestones: Tuple = ()
    """Milestone events."""

    deadlock_markers: Tuple[str, ...] = ()
    """Event IDs of deadlock markers."""

    escalation_markers: Tuple[str, ...] = ()
    """Event IDs of escalation markers."""

    resolution_markers: Tuple[str, ...] = ()
    """Event IDs of resolution markers."""

    # State hashes
    state_hashes: Tuple[str, ...] = ()
    """State hash chain (one per event)."""

    is_complete: bool = True
    """Whether the timeline is complete (not truncated)."""

    # Final state
    final_state_hash: str = ""
    """Hash of final state."""

    final_outcome: str = ""
    """Final outcome description."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata.to_dict(),
            "decision_id": self.decision_id,
            "events": [e.to_dict() for e in self.events],
            "summary": {
                "total_duration_ms": self.total_duration_ms,
                "event_count": self.event_count,
                "deadlock_count": self.deadlock_count,
                "escalation_count": self.escalation_count,
            },
            "final_state": {
                "hash": self.final_state_hash,
                "outcome": self.final_outcome,
            },
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# WEIGHT INSPECTOR VIEW
# =============================================================================

@dataclass(frozen=True)
class WeightComponent:
    """A component of an entity's weight."""
    
    component_name: str
    """Name of the weight component."""
    
    raw_value: float
    """Raw value before normalization."""
    
    normalized_value: float
    """Value after normalization (0.0-1.0)."""
    
    contribution: float
    """Contribution to final weight."""
    
    source: str = ""
    """Where this weight comes from."""
    
    is_penalty: bool = False
    """Whether this is a penalty (negative contribution)."""
    
    is_decay: bool = False
    """Whether this represents decay."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "component_name": self.component_name,
            "raw_value": self.raw_value,
            "normalized_value": self.normalized_value,
            "contribution": self.contribution,
            "source": self.source,
            "is_penalty": self.is_penalty,
            "is_decay": self.is_decay,
        }


@dataclass(frozen=True)
class EntityWeightBreakdown:
    """Complete weight breakdown for an entity."""
    
    entity_id: str
    """Entity identifier."""
    
    entity_type: str
    """Type of entity."""
    
    entity_label: str
    """Human-readable label."""
    
    # Weight components
    components: Tuple[WeightComponent, ...]
    """All weight components."""
    
    # Final weight
    final_weight: float = 0.0
    """Final computed weight."""
    
    confidence: float = 0.0
    """Confidence in the weight."""
    
    authority: float = 0.0
    """Authority component."""
    
    # Impact assessment
    was_decisive: bool = False
    """Whether this weight was decisive in resolution."""
    
    would_change_outcome: bool = False
    """Whether changing this weight would change outcome."""
    
    # Source
    source_audit_id: str = ""
    """Audit record source."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "entity_type": self.entity_type,
            "entity_label": self.entity_label,
            "components": [c.to_dict() for c in self.components],
            "final_weight": self.final_weight,
            "confidence": self.confidence,
            "authority": self.authority,
            "impact": {
                "was_decisive": self.was_decisive,
                "would_change_outcome": self.would_change_outcome,
            },
            "source_audit_id": self.source_audit_id,
        }


@dataclass(frozen=True)
class WeightInspectorView:
    """Complete weight inspector visualization."""
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    decision_id: str
    """Decision these weights apply to."""
    
    entities: Tuple[EntityWeightBreakdown, ...]
    """All entity weight breakdowns."""
    
    # Summary
    total_entities: int = 0
    """Number of entities."""
    
    decisive_entities: int = 0
    """Number of entities that were decisive."""
    
    # Weight distribution
    weight_min: float = 0.0
    """Minimum weight."""
    
    weight_max: float = 0.0
    """Maximum weight."""
    
    weight_mean: float = 0.0
    """Mean weight."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata.to_dict(),
            "decision_id": self.decision_id,
            "entities": [e.to_dict() for e in self.entities],
            "summary": {
                "total_entities": self.total_entities,
                "decisive_entities": self.decisive_entities,
            },
            "weight_distribution": {
                "min": self.weight_min,
                "max": self.weight_max,
                "mean": self.weight_mean,
            },
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# DEADLOCK PROOF VIEW
# =============================================================================

@dataclass(frozen=True)
class DeadlockCycle:
    """A detected deadlock cycle."""
    
    cycle_id: str
    """Unique cycle identifier."""
    
    nodes: Tuple[str, ...]
    """Node IDs in the cycle (ordered)."""
    
    edges: Tuple[str, ...]
    """Edge IDs forming the cycle."""
    
    cycle_type: str = "CIRCULAR_WAIT"
    """Type of deadlock (CIRCULAR_WAIT, MUTUAL_EXCLUSION, etc.)."""
    
    detected_at: str = ""
    """When cycle was detected."""
    
    resolved: bool = False
    """Whether cycle was resolved."""
    
    resolution_method: str = ""
    """How cycle was resolved (if resolved)."""
    
    def to_dict(self) -> Dict[str, Any]:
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
    """A constraint that blocks progress."""
    
    constraint_id: str
    """Constraint identifier."""
    
    constraint_type: str
    """Type of constraint."""
    
    description: str
    """Human-readable description."""
    
    blocking_entities: Tuple[str, ...]
    """Entities being blocked."""
    
    blocked_by: Tuple[str, ...]
    """What's causing the block."""
    
    is_resolvable: bool = True
    """Whether this block can be resolved."""
    
    def to_dict(self) -> Dict[str, Any]:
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
    """Complete deadlock proof visualization."""
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    decision_id: str
    """Decision where deadlock occurred."""
    
    # Cycles
    cycles: Tuple[DeadlockCycle, ...]
    """All detected cycles."""
    
    # Constraint blocks
    constraint_blocks: Tuple[ConstraintBlock, ...]
    """All constraint blocks."""
    
    # Fixed-point detection
    fixed_point_detected: bool = False
    """Whether a fixed point was detected."""
    
    fixed_point_hash: str = ""
    """Hash of the fixed-point state."""
    
    iterations_to_fixed_point: int = 0
    """Iterations before fixed point."""
    
    # Proof
    proof_hash: str = ""
    """Cryptographic proof of deadlock."""
    
    proof_valid: bool = False
    """Whether proof is verified valid."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata.to_dict(),
            "decision_id": self.decision_id,
            "cycles": [c.to_dict() for c in self.cycles],
            "constraint_blocks": [b.to_dict() for b in self.constraint_blocks],
            "fixed_point": {
                "detected": self.fixed_point_detected,
                "hash": self.fixed_point_hash,
                "iterations": self.iterations_to_fixed_point,
            },
            "proof": {
                "hash": self.proof_hash,
                "valid": self.proof_valid,
            },
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# RESOLUTION DIFF VIEW
# =============================================================================

@dataclass(frozen=True)
class StrategyEvaluation:
    """Evaluation of a resolution strategy."""
    
    strategy_id: str
    """Strategy identifier."""
    
    strategy_name: str
    """Human-readable name."""
    
    # Evaluation results
    was_evaluated: bool = True
    """Whether strategy was evaluated."""
    
    was_applicable: bool = True
    """Whether strategy was applicable."""
    
    was_selected: bool = False
    """Whether this strategy was selected."""
    
    # Scores
    applicability_score: float = 0.0
    """How applicable (0.0-1.0)."""
    
    effectiveness_score: float = 0.0
    """Predicted effectiveness (0.0-1.0)."""
    
    cost_score: float = 0.0
    """Cost of applying (0.0-1.0, lower is better)."""
    
    final_score: float = 0.0
    """Final combined score."""
    
    # Reasons
    selection_reason: str = ""
    """Why selected (if selected)."""
    
    rejection_reason: str = ""
    """Why rejected (if rejected)."""
    
    # Prerequisites
    prerequisites_met: Tuple[str, ...] = ()
    """Prerequisites that were met."""
    
    prerequisites_failed: Tuple[str, ...] = ()
    """Prerequisites that failed."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "strategy_id": self.strategy_id,
            "strategy_name": self.strategy_name,
            "evaluation": {
                "was_evaluated": self.was_evaluated,
                "was_applicable": self.was_applicable,
                "was_selected": self.was_selected,
            },
            "scores": {
                "applicability": self.applicability_score,
                "effectiveness": self.effectiveness_score,
                "cost": self.cost_score,
                "final": self.final_score,
            },
            "reasons": {
                "selection": self.selection_reason,
                "rejection": self.rejection_reason,
            },
            "prerequisites": {
                "met": list(self.prerequisites_met),
                "failed": list(self.prerequisites_failed),
            },
        }


@dataclass(frozen=True)
class ResolutionDiffView:
    """Complete resolution diff visualization."""
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    decision_id: str
    """Decision being resolved."""
    
    conflict_id: str
    """Conflict being resolved."""
    
    # Strategies
    strategies: Tuple[StrategyEvaluation, ...]
    """All evaluated strategies."""
    
    # Winner
    winning_strategy_id: Optional[str] = None
    """ID of winning strategy (if any)."""
    
    # Comparison
    winner_vs_runner_up_diff: float = 0.0
    """Score difference between winner and second place."""
    
    was_close_call: bool = False
    """Whether the decision was close."""
    
    # Outcome
    resolution_successful: bool = False
    """Whether resolution succeeded."""
    
    resolution_outcome: str = ""
    """Description of outcome."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata.to_dict(),
            "decision_id": self.decision_id,
            "conflict_id": self.conflict_id,
            "strategies": [s.to_dict() for s in self.strategies],
            "winner": {
                "strategy_id": self.winning_strategy_id,
                "margin": self.winner_vs_runner_up_diff,
                "was_close_call": self.was_close_call,
            },
            "outcome": {
                "successful": self.resolution_successful,
                "description": self.resolution_outcome,
            },
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# LEARNING SUGGESTION VIEW
# =============================================================================

@dataclass(frozen=True)
class OutcomeComparison:
    """Comparison between observed and expected outcome."""
    
    metric_name: str
    """Name of the metric."""
    
    expected_value: float
    """What was expected."""
    
    observed_value: float
    """What was observed."""
    
    deviation: float
    """Deviation from expected."""
    
    deviation_significant: bool = False
    """Whether deviation is statistically significant."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metric_name": self.metric_name,
            "expected_value": self.expected_value,
            "observed_value": self.observed_value,
            "deviation": self.deviation,
            "deviation_significant": self.deviation_significant,
        }


@dataclass(frozen=True)
class LearningSuggestion:
    """A suggested learning action (NEVER applied automatically)."""
    
    suggestion_id: str
    """Unique suggestion identifier."""
    
    suggestion_type: str
    """Type of suggestion."""
    
    description: str
    """Human-readable description."""
    
    # What would change
    target_entity: str = ""
    """Entity that would be modified."""
    
    target_property: str = ""
    """Property that would be modified."""
    
    current_value: Any = None
    """Current value."""
    
    suggested_value: Any = None
    """Suggested new value."""
    
    # Confidence
    confidence: float = 0.0
    """Confidence in suggestion (0.0-1.0)."""
    
    # Safety
    is_safe: bool = True
    """Whether suggestion is considered safe."""
    
    poisoning_flag: bool = False
    """Whether poisoning is suspected."""
    
    poisoning_reason: str = ""
    """Reason for poisoning flag."""
    
    # Status
    status: str = "SUGGESTED"
    """Status: SUGGESTED, REVIEWED, REJECTED, ARCHIVED."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "suggestion_id": self.suggestion_id,
            "suggestion_type": self.suggestion_type,
            "description": self.description,
            "change": {
                "target_entity": self.target_entity,
                "target_property": self.target_property,
                "current_value": self.current_value,
                "suggested_value": self.suggested_value,
            },
            "confidence": self.confidence,
            "safety": {
                "is_safe": self.is_safe,
                "poisoning_flag": self.poisoning_flag,
                "poisoning_reason": self.poisoning_reason,
            },
            "status": self.status,
        }


@dataclass(frozen=True)
class LearningSuggestionView:
    """Complete learning suggestion visualization."""
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    decision_id: str
    """Decision that prompted suggestions."""
    
    # Outcome comparison
    outcome_comparisons: Tuple[OutcomeComparison, ...]
    """Observed vs expected comparisons."""
    
    # Suggestions
    suggestions: Tuple[LearningSuggestion, ...]
    """All learning suggestions."""
    
    # Safety summary
    total_suggestions: int = 0
    """Total number of suggestions."""
    
    safe_suggestions: int = 0
    """Number of safe suggestions."""
    
    flagged_suggestions: int = 0
    """Number of poisoning-flagged suggestions."""
    
    # CRITICAL: These are never applied
    auto_apply_blocked: bool = True
    """Auto-apply is always blocked."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata.to_dict(),
            "decision_id": self.decision_id,
            "outcome_comparisons": [o.to_dict() for o in self.outcome_comparisons],
            "suggestions": [s.to_dict() for s in self.suggestions],
            "summary": {
                "total_suggestions": self.total_suggestions,
                "safe_suggestions": self.safe_suggestions,
                "flagged_suggestions": self.flagged_suggestions,
            },
            "auto_apply_blocked": self.auto_apply_blocked,
            "WARNING": "These suggestions are for review only. They are NEVER auto-applied.",
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# POLICY VERSION GRAPH VIEW
# =============================================================================

@dataclass(frozen=True)
class PolicyVersion:
    """A version of a policy."""
    
    version_id: str
    """Unique version identifier."""
    
    policy_id: str
    """Policy this is a version of."""
    
    version_number: int
    """Numeric version."""
    
    # Timestamps
    created_at: str = ""
    """When version was created."""
    
    effective_from: str = ""
    """When version became effective."""
    
    effective_until: Optional[str] = None
    """When version was superseded."""
    
    # Status
    is_active: bool = False
    """Whether this is the active version."""
    
    is_rollback: bool = False
    """Whether this version is a rollback."""
    
    rolled_back_from: Optional[str] = None
    """Version this was rolled back from."""
    
    # Content hash
    content_hash: str = ""
    """Hash of policy content."""
    
    # Change info
    change_reason: str = ""
    """Why this version was created."""
    
    changed_by: str = ""
    """Who created this version."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "version_id": self.version_id,
            "policy_id": self.policy_id,
            "version_number": self.version_number,
            "timestamps": {
                "created_at": self.created_at,
                "effective_from": self.effective_from,
                "effective_until": self.effective_until,
            },
            "status": {
                "is_active": self.is_active,
                "is_rollback": self.is_rollback,
                "rolled_back_from": self.rolled_back_from,
            },
            "content_hash": self.content_hash,
            "change": {
                "reason": self.change_reason,
                "by": self.changed_by,
            },
        }


@dataclass(frozen=True)
class PolicyVersionEdge:
    """Edge between policy versions."""
    
    from_version_id: str
    """Source version."""
    
    to_version_id: str
    """Target version."""
    
    edge_type: str
    """SUPERSEDES, ROLLBACK_TO, BRANCH_FROM."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "from_version_id": self.from_version_id,
            "to_version_id": self.to_version_id,
            "edge_type": self.edge_type,
        }


@dataclass(frozen=True)
class PolicyVersionGraphView:
    """Complete policy version graph visualization."""
    
    metadata: VisualizationMetadata
    """Visualization metadata."""
    
    policy_id: str
    """Policy being visualized."""
    
    policy_name: str
    """Human-readable policy name."""
    
    # Versions
    versions: Tuple[PolicyVersion, ...]
    """All versions."""
    
    # Edges
    edges: Tuple[PolicyVersionEdge, ...]
    """Version relationships."""
    
    # Current state
    active_version_id: Optional[str] = None
    """Currently active version."""
    
    total_versions: int = 0
    """Total number of versions."""
    
    rollback_count: int = 0
    """Number of rollbacks."""
    
    # Proof
    active_version_proof_hash: str = ""
    """Proof of which version is active."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata.to_dict(),
            "policy_id": self.policy_id,
            "policy_name": self.policy_name,
            "versions": [v.to_dict() for v in self.versions],
            "edges": [e.to_dict() for e in self.edges],
            "current_state": {
                "active_version_id": self.active_version_id,
                "total_versions": self.total_versions,
                "rollback_count": self.rollback_count,
            },
            "proof": {
                "active_version_hash": self.active_version_proof_hash,
            },
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# REPLAY STATE
# =============================================================================

@dataclass(frozen=True)
class ReplayState:
    """State at a point in time for replay."""

    state_id: str = ""
    """Unique state identifier."""

    timestamp: str = ""
    """Timestamp of this state."""

    sequence_number: int = 0
    """Deterministic sequence number."""

    state_hash: str = ""
    """Hash of complete state."""
    
    # Partial state (for display)
    summary: Dict[str, Any] = field(default_factory=dict)
    """Summary of state for display."""

    # Navigation
    previous_state_id: Optional[str] = None
    """Previous state in sequence."""

    next_state_id: Optional[str] = None
    """Next state in sequence."""

    # Extended fields used by ReplaySessionBuilder
    step_index: int = 0
    """0-based index of this step in the replay session."""

    event_at_step: Optional[Any] = None
    """The TimelineEvent that caused this state."""

    cumulative_state_hash: str = ""
    """Cumulative hash of all events up to this point."""

    active_conflicts: Tuple[str, ...] = ()
    """Active (unresolved) conflict IDs at this state."""

    pending_resolutions: Tuple[str, ...] = ()
    """Pending resolution IDs at this state."""

    current_weights: Dict[str, float] = field(default_factory=dict)
    """Entity weight map at this state."""

    is_deadlocked: bool = False
    """Whether the decision is deadlocked at this state."""

    is_escalated: bool = False
    """Whether the decision is escalated at this state."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "state_id": self.state_id,
            "timestamp": self.timestamp,
            "sequence_number": self.sequence_number,
            "state_hash": self.state_hash,
            "summary": self.summary,
            "navigation": {
                "previous": self.previous_state_id,
                "next": self.next_state_id,
            },
        }


@dataclass(frozen=True)
class ReplaySession:
    """A replay session for time-travel debugging."""
    
    session_id: str
    """Unique session identifier."""
    
    decision_id: str
    """Decision being replayed."""
    
    # States
    states: Tuple[ReplayState, ...] = ()
    """All states in order."""

    current_position: int = 0
    """Current position in replay."""

    # Bounds
    total_states: int = 0
    """Total number of states."""

    start_timestamp: str = ""
    """Start of replay range."""

    end_timestamp: str = ""
    """End of replay range."""

    # Extended fields used by ReplaySessionBuilder
    total_steps: int = 0
    """Total number of steps in the session."""

    current_step: int = 0
    """Current step index (0-based)."""

    current_state: Optional[Any] = None
    """ReplayState at the current step."""

    first_event_time: str = ""
    """Timestamp of the first event."""

    last_event_time: str = ""
    """Timestamp of the last event."""

    can_step_forward: bool = False
    """Whether stepping forward is possible."""

    can_step_backward: bool = False
    """Whether stepping backward is possible."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "decision_id": self.decision_id,
            "states": [s.to_dict() for s in self.states],
            "current_position": self.current_position,
            "bounds": {
                "total_states": self.total_states,
                "start": self.start_timestamp,
                "end": self.end_timestamp,
            },
        }


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def compute_visualization_hash(data: Dict[str, Any]) -> str:
    """Compute deterministic hash of visualization data."""
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def create_metadata(
    view_type: ViewType,
    source_audit_ids: Tuple[str, ...],
    decision_id: Optional[str] = None,
    time_range: Optional[Tuple[str, str]] = None,
    is_partial: bool = False,
    redacted_count: int = 0,
) -> VisualizationMetadata:
    """Create visualization metadata."""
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
