"""
DecisionOS Visual Debugger
==========================

Read-only visualization layer for the DecisionOS decision engine.

This module provides insight into decision-making processes WITHOUT
any ability to control or mutate the system. It is a pure observation
layer designed for debugging, auditing, and understanding.

CORE PRINCIPLES:
    1. READ-ONLY: No mutation methods exist
    2. DETERMINISTIC: Same inputs → same outputs
    3. TRACEABLE: Every view links to source artifacts
    4. FRONTEND-AGNOSTIC: Returns data, not UI

VISUAL MODES:
    - CONFLICT_GRAPH_VIEW: Network of conflicts and relationships
    - DECISION_TIMELINE_VIEW: Ordered event timeline with state hashes
    - WEIGHT_INSPECTOR: Weight breakdown for entities
    - DEADLOCK_PROOF_VIEW: Cycle detection and blocking analysis
    - RESOLUTION_DIFF_VIEW: Strategy comparison
    - LEARNING_SUGGESTION_VIEW: Suggestions (all blocked from auto-apply)
    - POLICY_VERSION_GRAPH: Policy lineage and rollback history

USAGE:
    >>> from debugger import create_debugger, ViewType, RenderFormat
    >>> 
    >>> debugger = create_debugger(audit_source)
    >>> 
    >>> # Get conflict graph
    >>> response = debugger.get_conflict_graph("decision-123")
    >>> print(response.view.to_json())
    >>> 
    >>> # Get timeline with rendering
    >>> response = debugger.get_timeline(
    ...     "decision-123",
    ...     render_format=RenderFormat.MERMAID,
    ... )
    >>> print(response.rendered)
    >>> 
    >>> # Time-travel debugging
    >>> session, error = debugger.create_replay_session("decision-123")
    >>> session, _ = debugger.replay_step_forward("decision-123", session)
    >>> print(session.current_state)

Author: DecisionOS Debugger Team
Schema Version: 1.0.0
"""

from __future__ import annotations

# Version
__version__ = "1.0.0"

# Schema version for visualization data
DEBUGGER_SCHEMA_VERSION = "1.0.0"

# =============================================================================
# MODELS
# =============================================================================

from .debugger_models import (
    # Schema version
    DEBUGGER_SCHEMA_VERSION,
    
    # Enums
    EdgeType,
    NodeType,
    RenderFormat,
    TimelineEventType,
    ViewType,
    
    # Metadata
    VisualizationMetadata,
    
    # Graph models
    GraphEdge,
    GraphNode,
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

# =============================================================================
# BUILDERS
# =============================================================================

from .graph_builder import (
    # Configuration
    GraphBuilderConfig,
    DEFAULT_GRAPH_CONFIG,
    
    # Audit interface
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
    
    # Hash computation
    StateHashComputer,
    
    # Builders
    TimelineBuilder,
    ReplaySessionBuilder,
    
    # Renderer
    TimelineRenderer,
)

from .diff_renderer import (
    # Configuration
    ResolutionDiffConfig,
    DEFAULT_DIFF_CONFIG,
    
    # Builders
    ResolutionDiffBuilder,
    WeightInspectorBuilder,
    LearningSuggestionBuilder,
    
    # Renderers
    PolicyDiffRenderer,
    DiffRenderer,
)

# =============================================================================
# API
# =============================================================================

from .debugger_api import (
    # Response types
    DebuggerResponse,
    DebuggerQuery,
    
    # API
    DebuggerAPI,
    BatchDebugger,
    
    # Factory functions
    create_debugger,
    create_batch_debugger,
)

# =============================================================================
# PUBLIC API
# =============================================================================

__all__ = [
    # Version
    "__version__",
    "DEBUGGER_SCHEMA_VERSION",
    
    # Enums
    "ViewType",
    "RenderFormat",
    "NodeType",
    "EdgeType",
    "TimelineEventType",
    
    # Metadata
    "VisualizationMetadata",
    
    # Graph views
    "GraphNode",
    "GraphEdge",
    "ConflictGraphView",
    
    # Timeline views
    "TimelineEvent",
    "DecisionTimelineView",
    
    # Weight views
    "WeightComponent",
    "EntityWeightBreakdown",
    "WeightInspectorView",
    
    # Deadlock views
    "DeadlockCycle",
    "ConstraintBlock",
    "DeadlockProofView",
    
    # Resolution views
    "StrategyEvaluation",
    "ResolutionDiffView",
    
    # Learning views
    "OutcomeComparison",
    "LearningSuggestion",
    "LearningSuggestionView",
    
    # Policy views
    "PolicyVersion",
    "PolicyVersionEdge",
    "PolicyVersionGraphView",
    
    # Replay
    "ReplayState",
    "ReplaySession",
    
    # Configuration
    "GraphBuilderConfig",
    "DEFAULT_GRAPH_CONFIG",
    "TimelineBuilderConfig",
    "DEFAULT_TIMELINE_CONFIG",
    "ResolutionDiffConfig",
    "DEFAULT_DIFF_CONFIG",
    
    # Audit interface
    "AuditSource",
    "MockAuditSource",
    
    # Builders
    "ConflictGraphBuilder",
    "PolicyVersionGraphBuilder",
    "DeadlockGraphBuilder",
    "TimelineBuilder",
    "ReplaySessionBuilder",
    "ResolutionDiffBuilder",
    "WeightInspectorBuilder",
    "LearningSuggestionBuilder",
    "StateHashComputer",
    
    # Renderers
    "GraphRenderer",
    "TimelineRenderer",
    "PolicyDiffRenderer",
    "DiffRenderer",
    
    # API
    "DebuggerResponse",
    "DebuggerQuery",
    "DebuggerAPI",
    "BatchDebugger",
    
    # Factory functions
    "create_debugger",
    "create_batch_debugger",
    
    # Utilities
    "compute_visualization_hash",
    "create_metadata",
]
