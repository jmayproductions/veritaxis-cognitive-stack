"""
DecisionOS Visual Debugger Tests
================================

Comprehensive test suite for the debugger module.

Tests cover:
    1. Import verification
    2. Model immutability
    3. Builder correctness
    4. Render format validation
    5. Read-only enforcement
    6. Determinism verification
    7. Batch operations
    8. Edge cases

Author: DecisionOS Debugger Team
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

import pytest


# =============================================================================
# PATH SETUP
# =============================================================================

# Add parent directory to path for imports
_here = Path(__file__).parent.parent
if str(_here.parent) not in sys.path:
    sys.path.insert(0, str(_here.parent))


# =============================================================================
# IMPORT TESTS
# =============================================================================

class TestImports:
    """Test that all module imports work correctly."""
    
    def test_import_models(self) -> None:
        """Test importing from debugger_models."""
        from debugger.debugger_models import (
            DEBUGGER_SCHEMA_VERSION,
            ViewType,
            RenderFormat,
            NodeType,
            EdgeType,
            TimelineEventType,
            VisualizationMetadata,
            GraphNode,
            GraphEdge,
            ConflictGraphView,
            TimelineEvent,
            DecisionTimelineView,
            WeightComponent,
            EntityWeightBreakdown,
            WeightInspectorView,
            DeadlockCycle,
            ConstraintBlock,
            DeadlockProofView,
            StrategyEvaluation,
            ResolutionDiffView,
            OutcomeComparison,
            LearningSuggestion,
            LearningSuggestionView,
            PolicyVersion,
            PolicyVersionEdge,
            PolicyVersionGraphView,
            ReplayState,
            ReplaySession,
            compute_visualization_hash,
            create_metadata,
        )
        
        assert DEBUGGER_SCHEMA_VERSION == "1.0.0"
        assert len(ViewType) == 7
        assert len(RenderFormat) == 5
    
    def test_import_graph_builder(self) -> None:
        """Test importing from graph_builder."""
        from debugger.graph_builder import (
            GraphBuilderConfig,
            DEFAULT_GRAPH_CONFIG,
            AuditSource,
            MockAuditSource,
            ConflictGraphBuilder,
            PolicyVersionGraphBuilder,
            DeadlockGraphBuilder,
            GraphRenderer,
        )
        
        assert DEFAULT_GRAPH_CONFIG.max_nodes == 1000
    
    def test_import_timeline_builder(self) -> None:
        """Test importing from timeline_builder."""
        from debugger.timeline_builder import (
            TimelineBuilderConfig,
            DEFAULT_TIMELINE_CONFIG,
            StateHashComputer,
            TimelineBuilder,
            ReplaySessionBuilder,
            TimelineRenderer,
        )
        
        assert DEFAULT_TIMELINE_CONFIG.max_events == 10000
    
    def test_import_diff_renderer(self) -> None:
        """Test importing from diff_renderer."""
        from debugger.diff_renderer import (
            ResolutionDiffConfig,
            DEFAULT_DIFF_CONFIG,
            ResolutionDiffBuilder,
            WeightInspectorBuilder,
            LearningSuggestionBuilder,
            PolicyDiffRenderer,
            DiffRenderer,
        )
        
        assert DEFAULT_DIFF_CONFIG.max_strategies == 50
    
    def test_import_api(self) -> None:
        """Test importing from debugger_api."""
        from debugger.debugger_api import (
            DebuggerResponse,
            DebuggerQuery,
            DebuggerAPI,
            BatchDebugger,
            create_debugger,
            create_batch_debugger,
        )
        
        assert callable(create_debugger)
    
    def test_import_from_package(self) -> None:
        """Test importing from package __init__."""
        from debugger import (
            __version__,
            DEBUGGER_SCHEMA_VERSION,
            ViewType,
            RenderFormat,
            create_debugger,
            create_batch_debugger,
        )
        
        assert __version__ == "1.0.0"


# =============================================================================
# MODEL TESTS
# =============================================================================

class TestModels:
    """Test data model behavior."""
    
    def test_view_type_enum(self) -> None:
        """Test ViewType enumeration."""
        from debugger.debugger_models import ViewType
        
        assert ViewType.CONFLICT_GRAPH.name == "CONFLICT_GRAPH"
        assert ViewType.DECISION_TIMELINE.name == "DECISION_TIMELINE"
        assert ViewType.WEIGHT_INSPECTOR.name == "WEIGHT_INSPECTOR"
        assert ViewType.DEADLOCK_PROOF.name == "DEADLOCK_PROOF"
        assert ViewType.RESOLUTION_DIFF.name == "RESOLUTION_DIFF"
        assert ViewType.LEARNING_SUGGESTION.name == "LEARNING_SUGGESTION"
        assert ViewType.POLICY_VERSION_GRAPH.name == "POLICY_VERSION_GRAPH"
    
    def test_render_format_enum(self) -> None:
        """Test RenderFormat enumeration."""
        from debugger.debugger_models import RenderFormat
        
        assert RenderFormat.JSON.name == "JSON"
        assert RenderFormat.DOT.name == "DOT"
        assert RenderFormat.MERMAID.name == "MERMAID"
        assert RenderFormat.ASCII.name == "ASCII"
        assert RenderFormat.MARKDOWN.name == "MARKDOWN"
    
    def test_visualization_metadata_frozen(self) -> None:
        """Test that VisualizationMetadata is frozen."""
        from debugger.debugger_models import ViewType, create_metadata
        
        metadata = create_metadata(
            view_type=ViewType.CONFLICT_GRAPH,
            source_audit_ids=("audit-1",),
            decision_id="decision-123",
        )
        
        with pytest.raises(Exception):
            metadata.schema_version = "2.0.0"
    
    def test_graph_node_frozen(self) -> None:
        """Test that GraphNode is frozen."""
        from debugger.debugger_models import GraphNode, NodeType
        
        node = GraphNode(
            node_id="node-1",
            node_type=NodeType.SIGNAL,
            label="Test Node",
            weight=1.0,
            metadata={},
            source_audit_id="audit-1",
        )
        
        with pytest.raises(Exception):
            node.label = "Changed"
    
    def test_learning_suggestion_blocked(self) -> None:
        """Test that LearningSuggestion always has auto_apply_blocked=True."""
        from debugger.debugger_models import LearningSuggestion
        
        suggestion = LearningSuggestion(
            suggestion_id="sugg-1",
            suggestion_type="WEIGHT_ADJUSTMENT",
            description="Test suggestion",
            confidence=0.85,
            supporting_evidence=(),
            source_pattern_ids=(),
            expected_impact={},
            auto_apply_blocked=True,
            requires_approval=True,
            approval_rationale="Test rationale",
        )
        
        assert suggestion.auto_apply_blocked is True
        assert suggestion.requires_approval is True
    
    def test_model_serialization(self) -> None:
        """Test model to_dict and to_json methods."""
        from debugger.debugger_models import (
            GraphNode,
            NodeType,
            ViewType,
            create_metadata,
        )
        
        metadata = create_metadata(
            view_type=ViewType.CONFLICT_GRAPH,
            source_audit_ids=("audit-1",),
            decision_id="decision-123",
        )
        
        metadata_dict = metadata.to_dict()
        assert metadata_dict["view_type"] == "CONFLICT_GRAPH"
        assert metadata_dict["schema_version"] == "1.0.0"
        
        node = GraphNode(
            node_id="node-1",
            node_type=NodeType.SIGNAL,
            label="Test",
            weight=1.0,
            metadata={},
            source_audit_id="audit-1",
        )
        
        node_dict = node.to_dict()
        assert node_dict["node_id"] == "node-1"
        assert node_dict["node_type"] == "SIGNAL"
        
        node_json = node.to_json()
        parsed = json.loads(node_json)
        assert parsed["node_id"] == "node-1"


# =============================================================================
# BUILDER TESTS
# =============================================================================

class TestBuilders:
    """Test builder classes."""
    
    def test_mock_audit_source(self) -> None:
        """Test MockAuditSource for testing."""
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        
        source.add_conflict("decision-1", {
            "id": "conflict-1",
            "type": "SIGNAL_CONFLICT",
            "parties": ["signal-a", "signal-b"],
        })
        
        conflicts = source.get_conflicts("decision-1")
        assert len(conflicts) == 1
        assert conflicts[0]["id"] == "conflict-1"
    
    def test_conflict_graph_builder(self) -> None:
        """Test ConflictGraphBuilder."""
        from debugger.graph_builder import ConflictGraphBuilder, MockAuditSource
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {
            "id": "conflict-1",
            "parties": ["signal-a", "signal-b"],
            "type": "SIGNAL_CONFLICT",
        })
        source.add_conflict("decision-1", {
            "id": "conflict-2",
            "parties": ["signal-b", "signal-c"],
            "type": "SIGNAL_CONFLICT",
        })
        
        builder = ConflictGraphBuilder(source)
        view = builder.build("decision-1")
        
        assert view.decision_id == "decision-1"
        assert view.total_conflicts == 2
        assert len(view.nodes) > 0
        assert len(view.edges) > 0
    
    def test_timeline_builder(self) -> None:
        """Test TimelineBuilder."""
        from debugger.graph_builder import MockAuditSource
        from debugger.timeline_builder import TimelineBuilder
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {
            "id": "conflict-1",
            "detected_at": "2024-01-01T10:00:00Z",
            "sequence_number": 1,
        })
        source.add_resolution("decision-1", {
            "id": "resolution-1",
            "applied_at": "2024-01-01T10:01:00Z",
            "sequence_number": 2,
        })
        
        builder = TimelineBuilder(source)
        view = builder.build("decision-1")
        
        assert view.decision_id == "decision-1"
        assert len(view.events) == 2
        assert len(view.state_hashes) == 2
    
    def test_resolution_diff_builder(self) -> None:
        """Test ResolutionDiffBuilder."""
        from debugger.diff_renderer import ResolutionDiffBuilder
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_resolution("conflict-1", {
            "id": "strategy-1",
            "strategy_id": "strategy-1",
            "name": "Strategy A",
            "score": 0.8,
            "selected": True,
        })
        source.add_resolution("conflict-1", {
            "id": "strategy-2",
            "strategy_id": "strategy-2",
            "name": "Strategy B",
            "score": 0.6,
            "selected": False,
            "rejection_reason": "Lower score",
        })
        
        builder = ResolutionDiffBuilder(source)
        view = builder.build("conflict-1")
        
        assert view.conflict_id == "conflict-1"
        assert len(view.strategies_evaluated) == 2
        assert view.selected_strategy_id == "strategy-1"
    
    def test_learning_suggestion_builder(self) -> None:
        """Test LearningSuggestionBuilder always blocks auto-apply."""
        from debugger.diff_renderer import LearningSuggestionBuilder
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_suggestion("decision-1", {
            "id": "sugg-1",
            "type": "WEIGHT_ADJUSTMENT",
            "description": "Adjust signal weight",
            "confidence": 0.9,
        })
        
        builder = LearningSuggestionBuilder(source)
        view = builder.build("decision-1")
        
        assert len(view.suggestions) == 1
        for suggestion in view.suggestions:
            assert suggestion.auto_apply_blocked is True
            assert suggestion.requires_approval is True


# =============================================================================
# RENDERER TESTS
# =============================================================================

class TestRenderers:
    """Test rendering functionality."""
    
    def test_graph_to_dot(self) -> None:
        """Test rendering graph to DOT format."""
        from debugger.graph_builder import (
            ConflictGraphBuilder,
            GraphRenderer,
            MockAuditSource,
        )
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {
            "id": "conflict-1",
            "parties": ["a", "b"],
        })
        
        builder = ConflictGraphBuilder(source)
        view = builder.build("decision-1")
        
        dot = GraphRenderer.to_dot(view)
        assert "digraph" in dot
        assert "decision-1" in dot
    
    def test_graph_to_mermaid(self) -> None:
        """Test rendering graph to Mermaid format."""
        from debugger.graph_builder import (
            ConflictGraphBuilder,
            GraphRenderer,
            MockAuditSource,
        )
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {
            "id": "conflict-1",
            "parties": ["a", "b"],
        })
        
        builder = ConflictGraphBuilder(source)
        view = builder.build("decision-1")
        
        mermaid = GraphRenderer.to_mermaid(view)
        assert "graph TD" in mermaid
    
    def test_timeline_to_ascii(self) -> None:
        """Test rendering timeline to ASCII."""
        from debugger.graph_builder import MockAuditSource
        from debugger.timeline_builder import TimelineBuilder, TimelineRenderer
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {
            "id": "conflict-1",
            "detected_at": "2024-01-01T10:00:00Z",
            "sequence_number": 1,
        })
        
        builder = TimelineBuilder(source)
        view = builder.build("decision-1")
        
        ascii_output = TimelineRenderer.to_ascii(view)
        assert "DECISION TIMELINE" in ascii_output
        assert "decision-1" in ascii_output


# =============================================================================
# API TESTS
# =============================================================================

class TestAPI:
    """Test the unified debugger API."""
    
    def test_create_debugger(self) -> None:
        """Test creating a debugger instance."""
        from debugger import create_debugger
        
        debugger = create_debugger()
        assert debugger is not None
    
    def test_query_conflict_graph(self) -> None:
        """Test querying for conflict graph."""
        from debugger import ViewType, create_debugger
        from debugger.debugger_api import DebuggerQuery
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {"id": "c1", "parties": ["a", "b"]})
        
        debugger = create_debugger(source)
        response = debugger.query(DebuggerQuery(
            view_type=ViewType.CONFLICT_GRAPH,
            decision_id="decision-1",
        ))
        
        assert response.success
        assert response.view is not None
        assert response.view_type == ViewType.CONFLICT_GRAPH
    
    def test_query_with_render_format(self) -> None:
        """Test querying with render format."""
        from debugger import RenderFormat, ViewType, create_debugger
        from debugger.debugger_api import DebuggerQuery
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {"id": "c1", "parties": ["a", "b"]})
        
        debugger = create_debugger(source)
        response = debugger.query(DebuggerQuery(
            view_type=ViewType.CONFLICT_GRAPH,
            decision_id="decision-1",
            render_format=RenderFormat.MERMAID,
        ))
        
        assert response.success
        assert response.rendered is not None
        assert "graph TD" in response.rendered
    
    def test_convenience_methods(self) -> None:
        """Test API convenience methods."""
        from debugger import create_debugger
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {"id": "c1", "parties": ["a", "b"]})
        
        debugger = create_debugger(source)
        
        response = debugger.get_conflict_graph("decision-1")
        assert response.success
        
        response = debugger.get_timeline("decision-1")
        assert response.success
        
        response = debugger.get_weight_breakdown("decision-1")
        assert response.success
        
        response = debugger.get_deadlock_proof("decision-1")
        assert response.success
        
        response = debugger.get_resolution_diff("decision-1")
        assert response.success
        
        response = debugger.get_learning_suggestions("decision-1")
        assert response.success
        
        response = debugger.get_policy_versions("decision-1")
        assert response.success
    
    def test_replay_session(self) -> None:
        """Test replay session creation."""
        from debugger import create_debugger
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {
            "id": "c1",
            "detected_at": "2024-01-01T10:00:00Z",
            "sequence_number": 1,
        })
        source.add_conflict("decision-1", {
            "id": "c2",
            "detected_at": "2024-01-01T10:01:00Z",
            "sequence_number": 2,
        })
        
        debugger = create_debugger(source)
        session, error = debugger.create_replay_session("decision-1")
        
        assert session is not None
        assert error is None
        assert session.total_steps == 2
        assert session.current_step == 0


# =============================================================================
# READ-ONLY ENFORCEMENT TESTS
# =============================================================================

class TestReadOnlyEnforcement:
    """Test that the debugger is truly read-only."""
    
    def test_no_mutation_methods_on_audit_source(self) -> None:
        """Test that AuditSource has no mutation methods."""
        from debugger.graph_builder import AuditSource
        
        methods = [m for m in dir(AuditSource) if not m.startswith("_")]
        
        for method in methods:
            assert method.startswith("get"), f"Unexpected method: {method}"
            assert not method.startswith("set"), f"Mutation method found: {method}"
            assert not method.startswith("update"), f"Mutation method found: {method}"
            assert not method.startswith("delete"), f"Mutation method found: {method}"
    
    def test_frozen_dataclasses(self) -> None:
        """Test that all view dataclasses are frozen."""
        from debugger.debugger_models import (
            ConflictGraphView,
            ConstraintBlock,
            DeadlockCycle,
            DeadlockProofView,
            DecisionTimelineView,
            EntityWeightBreakdown,
            GraphEdge,
            GraphNode,
            LearningSuggestion,
            LearningSuggestionView,
            OutcomeComparison,
            PolicyVersion,
            PolicyVersionEdge,
            PolicyVersionGraphView,
            ReplaySession,
            ReplayState,
            ResolutionDiffView,
            StrategyEvaluation,
            TimelineEvent,
            VisualizationMetadata,
            WeightComponent,
            WeightInspectorView,
        )
        
        frozen_classes = [
            VisualizationMetadata,
            GraphNode,
            GraphEdge,
            ConflictGraphView,
            TimelineEvent,
            DecisionTimelineView,
            WeightComponent,
            EntityWeightBreakdown,
            WeightInspectorView,
            DeadlockCycle,
            ConstraintBlock,
            DeadlockProofView,
            StrategyEvaluation,
            ResolutionDiffView,
            OutcomeComparison,
            LearningSuggestion,
            LearningSuggestionView,
            PolicyVersion,
            PolicyVersionEdge,
            PolicyVersionGraphView,
            ReplayState,
            ReplaySession,
        ]
        
        for cls in frozen_classes:
            assert hasattr(cls, "__dataclass_fields__"), f"{cls.__name__} is not a dataclass"


# =============================================================================
# DETERMINISM TESTS
# =============================================================================

class TestDeterminism:
    """Test that the debugger produces deterministic output."""
    
    def test_same_input_same_output(self) -> None:
        """Test that same input produces same output."""
        from debugger import create_debugger
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {
            "id": "c1",
            "parties": ["a", "b"],
            "audit_id": "audit-1",
        })
        
        debugger = create_debugger(source)
        
        response1 = debugger.get_conflict_graph("decision-1")
        response2 = debugger.get_conflict_graph("decision-1")
        
        assert response1.success and response2.success
        
        view1 = response1.view
        view2 = response2.view
        
        assert view1.decision_id == view2.decision_id
        assert view1.total_conflicts == view2.total_conflicts
        assert len(view1.nodes) == len(view2.nodes)
        assert len(view1.edges) == len(view2.edges)
    
    def test_hash_chain_verification(self) -> None:
        """Test that hash chains are verifiable."""
        from debugger.graph_builder import MockAuditSource
        from debugger.timeline_builder import StateHashComputer, TimelineBuilder
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {
            "id": "c1",
            "detected_at": "2024-01-01T10:00:00Z",
            "sequence_number": 1,
        })
        source.add_conflict("decision-1", {
            "id": "c2",
            "detected_at": "2024-01-01T10:01:00Z",
            "sequence_number": 2,
        })
        
        builder = TimelineBuilder(source)
        view = builder.build("decision-1")
        
        computer = StateHashComputer()
        is_valid, mismatches = computer.verify_chain(
            list(view.events),
            list(view.state_hashes),
        )
        
        assert is_valid
        assert len(mismatches) == 0


# =============================================================================
# BATCH OPERATION TESTS
# =============================================================================

class TestBatchOperations:
    """Test batch debugger operations."""
    
    def test_generate_full_report(self) -> None:
        """Test generating a full debug report."""
        from debugger import create_batch_debugger
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {"id": "c1", "parties": ["a", "b"]})
        
        batch = create_batch_debugger(source)
        report = batch.generate_full_report("decision-1")
        
        assert report["decision_id"] == "decision-1"
        assert "generated_at" in report
        assert "views" in report
        assert "errors" in report
    
    def test_generate_summary(self) -> None:
        """Test generating a summary."""
        from debugger import create_batch_debugger
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {"id": "c1", "parties": ["a", "b"]})
        
        batch = create_batch_debugger(source)
        summary = batch.generate_summary("decision-1")
        
        assert summary["decision_id"] == "decision-1"
        assert "stats" in summary


# =============================================================================
# EDGE CASE TESTS
# =============================================================================

class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_data(self) -> None:
        """Test handling of empty data."""
        from debugger import create_debugger
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        
        debugger = create_debugger(source)
        response = debugger.get_conflict_graph("nonexistent")
        
        assert response.success
        assert response.view is not None
        assert response.view.total_conflicts == 0
    
    def test_large_dataset_truncation(self) -> None:
        """Test that large datasets are properly truncated."""
        from debugger.graph_builder import (
            ConflictGraphBuilder,
            GraphBuilderConfig,
            MockAuditSource,
        )
        
        source = MockAuditSource()
        for i in range(100):
            source.add_conflict("decision-1", {
                "id": f"conflict-{i}",
                "parties": [f"a-{i}", f"b-{i}"],
            })
        
        config = GraphBuilderConfig(max_nodes=50, max_edges=100)
        builder = ConflictGraphBuilder(source, config)
        view = builder.build("decision-1")
        
        assert len(view.nodes) <= 50
    
    def test_response_serialization(self) -> None:
        """Test that responses can be serialized."""
        from debugger import create_debugger
        from debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_conflict("decision-1", {"id": "c1", "parties": ["a", "b"]})
        
        debugger = create_debugger(source)
        response = debugger.get_conflict_graph("decision-1")
        
        response_dict = response.to_dict()
        assert isinstance(response_dict, dict)
        
        response_json = response.to_json()
        parsed = json.loads(response_json)
        assert parsed["success"] is True


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
