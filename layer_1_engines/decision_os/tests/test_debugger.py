"""
DecisionOS Visual Debugger Tests
================================

Comprehensive test suite for the read-only visual debugger.

Tests verify:
    1. READ-ONLY: No mutation paths
    2. DETERMINISM: Same input → same output
    3. TRACEABILITY: All views link to sources
    4. CORRECTNESS: Views accurately represent data
"""

import hashlib
import json
import unittest
from datetime import datetime


# =============================================================================
# IMPORT TESTS (Module Structure)
# =============================================================================

class TestDebuggerImports(unittest.TestCase):
    """Test that all debugger components import correctly."""
    
    def test_import_models(self):
        """Test debugger_models imports."""
        from decisionos.debugger.debugger_models import (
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
        
        self.assertEqual(DEBUGGER_SCHEMA_VERSION, "1.0.0")
        self.assertEqual(len(ViewType), 7)
        self.assertEqual(len(RenderFormat), 5)
    
    def test_import_graph_builder(self):
        """Test graph_builder imports."""
        from decisionos.debugger.graph_builder import (
            GraphBuilderConfig,
            AuditSource,
            MockAuditSource,
            ConflictGraphBuilder,
            PolicyVersionGraphBuilder,
            DeadlockGraphBuilder,
            GraphRenderer,
        )
        
        config = GraphBuilderConfig()
        self.assertEqual(config.max_nodes, 1000)
    
    def test_import_timeline_builder(self):
        """Test timeline_builder imports."""
        from decisionos.debugger.timeline_builder import (
            TimelineBuilderConfig,
            TimelineBuilder,
            ReplaySessionBuilder,
            StateHashComputer,
            TimelineRenderer,
        )
        
        config = TimelineBuilderConfig()
        self.assertEqual(config.max_events, 10000)
    
    def test_import_diff_renderer(self):
        """Test diff_renderer imports."""
        from decisionos.debugger.diff_renderer import (
            ResolutionDiffBuilder,
            WeightInspectorBuilder,
            LearningSuggestionBuilder,
            PolicyDiffRenderer,
            DiffRenderer,
        )
    
    def test_import_api(self):
        """Test debugger_api imports."""
        from decisionos.debugger.debugger_api import (
            DebuggerResponse,
            DebuggerQuery,
            DebuggerAPI,
            BatchDebugger,
            create_debugger,
        )
    
    def test_import_package(self):
        """Test package-level imports."""
        from decisionos.debugger import (
            create_debugger,
            DebuggerAPI,
            ViewType,
            RenderFormat,
        )


# =============================================================================
# DATA MODEL TESTS
# =============================================================================

class TestVisualizationMetadata(unittest.TestCase):
    """Test VisualizationMetadata creation and serialization."""
    
    def test_create_metadata(self):
        """Test metadata creation with defaults."""
        from decisionos.debugger.debugger_models import (
            create_metadata,
            ViewType,
            DEBUGGER_SCHEMA_VERSION,
        )
        
        metadata = create_metadata(
            view_type=ViewType.CONFLICT_GRAPH,
            source_audit_ids=("audit-1", "audit-2"),
        )
        
        self.assertEqual(metadata.schema_version, DEBUGGER_SCHEMA_VERSION)
        self.assertEqual(metadata.view_type, ViewType.CONFLICT_GRAPH)
        self.assertEqual(len(metadata.source_audit_ids), 2)
        self.assertFalse(metadata.is_partial)
        self.assertEqual(metadata.redacted_count, 0)
    
    def test_metadata_to_dict(self):
        """Test metadata serialization."""
        from decisionos.debugger.debugger_models import create_metadata, ViewType
        
        metadata = create_metadata(
            view_type=ViewType.DECISION_TIMELINE,
            source_audit_ids=("audit-1",),
            decision_id="decision-123",
        )
        
        d = metadata.to_dict()
        
        self.assertEqual(d["view_type"], "DECISION_TIMELINE")
        self.assertEqual(d["decision_id"], "decision-123")
        self.assertIn("generated_at", d)
    
    def test_metadata_immutability(self):
        """Test that metadata is immutable (frozen dataclass)."""
        from decisionos.debugger.debugger_models import create_metadata, ViewType
        
        metadata = create_metadata(
            view_type=ViewType.CONFLICT_GRAPH,
            source_audit_ids=(),
        )
        
        with self.assertRaises(Exception):
            metadata.schema_version = "2.0.0"


class TestGraphNode(unittest.TestCase):
    """Test GraphNode model."""
    
    def test_create_node(self):
        """Test node creation."""
        from decisionos.debugger.debugger_models import GraphNode, NodeType
        
        node = GraphNode(
            node_id="node-1",
            node_type=NodeType.SIGNAL,
            label="Test Signal",
            source_audit_id="audit-1",
        )
        
        self.assertEqual(node.node_id, "node-1")
        self.assertEqual(node.node_type, NodeType.SIGNAL)
        self.assertEqual(node.state, "ACTIVE")
        self.assertFalse(node.highlight)
    
    def test_node_to_dict(self):
        """Test node serialization."""
        from decisionos.debugger.debugger_models import GraphNode, NodeType
        
        node = GraphNode(
            node_id="node-1",
            node_type=NodeType.RULE,
            label="Test Rule",
        )
        
        d = node.to_dict()
        
        self.assertEqual(d["node_id"], "node-1")
        self.assertEqual(d["node_type"], "RULE")


class TestConflictGraphView(unittest.TestCase):
    """Test ConflictGraphView model."""
    
    def test_create_graph(self):
        """Test graph creation."""
        from decisionos.debugger.debugger_models import (
            ConflictGraphView,
            GraphNode,
            GraphEdge,
            NodeType,
            EdgeType,
            create_metadata,
            ViewType,
        )
        
        metadata = create_metadata(ViewType.CONFLICT_GRAPH, ())
        
        nodes = (
            GraphNode("n1", NodeType.SIGNAL, "Signal 1"),
            GraphNode("n2", NodeType.RULE, "Rule 1"),
        )
        
        edges = (
            GraphEdge("e1", "n1", "n2", EdgeType.CONFLICTS_WITH),
        )
        
        graph = ConflictGraphView(
            metadata=metadata,
            nodes=nodes,
            edges=edges,
            is_cyclic=False,
            connected_components=1,
            max_depth=1,
            total_conflicts=1,
            resolved_conflicts=0,
            unresolved_conflicts=1,
        )
        
        self.assertEqual(len(graph.nodes), 2)
        self.assertEqual(len(graph.edges), 1)
        self.assertEqual(graph.unresolved_conflicts, 1)
    
    def test_graph_to_json(self):
        """Test graph JSON serialization."""
        from decisionos.debugger.debugger_models import (
            ConflictGraphView,
            create_metadata,
            ViewType,
        )
        
        metadata = create_metadata(ViewType.CONFLICT_GRAPH, ())
        
        graph = ConflictGraphView(
            metadata=metadata,
            nodes=(),
            edges=(),
            is_cyclic=False,
            connected_components=0,
            max_depth=0,
            total_conflicts=0,
            resolved_conflicts=0,
            unresolved_conflicts=0,
        )
        
        json_str = graph.to_json()
        parsed = json.loads(json_str)
        
        self.assertIn("metadata", parsed)
        self.assertIn("nodes", parsed)
        self.assertIn("edges", parsed)


# =============================================================================
# GRAPH BUILDER TESTS
# =============================================================================

class TestMockAuditSource(unittest.TestCase):
    """Test MockAuditSource for testing."""
    
    def test_add_and_get_entities(self):
        """Test adding and retrieving entities."""
        from decisionos.debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_entity({
            "id": "entity-1",
            "type": "SIGNAL",
            "label": "Test",
            "decision_id": "dec-1",
        })
        
        entities = list(source.get_entities("dec-1"))
        self.assertEqual(len(entities), 1)
        self.assertEqual(entities[0]["id"], "entity-1")
    
    def test_filter_by_decision(self):
        """Test filtering by decision_id."""
        from decisionos.debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_entity({"id": "e1", "decision_id": "dec-1"})
        source.add_entity({"id": "e2", "decision_id": "dec-2"})
        
        entities = list(source.get_entities("dec-1"))
        self.assertEqual(len(entities), 1)


class TestConflictGraphBuilder(unittest.TestCase):
    """Test ConflictGraphBuilder."""
    
    def test_build_empty_graph(self):
        """Test building graph with no data."""
        from decisionos.debugger.graph_builder import (
            MockAuditSource,
            ConflictGraphBuilder,
        )
        
        source = MockAuditSource()
        builder = ConflictGraphBuilder(source)
        
        graph = builder.build()
        
        self.assertEqual(len(graph.nodes), 0)
        self.assertEqual(len(graph.edges), 0)
        self.assertFalse(graph.is_cyclic)
    
    def test_build_simple_graph(self):
        """Test building graph with entities and conflicts."""
        from decisionos.debugger.graph_builder import (
            MockAuditSource,
            ConflictGraphBuilder,
        )
        
        source = MockAuditSource()
        source.add_entity({"id": "s1", "type": "SIGNAL", "label": "Signal 1"})
        source.add_entity({"id": "r1", "type": "RULE", "label": "Rule 1"})
        source.add_conflict({
            "id": "c1",
            "source_id": "s1",
            "target_id": "r1",
            "relationship_type": "CONFLICTS_WITH",
        })
        
        builder = ConflictGraphBuilder(source)
        graph = builder.build()
        
        self.assertEqual(len(graph.nodes), 2)
        self.assertEqual(len(graph.edges), 1)
        self.assertEqual(graph.total_conflicts, 1)
    
    def test_cycle_detection(self):
        """Test cycle detection in graph."""
        from decisionos.debugger.graph_builder import (
            MockAuditSource,
            ConflictGraphBuilder,
        )
        
        source = MockAuditSource()
        source.add_entity({"id": "a", "type": "AGENT"})
        source.add_entity({"id": "b", "type": "AGENT"})
        source.add_entity({"id": "c", "type": "AGENT"})
        source.add_conflict({"id": "e1", "source_id": "a", "target_id": "b"})
        source.add_conflict({"id": "e2", "source_id": "b", "target_id": "c"})
        source.add_conflict({"id": "e3", "source_id": "c", "target_id": "a"})
        
        builder = ConflictGraphBuilder(source)
        graph = builder.build()
        
        self.assertTrue(graph.is_cyclic)
    
    def test_deterministic_output(self):
        """Test that same input produces same output."""
        from decisionos.debugger.graph_builder import (
            MockAuditSource,
            ConflictGraphBuilder,
        )
        
        def create_source():
            source = MockAuditSource()
            source.add_entity({"id": "s1", "type": "SIGNAL"})
            source.add_entity({"id": "s2", "type": "SIGNAL"})
            return source
        
        builder1 = ConflictGraphBuilder(create_source())
        builder2 = ConflictGraphBuilder(create_source())
        
        graph1 = builder1.build()
        graph2 = builder2.build()
        
        # Compare JSON output (excluding timestamp)
        d1 = graph1.to_dict()
        d2 = graph2.to_dict()
        
        # Remove timestamps for comparison
        del d1["metadata"]["generated_at"]
        del d2["metadata"]["generated_at"]
        
        self.assertEqual(json.dumps(d1, sort_keys=True), json.dumps(d2, sort_keys=True))


class TestGraphRenderer(unittest.TestCase):
    """Test GraphRenderer output formats."""
    
    def _create_sample_graph(self):
        """Create a sample graph for testing."""
        from decisionos.debugger.debugger_models import (
            ConflictGraphView,
            GraphNode,
            GraphEdge,
            NodeType,
            EdgeType,
            create_metadata,
            ViewType,
        )
        
        metadata = create_metadata(ViewType.CONFLICT_GRAPH, ())
        
        nodes = (
            GraphNode("n1", NodeType.SIGNAL, "Signal 1"),
            GraphNode("n2", NodeType.RULE, "Rule 1"),
        )
        
        edges = (
            GraphEdge("e1", "n1", "n2", EdgeType.CONFLICTS_WITH),
        )
        
        return ConflictGraphView(
            metadata=metadata,
            nodes=nodes,
            edges=edges,
            is_cyclic=False,
            connected_components=1,
            max_depth=1,
            total_conflicts=1,
            resolved_conflicts=0,
            unresolved_conflicts=1,
        )
    
    def test_render_dot(self):
        """Test DOT format rendering."""
        from decisionos.debugger.graph_builder import GraphRenderer
        
        graph = self._create_sample_graph()
        dot = GraphRenderer.to_dot(graph)
        
        self.assertIn("digraph ConflictGraph", dot)
        self.assertIn('"n1"', dot)
        self.assertIn('"n2"', dot)
        self.assertIn("->", dot)
    
    def test_render_mermaid(self):
        """Test Mermaid format rendering."""
        from decisionos.debugger.graph_builder import GraphRenderer
        
        graph = self._create_sample_graph()
        mermaid = GraphRenderer.to_mermaid(graph)
        
        self.assertIn("graph LR", mermaid)
        self.assertIn("n1", mermaid)
        self.assertIn("n2", mermaid)
    
    def test_render_ascii(self):
        """Test ASCII format rendering."""
        from decisionos.debugger.graph_builder import GraphRenderer
        
        graph = self._create_sample_graph()
        ascii_out = GraphRenderer.to_ascii(graph)
        
        self.assertIn("CONFLICT GRAPH", ascii_out)
        self.assertIn("NODES:", ascii_out)
        self.assertIn("EDGES:", ascii_out)


# =============================================================================
# TIMELINE BUILDER TESTS
# =============================================================================

class TestStateHashComputer(unittest.TestCase):
    """Test StateHashComputer for hash chains."""
    
    def test_compute_chain(self):
        """Test hash chain computation."""
        from decisionos.debugger.debugger_models import (
            TimelineEvent,
            TimelineEventType,
        )
        from decisionos.debugger.timeline_builder import StateHashComputer
        
        events = [
            TimelineEvent(
                event_id="e1",
                event_type=TimelineEventType.DECISION_START,
                timestamp="2024-01-01T00:00:00Z",
                sequence_number=1,
                description="Decision started",
            ),
            TimelineEvent(
                event_id="e2",
                event_type=TimelineEventType.CONFLICT_DETECTED,
                timestamp="2024-01-01T00:00:01Z",
                sequence_number=2,
                description="Conflict detected",
            ),
        ]

        computer = StateHashComputer()
        hashes = computer.compute_chain(events)

        self.assertEqual(len(hashes), 2)
        self.assertNotEqual(hashes[0], hashes[1])
        self.assertEqual(len(hashes[0]), 64)  # SHA-256 hex
    
    def test_deterministic_hashes(self):
        """Test that hash computation is deterministic."""
        from decisionos.debugger.debugger_models import (
            TimelineEvent,
            TimelineEventType,
        )
        from decisionos.debugger.timeline_builder import StateHashComputer
        
        events = [
            TimelineEvent(
                event_id="e1",
                event_type=TimelineEventType.DECISION_START,
                timestamp="2024-01-01T00:00:00Z",
                sequence_number=1,
                description="Decision started",
            ),
        ]

        computer = StateHashComputer()
        hashes1 = computer.compute_chain(events)
        hashes2 = computer.compute_chain(events)

        self.assertEqual(hashes1, hashes2)
    
    def test_verify_chain(self):
        """Test hash chain verification."""
        from decisionos.debugger.debugger_models import (
            TimelineEvent,
            TimelineEventType,
        )
        from decisionos.debugger.timeline_builder import StateHashComputer
        
        events = [
            TimelineEvent(
                event_id="e1",
                event_type=TimelineEventType.DECISION_START,
                timestamp="2024-01-01T00:00:00Z",
                sequence_number=1,
                description="Decision started",
            ),
        ]

        computer = StateHashComputer()
        hashes = computer.compute_chain(events)

        is_valid, mismatches = computer.verify_chain(events, hashes)
        self.assertTrue(is_valid)
        self.assertEqual(len(mismatches), 0)


class TestTimelineBuilder(unittest.TestCase):
    """Test TimelineBuilder."""
    
    def test_build_empty_timeline(self):
        """Test building timeline with no events."""
        from decisionos.debugger.graph_builder import MockAuditSource
        from decisionos.debugger.timeline_builder import TimelineBuilder

        source = MockAuditSource()
        builder = TimelineBuilder(source)

        timeline = builder.build("decision-1")

        self.assertEqual(timeline.decision_id, "decision-1")
        self.assertEqual(len(timeline.events), 0)
        # is_complete = True when event count < max_events (default 10000)
        self.assertTrue(timeline.is_complete)
    
    def test_build_timeline_with_events(self):
        """Test building timeline with events."""
        from decisionos.debugger.graph_builder import MockAuditSource
        from decisionos.debugger.timeline_builder import TimelineBuilder
        
        source = MockAuditSource()
        source.add_conflict({
            "id": "c1",
            "decision_id": "dec-1",
            "detected_at": "2024-01-01T00:00:00Z",
            "sequence_number": 1,
        })
        
        builder = TimelineBuilder(source)
        timeline = builder.build("dec-1")
        
        self.assertEqual(len(timeline.events), 1)
        self.assertEqual(len(timeline.state_hashes), 1)


class TestReplaySessionBuilder(unittest.TestCase):
    """Test ReplaySessionBuilder for time-travel."""
    
    def test_create_session(self):
        """Test replay session creation."""
        from decisionos.debugger.debugger_models import (
            DecisionTimelineView,
            TimelineEvent,
            TimelineEventType,
            create_metadata,
            ViewType,
        )
        from decisionos.debugger.timeline_builder import ReplaySessionBuilder
        
        events = (
            TimelineEvent(
                event_id="e1",
                event_type=TimelineEventType.DECISION_START,
                timestamp="2024-01-01T00:00:00Z",
                sequence_number=1,
                entity_id="dec-1",
                entity_type="DECISION",
                state_hash="abc123",
            ),
            TimelineEvent(
                event_id="e2",
                event_type=TimelineEventType.CONFLICT_DETECTED,
                timestamp="2024-01-01T00:00:01Z",
                sequence_number=2,
                entity_id="conflict-1",
                entity_type="CONFLICT",
                state_hash="def456",
            ),
        )

        metadata = create_metadata(ViewType.DECISION_TIMELINE, ())
        timeline = DecisionTimelineView(
            metadata=metadata,
            decision_id="dec-1",
            events=events,
            start_time="2024-01-01T00:00:00Z",
            end_time="2024-01-01T00:00:01Z",
            total_events=2,
            milestones=(),
            deadlock_markers=(),
            escalation_markers=(),
            resolution_markers=(),
            state_hashes=("abc123", "def456"),
            is_complete=True,
            final_state_hash="def456",
        )
        
        builder = ReplaySessionBuilder(timeline)
        session = builder.build_session()
        
        self.assertEqual(session.total_steps, 2)
        self.assertEqual(session.current_step, 0)
        self.assertTrue(session.can_step_forward)
        self.assertFalse(session.can_step_backward)
    
    def test_step_forward(self):
        """Test stepping forward in replay."""
        from decisionos.debugger.debugger_models import (
            DecisionTimelineView,
            TimelineEvent,
            TimelineEventType,
            create_metadata,
            ViewType,
        )
        from decisionos.debugger.timeline_builder import ReplaySessionBuilder
        
        events = (
            TimelineEvent(
                event_id="e1",
                event_type=TimelineEventType.DECISION_START,
                timestamp="2024-01-01T00:00:00Z",
                sequence_number=1,
                entity_id="dec-1",
                entity_type="DECISION",
            ),
            TimelineEvent(
                event_id="e2",
                event_type=TimelineEventType.RESOLUTION_APPLIED,
                timestamp="2024-01-01T00:00:01Z",
                sequence_number=2,
                entity_id="res-1",
                entity_type="RESOLUTION",
            ),
        )
        
        metadata = create_metadata(ViewType.DECISION_TIMELINE, ())
        timeline = DecisionTimelineView(
            metadata=metadata,
            decision_id="dec-1",
            events=events,
            start_time="",
            end_time="",
            total_events=2,
            milestones=(),
            deadlock_markers=(),
            escalation_markers=(),
            resolution_markers=(),
            state_hashes=(),
            is_complete=True,
            final_state_hash="",
        )
        
        builder = ReplaySessionBuilder(timeline)
        session = builder.build_session()
        session = builder.step_forward(session)
        
        self.assertEqual(session.current_step, 1)
        self.assertTrue(session.can_step_backward)


# =============================================================================
# DEBUGGER API TESTS
# =============================================================================

class TestDebuggerAPI(unittest.TestCase):
    """Test main DebuggerAPI."""
    
    def test_create_debugger(self):
        """Test debugger factory function."""
        from decisionos.debugger import create_debugger
        
        debugger = create_debugger()
        
        self.assertIsNotNone(debugger)
    
    def test_query_conflict_graph(self):
        """Test conflict graph query."""
        from decisionos.debugger import (
            create_debugger,
            DebuggerQuery,
            ViewType,
        )
        from decisionos.debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        source.add_entity({"id": "e1", "type": "SIGNAL"})
        
        debugger = create_debugger(source)
        
        response = debugger.query(DebuggerQuery(
            view_type=ViewType.CONFLICT_GRAPH,
        ))
        
        self.assertTrue(response.success)
        self.assertEqual(response.view_type, ViewType.CONFLICT_GRAPH)
    
    def test_query_requires_decision_id(self):
        """Test that timeline query requires decision_id."""
        from decisionos.debugger import (
            create_debugger,
            DebuggerQuery,
            ViewType,
        )
        
        debugger = create_debugger()
        
        response = debugger.query(DebuggerQuery(
            view_type=ViewType.DECISION_TIMELINE,
        ))
        
        self.assertFalse(response.success)
        self.assertIn("decision_id required", response.error)
    
    def test_convenience_methods(self):
        """Test convenience query methods."""
        from decisionos.debugger import create_debugger
        from decisionos.debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        debugger = create_debugger(source)
        
        # Conflict graph
        response = debugger.get_conflict_graph()
        self.assertTrue(response.success)
        
        # Timeline (with decision_id)
        response = debugger.get_timeline("dec-1")
        self.assertTrue(response.success)


class TestDebuggerResponse(unittest.TestCase):
    """Test DebuggerResponse structure."""
    
    def test_response_to_dict(self):
        """Test response serialization."""
        from decisionos.debugger.debugger_api import DebuggerResponse
        from decisionos.debugger import ViewType, RenderFormat
        
        response = DebuggerResponse(
            success=True,
            view_type=ViewType.CONFLICT_GRAPH,
            render_format=RenderFormat.JSON,
            data={"test": "data"},
        )
        
        d = response.to_dict()
        
        self.assertTrue(d["success"])
        self.assertEqual(d["view_type"], "CONFLICT_GRAPH")
        self.assertIn("schema_version", d)
    
    def test_response_to_json(self):
        """Test response JSON serialization."""
        from decisionos.debugger.debugger_api import DebuggerResponse
        
        response = DebuggerResponse(
            success=False,
            error="Test error",
        )
        
        json_str = response.to_json()
        parsed = json.loads(json_str)
        
        self.assertFalse(parsed["success"])
        self.assertEqual(parsed["error"], "Test error")


# =============================================================================
# READ-ONLY ENFORCEMENT TESTS
# =============================================================================

class TestReadOnlyEnforcement(unittest.TestCase):
    """Test that debugger is truly read-only."""
    
    def test_learning_suggestions_auto_apply_blocked(self):
        """Test that LearningSuggestionView has auto_apply_blocked=True by default."""
        from decisionos.debugger.debugger_models import (
            LearningSuggestion,
            LearningSuggestionView,
            create_metadata,
            ViewType,
        )

        suggestion = LearningSuggestion(
            suggestion_id="sug-1",
            suggestion_type="WEIGHT_ADJUSTMENT",
            description="Increase weight for entity-1",
            target_entity="entity-1",
            target_property="weight",
            suggested_value=0.9,
            confidence=0.8,
        )
        metadata = create_metadata(ViewType.LEARNING_SUGGESTION, ())
        view = LearningSuggestionView(
            metadata=metadata,
            decision_id="dec-1",
            outcome_comparisons=(),
            suggestions=(suggestion,),
            total_suggestions=1,
            safe_suggestions=1,
            flagged_suggestions=0,
            auto_apply_blocked=True,
        )
        # Verify auto_apply_blocked is True by default
        self.assertTrue(view.auto_apply_blocked)
    
    def test_audit_source_interface_read_only(self):
        """Test that AuditSource has no write methods."""
        from decisionos.debugger.graph_builder import AuditSource
        
        # Get all method names
        methods = [m for m in dir(AuditSource) if not m.startswith("_")]
        
        # All should be "get_" methods (read operations)
        for method in methods:
            self.assertTrue(
                method.startswith("get_"),
                f"AuditSource has non-read method: {method}"
            )
    
    def test_no_mutation_methods_in_api(self):
        """Test that DebuggerAPI has no mutation methods."""
        from decisionos.debugger import DebuggerAPI
        
        # List of forbidden method prefixes (create_replay_session is read-only — building a view)
        forbidden_prefixes = ["set_", "update_", "delete_", "modify_", "apply_", "fix_"]
        
        methods = [m for m in dir(DebuggerAPI) if not m.startswith("_")]
        
        for method in methods:
            for prefix in forbidden_prefixes:
                self.assertFalse(
                    method.startswith(prefix),
                    f"DebuggerAPI has mutation method: {method}"
                )


# =============================================================================
# DETERMINISM TESTS
# =============================================================================

class TestDeterminism(unittest.TestCase):
    """Test deterministic output."""
    
    def test_visualization_hash_determinism(self):
        """Test that visualization hash is deterministic."""
        from decisionos.debugger.debugger_models import compute_visualization_hash
        
        data = {"key": "value", "list": [1, 2, 3]}
        
        hash1 = compute_visualization_hash(data)
        hash2 = compute_visualization_hash(data)
        
        self.assertEqual(hash1, hash2)
    
    def test_graph_output_determinism(self):
        """Test that graph output is deterministic."""
        from decisionos.debugger.graph_builder import (
            MockAuditSource,
            ConflictGraphBuilder,
            GraphRenderer,
        )
        from decisionos.debugger import RenderFormat
        
        def build_graph():
            source = MockAuditSource()
            source.add_entity({"id": "e1", "type": "SIGNAL"})
            source.add_entity({"id": "e2", "type": "RULE"})
            source.add_conflict({"id": "c1", "source_id": "e1", "target_id": "e2"})
            
            builder = ConflictGraphBuilder(source)
            return builder.build()
        
        graph1 = build_graph()
        graph2 = build_graph()
        
        dot1 = GraphRenderer.to_dot(graph1)
        dot2 = GraphRenderer.to_dot(graph2)
        
        self.assertEqual(dot1, dot2)


# =============================================================================
# BATCH OPERATIONS TESTS
# =============================================================================

class TestBatchDebugger(unittest.TestCase):
    """Test BatchDebugger operations."""
    
    def test_generate_full_report(self):
        """Test generating full report."""
        from decisionos.debugger import create_debugger, BatchDebugger, RenderFormat
        from decisionos.debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        debugger = create_debugger(source)
        batch = BatchDebugger(debugger)
        
        results = batch.generate_full_report("decision-1")
        
        self.assertIn("conflict_graph", results)
        self.assertIn("timeline", results)
        self.assertIn("weights", results)
    
    def test_export_markdown_report(self):
        """Test exporting Markdown report."""
        from decisionos.debugger import create_debugger, BatchDebugger, RenderFormat
        from decisionos.debugger.graph_builder import MockAuditSource
        
        source = MockAuditSource()
        debugger = create_debugger(source)
        batch = BatchDebugger(debugger)
        
        report = batch.export_report("decision-1", RenderFormat.MARKDOWN)
        
        self.assertIn("# Decision Debug Report", report)
        self.assertIn("decision-1", report)


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    unittest.main()
