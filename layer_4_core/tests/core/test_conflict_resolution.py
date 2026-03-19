"""
Tests for conflict resolution system.
Simplified version focused on core resolution logic.
"""

import pytest
from datetime import datetime, timezone, timedelta

from mayskull.core.governance.advanced.conflict_models import (
    ConflictType,
    ConflictContext,
    ConflictEvidence,
    DetectedConflict,
    EntityReference,
    EntityType,
    ResolutionClass,
    generate_conflict_id,
    compute_reproducibility_hash,
)
from mayskull.core.governance.advanced.conflict_resolution import (
    ConflictResolutionEngine,
    ResolutionDecision,
    ResolutionPolicy,
    ResolutionStatus,
    ResolutionStrategy,
)


# ═══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def create_test_conflict(
    conflict_type=ConflictType.AGENT_DISAGREEMENT,
    num_entities=3,
    severity=0.6
):
    """Helper to create a valid DetectedConflict for testing."""
    entities = tuple(
        EntityReference(
            entity_type=EntityType.AGENT,
            entity_id=f"agent_{i}",
            timestamp=datetime.now(timezone.utc) - timedelta(seconds=10-i)
        )
        for i in range(1, num_entities + 1)
    )
    
    evidence = ConflictEvidence(
        description="Test conflict",
        data_points=("test_data",),
        detection_rule="test_rule",
    )
    
    context = ConflictContext(
        input_state={"test": "state"},
        active_rules=("rule_1",),
        active_agents=tuple(f"agent_{i}" for i in range(1, num_entities + 1)),
        active_overrides=(),
        timestamp=datetime.now(timezone.utc),
        trace_id="test-trace-001",
    )
    
    return DetectedConflict(
        conflict_id=generate_conflict_id(),
        conflict_type=conflict_type,
        involved_entities=entities,
        severity_score=severity,
        reproducibility_hash=compute_reproducibility_hash(context.to_dict()),
        blocking=False,
        recommended_resolution_class=ResolutionClass.VOTING,
        evidence=(evidence,),
        context=context,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# RESOLUTION POLICY TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_resolution_policy_defaults():
    """Test default resolution policy."""
    policy = ResolutionPolicy()
    
    assert policy.min_confidence == 0.7
    assert policy.weight_separation_threshold == 0.1
    assert policy.majority_threshold == 0.5
    assert policy.authority_threshold == 0.8
    assert policy.allow_escalation is True
    assert policy.max_auto_resolve_severity == 0.8
    assert len(policy.strategy_preference) == 7


def test_resolution_policy_custom():
    """Test custom resolution policy."""
    policy = ResolutionPolicy(
        min_confidence=0.9,
        allow_escalation=False,
        strategy_preference=(ResolutionStrategy.POLICY_PRECEDENCE,),
    )
    
    assert policy.min_confidence == 0.9
    assert policy.allow_escalation is False
    assert len(policy.strategy_preference) == 1


# ═══════════════════════════════════════════════════════════════════════════════
# WEIGHTED DOMINANCE TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_weighted_dominance_clear_winner():
    """Test weighted dominance with clear winner."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict()
    
    context = {
        "entity_weights": {
            "agent_1": 0.9,
            "agent_2": 0.4,
            "agent_3": 0.3,
        }
    }
    
    decision = engine._resolve_weighted_dominance(conflict, context)
    
    assert decision.status == ResolutionStatus.RESOLVED
    assert decision.strategy == ResolutionStrategy.WEIGHTED_DOMINANCE
    assert decision.selected_entity.entity_id == "agent_1"
    assert len(decision.rejected_entities) == 2
    assert decision.confidence > 0.7


def test_weighted_dominance_insufficient_separation():
    """Test weighted dominance with insufficient weight separation."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict()
    
    context = {
        "entity_weights": {
            "agent_1": 0.51,
            "agent_2": 0.50,
            "agent_3": 0.49,
        }
    }
    
    with pytest.raises(ValueError, match="Weight separation insufficient"):
        engine._resolve_weighted_dominance(conflict, context)


# ═══════════════════════════════════════════════════════════════════════════════
# MAJORITY CONSENSUS TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_majority_consensus_clear_majority():
    """Test majority consensus with clear majority."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict()
    
    context = {
        "entity_votes": {
            "agent_1": "option_A",
            "agent_2": "option_A",
            "agent_3": "option_B",
        }
    }
    
    decision = engine._resolve_majority_consensus(conflict, context)
    
    assert decision.status == ResolutionStatus.RESOLVED
    assert decision.strategy == ResolutionStrategy.MAJORITY_CONSENSUS
    assert decision.selected_entity.entity_id in ["agent_1", "agent_2"]
    assert decision.confidence > 0.5


def test_majority_consensus_insufficient_entities():
    """Test majority consensus with too few entities."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict(num_entities=2)
    
    context = {"entity_votes": {"agent_1": "A", "agent_2": "B"}}
    
    with pytest.raises(ValueError, match="Need at least 3 entities"):
        engine._resolve_majority_consensus(conflict, context)


# ═══════════════════════════════════════════════════════════════════════════════
# AUTHORITY OVERRIDE TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_authority_override_high_authority():
    """Test authority override with sufficient authority."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict()
    
    context = {
        "entity_authority": {
            "agent_1": 0.9,
            "agent_2": 0.5,
            "agent_3": 0.3,
        }
    }
    
    decision = engine._resolve_authority_override(conflict, context)
    
    assert decision.status == ResolutionStatus.RESOLVED
    assert decision.strategy == ResolutionStrategy.AUTHORITY_OVERRIDE
    assert decision.selected_entity.entity_id == "agent_1"
    assert decision.confidence == 0.9


# ═══════════════════════════════════════════════════════════════════════════════
# POLICY PRECEDENCE TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_policy_precedence_valid():
    """Test policy precedence with valid policy decision."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict()
    
    context = {"policy_decision": "agent_2"}
    
    decision = engine._resolve_policy_precedence(conflict, context)
    
    assert decision.status == ResolutionStatus.RESOLVED
    assert decision.strategy == ResolutionStrategy.POLICY_PRECEDENCE
    assert decision.selected_entity.entity_id == "agent_2"
    assert decision.confidence == 1.0


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPORAL ORDERING TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_temporal_ordering():
    """Test temporal ordering (most recent wins)."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict()
    
    decision = engine._resolve_temporal_ordering(conflict, {})
    
    assert decision.status == ResolutionStatus.RESOLVED
    assert decision.strategy == ResolutionStrategy.TEMPORAL_ORDERING
    assert decision.selected_entity.entity_id == "agent_3"  # Most recent
    assert decision.confidence == 0.8


# ═══════════════════════════════════════════════════════════════════════════════
# RISK MINIMIZATION TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_risk_minimization():
    """Test risk minimization."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict()
    
    context = {
        "entity_risks": {
            "agent_1": 0.8,
            "agent_2": 0.2,
            "agent_3": 0.5,
        }
    }
    
    decision = engine._resolve_risk_minimization(conflict, context)
    
    assert decision.status == ResolutionStatus.RESOLVED
    assert decision.strategy == ResolutionStrategy.RISK_MINIMIZATION
    assert decision.selected_entity.entity_id == "agent_2"  # Lowest risk
    assert decision.confidence == 0.8  # 1.0 - 0.2


# ═══════════════════════════════════════════════════════════════════════════════
# ESCALATION TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_escalation_allowed():
    """Test escalation when allowed."""
    engine = ConflictResolutionEngine(
        policy=ResolutionPolicy(allow_escalation=True)
    )
    conflict = create_test_conflict()
    
    decision = engine._escalate(conflict, "Test escalation")
    
    assert decision.status == ResolutionStatus.ESCALATED
    assert decision.strategy == ResolutionStrategy.ESCALATION
    assert decision.selected_entity is None
    assert decision.confidence == 0.0
    assert decision.resolved_by == "awaiting_human"


def test_escalation_disallowed():
    """Test escalation when disallowed."""
    engine = ConflictResolutionEngine(
        policy=ResolutionPolicy(allow_escalation=False)
    )
    conflict = create_test_conflict()
    
    with pytest.raises(ValueError, match="Escalation not allowed"):
        engine._escalate(conflict, "Test escalation")


# ═══════════════════════════════════════════════════════════════════════════════
# ENGINE INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_engine_resolve_with_strategy_fallback():
    """Test engine tries strategies in order until one succeeds."""
    policy = ResolutionPolicy(
        strategy_preference=(
            ResolutionStrategy.POLICY_PRECEDENCE,
            ResolutionStrategy.WEIGHTED_DOMINANCE,
        )
    )
    engine = ConflictResolutionEngine(policy=policy)
    conflict = create_test_conflict()
    
    # Policy precedence should fail, weighted dominance should succeed
    context = {
        "entity_weights": {
            "agent_1": 0.9,
            "agent_2": 0.3,
            "agent_3": 0.2,
        }
    }
    
    decision = engine.resolve(conflict, context)
    
    assert decision.status == ResolutionStatus.RESOLVED
    assert decision.strategy == ResolutionStrategy.WEIGHTED_DOMINANCE


def test_engine_auto_escalate_high_severity():
    """Test engine auto-escalates high severity conflicts."""
    policy = ResolutionPolicy(max_auto_resolve_severity=0.7)
    engine = ConflictResolutionEngine(policy=policy)
    
    high_severity_conflict = create_test_conflict(
        conflict_type=ConflictType.DEADLOCK,
        num_entities=2,
        severity=0.95  # Above threshold
    )
    
    decision = engine.resolve(high_severity_conflict)
    
    assert decision.status == ResolutionStatus.ESCALATED
    assert "Severity exceeds" in decision.reasoning


def test_engine_resolution_history():
    """Test engine tracks resolution history."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict()
    
    context = {
        "entity_weights": {
            "agent_1": 0.9,
            "agent_2": 0.3,
            "agent_3": 0.2,
        }
    }
    
    decision1 = engine.resolve(conflict, context)
    decision2 = engine.resolve(conflict, context)
    
    history = engine.get_resolution_history()
    
    assert len(history) >= 2  # May include escalations
    assert history[0].resolution_id == decision1.resolution_id


def test_engine_statistics():
    """Test engine statistics generation."""
    engine = ConflictResolutionEngine()
    conflict = create_test_conflict()
    
    context = {
        "entity_weights": {
            "agent_1": 0.9,
            "agent_2": 0.3,
            "agent_3": 0.2,
        }
    }
    
    # Resolve multiple conflicts
    for _ in range(3):
        engine.resolve(conflict, context)
    
    stats = engine.get_statistics()
    
    assert stats["total_resolutions"] >= 3
    assert len(stats["by_strategy"]) > 0
    assert 0.0 <= stats["avg_confidence"] <= 1.0


# ═══════════════════════════════════════════════════════════════════════════════
# RESOLUTION DECISION TESTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_resolution_decision_validation():
    """Test resolution decision validation."""
    conflict = create_test_conflict(num_entities=1)
    entity = conflict.involved_entities[0]
    
    # Valid decision
    decision = ResolutionDecision(
        resolution_id="RES-001",
        conflict=conflict,
        strategy=ResolutionStrategy.WEIGHTED_DOMINANCE,
        status=ResolutionStatus.RESOLVED,
        selected_entity=entity,
        rejected_entities=(),
        reasoning="Test",
        confidence=0.8,
    )
    
    assert decision.confidence == 0.8


def test_resolution_decision_invalid_confidence():
    """Test resolution decision with invalid confidence."""
    conflict = create_test_conflict(num_entities=1)
    entity = conflict.involved_entities[0]
    
    with pytest.raises(ValueError, match="confidence must be 0.0-1.0"):
        ResolutionDecision(
            resolution_id="RES-001",
            conflict=conflict,
            strategy=ResolutionStrategy.WEIGHTED_DOMINANCE,
            status=ResolutionStatus.RESOLVED,
            selected_entity=entity,
            rejected_entities=(),
            reasoning="Test",
            confidence=1.5,  # Invalid
        )


def test_resolution_decision_resolved_requires_winner():
    """Test that RESOLVED status requires selected_entity."""
    conflict = create_test_conflict(num_entities=1)
    
    with pytest.raises(ValueError, match="RESOLVED status requires selected_entity"):
        ResolutionDecision(
            resolution_id="RES-001",
            conflict=conflict,
            strategy=ResolutionStrategy.WEIGHTED_DOMINANCE,
            status=ResolutionStatus.RESOLVED,
            selected_entity=None,  # Missing!
            rejected_entities=(),
            reasoning="Test",
            confidence=0.8,
        )


def test_resolution_decision_to_dict():
    """Test resolution decision serialization."""
    conflict = create_test_conflict()
    entity = conflict.involved_entities[0]
    
    decision = ResolutionDecision(
        resolution_id="RES-001",
        conflict=conflict,
        strategy=ResolutionStrategy.WEIGHTED_DOMINANCE,
        status=ResolutionStatus.RESOLVED,
        selected_entity=entity,
        rejected_entities=conflict.involved_entities[1:],
        reasoning="Test reasoning",
        confidence=0.85,
        metadata={"test_key": "test_value"},
    )
    
    data = decision.to_dict()
    
    assert data["resolution_id"] == "RES-001"
    assert data["strategy"] == "weighted_dominance"
    assert data["status"] == "resolved"
    assert data["confidence"] == 0.85
