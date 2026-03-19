"""
DecisionOS Visual Debugger Package
==================================

Read-only visual debugging for deterministic decision engines.

This package provides INSIGHT, not CONTROL:
    - It cannot mutate state
    - It cannot influence resolution
    - It cannot approve changes
    - It can only observe and visualize

DESIGN PRINCIPLES:
    1. READ-ONLY: No mutation paths exist
    2. DETERMINISTIC: Same queries → same visualizations
    3. TRACEABLE: Every visualization links to audit artifacts
    4. FRONTEND-AGNOSTIC: Structured output for any consumer
    5. TIME-TRAVEL: Replay at any historical state

SUPPORTED VIEWS:
    1. CONFLICT_GRAPH_VIEW - Entity relationships and conflicts
    2. DECISION_TIMELINE_VIEW - Event sequence with state hashes
    3. WEIGHT_INSPECTOR - Per-entity weight breakdown
    4. DEADLOCK_PROOF_VIEW - Cycle and fixed-point detection
    5. RESOLUTION_DIFF_VIEW - Strategy comparison
    6. LEARNING_SUGGESTION_VIEW - Observed vs expected (read-only)
    7. POLICY_VERSION_GRAPH - Version lineage

Author: DecisionOS Debugger Team
"""

from .debugger_models import (
    # Schema version
    DEBUGGER_SCHEMA_VERSION,
    
    # Enums
    ViewType,
    RenderFormat,
    NodeType,
    EdgeType,
    TimelineEventType,
    
    # Metadata
    VisualizationMetadata,
    
    # Graph models
    GraphNode,
    GraphEdge,
    ConflictGraphView,
    
    # Timeline models
    TimelineEvent,
    DecisionTimelineView,
    
    # Weight models
    WeightComponent,
    EntityWeightBreakdown,
    WeightInspectorView,
    
    # Deadlock models
    DeadlockCycle,
    ConstraintBlock,
    DeadlockProofView,
    
    # Resolution models
    StrategyEvaluation,
    ResolutionDiffView,
    
    # Learning models
    OutcomeComparison,
    LearningSuggestion,
    LearningSuggestionView,
    
    # Policy models
    PolicyVersion,
    PolicyVersionEdge,
    PolicyVersionGraphView,
    
    # Replay models
    ReplayState,
    ReplaySession,
    
    # Utilities
    compute_visualization_hash,
    create_metadata,
)

from .graph_builder import (
    # Configuration
    GraphBuilderConfig,
    DEFAULT_GRAPH_CONFIG,
    
    # Audit source interface
    AuditSource,
    MockAuditSource,
    
    # Builders
    ConflictGraphBuilder,
    PolicyVersionGraphBuilder,
    DeadlockGraphBuilder,
    
    # Renderer
    GraphRenderer,
)

from .timeline_builder import (
    # Configuration
    TimelineBuilderConfig,
    DEFAULT_TIMELINE_CONFIG,
    
    # Builders
    TimelineBuilder,
    ReplaySessionBuilder,
    StateHashComputer,
    
    # Renderer
    TimelineRenderer,
)

from .diff_renderer import (
    # Builders
    ResolutionDiffBuilder,
    WeightInspectorBuilder,
    LearningSuggestionBuilder,
    
    # Renderers
    PolicyDiffRenderer,
    DiffRenderer,
)

from .debugger_api import (
    # Response types
    DebuggerResponse,
    DebuggerQuery,
    
    # Main API
    DebuggerAPI,
    BatchDebugger,
    
    # Factory
    create_debugger,
)


__all__ = [
    # Version
    "DEBUGGER_SCHEMA_VERSION",
    
    # Enums
    "ViewType",
    "RenderFormat",
    "NodeType",
    "EdgeType",
    "TimelineEventType",
    
    # Metadata
    "VisualizationMetadata",
    
    # Graph models
    "GraphNode",
    "GraphEdge",
    "ConflictGraphView",
    
    # Timeline models
    "TimelineEvent",
    "DecisionTimelineView",
    
    # Weight models
    "WeightComponent",
    "EntityWeightBreakdown",
    "WeightInspectorView",
    
    # Deadlock models
    "DeadlockCycle",
    "ConstraintBlock",
    "DeadlockProofView",
    
    # Resolution models
    "StrategyEvaluation",
    "ResolutionDiffView",
    
    # Learning models
    "OutcomeComparison",
    "LearningSuggestion",
    "LearningSuggestionView",
    
    # Policy models
    "PolicyVersion",
    "PolicyVersionEdge",
    "PolicyVersionGraphView",
    
    # Replay models
    "ReplayState",
    "ReplaySession",
    
    # Utilities
    "compute_visualization_hash",
    "create_metadata",
    
    # Graph builders
    "GraphBuilderConfig",
    "DEFAULT_GRAPH_CONFIG",
    "AuditSource",
    "MockAuditSource",
    "ConflictGraphBuilder",
    "PolicyVersionGraphBuilder",
    "DeadlockGraphBuilder",
    "GraphRenderer",
    
    # Timeline builders
    "TimelineBuilderConfig",
    "DEFAULT_TIMELINE_CONFIG",
    "TimelineBuilder",
    "ReplaySessionBuilder",
    "StateHashComputer",
    "TimelineRenderer",
    
    # Diff builders
    "ResolutionDiffBuilder",
    "WeightInspectorBuilder",
    "LearningSuggestionBuilder",
    "PolicyDiffRenderer",
    "DiffRenderer",
    
    # API
    "DebuggerResponse",
    "DebuggerQuery",
    "DebuggerAPI",
    "BatchDebugger",
    "create_debugger",
]
