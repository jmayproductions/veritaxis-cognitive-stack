"""
DecisionOS Debugger API
=======================

Unified API for accessing all debugger visualizations.

DESIGN PRINCIPLES:
    1. READ-ONLY: No mutation methods exist
    2. UNIFIED: Single entry point for all views
    3. DETERMINISTIC: Same query → same visualization
    4. FRONTEND-AGNOSTIC: Returns structured data, not UI

Usage:
    >>> from debugger import create_debugger
    >>> debugger = create_debugger(audit_source)
    >>> view = debugger.get_conflict_graph("decision-123")
    >>> print(view.to_json())

Author: DecisionOS Debugger Team
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union

from .debugger_models import (
    ConflictGraphView,
    DeadlockProofView,
    DecisionTimelineView,
    LearningSuggestionView,
    PolicyVersionGraphView,
    RenderFormat,
    ReplaySession,
    ResolutionDiffView,
    ViewType,
    VisualizationMetadata,
    WeightInspectorView,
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
    GraphRenderer,
    MockAuditSource,
    PolicyVersionGraphBuilder,
)
from .timeline_builder import (
    ReplaySessionBuilder,
    TimelineBuilder,
    TimelineRenderer,
)


# =============================================================================
# DEBUGGER RESPONSE
# =============================================================================

@dataclass(frozen=True)
class DebuggerResponse:
    """
    Response from a debugger query.
    
    Wraps the visualization with metadata about the query.
    """
    
    success: bool
    """Whether the query succeeded."""
    
    view_type: ViewType
    """Type of view returned."""
    
    view: Optional[Union[
        ConflictGraphView,
        DecisionTimelineView,
        WeightInspectorView,
        DeadlockProofView,
        ResolutionDiffView,
        LearningSuggestionView,
        PolicyVersionGraphView,
    ]]
    """The visualization data."""
    
    rendered: Optional[str]
    """Pre-rendered output if requested."""
    
    render_format: Optional[RenderFormat]
    """Format of rendered output."""
    
    query_time_ms: float
    """Time taken to generate response."""
    
    error: Optional[str]
    """Error message if query failed."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert response to dictionary."""
        return {
            "success": self.success,
            "view_type": self.view_type.name,
            "view": self.view.to_dict() if self.view else None,
            "rendered": self.rendered,
            "render_format": self.render_format.name if self.render_format else None,
            "query_time_ms": self.query_time_ms,
            "error": self.error,
        }
    
    def to_json(self) -> str:
        """Convert response to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


# =============================================================================
# DEBUGGER QUERY
# =============================================================================

@dataclass(frozen=True)
class DebuggerQuery:
    """
    Query parameters for debugger requests.
    """
    
    view_type: ViewType
    """Type of view to generate."""
    
    decision_id: str
    """Decision context."""
    
    entity_id: Optional[str] = None
    """Optional specific entity to focus on."""
    
    time_range: Optional[Tuple[str, str]] = None
    """Optional time range filter."""
    
    render_format: Optional[RenderFormat] = None
    """Optional format to pre-render to."""
    
    include_resolved: bool = True
    """Whether to include resolved conflicts."""
    
    max_results: int = 1000
    """Maximum results to return."""


# =============================================================================
# DEBUGGER API
# =============================================================================

class DebuggerAPI:
    """
    Main debugger API for accessing visualizations.
    
    This is a READ-ONLY interface. It consumes audit data
    and produces visualizations. It cannot mutate state.
    
    Example:
        >>> debugger = DebuggerAPI(audit_source)
        >>> response = debugger.query(DebuggerQuery(
        ...     view_type=ViewType.CONFLICT_GRAPH,
        ...     decision_id="decision-123",
        ... ))
        >>> if response.success:
        ...     print(response.rendered)
    """
    
    def __init__(self, audit_source: AuditSource):
        """
        Initialize the debugger API.
        
        Args:
            audit_source: Read-only source of audit data
        """
        self._audit_source = audit_source
        
        self._conflict_graph_builder = ConflictGraphBuilder(audit_source)
        self._policy_version_builder = PolicyVersionGraphBuilder(audit_source)
        self._deadlock_builder = DeadlockGraphBuilder(audit_source)
        self._timeline_builder = TimelineBuilder(audit_source)
        self._resolution_diff_builder = ResolutionDiffBuilder(audit_source)
        self._weight_inspector_builder = WeightInspectorBuilder(audit_source)
        self._learning_suggestion_builder = LearningSuggestionBuilder(audit_source)
    
    def query(self, query: DebuggerQuery) -> DebuggerResponse:
        """
        Execute a debugger query.
        
        Args:
            query: Query parameters
            
        Returns:
            DebuggerResponse with visualization or error
        """
        import time
        start_time = time.perf_counter()
        
        try:
            view = self._build_view(query)
            rendered = None
            
            if query.render_format:
                rendered = self._render_view(view, query.render_format)
            
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            
            return DebuggerResponse(
                success=True,
                view_type=query.view_type,
                view=view,
                rendered=rendered,
                render_format=query.render_format,
                query_time_ms=elapsed_ms,
                error=None,
            )
        
        except Exception as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            
            return DebuggerResponse(
                success=False,
                view_type=query.view_type,
                view=None,
                rendered=None,
                render_format=None,
                query_time_ms=elapsed_ms,
                error=str(e),
            )
    
    def _build_view(self, query: DebuggerQuery) -> Any:
        """Build the appropriate view for the query."""
        if query.view_type == ViewType.CONFLICT_GRAPH:
            return self._conflict_graph_builder.build(query.decision_id)
        
        elif query.view_type == ViewType.DECISION_TIMELINE:
            return self._timeline_builder.build(
                query.decision_id,
                query.time_range,
            )
        
        elif query.view_type == ViewType.WEIGHT_INSPECTOR:
            entity_ids = [query.entity_id] if query.entity_id else None
            return self._weight_inspector_builder.build(
                query.decision_id,
                entity_ids,
            )
        
        elif query.view_type == ViewType.DEADLOCK_PROOF:
            return self._deadlock_builder.build(query.decision_id)
        
        elif query.view_type == ViewType.RESOLUTION_DIFF:
            return self._resolution_diff_builder.build(
                query.decision_id,
                query.entity_id,
            )
        
        elif query.view_type == ViewType.LEARNING_SUGGESTION:
            return self._learning_suggestion_builder.build(
                query.decision_id,
                query.max_results,
            )
        
        elif query.view_type == ViewType.POLICY_VERSION_GRAPH:
            policy_id = query.entity_id or query.decision_id
            return self._policy_version_builder.build(policy_id)
        
        else:
            raise ValueError(f"Unknown view type: {query.view_type}")
    
    def _render_view(self, view: Any, format: RenderFormat) -> str:
        """Render a view to the specified format."""
        if format == RenderFormat.JSON:
            return view.to_json()
        
        if isinstance(view, ConflictGraphView):
            if format == RenderFormat.DOT:
                return GraphRenderer.to_dot(view)
            elif format == RenderFormat.MERMAID:
                return GraphRenderer.to_mermaid(view)
            elif format == RenderFormat.ASCII:
                return GraphRenderer.to_ascii(view)
            elif format == RenderFormat.MARKDOWN:
                return GraphRenderer.to_markdown(view)
        
        elif isinstance(view, DecisionTimelineView):
            if format == RenderFormat.ASCII:
                return TimelineRenderer.to_ascii(view)
            elif format == RenderFormat.MERMAID:
                return TimelineRenderer.to_mermaid(view)
            elif format == RenderFormat.MARKDOWN:
                return TimelineRenderer.to_markdown(view)
        
        elif isinstance(view, ResolutionDiffView):
            if format == RenderFormat.MARKDOWN:
                return DiffRenderer.render_resolution_diff(view, "markdown")
        
        return view.to_json()
    
    # =========================================================================
    # CONVENIENCE METHODS
    # =========================================================================
    
    def get_conflict_graph(
        self,
        decision_id: str,
        render_format: Optional[RenderFormat] = None,
    ) -> DebuggerResponse:
        """Get a conflict graph view."""
        return self.query(DebuggerQuery(
            view_type=ViewType.CONFLICT_GRAPH,
            decision_id=decision_id,
            render_format=render_format,
        ))
    
    def get_timeline(
        self,
        decision_id: str,
        time_range: Optional[Tuple[str, str]] = None,
        render_format: Optional[RenderFormat] = None,
    ) -> DebuggerResponse:
        """Get a decision timeline view."""
        return self.query(DebuggerQuery(
            view_type=ViewType.DECISION_TIMELINE,
            decision_id=decision_id,
            time_range=time_range,
            render_format=render_format,
        ))
    
    def get_weight_breakdown(
        self,
        decision_id: str,
        entity_id: Optional[str] = None,
    ) -> DebuggerResponse:
        """Get a weight inspector view."""
        return self.query(DebuggerQuery(
            view_type=ViewType.WEIGHT_INSPECTOR,
            decision_id=decision_id,
            entity_id=entity_id,
        ))
    
    def get_deadlock_proof(
        self,
        decision_id: str,
        render_format: Optional[RenderFormat] = None,
    ) -> DebuggerResponse:
        """Get a deadlock proof view."""
        return self.query(DebuggerQuery(
            view_type=ViewType.DEADLOCK_PROOF,
            decision_id=decision_id,
            render_format=render_format,
        ))
    
    def get_resolution_diff(
        self,
        conflict_id: str,
        resolution_id: Optional[str] = None,
    ) -> DebuggerResponse:
        """Get a resolution diff view."""
        return self.query(DebuggerQuery(
            view_type=ViewType.RESOLUTION_DIFF,
            decision_id=conflict_id,
            entity_id=resolution_id,
        ))
    
    def get_learning_suggestions(
        self,
        decision_id: str,
        max_suggestions: int = 20,
    ) -> DebuggerResponse:
        """Get learning suggestions (all blocked from auto-apply)."""
        return self.query(DebuggerQuery(
            view_type=ViewType.LEARNING_SUGGESTION,
            decision_id=decision_id,
            max_results=max_suggestions,
        ))
    
    def get_policy_versions(
        self,
        policy_id: str,
        render_format: Optional[RenderFormat] = None,
    ) -> DebuggerResponse:
        """Get a policy version graph."""
        return self.query(DebuggerQuery(
            view_type=ViewType.POLICY_VERSION_GRAPH,
            decision_id=policy_id,
            render_format=render_format,
        ))
    
    # =========================================================================
    # REPLAY SESSION
    # =========================================================================
    
    def create_replay_session(
        self,
        decision_id: str,
    ) -> Tuple[Optional[ReplaySession], Optional[str]]:
        """
        Create a replay session for time-travel debugging.
        
        Returns:
            Tuple of (session, error_message)
        """
        try:
            timeline_response = self.get_timeline(decision_id)
            
            if not timeline_response.success or not timeline_response.view:
                return None, timeline_response.error
            
            timeline = timeline_response.view
            if not isinstance(timeline, DecisionTimelineView):
                return None, "Unexpected view type"
            
            builder = ReplaySessionBuilder(timeline)
            session = builder.build_session()
            
            return session, None
        
        except Exception as e:
            return None, str(e)
    
    def replay_step_forward(
        self,
        decision_id: str,
        session: ReplaySession,
    ) -> Tuple[Optional[ReplaySession], Optional[str]]:
        """Step forward in a replay session."""
        try:
            timeline_response = self.get_timeline(decision_id)
            
            if not timeline_response.success or not timeline_response.view:
                return None, timeline_response.error
            
            timeline = timeline_response.view
            if not isinstance(timeline, DecisionTimelineView):
                return None, "Unexpected view type"
            
            builder = ReplaySessionBuilder(timeline)
            new_session = builder.step_forward(session)
            
            return new_session, None
        
        except Exception as e:
            return None, str(e)
    
    def replay_step_backward(
        self,
        decision_id: str,
        session: ReplaySession,
    ) -> Tuple[Optional[ReplaySession], Optional[str]]:
        """Step backward in a replay session."""
        try:
            timeline_response = self.get_timeline(decision_id)
            
            if not timeline_response.success or not timeline_response.view:
                return None, timeline_response.error
            
            timeline = timeline_response.view
            if not isinstance(timeline, DecisionTimelineView):
                return None, "Unexpected view type"
            
            builder = ReplaySessionBuilder(timeline)
            new_session = builder.step_backward(session)
            
            return new_session, None
        
        except Exception as e:
            return None, str(e)


# =============================================================================
# BATCH DEBUGGER
# =============================================================================

class BatchDebugger:
    """
    Batch debugger for generating full debug reports.
    
    Generates all views for a decision in one call.
    """
    
    def __init__(self, debugger: DebuggerAPI):
        self._debugger = debugger
    
    def generate_full_report(
        self,
        decision_id: str,
        render_format: RenderFormat = RenderFormat.MARKDOWN,
    ) -> Dict[str, Any]:
        """
        Generate a full debug report for a decision.
        
        Returns:
            Dictionary with all views and rendered outputs
        """
        report: Dict[str, Any] = {
            "decision_id": decision_id,
            "generated_at": datetime.now().isoformat(),
            "views": {},
            "errors": [],
        }
        
        view_types = [
            ViewType.CONFLICT_GRAPH,
            ViewType.DECISION_TIMELINE,
            ViewType.WEIGHT_INSPECTOR,
            ViewType.DEADLOCK_PROOF,
            ViewType.RESOLUTION_DIFF,
            ViewType.LEARNING_SUGGESTION,
        ]
        
        for view_type in view_types:
            response = self._debugger.query(DebuggerQuery(
                view_type=view_type,
                decision_id=decision_id,
                render_format=render_format,
            ))
            
            if response.success:
                report["views"][view_type.name] = {
                    "data": response.view.to_dict() if response.view else None,
                    "rendered": response.rendered,
                    "query_time_ms": response.query_time_ms,
                }
            else:
                report["errors"].append({
                    "view_type": view_type.name,
                    "error": response.error,
                })
        
        return report
    
    def generate_summary(self, decision_id: str) -> Dict[str, Any]:
        """
        Generate a summary of the decision state.
        
        Returns lightweight overview without full data.
        """
        summary: Dict[str, Any] = {
            "decision_id": decision_id,
            "generated_at": datetime.now().isoformat(),
            "stats": {},
        }
        
        conflict_response = self._debugger.get_conflict_graph(decision_id)
        if conflict_response.success and conflict_response.view:
            view = conflict_response.view
            if isinstance(view, ConflictGraphView):
                summary["stats"]["conflicts"] = {
                    "total": view.total_conflicts,
                    "active": view.active_conflicts,
                    "resolved": view.resolved_conflicts,
                    "has_cycles": view.has_cycles,
                }
        
        timeline_response = self._debugger.get_timeline(decision_id)
        if timeline_response.success and timeline_response.view:
            view = timeline_response.view
            if isinstance(view, DecisionTimelineView):
                summary["stats"]["timeline"] = {
                    "total_events": view.total_events,
                    "milestones": len(view.milestones),
                    "deadlocks": len(view.deadlock_markers),
                    "escalations": len(view.escalation_markers),
                    "resolutions": len(view.resolution_markers),
                }
        
        suggestions_response = self._debugger.get_learning_suggestions(decision_id)
        if suggestions_response.success and suggestions_response.view:
            view = suggestions_response.view
            if isinstance(view, LearningSuggestionView):
                summary["stats"]["learning"] = {
                    "suggestions": len(view.suggestions),
                    "all_blocked": all(s.auto_apply_blocked for s in view.suggestions),
                }
        
        return summary


# =============================================================================
# FACTORY FUNCTION
# =============================================================================

def create_debugger(
    audit_source: Optional[AuditSource] = None,
) -> DebuggerAPI:
    """
    Create a debugger instance.
    
    Args:
        audit_source: Optional audit source. If not provided,
                     a mock source is created for testing.
    
    Returns:
        Configured DebuggerAPI instance
    """
    if audit_source is None:
        audit_source = MockAuditSource()
    
    return DebuggerAPI(audit_source)


def create_batch_debugger(
    audit_source: Optional[AuditSource] = None,
) -> BatchDebugger:
    """
    Create a batch debugger instance.
    
    Args:
        audit_source: Optional audit source
    
    Returns:
        Configured BatchDebugger instance
    """
    debugger = create_debugger(audit_source)
    return BatchDebugger(debugger)
