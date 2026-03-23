"""
DecisionOS Debugger API
=======================

Unified read-only API for all debug visualizations.

DESIGN PRINCIPLES:
    1. READ-ONLY: No mutation paths exist
    2. UNIFIED: Single entry point for all views
    3. DETERMINISTIC: Same queries → same results
    4. FRONTEND-AGNOSTIC: Structured output for any consumer

API FEATURES:
    - Query by decision_id, time_range, audit_ids
    - Multiple render formats (JSON, DOT, Mermaid, ASCII, Markdown)
    - Schema versioning for compatibility
    - Deterministic ordering in all outputs

Author: DecisionOS Debugger Team
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple, Union

from .debugger_models import (
    ConflictGraphView,
    DeadlockProofView,
    DecisionTimelineView,
    LearningSuggestionView,
    PolicyVersionGraphView,
    RenderFormat,
    ResolutionDiffView,
    ViewType,
    VisualizationMetadata,
    WeightInspectorView,
    DEBUGGER_SCHEMA_VERSION,
)
from .diff_renderer import (
    DiffRenderer,
    LearningSuggestionBuilder,
    PolicyDiffRenderer,
    ResolutionDiffBuilder,
    WeightInspectorBuilder,
)
from .graph_builder import (
    AuditSource,
    ConflictGraphBuilder,
    DeadlockGraphBuilder,
    GraphBuilderConfig,
    GraphRenderer,
    MockAuditSource,
    PolicyVersionGraphBuilder,
)
from .timeline_builder import (
    ReplaySessionBuilder,
    TimelineBuilder,
    TimelineBuilderConfig,
    TimelineRenderer,
)


# =============================================================================
# API RESPONSE TYPES
# =============================================================================

@dataclass(frozen=True)
class DebuggerResponse:
    """
    Standard response wrapper for all debugger operations.
    
    Provides consistent structure for API consumers.
    """
    
    success: bool
    """Whether the operation succeeded."""
    
    schema_version: str = DEBUGGER_SCHEMA_VERSION
    """API schema version for compatibility checking."""
    
    generated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    """When this response was generated."""
    
    view_type: Optional[ViewType] = None
    """Type of visualization returned."""
    
    render_format: RenderFormat = RenderFormat.JSON
    """Format of the rendered output."""
    
    data: Optional[Any] = None
    """The visualization data (type depends on view_type)."""
    
    rendered: Optional[str] = None
    """Rendered string output (for non-JSON formats)."""
    
    error: Optional[str] = None
    """Error message if success=False."""
    
    warnings: Tuple[str, ...] = tuple()
    """Non-fatal warnings."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "success": self.success,
            "schema_version": self.schema_version,
            "generated_at": self.generated_at,
        }
        
        if self.view_type:
            result["view_type"] = self.view_type.name
        
        result["render_format"] = self.render_format.name
        
        if self.data is not None:
            if hasattr(self.data, "to_dict"):
                result["data"] = self.data.to_dict()
            else:
                result["data"] = self.data
        
        if self.rendered:
            result["rendered"] = self.rendered
        
        if self.error:
            result["error"] = self.error
        
        if self.warnings:
            result["warnings"] = list(self.warnings)
        
        return result
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# QUERY TYPES
# =============================================================================

@dataclass(frozen=True)
class DebuggerQuery:
    """
    Query parameters for debugger operations.
    """
    
    view_type: ViewType
    """Type of visualization to generate."""
    
    render_format: RenderFormat = RenderFormat.JSON
    """Output format."""
    
    decision_id: Optional[str] = None
    """Specific decision to query."""
    
    entity_ids: Optional[Tuple[str, ...]] = None
    """Specific entities to include."""
    
    audit_ids: Optional[Tuple[str, ...]] = None
    """Specific audit records to use as source."""
    
    time_range_start: Optional[str] = None
    """Start of time range filter."""
    
    time_range_end: Optional[str] = None
    """End of time range filter."""
    
    policy_id: Optional[str] = None
    """Policy ID for policy-specific views."""
    
    resolution_id: Optional[str] = None
    """Resolution ID for resolution-specific views."""
    
    include_resolved: bool = True
    """Whether to include resolved conflicts."""
    
    include_redacted: bool = True
    """Whether to include redacted entities."""
    
    max_results: Optional[int] = None
    """Maximum results to return."""
    
    @property
    def time_range(self) -> Optional[Tuple[str, str]]:
        """Get time range as tuple."""
        if self.time_range_start and self.time_range_end:
            return (self.time_range_start, self.time_range_end)
        return None


# =============================================================================
# MAIN DEBUGGER API
# =============================================================================

class DebuggerAPI:
    """
    Unified API for DecisionOS visual debugging.
    
    This is a READ-ONLY interface. It cannot:
    - Modify decisions
    - Apply fixes
    - Approve changes
    - Influence resolution
    
    It can only:
    - Query audit data
    - Build visualizations
    - Render to various formats
    """
    
    def __init__(
        self,
        audit_source: AuditSource,
        graph_config: Optional[GraphBuilderConfig] = None,
        timeline_config: Optional[TimelineBuilderConfig] = None,
    ):
        """
        Initialize the debugger API.
        
        Args:
            audit_source: Read-only source of audit data
            graph_config: Configuration for graph building
            timeline_config: Configuration for timeline building
        """
        self._audit_source = audit_source
        self._graph_config = graph_config or GraphBuilderConfig()
        self._timeline_config = timeline_config or TimelineBuilderConfig()
        
        # Initialize builders
        self._conflict_graph_builder = ConflictGraphBuilder(
            audit_source, self._graph_config
        )
        self._timeline_builder = TimelineBuilder(
            audit_source, self._timeline_config
        )
        self._deadlock_builder = DeadlockGraphBuilder(audit_source)
        self._policy_version_builder = PolicyVersionGraphBuilder(audit_source)
        self._resolution_diff_builder = ResolutionDiffBuilder(audit_source)
        self._weight_inspector_builder = WeightInspectorBuilder(audit_source)
        self._learning_suggestion_builder = LearningSuggestionBuilder(audit_source)
    
    def query(self, query: DebuggerQuery) -> DebuggerResponse:
        """
        Execute a debugger query.
        
        This is the main entry point for all visualizations.
        
        Args:
            query: Query parameters
            
        Returns:
            DebuggerResponse with visualization data
        """
        try:
            if query.view_type == ViewType.CONFLICT_GRAPH:
                return self._build_conflict_graph(query)
            elif query.view_type == ViewType.DECISION_TIMELINE:
                return self._build_timeline(query)
            elif query.view_type == ViewType.WEIGHT_INSPECTOR:
                return self._build_weight_inspector(query)
            elif query.view_type == ViewType.DEADLOCK_PROOF:
                return self._build_deadlock_proof(query)
            elif query.view_type == ViewType.RESOLUTION_DIFF:
                return self._build_resolution_diff(query)
            elif query.view_type == ViewType.LEARNING_SUGGESTION:
                return self._build_learning_suggestions(query)
            elif query.view_type == ViewType.POLICY_VERSION_GRAPH:
                return self._build_policy_version_graph(query)
            else:
                return DebuggerResponse(
                    success=False,
                    error=f"Unsupported view type: {query.view_type}",
                )
        except Exception as e:
            return DebuggerResponse(
                success=False,
                error=str(e),
            )
    
    def _build_conflict_graph(self, query: DebuggerQuery) -> DebuggerResponse:
        """Build conflict graph visualization."""
        view = self._conflict_graph_builder.build(
            decision_id=query.decision_id,
            time_range=query.time_range,
        )
        
        rendered = None
        if query.render_format != RenderFormat.JSON:
            rendered = GraphRenderer.render(view, query.render_format)
        
        warnings = []
        if view.metadata.is_partial:
            warnings.append("Results truncated due to size limits")
        if view.metadata.redacted_count > 0:
            warnings.append(f"{view.metadata.redacted_count} entities redacted")
        
        return DebuggerResponse(
            success=True,
            view_type=ViewType.CONFLICT_GRAPH,
            render_format=query.render_format,
            data=view,
            rendered=rendered,
            warnings=tuple(warnings),
        )
    
    def _build_timeline(self, query: DebuggerQuery) -> DebuggerResponse:
        """Build decision timeline visualization."""
        if not query.decision_id:
            return DebuggerResponse(
                success=False,
                error="decision_id required for timeline view",
            )
        
        view = self._timeline_builder.build(
            decision_id=query.decision_id,
            time_range=query.time_range,
        )
        
        rendered = None
        if query.render_format == RenderFormat.ASCII:
            rendered = TimelineRenderer.to_ascii(view)
        elif query.render_format == RenderFormat.MERMAID:
            rendered = TimelineRenderer.to_mermaid(view)
        elif query.render_format == RenderFormat.MARKDOWN:
            rendered = TimelineRenderer.to_markdown(view)
        
        warnings = []
        if not view.is_complete:
            warnings.append("Timeline truncated due to event limit")
        
        return DebuggerResponse(
            success=True,
            view_type=ViewType.DECISION_TIMELINE,
            render_format=query.render_format,
            data=view,
            rendered=rendered,
            warnings=tuple(warnings),
        )
    
    def _build_weight_inspector(self, query: DebuggerQuery) -> DebuggerResponse:
        """Build weight inspector visualization."""
        if not query.decision_id:
            return DebuggerResponse(
                success=False,
                error="decision_id required for weight inspector",
            )
        
        entity_ids = list(query.entity_ids) if query.entity_ids else None
        
        view = self._weight_inspector_builder.build(
            decision_id=query.decision_id,
            entity_ids=entity_ids,
        )
        
        rendered = None
        if query.render_format != RenderFormat.JSON:
            rendered = DiffRenderer.render_weight_inspector(view, query.render_format)
        
        warnings = []
        if view.anomaly_entity_ids:
            warnings.append(f"{len(view.anomaly_entity_ids)} entities have weight anomalies")
        
        return DebuggerResponse(
            success=True,
            view_type=ViewType.WEIGHT_INSPECTOR,
            render_format=query.render_format,
            data=view,
            rendered=rendered,
            warnings=tuple(warnings),
        )
    
    def _build_deadlock_proof(self, query: DebuggerQuery) -> DebuggerResponse:
        """Build deadlock proof visualization."""
        if not query.decision_id:
            return DebuggerResponse(
                success=False,
                error="decision_id required for deadlock proof",
            )
        
        view = self._deadlock_builder.build(query.decision_id)
        
        warnings = []
        if view.cycles:
            warnings.append(f"{len(view.cycles)} deadlock cycles detected")
        if not view.proof_valid:
            warnings.append("Proof verification failed")
        
        return DebuggerResponse(
            success=True,
            view_type=ViewType.DEADLOCK_PROOF,
            render_format=query.render_format,
            data=view,
            warnings=tuple(warnings),
        )
    
    def _build_resolution_diff(self, query: DebuggerQuery) -> DebuggerResponse:
        """Build resolution diff visualization."""
        if not query.decision_id:
            return DebuggerResponse(
                success=False,
                error="decision_id required for resolution diff",
            )
        
        view = self._resolution_diff_builder.build(
            decision_id=query.decision_id,
            resolution_id=query.resolution_id,
        )
        
        rendered = None
        if query.render_format != RenderFormat.JSON:
            rendered = DiffRenderer.render_resolution_diff(view, query.render_format)
        
        return DebuggerResponse(
            success=True,
            view_type=ViewType.RESOLUTION_DIFF,
            render_format=query.render_format,
            data=view,
            rendered=rendered,
        )
    
    def _build_learning_suggestions(self, query: DebuggerQuery) -> DebuggerResponse:
        """Build learning suggestions visualization."""
        view = self._learning_suggestion_builder.build(
            decision_id=query.decision_id,
            time_range=query.time_range,
        )
        
        rendered = None
        if query.render_format != RenderFormat.JSON:
            rendered = DiffRenderer.render_learning_suggestions(view, query.render_format)
        
        warnings = ["AUTO-APPLY BLOCKED: Suggestions are read-only"]
        if view.poisoning_flagged_count > 0:
            warnings.append(f"{view.poisoning_flagged_count} suggestions flagged for poisoning")
        
        return DebuggerResponse(
            success=True,
            view_type=ViewType.LEARNING_SUGGESTION,
            render_format=query.render_format,
            data=view,
            rendered=rendered,
            warnings=tuple(warnings),
        )
    
    def _build_policy_version_graph(self, query: DebuggerQuery) -> DebuggerResponse:
        """Build policy version graph visualization."""
        if not query.policy_id:
            return DebuggerResponse(
                success=False,
                error="policy_id required for policy version graph",
            )
        
        view = self._policy_version_builder.build(query.policy_id)
        
        warnings = []
        if view.rollback_count > 0:
            warnings.append(f"{view.rollback_count} rollbacks in version history")
        
        return DebuggerResponse(
            success=True,
            view_type=ViewType.POLICY_VERSION_GRAPH,
            render_format=query.render_format,
            data=view,
            warnings=tuple(warnings),
        )
    
    # =========================================================================
    # CONVENIENCE METHODS
    # =========================================================================
    
    def get_conflict_graph(
        self,
        decision_id: Optional[str] = None,
        render_format: RenderFormat = RenderFormat.JSON,
    ) -> DebuggerResponse:
        """Convenience method for conflict graph."""
        return self.query(DebuggerQuery(
            view_type=ViewType.CONFLICT_GRAPH,
            render_format=render_format,
            decision_id=decision_id,
        ))
    
    def get_timeline(
        self,
        decision_id: str,
        render_format: RenderFormat = RenderFormat.JSON,
    ) -> DebuggerResponse:
        """Convenience method for decision timeline."""
        return self.query(DebuggerQuery(
            view_type=ViewType.DECISION_TIMELINE,
            render_format=render_format,
            decision_id=decision_id,
        ))
    
    def get_weight_breakdown(
        self,
        decision_id: str,
        entity_ids: Optional[List[str]] = None,
        render_format: RenderFormat = RenderFormat.JSON,
    ) -> DebuggerResponse:
        """Convenience method for weight inspector."""
        return self.query(DebuggerQuery(
            view_type=ViewType.WEIGHT_INSPECTOR,
            render_format=render_format,
            decision_id=decision_id,
            entity_ids=tuple(entity_ids) if entity_ids else None,
        ))
    
    def get_deadlock_proof(
        self,
        decision_id: str,
        render_format: RenderFormat = RenderFormat.JSON,
    ) -> DebuggerResponse:
        """Convenience method for deadlock proof."""
        return self.query(DebuggerQuery(
            view_type=ViewType.DEADLOCK_PROOF,
            render_format=render_format,
            decision_id=decision_id,
        ))
    
    def get_resolution_diff(
        self,
        decision_id: str,
        resolution_id: Optional[str] = None,
        render_format: RenderFormat = RenderFormat.JSON,
    ) -> DebuggerResponse:
        """Convenience method for resolution diff."""
        return self.query(DebuggerQuery(
            view_type=ViewType.RESOLUTION_DIFF,
            render_format=render_format,
            decision_id=decision_id,
            resolution_id=resolution_id,
        ))
    
    def get_learning_suggestions(
        self,
        decision_id: Optional[str] = None,
        render_format: RenderFormat = RenderFormat.JSON,
    ) -> DebuggerResponse:
        """Convenience method for learning suggestions."""
        return self.query(DebuggerQuery(
            view_type=ViewType.LEARNING_SUGGESTION,
            render_format=render_format,
            decision_id=decision_id,
        ))
    
    def get_policy_versions(
        self,
        policy_id: str,
        render_format: RenderFormat = RenderFormat.JSON,
    ) -> DebuggerResponse:
        """Convenience method for policy version graph."""
        return self.query(DebuggerQuery(
            view_type=ViewType.POLICY_VERSION_GRAPH,
            render_format=render_format,
            policy_id=policy_id,
        ))
    
    # =========================================================================
    # REPLAY SESSION MANAGEMENT
    # =========================================================================
    
    def create_replay_session(
        self,
        decision_id: str,
    ) -> Tuple[ReplaySessionBuilder, DebuggerResponse]:
        """
        Create a replay session for time-travel debugging.
        
        Returns:
            Tuple of (session_builder, initial_response)
        """
        timeline_response = self.get_timeline(decision_id)
        
        if not timeline_response.success:
            return None, timeline_response
        
        timeline = timeline_response.data
        session_builder = ReplaySessionBuilder(timeline)
        session = session_builder.build_session()
        
        return session_builder, DebuggerResponse(
            success=True,
            view_type=ViewType.DECISION_TIMELINE,
            data={
                "session": {
                    "session_id": session.session_id,
                    "decision_id": session.decision_id,
                    "total_steps": session.total_steps,
                    "current_step": session.current_step,
                    "can_step_forward": session.can_step_forward,
                    "can_step_backward": session.can_step_backward,
                },
                "current_state": session.current_state.to_dict() if session.current_state else None,
            },
        )


# =============================================================================
# BATCH OPERATIONS
# =============================================================================

class BatchDebugger:
    """
    Batch operations for generating multiple views.
    
    Useful for static report generation.
    """
    
    def __init__(self, api: DebuggerAPI):
        self._api = api
    
    def generate_full_report(
        self,
        decision_id: str,
        render_format: RenderFormat = RenderFormat.MARKDOWN,
    ) -> Dict[str, DebuggerResponse]:
        """
        Generate all available views for a decision.
        
        Returns:
            Dict mapping view type name to response
        """
        results = {}
        
        # Conflict graph
        results["conflict_graph"] = self._api.get_conflict_graph(
            decision_id, render_format
        )
        
        # Timeline
        results["timeline"] = self._api.get_timeline(
            decision_id, render_format
        )
        
        # Weight breakdown
        results["weights"] = self._api.get_weight_breakdown(
            decision_id, render_format=render_format
        )
        
        # Deadlock proof
        results["deadlock"] = self._api.get_deadlock_proof(
            decision_id, render_format
        )
        
        # Resolution diff
        results["resolution"] = self._api.get_resolution_diff(
            decision_id, render_format=render_format
        )
        
        # Learning suggestions
        results["learning"] = self._api.get_learning_suggestions(
            decision_id, render_format
        )
        
        return results
    
    def export_report(
        self,
        decision_id: str,
        render_format: RenderFormat = RenderFormat.MARKDOWN,
    ) -> str:
        """
        Export full report as single document.
        
        Returns:
            Combined report string
        """
        results = self.generate_full_report(decision_id, render_format)
        
        if render_format == RenderFormat.MARKDOWN:
            return self._combine_markdown(decision_id, results)
        elif render_format == RenderFormat.JSON:
            return json.dumps(
                {k: v.to_dict() for k, v in results.items()},
                indent=2,
                sort_keys=True,
            )
        else:
            return self._combine_ascii(decision_id, results)
    
    def _combine_markdown(
        self,
        decision_id: str,
        results: Dict[str, DebuggerResponse],
    ) -> str:
        """Combine results into Markdown report."""
        lines = []
        lines.append(f"# Decision Debug Report: {decision_id}")
        lines.append("")
        lines.append(f"Generated at: {datetime.utcnow().isoformat()}Z")
        lines.append(f"Schema version: {DEBUGGER_SCHEMA_VERSION}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        for section_name, response in results.items():
            lines.append(f"## {section_name.replace('_', ' ').title()}")
            lines.append("")
            
            if not response.success:
                lines.append(f"> ⚠️ Error: {response.error}")
            elif response.rendered:
                # Strip leading headers from rendered content
                content = response.rendered
                if content.startswith("# "):
                    content = "\n".join(content.split("\n")[1:])
                lines.append(content)
            else:
                lines.append("```json")
                lines.append(json.dumps(response.data.to_dict() if hasattr(response.data, "to_dict") else response.data, indent=2))
                lines.append("```")
            
            lines.append("")
            
            if response.warnings:
                lines.append("**Warnings:**")
                for warning in response.warnings:
                    lines.append(f"- {warning}")
                lines.append("")
            
            lines.append("---")
            lines.append("")
        
        return "\n".join(lines)
    
    def _combine_ascii(
        self,
        decision_id: str,
        results: Dict[str, DebuggerResponse],
    ) -> str:
        """Combine results into ASCII report."""
        lines = []
        lines.append("=" * 80)
        lines.append(f"DECISION DEBUG REPORT: {decision_id}")
        lines.append("=" * 80)
        lines.append("")
        
        for section_name, response in results.items():
            if not response.success:
                lines.append(f"[ERROR] {section_name}: {response.error}")
            elif response.rendered:
                lines.append(response.rendered)
            else:
                lines.append(f"[{section_name}]")
                lines.append(str(response.data))
            
            lines.append("")
        
        return "\n".join(lines)


# =============================================================================
# FACTORY FUNCTION
# =============================================================================

def create_debugger(
    audit_source: Optional[AuditSource] = None,
    **config_options,
) -> DebuggerAPI:
    """
    Factory function to create a debugger API instance.
    
    Args:
        audit_source: Audit data source (uses mock if not provided)
        **config_options: Configuration options for builders
        
    Returns:
        Configured DebuggerAPI instance
    """
    if audit_source is None:
        audit_source = MockAuditSource()
    
    graph_config = None
    timeline_config = None
    
    if config_options:
        graph_config = GraphBuilderConfig(
            max_nodes=config_options.get("max_nodes", 1000),
            max_edges=config_options.get("max_edges", 5000),
            include_resolved=config_options.get("include_resolved", True),
            include_redacted=config_options.get("include_redacted", True),
        )
        
        timeline_config = TimelineBuilderConfig(
            max_events=config_options.get("max_events", 10000),
            include_internal=config_options.get("include_internal", False),
            compute_state_hashes=config_options.get("compute_state_hashes", True),
        )
    
    return DebuggerAPI(
        audit_source=audit_source,
        graph_config=graph_config,
        timeline_config=timeline_config,
    )
