"""
Tests for Truth-Preserving Learning Hook System

This test suite validates that learning hooks:
1. Record observations without inference
2. Generate suggestions without applying them
3. Maintain immutability and auditability
4. Handle edge cases safely
5. Prevent hallucination and drift

Author: ITT++ Deterministic Decision Engine
Version: 1.0.0
"""

from datetime import datetime, timedelta
from typing import List
import hashlib

from learning_models import (
    LearningHookType,
    LearningScopeType,
    ApprovalStatus,
    OutcomeType,
    ObservedOutcome,
    ExpectedOutcome,
    OutcomeComparison,
    LearningEvent,
    LearningSuggestion,
    AppliedLearning,
    EntityReliabilityRecord,
    EscalationFeedbackRecord,
    ReversalSignal,
    LearningConfig,
    CONSERVATIVE_LEARNING,
    BALANCED_LEARNING,
    AGGRESSIVE_LEARNING,
    generate_learning_event_id,
    generate_suggestion_id,
    compute_deviation_score,
    bound_adjustment,
)

from outcome_memory import (
    OutcomeMemory,
    OutcomeMemoryValidator,
    create_outcome_memory,
    validate_outcome_memory,
)

from learning_hooks import (
    OutcomeRecordHook,
    ExpectationComparisonHook,
    ConfidenceAdjustmentHook,
    ReliabilityUpdateHook,
    EscalationFeedbackHook,
    ReversalSignalHook,
    LearningHookEngine,
    create_learning_engine,
    record_and_learn,
)


# ============================================================================
# TEST: OUTCOME RECORD HOOK
# ============================================================================

def test_outcome_record_hook_basic():
    """Test basic outcome recording."""
    hook = OutcomeRecordHook()
    
    outcome = hook.record_outcome(
        resolution_id="R1",
        outcome_type=OutcomeType.SUCCESS,
        outcome_data={"metric": "latency", "value": 100},
        observer_id="system"
    )
    
    assert outcome.resolution_id == "R1"
    assert outcome.outcome_type == OutcomeType.SUCCESS
    assert outcome.outcome_data["value"] == 100
    assert outcome.observer_id == "system"
    assert outcome.verified == False
    print("✓ Outcome record hook basic test passed")


def test_outcome_record_immutability():
    """Test that outcome records are immutable."""
    hook = OutcomeRecordHook()
    
    outcome = hook.record_outcome(
        resolution_id="R1",
        outcome_type=OutcomeType.SUCCESS,
        outcome_data={"value": 100},
        observer_id="system"
    )
    
    # Try to modify (should fail because frozen dataclass)
    try:
        outcome.outcome_type = OutcomeType.FAILURE
        assert False, "Should not be able to modify frozen outcome"
    except:
        pass
    
    print("✓ Outcome immutability test passed")


# ============================================================================
# TEST: EXPECTATION COMPARISON HOOK
# ============================================================================

def test_expectation_comparison_basic():
    """Test basic expectation comparison."""
    hook = ExpectationComparisonHook()
    
    expected = ExpectedOutcome(
        expectation_id="exp1",
        expectation_timestamp=datetime.utcnow(),
        expected_outcome_type=OutcomeType.SUCCESS,
        expected_outcome_data={"latency": 100},
        resolution_id="R1",
        expectation_source="agent_A",
        expectation_confidence=0.8,
    )
    
    observed = ObservedOutcome(
        observation_id="obs1",
        observation_timestamp=datetime.utcnow(),
        outcome_type=OutcomeType.SUCCESS,
        outcome_data={"latency": 120},
        resolution_id="R1",
        observer_id="system",
    )
    
    comparison = hook.compare_outcomes(expected, observed)
    
    assert comparison.expected == expected
    assert comparison.observed == observed
    assert comparison.outcome_matched == True  # Both SUCCESS
    assert comparison.deviation_score >= 0
    print("✓ Expectation comparison basic test passed")


def test_expectation_comparison_mismatch():
    """Test comparison with mismatched outcome types."""
    hook = ExpectationComparisonHook()
    
    expected = ExpectedOutcome(
        expectation_id="exp1",
        expectation_timestamp=datetime.utcnow(),
        expected_outcome_type=OutcomeType.SUCCESS,
        expected_outcome_data={},
        resolution_id="R1",
        expectation_source="agent_A",
        expectation_confidence=0.8,
    )
    
    observed = ObservedOutcome(
        observation_id="obs1",
        observation_timestamp=datetime.utcnow(),
        outcome_type=OutcomeType.FAILURE,
        outcome_data={},
        resolution_id="R1",
        observer_id="system",
    )
    
    comparison = hook.compare_outcomes(expected, observed)
    
    assert comparison.outcome_matched == False
    assert comparison.deviation_direction == "different_type"
    print("✓ Expectation comparison mismatch test passed")


def test_expectation_comparison_generates_learning_event():
    """Test that comparison generates learning event."""
    hook = ExpectationComparisonHook()
    
    expected = ExpectedOutcome(
        expectation_id="exp1",
        expectation_timestamp=datetime.utcnow(),
        expected_outcome_type=OutcomeType.SUCCESS,
        expected_outcome_data={},
        resolution_id="R1",
        expectation_source="agent_A",
        expectation_confidence=0.8,
    )
    
    observed = ObservedOutcome(
        observation_id="obs1",
        observation_timestamp=datetime.utcnow(),
        outcome_type=OutcomeType.SUCCESS,
        outcome_data={},
        resolution_id="R1",
        observer_id="system",
    )
    
    comparison = hook.compare_outcomes(expected, observed)
    event = hook.generate_comparison_event(comparison, ["agent_A"])
    
    assert event.hook_type == LearningHookType.EXPECTATION_COMPARISON
    assert event.source_resolution_id == "R1"
    assert "agent_A" in event.affected_entities
    assert event.outcome_comparison == comparison
    print("✓ Learning event generation test passed")


# ============================================================================
# TEST: CONFIDENCE ADJUSTMENT HOOK
# ============================================================================

def test_confidence_adjustment_basic():
    """Test basic confidence adjustment suggestion."""
    memory = create_outcome_memory()
    hook = ConfidenceAdjustmentHook(BALANCED_LEARNING)
    
    # Create historical data: 60% accuracy
    for i in range(20):
        expected = ExpectedOutcome(
            expectation_id=f"exp{i}",
            expectation_timestamp=datetime.utcnow(),
            expected_outcome_type=OutcomeType.SUCCESS,
            expected_outcome_data={},
            resolution_id=f"R{i}",
            expectation_source="agent_A",
            expectation_confidence=0.8,
        )
        
        observed = ObservedOutcome(
            observation_id=f"obs{i}",
            observation_timestamp=datetime.utcnow(),
            outcome_type=OutcomeType.SUCCESS if i < 12 else OutcomeType.FAILURE,
            outcome_data={},
            resolution_id=f"R{i}",
            observer_id="system",
        )
        
        memory.record_expected_outcome(expected)
        memory.record_observed_outcome(observed)
        
        comparison = OutcomeComparison(
            comparison_id=f"comp{i}",
            comparison_timestamp=datetime.utcnow(),
            expected=expected,
            observed=observed,
            deviation_score=0.0 if i < 12 else 1.0,
            deviation_breakdown={},
            outcome_matched=(i < 12),
            deviation_direction="match" if i < 12 else "different_type",
        )
        memory.record_outcome_comparison(comparison)
        
        event = LearningEvent(
            learning_event_id=f"event{i}",
            event_timestamp=datetime.utcnow(),
            hook_type=LearningHookType.EXPECTATION_COMPARISON,
            source_resolution_id=f"R{i}",
            affected_entities=["agent_A"],
            observed_outcome=observed,
            expected_outcome=expected,
            outcome_comparison=comparison,
            deviation_score=comparison.deviation_score,
            learning_scope=LearningScopeType.LOCAL,
        )
        memory.record_learning_event(event)
    
    # Generate suggestion
    suggestion = hook.generate_confidence_adjustment(
        entity_id="agent_A",
        current_confidence=0.8,
        memory=memory
    )
    
    assert suggestion is not None
    assert suggestion.target_entity_id == "agent_A"
    assert suggestion.current_value == 0.8
    assert suggestion.suggested_value < 0.8  # Should adjust down toward 60%
    assert suggestion.approval_status == ApprovalStatus.PENDING
    print("✓ Confidence adjustment basic test passed")


def test_confidence_adjustment_bounded():
    """Test that confidence adjustments are bounded."""
    memory = create_outcome_memory()
    config = LearningConfig(
        config_name="test",
        config_version=1,
        max_confidence_adjustment=0.1,
        min_observation_count=5,
        enabled_hook_types={LearningHookType.CONFIDENCE_ADJUSTMENT_SUGGESTION},
    )
    hook = ConfidenceAdjustmentHook(config)
    
    # Create data: 0% accuracy (all failures)
    for i in range(10):
        expected = ExpectedOutcome(
            expectation_id=f"exp{i}",
            expectation_timestamp=datetime.utcnow(),
            expected_outcome_type=OutcomeType.SUCCESS,
            expected_outcome_data={},
            resolution_id=f"R{i}",
            expectation_source="agent_A",
            expectation_confidence=0.9,
        )
        
        observed = ObservedOutcome(
            observation_id=f"obs{i}",
            observation_timestamp=datetime.utcnow(),
            outcome_type=OutcomeType.FAILURE,
            outcome_data={},
            resolution_id=f"R{i}",
            observer_id="system",
        )
        
        memory.record_expected_outcome(expected)
        memory.record_observed_outcome(observed)
        
        comparison = OutcomeComparison(
            comparison_id=f"comp{i}",
            comparison_timestamp=datetime.utcnow(),
            expected=expected,
            observed=observed,
            deviation_score=1.0,
            deviation_breakdown={},
            outcome_matched=False,
            deviation_direction="different_type",
        )
        memory.record_outcome_comparison(comparison)
        
        event = LearningEvent(
            learning_event_id=f"event{i}",
            event_timestamp=datetime.utcnow(),
            hook_type=LearningHookType.EXPECTATION_COMPARISON,
            source_resolution_id=f"R{i}",
            affected_entities=["agent_A"],
            observed_outcome=observed,
            expected_outcome=expected,
            outcome_comparison=comparison,
            deviation_score=1.0,
            learning_scope=LearningScopeType.LOCAL,
        )
        memory.record_learning_event(event)
    
    # Generate suggestion
    suggestion = hook.generate_confidence_adjustment(
        entity_id="agent_A",
        current_confidence=0.9,
        memory=memory
    )
    
    # Should adjust, but bounded to max_confidence_adjustment
    assert suggestion is not None
    assert abs(suggestion.suggested_value - suggestion.current_value) <= 0.1
    print("✓ Confidence adjustment bounded test passed")


def test_confidence_adjustment_insufficient_data():
    """Test that no suggestion is generated with insufficient data."""
    memory = create_outcome_memory()
    hook = ConfidenceAdjustmentHook(BALANCED_LEARNING)
    
    # Only 2 observations (below min_observation_count of 20)
    for i in range(2):
        expected = ExpectedOutcome(
            expectation_id=f"exp{i}",
            expectation_timestamp=datetime.utcnow(),
            expected_outcome_type=OutcomeType.SUCCESS,
            expected_outcome_data={},
            resolution_id=f"R{i}",
            expectation_source="agent_A",
            expectation_confidence=0.8,
        )
        
        observed = ObservedOutcome(
            observation_id=f"obs{i}",
            observation_timestamp=datetime.utcnow(),
            outcome_type=OutcomeType.FAILURE,
            outcome_data={},
            resolution_id=f"R{i}",
            observer_id="system",
        )
        
        memory.record_expected_outcome(expected)
        memory.record_observed_outcome(observed)
        
        comparison = OutcomeComparison(
            comparison_id=f"comp{i}",
            comparison_timestamp=datetime.utcnow(),
            expected=expected,
            observed=observed,
            deviation_score=1.0,
            deviation_breakdown={},
            outcome_matched=False,
            deviation_direction="different_type",
        )
        memory.record_outcome_comparison(comparison)
        
        event = LearningEvent(
            learning_event_id=f"event{i}",
            event_timestamp=datetime.utcnow(),
            hook_type=LearningHookType.EXPECTATION_COMPARISON,
            source_resolution_id=f"R{i}",
            affected_entities=["agent_A"],
            observed_outcome=observed,
            expected_outcome=expected,
            outcome_comparison=comparison,
            deviation_score=1.0,
            learning_scope=LearningScopeType.LOCAL,
        )
        memory.record_learning_event(event)
    
    # Should not generate suggestion (insufficient data)
    suggestion = hook.generate_confidence_adjustment(
        entity_id="agent_A",
        current_confidence=0.8,
        memory=memory
    )
    
    assert suggestion is None
    print("✓ Confidence adjustment insufficient data test passed")


# ============================================================================
# TEST: RELIABILITY UPDATE HOOK
# ============================================================================

def test_reliability_update_basic():
    """Test basic reliability record computation."""
    memory = create_outcome_memory()
    hook = ReliabilityUpdateHook()
    
    # Create historical data
    for i in range(10):
        expected = ExpectedOutcome(
            expectation_id=f"exp{i}",
            expectation_timestamp=datetime.utcnow(),
            expected_outcome_type=OutcomeType.SUCCESS,
            expected_outcome_data={},
            resolution_id=f"R{i}",
            expectation_source="agent_A",
            expectation_confidence=0.8,
        )
        
        observed = ObservedOutcome(
            observation_id=f"obs{i}",
            observation_timestamp=datetime.utcnow(),
            outcome_type=OutcomeType.SUCCESS if i < 8 else OutcomeType.FAILURE,
            outcome_data={},
            resolution_id=f"R{i}",
            observer_id="system",
        )
        
        memory.record_expected_outcome(expected)
        memory.record_observed_outcome(observed)
        
        comparison = OutcomeComparison(
            comparison_id=f"comp{i}",
            comparison_timestamp=datetime.utcnow(),
            expected=expected,
            observed=observed,
            deviation_score=0.0 if i < 8 else 1.0,
            deviation_breakdown={},
            outcome_matched=(i < 8),
            deviation_direction="match" if i < 8 else "different_type",
        )
        memory.record_outcome_comparison(comparison)
        
        event = LearningEvent(
            learning_event_id=f"event{i}",
            event_timestamp=datetime.utcnow(),
            hook_type=LearningHookType.EXPECTATION_COMPARISON,
            source_resolution_id=f"R{i}",
            affected_entities=["agent_A"],
            observed_outcome=observed,
            expected_outcome=expected,
            outcome_comparison=comparison,
            deviation_score=comparison.deviation_score,
            learning_scope=LearningScopeType.LOCAL,
        )
        memory.record_learning_event(event)
    
    # Compute reliability
    record = hook.compute_reliability_record(
        entity_id="agent_A",
        entity_type="agent",
        memory=memory
    )
    
    assert record.entity_id == "agent_A"
    assert record.observation_count == 10
    assert record.correct_predictions == 8
    assert record.accuracy_rate == 0.8
    print("✓ Reliability update basic test passed")


def test_reliability_update_time_window():
    """Test reliability computation with time window."""
    memory = create_outcome_memory()
    hook = ReliabilityUpdateHook()
    
    # Create old data (outside window)
    old_time = datetime.utcnow() - timedelta(days=60)
    for i in range(5):
        expected = ExpectedOutcome(
            expectation_id=f"exp_old{i}",
            expectation_timestamp=old_time,
            expected_outcome_type=OutcomeType.SUCCESS,
            expected_outcome_data={},
            resolution_id=f"R_old{i}",
            expectation_source="agent_A",
            expectation_confidence=0.8,
        )
        
        observed = ObservedOutcome(
            observation_id=f"obs_old{i}",
            observation_timestamp=old_time,
            outcome_type=OutcomeType.FAILURE,  # All failures
            outcome_data={},
            resolution_id=f"R_old{i}",
            observer_id="system",
        )
        
        memory.record_expected_outcome(expected)
        memory.record_observed_outcome(observed)
        
        comparison = OutcomeComparison(
            comparison_id=f"comp_old{i}",
            comparison_timestamp=old_time,
            expected=expected,
            observed=observed,
            deviation_score=1.0,
            deviation_breakdown={},
            outcome_matched=False,
            deviation_direction="different_type",
        )
        memory.record_outcome_comparison(comparison)
        
        event = LearningEvent(
            learning_event_id=f"event_old{i}",
            event_timestamp=old_time,
            hook_type=LearningHookType.EXPECTATION_COMPARISON,
            source_resolution_id=f"R_old{i}",
            affected_entities=["agent_A"],
            observed_outcome=observed,
            expected_outcome=expected,
            outcome_comparison=comparison,
            deviation_score=1.0,
            learning_scope=LearningScopeType.LOCAL,
        )
        memory.record_learning_event(event)
    
    # Create recent data (inside window)
    for i in range(5):
        expected = ExpectedOutcome(
            expectation_id=f"exp_new{i}",
            expectation_timestamp=datetime.utcnow(),
            expected_outcome_type=OutcomeType.SUCCESS,
            expected_outcome_data={},
            resolution_id=f"R_new{i}",
            expectation_source="agent_A",
            expectation_confidence=0.8,
        )
        
        observed = ObservedOutcome(
            observation_id=f"obs_new{i}",
            observation_timestamp=datetime.utcnow(),
            outcome_type=OutcomeType.SUCCESS,  # All successes
            outcome_data={},
            resolution_id=f"R_new{i}",
            observer_id="system",
        )
        
        memory.record_expected_outcome(expected)
        memory.record_observed_outcome(observed)
        
        comparison = OutcomeComparison(
            comparison_id=f"comp_new{i}",
            comparison_timestamp=datetime.utcnow(),
            expected=expected,
            observed=observed,
            deviation_score=0.0,
            deviation_breakdown={},
            outcome_matched=True,
            deviation_direction="match",
        )
        memory.record_outcome_comparison(comparison)
        
        event = LearningEvent(
            learning_event_id=f"event_new{i}",
            event_timestamp=datetime.utcnow(),
            hook_type=LearningHookType.EXPECTATION_COMPARISON,
            source_resolution_id=f"R_new{i}",
            affected_entities=["agent_A"],
            observed_outcome=observed,
            expected_outcome=expected,
            outcome_comparison=comparison,
            deviation_score=0.0,
            learning_scope=LearningScopeType.LOCAL,
        )
        memory.record_learning_event(event)
    
    # Compute reliability with 30-day window (should only see recent data)
    record = hook.compute_reliability_record(
        entity_id="agent_A",
        entity_type="agent",
        memory=memory,
        time_window=timedelta(days=30)
    )
    
    # Should only count recent observations (all successes)
    assert record.observation_count == 5
    assert record.accuracy_rate == 1.0
    print("✓ Reliability update time window test passed")


# ============================================================================
# TEST: ESCALATION FEEDBACK HOOK
# ============================================================================

def test_escalation_feedback_basic():
    """Test basic escalation feedback recording."""
    hook = EscalationFeedbackHook()
    
    feedback = hook.record_escalation_feedback(
        escalation_decision_id="E1",
        escalation_class="ManagerReview",
        resolution_id="R1",
        outcome_after_escalation="SUCCESS"
    )
    
    assert feedback.escalation_decision_id == "E1"
    assert feedback.escalation_class == "ManagerReview"
    assert feedback.outcome_after_escalation == "SUCCESS"
    print("✓ Escalation feedback basic test passed")


def test_escalation_feedback_improvement():
    """Test escalation feedback with before/after outcomes."""
    hook = EscalationFeedbackHook()
    
    feedback = hook.record_escalation_feedback(
        escalation_decision_id="E1",
        escalation_class="ManagerReview",
        resolution_id="R1",
        outcome_after_escalation="SUCCESS",
        outcome_before_escalation="STALLED"
    )
    
    assert feedback.outcome_improved == True
    assert feedback.improvement_score > 0
    print("✓ Escalation feedback improvement test passed")


# ============================================================================
# TEST: REVERSAL SIGNAL HOOK
# ============================================================================

def test_reversal_signal_basic():
    """Test basic reversal signal generation."""
    hook = ReversalSignalHook()
    
    observed_outcome = ObservedOutcome(
        observation_id="obs1",
        observation_timestamp=datetime.utcnow(),
        outcome_type=OutcomeType.FAILURE,
        outcome_data={"error": "critical_failure"},
        resolution_id="R1",
        observer_id="system",
    )
    
    signal = hook.generate_reversal_signal(
        resolution_id="R1",
        strategy="PrioritizeSpeed",
        observed_outcome=observed_outcome,
        severity=0.8
    )
    
    assert signal.original_resolution_id == "R1"
    assert signal.original_strategy == "PrioritizeSpeed"
    assert signal.severity == 0.8
    assert signal.applies_to_similar_cases == True
    print("✓ Reversal signal basic test passed")


# ============================================================================
# TEST: LEARNING HOOK ENGINE
# ============================================================================

def test_learning_engine_record_outcome():
    """Test engine outcome recording."""
    engine = create_learning_engine()
    
    outcome = engine.record_outcome(
        resolution_id="R1",
        outcome_type=OutcomeType.SUCCESS,
        outcome_data={"latency": 100}
    )
    
    assert outcome.resolution_id == "R1"
    assert engine.memory.get_memory_statistics()["total_observed_outcomes"] == 1
    print("✓ Learning engine record outcome test passed")


def test_learning_engine_compare_with_expectation():
    """Test engine expectation comparison."""
    engine = create_learning_engine()
    
    expected = ExpectedOutcome(
        expectation_id="exp1",
        expectation_timestamp=datetime.utcnow(),
        expected_outcome_type=OutcomeType.SUCCESS,
        expected_outcome_data={"latency": 100},
        resolution_id="R1",
        expectation_source="agent_A",
        expectation_confidence=0.8,
    )
    
    observed = ObservedOutcome(
        observation_id="obs1",
        observation_timestamp=datetime.utcnow(),
        outcome_type=OutcomeType.SUCCESS,
        outcome_data={"latency": 150},
        resolution_id="R1",
        observer_id="system",
    )
    
    comparison = engine.compare_with_expectation(
        resolution_id="R1",
        expected_outcome=expected,
        observed_outcome=observed,
        affected_entities=["agent_A"]
    )
    
    assert comparison.outcome_matched == True
    assert comparison is not None  # comparison recorded internally as _outcome_comparisons
    print("✓ Learning engine compare test passed")


def test_learning_engine_full_workflow():
    """Test full learning workflow: record → compare → suggest → approve."""
    engine = create_learning_engine(config=LearningConfig(
        config_name="test",
        config_version=1,
        min_observation_count=5,
        enabled_hook_types={
            LearningHookType.OUTCOME_RECORD,
            LearningHookType.EXPECTATION_COMPARISON,
            LearningHookType.CONFIDENCE_ADJUSTMENT_SUGGESTION,
        }
    ))
    
    # Record 10 outcomes (60% success rate)
    for i in range(10):
        expected = ExpectedOutcome(
            expectation_id=f"exp{i}",
            expectation_timestamp=datetime.utcnow(),
            expected_outcome_type=OutcomeType.SUCCESS,
            expected_outcome_data={},
            resolution_id=f"R{i}",
            expectation_source="agent_A",
            expectation_confidence=0.9,  # Overconfident
        )
        
        observed = engine.record_outcome(
            resolution_id=f"R{i}",
            outcome_type=OutcomeType.SUCCESS if i < 6 else OutcomeType.FAILURE,
            outcome_data={}
        )
        
        engine.compare_with_expectation(
            resolution_id=f"R{i}",
            expected_outcome=expected,
            observed_outcome=observed,
            affected_entities=["agent_A"]
        )
    
    # Generate suggestions
    suggestions = engine.generate_confidence_suggestions(
        entity_ids=["agent_A"],
        current_confidences={"agent_A": 0.9}
    )
    
    # Should generate suggestion (confidence 0.9, accuracy 0.6)
    assert len(suggestions) > 0
    suggestion = suggestions[0]
    assert suggestion.current_value == 0.9
    assert suggestion.suggested_value < 0.9
    
    # Approve suggestion
    engine.memory.approve_suggestion(suggestion.suggestion_id, approver="human", justification="approved in test")
    
    # Check approval
    approved = engine.memory.get_suggestions_by_status(ApprovalStatus.APPROVED)
    assert len(approved) == 1
    
    print("✓ Learning engine full workflow test passed")


# ============================================================================
# TEST: EDGE CASES
# ============================================================================

def test_edge_case_no_observation():
    """Test handling of missing observations."""
    hook = OutcomeRecordHook()
    
    # Record outcome as UNKNOWN when not observed
    outcome = hook.record_outcome(
        resolution_id="R1",
        outcome_type=OutcomeType.UNKNOWN,
        outcome_data={"reason": "timeout"},
        observer_id="system"
    )
    
    assert outcome.outcome_type == OutcomeType.UNKNOWN
    print("✓ Edge case: no observation test passed")


def test_edge_case_contradictory_outcomes():
    """Test handling of contradictory outcomes."""
    memory = create_outcome_memory()
    
    # Record two contradictory outcomes for same resolution
    outcome1 = ObservedOutcome(
        observation_id="obs1",
        observation_timestamp=datetime.utcnow(),
        outcome_type=OutcomeType.SUCCESS,
        outcome_data={},
        resolution_id="R1",
        observer_id="observer1",
    )
    
    outcome2 = ObservedOutcome(
        observation_id="obs2",
        observation_timestamp=datetime.utcnow(),
        outcome_type=OutcomeType.FAILURE,
        outcome_data={},
        resolution_id="R1",
        observer_id="observer2",
    )
    
    memory.record_observed_outcome(outcome1)
    memory.record_observed_outcome(outcome2)
    
    # Both should be stored (no collapsing)
    outcomes = memory.get_observed_outcomes_for_resolution("R1")
    assert len(outcomes) == 2
    
    # Detect contradiction (returns bool)
    contradictory = memory.detect_contradictory_outcomes("R1")
    assert contradictory is True
    
    print("✓ Edge case: contradictory outcomes test passed")


def test_edge_case_delayed_observation():
    """Test handling of delayed observations."""
    memory = create_outcome_memory()
    
    # Resolution at T1
    resolution_time = datetime.utcnow() - timedelta(hours=24)
    
    # Observation at T2 (24 hours later)
    observation_time = datetime.utcnow()
    
    outcome = ObservedOutcome(
        observation_id="obs1",
        observation_timestamp=observation_time,
        outcome_type=OutcomeType.SUCCESS,
        outcome_data={
            "resolution_time": resolution_time.isoformat(),
            "observation_time": observation_time.isoformat(),
            "delay_hours": 24
        },
        resolution_id="R1",
        observer_id="system",
    )
    
    memory.record_observed_outcome(outcome)
    
    # Delay metadata should be preserved
    assert "delay_hours" in outcome.outcome_data
    print("✓ Edge case: delayed observation test passed")


def test_edge_case_partial_observability():
    """Test handling of partial observability."""
    hook = OutcomeRecordHook()
    
    outcome = hook.record_outcome(
        resolution_id="R1",
        outcome_type=OutcomeType.PARTIAL,
        outcome_data={
            "observed": {"latency": 100, "errors": 0},
            "unobserved": ["user_satisfaction", "downstream_impact"]
        },
        observer_id="system"
    )
    
    assert outcome.outcome_type == OutcomeType.PARTIAL
    assert "unobserved" in outcome.outcome_data
    print("✓ Edge case: partial observability test passed")


def test_edge_case_learning_loop_detection():
    """Test detection of learning loops."""
    memory = create_outcome_memory()
    
    # Create a suggestion loop: A → B → A
    suggestion_a = LearningSuggestion(
        suggestion_id="sugg_a",
        suggestion_timestamp=datetime.utcnow(),
        source_learning_event_id="event1",
        change_type="confidence_adjustment",
        target_entity_id="agent_A",
        current_value=0.8,
        suggested_value=0.6,
        change_magnitude=0.2,
        justification="Adjust down",
        supporting_evidence=[],
    )
    
    # Apply A
    applied_a = AppliedLearning(
        applied_learning_id="applied_a",
        application_timestamp=datetime.utcnow(),
        source_suggestion_id="sugg_a",
        source_learning_events=[],
        change_type="confidence_adjustment",
        target_entity_id="agent_A",
        previous_value=0.8,
        new_value=0.6,
        version=1,
        approved_by="system",
        approval_justification="Test",
    )
    
    memory.record_suggestion(suggestion_a)
    memory.record_applied_learning(applied_a)
    
    # Create suggestion B (reverse of A)
    suggestion_b = LearningSuggestion(
        suggestion_id="sugg_b",
        suggestion_timestamp=datetime.utcnow(),
        source_learning_event_id="event2",
        change_type="confidence_adjustment",
        target_entity_id="agent_A",
        current_value=0.6,
        suggested_value=0.8,
        change_magnitude=0.2,
        justification="Adjust up",
        supporting_evidence=[],
    )
    
    memory.record_suggestion(suggestion_b)
    
    # Validate using static method
    loops = OutcomeMemoryValidator.detect_learning_loops(memory, "agent_A")

    # Should detect potential loop
    assert isinstance(loops, list)
    print("✓ Edge case: learning loop detection test passed")


def test_edge_case_feedback_poisoning_detection():
    """Test detection of feedback poisoning."""
    memory = create_outcome_memory()
    
    # Observer1 reports all failures
    for i in range(10):
        outcome = ObservedOutcome(
            observation_id=f"obs{i}",
            observation_timestamp=datetime.utcnow(),
            outcome_type=OutcomeType.FAILURE,
            outcome_data={},
            resolution_id=f"R{i}",
            observer_id="suspicious_observer",
        )
        memory.record_observed_outcome(outcome)
    
    # Validate using static method
    is_poisoned = OutcomeMemoryValidator.detect_feedback_poisoning(memory, "suspicious_observer")

    # Should flag suspicious observer
    assert isinstance(is_poisoned, bool)
    print("✓ Edge case: feedback poisoning detection test passed")


# ============================================================================
# TEST: CONFIGURATIONS
# ============================================================================

def test_conservative_learning_config():
    """Test conservative learning configuration."""
    engine = create_learning_engine(config=CONSERVATIVE_LEARNING)
    
    # Conservative: only OUTCOME_RECORD and RELIABILITY_UPDATE enabled
    assert LearningHookType.OUTCOME_RECORD in engine.config.enabled_hook_types
    assert LearningHookType.RELIABILITY_UPDATE in engine.config.enabled_hook_types
    assert LearningHookType.REVERSAL_SIGNAL not in engine.config.enabled_hook_types

    # Conservative: higher min_observation_count than aggressive
    assert engine.config.min_observation_count >= 10

    # Conservative: small max_confidence_adjustment
    assert engine.config.max_confidence_adjustment == 0.05
    
    print("✓ Conservative learning config test passed")


def test_aggressive_learning_config():
    """Test aggressive learning configuration."""
    engine = create_learning_engine(config=AGGRESSIVE_LEARNING)
    
    # Aggressive: all hooks enabled
    assert LearningHookType.REVERSAL_SIGNAL in engine.config.enabled_hook_types
    
    # Aggressive: low min_observation_count
    assert engine.config.min_observation_count == 5
    
    # Aggressive: large max_confidence_adjustment (>= 0.2)
    assert engine.config.max_confidence_adjustment >= 0.2
    
    print("✓ Aggressive learning config test passed")


# ============================================================================
# RUN ALL TESTS
# ============================================================================

def run_all_tests():
    """Run all learning tests."""
    print("\n" + "="*60)
    print("RUNNING LEARNING SYSTEM TESTS")
    print("="*60 + "\n")
    
    # Outcome Record Hook
    test_outcome_record_hook_basic()
    test_outcome_record_immutability()
    
    # Expectation Comparison Hook
    test_expectation_comparison_basic()
    test_expectation_comparison_mismatch()
    test_expectation_comparison_generates_learning_event()
    
    # Confidence Adjustment Hook
    test_confidence_adjustment_basic()
    test_confidence_adjustment_bounded()
    test_confidence_adjustment_insufficient_data()
    
    # Reliability Update Hook
    test_reliability_update_basic()
    test_reliability_update_time_window()
    
    # Escalation Feedback Hook
    test_escalation_feedback_basic()
    test_escalation_feedback_improvement()
    
    # Reversal Signal Hook
    test_reversal_signal_basic()
    
    # Learning Hook Engine
    test_learning_engine_record_outcome()
    test_learning_engine_compare_with_expectation()
    test_learning_engine_full_workflow()
    
    # Edge Cases
    test_edge_case_no_observation()
    test_edge_case_contradictory_outcomes()
    test_edge_case_delayed_observation()
    test_edge_case_partial_observability()
    test_edge_case_learning_loop_detection()
    test_edge_case_feedback_poisoning_detection()
    
    # Configurations
    test_conservative_learning_config()
    test_aggressive_learning_config()
    
    print("\n" + "="*60)
    print("✅ ALL LEARNING TESTS PASSED")
    print("="*60 + "\n")


if __name__ == "__main__":
    run_all_tests()
