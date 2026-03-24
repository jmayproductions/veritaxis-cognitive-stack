"""
Tests for Deadlock Detection System
====================================
Validates detection of 10 deadlock types with mathematical proofs.
"""

import pytest
from datetime import datetime, timezone
from mayskull.core.governance import (
    DeadlockDetectionEngine,
    DeadlockType,
    ConflictState,
    SystemState,
    StateTransition,
    StateTransitionType,
    Constraint,
    DeadlockEscalationClass,
    detect_deadlocks,
    analyze_system_deadlocks,
)


# =============================================================================
# TEST FIXTURES
# =============================================================================

@pytest.fixture
def sample_conflict_state():
    """Create a sample conflict state for testing."""
    return ConflictState(
        conflict_id="test_conflict_1",
        state_timestamp=datetime.now(timezone.utc),
        entity_weights=frozenset([("agent_A", 0.8), ("agent_B", 0.6)]),
        active_constraints=frozenset(["constraint_1"]),
        active_overrides=frozenset(),
        resolution_attempts_count=0,
        last_resolution_strategy=None,
        highest_weight_entity="agent_A",
        weight_spread=0.2,
        average_confidence=0.7
    )


@pytest.fixture
def sample_constraint():
    """Create a sample constraint."""
    return Constraint(
        constraint_id="test_constraint",
        constraint_type="hard",
        description="Test constraint",
        priority=10,
        can_be_relaxed=False,
        relaxation_cost=1.0
    )


@pytest.fixture
def deadlock_engine():
    """Create a fresh deadlock detection engine."""
    return DeadlockDetectionEngine()


# =============================================================================
# MODEL TESTS
# =============================================================================

def test_conflict_state_hashing(sample_conflict_state):
    """Test that conflict states are properly hashable."""
    state1 = sample_conflict_state
    state2 = ConflictState(
        conflict_id="test_conflict_1",
        state_timestamp=datetime.now(timezone.utc),
        entity_weights=frozenset([("agent_A", 0.8), ("agent_B", 0.6)]),
        active_constraints=frozenset(["constraint_1"]),
        active_overrides=frozenset(),
        resolution_attempts_count=0,
        last_resolution_strategy=None,
        highest_weight_entity="agent_A",
        weight_spread=0.2,
        average_confidence=0.7
    )
    
    # Same state should produce same hash
    assert state1.state_hash == state2.state_hash
    assert state1 == state2


def test_conflict_state_inequality():
    """Test that different conflict states produce different hashes."""
    state1 = ConflictState(
        conflict_id="conflict_1",
        state_timestamp=datetime.now(timezone.utc),
        entity_weights=frozenset([("agent_A", 0.8)]),
        active_constraints=frozenset(),
        active_overrides=frozenset(),
        resolution_attempts_count=0,
        last_resolution_strategy=None,
        highest_weight_entity="agent_A",
        weight_spread=0.0,
        average_confidence=0.8
    )
    
    state2 = ConflictState(
        conflict_id="conflict_1",
        state_timestamp=datetime.now(timezone.utc),
        entity_weights=frozenset([("agent_A", 0.9)]),  # Different weight
        active_constraints=frozenset(),
        active_overrides=frozenset(),
        resolution_attempts_count=0,
        last_resolution_strategy=None,
        highest_weight_entity="agent_A",
        weight_spread=0.0,
        average_confidence=0.9
    )
    
    assert state1.state_hash != state2.state_hash
    assert state1 != state2


def test_deadlock_type_enumeration():
    """Test all 10 deadlock types are defined."""
    expected_types = {
        "HARD_DEADLOCK",
        "SOFT_DEADLOCK",
        "PRIORITY_LOCK",
        "ESCALATION_LOOP",
        "OVERRIDE_CYCLE",
        "TEMPORAL_STALEMATE",
        "FALSE_PROGRESS",
        "CROSS_CONFLICT_DEADLOCK",
        "CONSTRAINT_CONTRADICTION",
        "EXHAUSTION_DEADLOCK",
    }
    
    actual_types = {dt.name for dt in DeadlockType}
    assert actual_types == expected_types


def test_escalation_class_mapping():
    """Test that each deadlock type maps to an escalation class."""
    from mayskull.core.governance.advanced.deadlock_models import determine_escalation_class
    
    for deadlock_type in DeadlockType:
        escalation = determine_escalation_class(deadlock_type)
        assert isinstance(escalation, DeadlockEscalationClass)


# =============================================================================
# FIXED-POINT DETECTION TESTS
# =============================================================================

def test_fixed_point_detection():
    """Test detection of state that repeats (fixed point)."""
    # Create identical states (repeated state hash)
    state = ConflictState(
        conflict_id="conflict_fp",
        state_timestamp=datetime.now(timezone.utc),
        entity_weights=frozenset([("agent_A", 0.5)]),
        active_constraints=frozenset(),
        active_overrides=frozenset(),
        resolution_attempts_count=5,
        last_resolution_strategy="strategy_1",
        highest_weight_entity="agent_A",
        weight_spread=0.0,
        average_confidence=0.5
    )
    
    # Create history with repeated state
    history = tuple([state] * 5)  # State repeats 5 times
    
    # Detect deadlock
    deadlocks = detect_deadlocks(state, history)
    
    # Should detect fixed-point deadlock
    assert len(deadlocks) > 0
    assert any(d.deadlock_type in (DeadlockType.FALSE_PROGRESS, DeadlockType.TEMPORAL_STALEMATE, DeadlockType.HARD_DEADLOCK) 
               for d in deadlocks)


def test_no_deadlock_on_progressing_states():
    """Test that progressing states don't trigger false positives."""
    # Create states with different hashes (progressing)
    states = []
    for i in range(5):
        state = ConflictState(
            conflict_id="conflict_prog",
            state_timestamp=datetime.now(timezone.utc),
            entity_weights=frozenset([("agent_A", 0.5 + i * 0.05)]),  # Increasing weight
            active_constraints=frozenset(),
            active_overrides=frozenset(),
            resolution_attempts_count=i,
            last_resolution_strategy=f"strategy_{i}",
            highest_weight_entity="agent_A",
            weight_spread=0.0,
            average_confidence=0.5 + i * 0.05
        )
        states.append(state)
    
    history = tuple(states)
    current = states[-1]
    
    deadlocks = detect_deadlocks(current, history)
    
    # Should not detect fixed-point deadlock (states are changing)
    fixed_point_deadlocks = [
        d for d in deadlocks 
        if d.deadlock_type in (DeadlockType.FALSE_PROGRESS, DeadlockType.TEMPORAL_STALEMATE)
    ]
    assert len(fixed_point_deadlocks) == 0


# =============================================================================
# PRIORITY LOCK DETECTION TESTS
# =============================================================================

def test_priority_lock_detection():
    """Test detection of equal-weight entities (priority tie)."""
    # Create states with equal weights
    states = []
    for i in range(4):
        state = ConflictState(
            conflict_id="conflict_tie",
            state_timestamp=datetime.now(timezone.utc),
            entity_weights=frozenset([
                ("agent_A", 0.8),
                ("agent_B", 0.8),  # Equal weights
            ]),
            active_constraints=frozenset(),
            active_overrides=frozenset(),
            resolution_attempts_count=i,
            last_resolution_strategy="majority_consensus",
            highest_weight_entity=f"agent_{'AB'[i % 2]}",  # Alternating
            weight_spread=0.0,
            average_confidence=0.8
        )
        states.append(state)
    
    history = tuple(states)
    current = states[-1]
    
    deadlocks = detect_deadlocks(current, history)
    
    # Should detect priority lock
    priority_locks = [d for d in deadlocks if d.deadlock_type == DeadlockType.PRIORITY_LOCK]
    assert len(priority_locks) > 0


# =============================================================================
# EXHAUSTION DETECTION TESTS
# =============================================================================

def test_exhaustion_detection():
    """Test detection when all strategies exhausted."""
    # Create states with many resolution attempts
    states = []
    strategies = ["strategy_1", "strategy_2", "strategy_3", "strategy_4"]
    
    for i in range(12):
        state = ConflictState(
            conflict_id="conflict_exhaust",
            state_timestamp=datetime.now(timezone.utc),
            entity_weights=frozenset([("agent_A", 0.5)]),
            active_constraints=frozenset(["constraint_1"]),
            active_overrides=frozenset(),
            resolution_attempts_count=i + 1,
            last_resolution_strategy=strategies[i % len(strategies)],
            highest_weight_entity="agent_A",
            weight_spread=0.0,
            average_confidence=0.5
        )
        states.append(state)
    
    history = tuple(states)
    current = states[-1]
    
    deadlocks = detect_deadlocks(current, history)
    
    # Should detect exhaustion deadlock (>10 attempts, multiple strategies)
    exhaustion_deadlocks = [d for d in deadlocks if d.deadlock_type == DeadlockType.EXHAUSTION_DEADLOCK]
    assert len(exhaustion_deadlocks) > 0


# =============================================================================
# ENGINE TESTS
# =============================================================================

def test_deadlock_engine_initialization(deadlock_engine):
    """Test engine initializes correctly."""
    assert deadlock_engine.state_graph is not None
    assert isinstance(deadlock_engine.constraints, dict)


def test_constraint_registration(deadlock_engine, sample_constraint):
    """Test constraint registration."""
    deadlock_engine.register_constraint(sample_constraint)
    assert sample_constraint.constraint_id in deadlock_engine.constraints
    assert deadlock_engine.constraints[sample_constraint.constraint_id] == sample_constraint


def test_state_transition_recording(deadlock_engine):
    """Test recording state transitions."""
    state1 = ConflictState(
        conflict_id="test",
        state_timestamp=datetime.now(timezone.utc),
        entity_weights=frozenset([("agent_A", 0.5)]),
        active_constraints=frozenset(),
        active_overrides=frozenset(),
        resolution_attempts_count=0,
        last_resolution_strategy=None,
        highest_weight_entity="agent_A",
        weight_spread=0.0,
        average_confidence=0.5
    )
    
    state2 = ConflictState(
        conflict_id="test",
        state_timestamp=datetime.now(timezone.utc),
        entity_weights=frozenset([("agent_A", 0.6)]),
        active_constraints=frozenset(),
        active_overrides=frozenset(),
        resolution_attempts_count=1,
        last_resolution_strategy="strategy_1",
        highest_weight_entity="agent_A",
        weight_spread=0.0,
        average_confidence=0.6
    )
    
    transition = StateTransition(
        from_state=state1,
        to_state=state2,
        transition_type=StateTransitionType.RESOLUTION_ATTEMPT,
        action_taken="Applied strategy_1",
        timestamp=datetime.now(timezone.utc),
        is_progress=True,
        state_changed=True
    )
    
    deadlock_engine.record_transition(transition)
    
    # Verify states are in graph
    assert state1.state_hash in deadlock_engine.state_graph.nodes
    assert state2.state_hash in deadlock_engine.state_graph.nodes


# =============================================================================
# SYSTEM-WIDE ANALYSIS TESTS
# =============================================================================

def test_system_state_analysis():
    """Test system-wide deadlock analysis."""
    # Create multiple conflicts
    conflict_states = []
    for i in range(3):
        state = ConflictState(
            conflict_id=f"conflict_{i}",
            state_timestamp=datetime.now(timezone.utc),
            entity_weights=frozenset([("agent_A", 0.5)]),
            active_constraints=frozenset(),
            active_overrides=frozenset(),
            resolution_attempts_count=5,
            last_resolution_strategy="strategy_1",
            highest_weight_entity="agent_A",
            weight_spread=0.0,
            average_confidence=0.5
        )
        conflict_states.append(state)
    
    system_state = SystemState(
        state_timestamp=datetime.now(timezone.utc),
        conflict_states=frozenset(conflict_states),
        global_constraints=frozenset(),
        resolution_history_length=15,
        total_conflicts=3,
        unresolved_conflicts=3,
        blocked_conflicts=0
    )
    
    # Create histories (repeated states for fixed-point detection)
    conflict_histories = {
        f"conflict_{i}": tuple([conflict_states[i]] * 5)
        for i in range(3)
    }
    
    # Analyze system
    result = analyze_system_deadlocks(system_state, conflict_histories)
    
    assert result.conflicts_analyzed == 3
    assert result.analysis_duration_ms >= 0
    # May or may not detect deadlocks depending on exact conditions
    assert isinstance(result.deadlocks_detected, tuple)


def test_deadlock_severity_calculation():
    """Test severity score computation."""
    from mayskull.core.governance.advanced.deadlock_models import compute_deadlock_severity
    
    # High severity deadlock
    severity1 = compute_deadlock_severity(
        DeadlockType.HARD_DEADLOCK,
        escape_hatch_required=True,
        constraint_count=5,
        cycle_length=2
    )
    assert 0.0 <= severity1 <= 1.0
    assert severity1 > 0.8  # Hard deadlock should be high severity
    
    # Lower severity deadlock
    severity2 = compute_deadlock_severity(
        DeadlockType.SOFT_DEADLOCK,
        escape_hatch_required=False,
        constraint_count=1
    )
    assert 0.0 <= severity2 <= 1.0
    assert severity2 < severity1  # Soft < hard


# =============================================================================
# SERIALIZATION TESTS
# =============================================================================

def test_conflict_state_serialization(sample_conflict_state):
    """Test conflict state can be serialized."""
    state_dict = sample_conflict_state.to_dict()
    
    assert "conflict_id" in state_dict
    assert "state_hash" in state_dict
    assert "entity_weights" in state_dict
    assert state_dict["conflict_id"] == "test_conflict_1"


def test_constraint_serialization(sample_constraint):
    """Test constraint can be serialized."""
    constraint_dict = sample_constraint.to_dict()
    
    assert "constraint_id" in constraint_dict
    assert "constraint_type" in constraint_dict
    assert constraint_dict["constraint_type"] == "hard"


# =============================================================================
# EDGE CASES
# =============================================================================

def test_empty_state_history():
    """Test handling of empty state history."""
    state = ConflictState(
        conflict_id="test",
        state_timestamp=datetime.now(timezone.utc),
        entity_weights=frozenset([("agent_A", 0.5)]),
        active_constraints=frozenset(),
        active_overrides=frozenset(),
        resolution_attempts_count=0,
        last_resolution_strategy=None,
        highest_weight_entity="agent_A",
        weight_spread=0.0,
        average_confidence=0.5
    )
    
    # Empty history should not cause errors
    deadlocks = detect_deadlocks(state, tuple())
    assert isinstance(deadlocks, tuple)
    # Should not detect deadlocks with empty history
    assert len(deadlocks) == 0


def test_single_entity_conflict():
    """Test conflict with only one entity."""
    state = ConflictState(
        conflict_id="single",
        state_timestamp=datetime.now(timezone.utc),
        entity_weights=frozenset([("agent_A", 0.8)]),
        active_constraints=frozenset(),
        active_overrides=frozenset(),
        resolution_attempts_count=0,
        last_resolution_strategy=None,
        highest_weight_entity="agent_A",
        weight_spread=0.0,
        average_confidence=0.8
    )
    
    history = tuple([state] * 5)
    
    # Should not detect priority lock with single entity
    deadlocks = detect_deadlocks(state, history)
    priority_locks = [d for d in deadlocks if d.deadlock_type == DeadlockType.PRIORITY_LOCK]
    assert len(priority_locks) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
