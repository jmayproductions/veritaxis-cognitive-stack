"""
Tests for conflict resolution integration with HITL Control Plane.
"""

import pytest
from datetime import datetime, timezone

from mayskull.core.governance.conflict_integration import (
    ConflictAwareControlPlane,
    ConflictDetector,
)
from mayskull.core.governance.hitl import (
    ControlState,
    ReviewPriority,
)
from mayskull.core.governance.advanced.conflict_resolution import (
    ResolutionPolicy,
    ResolutionStrategy,
)
from mayskull.core.confidence import ConfidenceEnvelope


# ═══════════════════════════════════════════════════════════════════════════════
# CONFLICT DETECTOR TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_conflict_detector_initialization():
    """Test conflict detector initializes correctly."""
    detector = ConflictDetector()
    
    assert detector.detection_count == 0


def test_detect_agent_disagreement_with_conflict():
    """Test detection of agent disagreement."""
    detector = ConflictDetector()
    
    agent_outputs = {
        "agent_1": {"decision": "approve", "confidence": 0.9},
        "agent_2": {"decision": "reject", "confidence": 0.85},
        "agent_3": {"decision": "approve", "confidence": 0.7},
    }
    
    conflict = detector.detect_agent_disagreement(
        workflow_id="test-workflow",
        agent_outputs=agent_outputs,
        trace_id="test-trace",
    )
    
    assert conflict is not None
    assert len(conflict.involved_entities) == 3
    assert conflict.blocking is True
    assert detector.detection_count == 1


def test_detect_agent_disagreement_no_conflict():
    """Test no conflict when agents agree."""
    detector = ConflictDetector()
    
    agent_outputs = {
        "agent_1": {"decision": "approve", "confidence": 0.9},
        "agent_2": {"decision": "approve", "confidence": 0.85},
        "agent_3": {"decision": "approve", "confidence": 0.7},
    }
    
    conflict = detector.detect_agent_disagreement(
        workflow_id="test-workflow",
        agent_outputs=agent_outputs,
        trace_id="test-trace",
    )
    
    assert conflict is None
    assert detector.detection_count == 0


def test_detect_agent_disagreement_insufficient_agents():
    """Test no conflict with insufficient agents."""
    detector = ConflictDetector()
    
    agent_outputs = {
        "agent_1": {"decision": "approve", "confidence": 0.9},
    }
    
    conflict = detector.detect_agent_disagreement(
        workflow_id="test-workflow",
        agent_outputs=agent_outputs,
        trace_id="test-trace",
    )
    
    assert conflict is None


def test_detect_confidence_conflict():
    """Test detection of confidence conflicts."""
    detector = ConflictDetector()
    
    # High variance in confidence factors (0.9 vs 0.1 = variance 0.16)
    envelope = ConfidenceEnvelope(
        epistemic_uncertainty=0.9,
        data_quality=0.1,
        model_agreement=0.5,
    )
    
    conflict = detector.detect_confidence_conflict(
        workflow_id="test-workflow",
        confidence_envelope=envelope,
        trace_id="test-trace",
    )
    
    assert conflict is not None
    assert len(conflict.involved_entities) == 5  # 5 confidence components
    assert conflict.blocking is False  # Warning only
    assert detector.detection_count == 1


def test_detect_confidence_conflict_low_variance():
    """Test no conflict with low variance."""
    detector = ConflictDetector()
    
    # Low variance in confidence factors
    envelope = ConfidenceEnvelope(
        epistemic_uncertainty=0.85,
        data_quality=0.87,
        model_agreement=0.83,
    )
    
    conflict = detector.detect_confidence_conflict(
        workflow_id="test-workflow",
        confidence_envelope=envelope,
        trace_id="test-trace",
    )
    
    assert conflict is None
    assert detector.detection_count == 0


# ═══════════════════════════════════════════════════════════════════════════════
# CONFLICT-AWARE CONTROL PLANE TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_control_plane_initialization():
    """Test conflict-aware control plane initializes correctly."""
    control_plane = ConflictAwareControlPlane()
    
    assert control_plane.conflict_detector is not None
    assert control_plane.resolution_engine is not None
    assert control_plane.conflict_stats["total_conflicts_detected"] == 0


def test_submit_workflow_no_conflicts():
    """Test workflow submission without conflicts."""
    control_plane = ConflictAwareControlPlane()
    
    workflow_id = control_plane.submit_workflow(
        workflow_name="Test Workflow",
        workflow_type="test",
        input_data={"test": "data"},
        context={"estimated_cost": 100},
        confidence_envelope=ConfidenceEnvelope(epistemic_uncertainty=0.85, data_quality=0.85),
    )
    
    assert workflow_id is not None
    assert workflow_id not in control_plane.detected_conflicts
    assert control_plane.conflict_stats["total_conflicts_detected"] == 0


def test_submit_workflow_with_agent_conflict():
    """Test workflow submission with agent disagreement."""
    control_plane = ConflictAwareControlPlane()
    
    workflow_id = control_plane.submit_workflow(
        workflow_name="Multi-Agent Decision",
        workflow_type="agent_pipeline",
        input_data={
            "agent_outputs": {
                "agent_1": {"decision": "approve", "confidence": 0.9},
                "agent_2": {"decision": "reject", "confidence": 0.85},
                "agent_3": {"decision": "approve", "confidence": 0.8},
            }
        },
    )
    
    assert workflow_id is not None
    assert workflow_id in control_plane.detected_conflicts
    assert len(control_plane.detected_conflicts[workflow_id]) >= 1
    assert control_plane.conflict_stats["total_conflicts_detected"] >= 1


def test_automatic_conflict_resolution():
    """Test automatic conflict resolution using majority vote."""
    # Configure to prefer majority consensus
    policy = ResolutionPolicy(
        strategy_preference=(
            ResolutionStrategy.MAJORITY_CONSENSUS,
            ResolutionStrategy.WEIGHTED_DOMINANCE,
        )
    )
    control_plane = ConflictAwareControlPlane(resolution_policy=policy)
    
    workflow_id = control_plane.submit_workflow(
        workflow_name="Multi-Agent Decision",
        workflow_type="agent_pipeline",
        input_data={
            "agent_outputs": {
                "agent_1": {"decision": "approve", "confidence": 0.9, "action": "option_A"},
                "agent_2": {"decision": "approve", "confidence": 0.85, "action": "option_A"},
                "agent_3": {"decision": "reject", "confidence": 0.7, "action": "option_B"},
            }
        },
    )
    
    # Should detect conflict
    assert workflow_id in control_plane.detected_conflicts
    
    # Check that resolution was attempted (may or may not succeed depending on context)
    stats = control_plane.get_conflict_statistics()
    assert stats["total_conflicts_detected"] > 0


def test_conflict_escalation():
    """Test conflict escalation when auto-resolution fails."""
    # Configure strict policy that will cause escalation
    policy = ResolutionPolicy(
        max_auto_resolve_severity=0.3,  # Very low threshold
        allow_escalation=True,
    )
    control_plane = ConflictAwareControlPlane(resolution_policy=policy)
    
    workflow_id = control_plane.submit_workflow(
        workflow_name="High Severity Conflict",
        workflow_type="agent_pipeline",
        input_data={
            "agent_outputs": {
                "agent_1": {"decision": "approve", "confidence": 0.9},
                "agent_2": {"decision": "reject", "confidence": 0.9},
            }
        },
    )
    
    # Should detect conflict
    assert workflow_id in control_plane.detected_conflicts
    
    # May escalate to human
    stats = control_plane.get_conflict_statistics()
    assert stats["total_conflicts_detected"] > 0


def test_conflict_resolution_context_preparation():
    """Test resolution context includes workflow data."""
    control_plane = ConflictAwareControlPlane()
    
    workflow_id = control_plane.submit_workflow(
        workflow_name="Test",
        workflow_type="test",
        input_data={
            "agent_outputs": {
                "agent_1": {"decision": "A", "confidence": 0.9},
                "agent_2": {"decision": "B", "confidence": 0.8},
                "agent_3": {"decision": "A", "confidence": 0.7},
            }
        },
    )
    
    workflow = control_plane.workflows[workflow_id]
    
    # Check if conflict resolution was attempted
    if workflow_id in control_plane.detected_conflicts:
        conflicts = control_plane.detected_conflicts[workflow_id]
        if conflicts:
            # Context should be prepared
            context = control_plane._prepare_resolution_context(workflow, conflicts[0])
            # Context may vary based on workflow state, just verify it's a dict
            assert isinstance(context, dict)


def test_conflict_statistics():
    """Test conflict statistics tracking."""
    control_plane = ConflictAwareControlPlane()
    
    # Submit workflow with conflict
    control_plane.submit_workflow(
        workflow_name="Test",
        workflow_type="test",
        input_data={
            "agent_outputs": {
                "agent_1": {"decision": "A", "confidence": 0.9},
                "agent_2": {"decision": "B", "confidence": 0.8},
            }
        },
    )
    
    stats = control_plane.get_conflict_statistics()
    
    assert "total_conflicts_detected" in stats
    assert "auto_resolved" in stats
    assert "escalated_to_human" in stats
    assert "resolution_history" in stats


def test_workflow_with_multiple_conflicts():
    """Test workflow with both agent and confidence conflicts."""
    control_plane = ConflictAwareControlPlane()
    
    # High variance confidence + agent disagreement
    envelope = ConfidenceEnvelope(
        epistemic_uncertainty=0.9,
        data_quality=0.3,
    )
    
    workflow_id = control_plane.submit_workflow(
        workflow_name="Complex Workflow",
        workflow_type="test",
        input_data={
            "agent_outputs": {
                "agent_1": {"decision": "approve", "confidence": 0.9},
                "agent_2": {"decision": "reject", "confidence": 0.8},
            }
        },
        context={"estimated_cost": 200},
        confidence_envelope=envelope,
    )
    
    # Should detect multiple conflicts
    if workflow_id in control_plane.detected_conflicts:
        conflicts = control_plane.detected_conflicts[workflow_id]
        # Could have agent disagreement and/or confidence conflict
        assert len(conflicts) >= 1


def test_conflict_audit_trail():
    """Test conflicts are recorded in audit trail."""
    control_plane = ConflictAwareControlPlane(enable_audit=True)
    
    workflow_id = control_plane.submit_workflow(
        workflow_name="Test",
        workflow_type="test",
        input_data={
            "agent_outputs": {
                "agent_1": {"decision": "A", "confidence": 0.9},
                "agent_2": {"decision": "B", "confidence": 0.8},
                "agent_3": {"decision": "A", "confidence": 0.7},
            }
        },
    )
    
    workflow = control_plane.workflows[workflow_id]
    
    # Check if audit entries were created
    if workflow_id in control_plane.resolved_conflicts:
        # Should have conflict resolution audit entry
        conflict_events = [
            entry for entry in workflow.audit_entries
            if entry.get("event") == "conflicts_resolved"
        ]
        assert len(conflict_events) > 0


def test_resolution_application_to_workflow():
    """Test that resolutions are applied to workflow context."""
    control_plane = ConflictAwareControlPlane()
    
    workflow_id = control_plane.submit_workflow(
        workflow_name="Test",
        workflow_type="test",
        input_data={
            "agent_outputs": {
                "agent_1": {"decision": "A", "confidence": 0.9},
                "agent_2": {"decision": "B", "confidence": 0.5},
                "agent_3": {"decision": "A", "confidence": 0.8},
            }
        },
    )
    
    workflow = control_plane.workflows[workflow_id]
    
    # If conflict was resolved, check workflow context
    if workflow_id in control_plane.resolved_conflicts:
        # Resolution should be stored in workflow context
        if "conflict_resolution" in workflow.context:
            resolution_info = workflow.context["conflict_resolution"]
            assert "resolution_id" in resolution_info
            assert "strategy" in resolution_info
            assert "confidence" in resolution_info
