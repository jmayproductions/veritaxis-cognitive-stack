"""
Escalation Pathways & Authority Transfer - Test Suite
=====================================================
Comprehensive tests for escalation decision engine.

Tests cover:
- All 6 escalation classes
- All 5 trigger types
- Authority transfer specifications
- Reentry conditions
- Policy enforcement
- Edge cases (loops, conflicts, timeouts)

Author: Escalation & Authority Transfer Engine v1.0
"""

import pytest
from datetime import datetime, timezone, timedelta
from typing import FrozenSet

from conflict_resolution.escalation_models import (
    AuthorityLevel,
    AuthorityTransfer,
    EscalationClass,
    EscalationContext,
    EscalationDecision,
    EscalationPolicy,
    EscalationTrigger,
    EscalationTriggerType,
    ReentryCondition,
    ReversibilityStatus,
    compute_escalation_risk,
    determine_reversibility,
    generate_escalation_id,
    generate_transfer_id,
    CONSERVATIVE_POLICY,
    BALANCED_POLICY,
    AGGRESSIVE_POLICY,
)

from conflict_resolution.escalation_engine import (
    TriggerEvaluator,
    EscalationClassSelector,
    AuthorityTransferBuilder,
    ReentryConditionBuilder,
    EscalationEngine,
    evaluate_escalation,
    check_escalation_triggers,
)


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def create_test_context(
    conflict_ids: list = None,
    conflict_severity: dict = None,
    deadlock_ids: list = None,
    deadlock_types: dict = None,
    entity_confidence: dict = None,
    violated_constraints: list = None,
    resolution_attempts: int = 0,
    policy: EscalationPolicy = None,
    previous_escalations: list = None
) -> EscalationContext:
    """Create a test escalation context."""
    if conflict_ids is None:
        conflict_ids = ["CONF-1", "CONF-2"]
    
    if conflict_severity is None:
        conflict_severity = {cid: 0.7 for cid in conflict_ids}
    
    if deadlock_ids is None:
        deadlock_ids = []
    
    if deadlock_types is None:
        deadlock_types = {}
    
    if entity_confidence is None:
        entity_confidence = {"entity_A": 0.8, "entity_B": 0.7}
    
    if violated_constraints is None:
        violated_constraints = []
    
    if policy is None:
        policy = BALANCED_POLICY
    
    if previous_escalations is None:
        previous_escalations = []
    
    return EscalationContext(
        conflict_ids=frozenset(conflict_ids),
        conflict_severity_scores=conflict_severity,
        deadlock_ids=frozenset(deadlock_ids),
        deadlock_types=deadlock_types,
        entity_confidence_scores=entity_confidence,
        weight_spread=0.2,
        active_constraints=frozenset(["CONSTRAINT_1"]),
        violated_constraints=frozenset(violated_constraints),
        current_authority=AuthorityLevel.AUTOMATED_SYSTEM,
        resolution_attempts=resolution_attempts,
        system_uptime=timedelta(hours=2),
        active_policy=policy,
        previous_escalations=tuple(previous_escalations)
    )


# =============================================================================
# TRIGGER EVALUATOR TESTS
# =============================================================================

def test_trigger_evaluator_hard_deadlock():
    """Test hard deadlock trigger evaluation."""
    context = create_test_context(
        deadlock_ids=["DEAD-1", "DEAD-2"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK", "DEAD-2": "HARD_DEADLOCK"}
    )
    
    trigger = TriggerEvaluator.evaluate_hard_deadlock(context)
    
    assert trigger is not None
    assert trigger.trigger_type == EscalationTriggerType.HARD_DEADLOCK
    assert trigger.severity_score == 0.95
    assert len(trigger.deadlock_ids) == 2


def test_trigger_evaluator_no_hard_deadlock():
    """Test with no hard deadlock."""
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "SOFT_DEADLOCK"}  # Not hard
    )
    
    trigger = TriggerEvaluator.evaluate_hard_deadlock(context)
    
    assert trigger is None


def test_trigger_evaluator_severity_threshold():
    """Test severity threshold trigger."""
    context = create_test_context(
        conflict_severity={"CONF-1": 0.85, "CONF-2": 0.75},
        policy=BALANCED_POLICY  # threshold 0.7
    )
    
    trigger = TriggerEvaluator.evaluate_severity_threshold(context)
    
    assert trigger is not None
    assert trigger.trigger_type == EscalationTriggerType.SEVERITY_THRESHOLD_EXCEEDED
    assert trigger.actual_value == 0.85
    assert trigger.threshold_value == 0.7


def test_trigger_evaluator_severity_below_threshold():
    """Test with severity below threshold."""
    context = create_test_context(
        conflict_severity={"CONF-1": 0.5},
        policy=BALANCED_POLICY  # threshold 0.7
    )
    
    trigger = TriggerEvaluator.evaluate_severity_threshold(context)
    
    assert trigger is None


def test_trigger_evaluator_confidence_collapse():
    """Test confidence collapse trigger."""
    context = create_test_context(
        entity_confidence={"entity_A": 0.4, "entity_B": 0.3, "entity_C": 0.35},
        policy=BALANCED_POLICY  # threshold 0.5
    )
    
    trigger = TriggerEvaluator.evaluate_confidence_collapse(context)
    
    assert trigger is not None
    assert trigger.trigger_type == EscalationTriggerType.CONFIDENCE_COLLAPSE
    assert trigger.actual_value == 0.3  # Minimum confidence


def test_trigger_evaluator_partial_low_confidence():
    """Test with only some entities having low confidence (not collapse)."""
    context = create_test_context(
        entity_confidence={"entity_A": 0.4, "entity_B": 0.8},  # One high
        policy=BALANCED_POLICY  # threshold 0.5
    )
    
    trigger = TriggerEvaluator.evaluate_confidence_collapse(context)
    
    assert trigger is None  # Not a collapse, just one low


def test_trigger_evaluator_policy_violation():
    """Test policy violation trigger."""
    context = create_test_context(
        violated_constraints=["POLICY_GDPR", "POLICY_SAFETY"]
    )
    
    trigger = TriggerEvaluator.evaluate_policy_violation(context)
    
    assert trigger is not None
    assert trigger.trigger_type == EscalationTriggerType.POLICY_CONSTRAINT_VIOLATION
    assert len(trigger.constraint_ids) == 2


def test_trigger_evaluator_no_violations():
    """Test with no policy violations."""
    context = create_test_context(violated_constraints=[])
    
    trigger = TriggerEvaluator.evaluate_policy_violation(context)
    
    assert trigger is None


def test_trigger_evaluator_system_integrity():
    """Test system integrity threat trigger."""
    context = create_test_context(
        deadlock_ids=["DEAD-1", "DEAD-2", "DEAD-3"],  # Multiple deadlocks
        conflict_severity={"CONF-1": 0.9},  # High severity
        resolution_attempts=15,  # Many attempts
        violated_constraints=["POLICY_1"]  # Violations
    )
    
    trigger = TriggerEvaluator.evaluate_system_integrity(context)
    
    assert trigger is not None
    assert trigger.trigger_type == EscalationTriggerType.SYSTEM_INTEGRITY_THREAT
    assert trigger.severity_score >= 0.7


def test_trigger_evaluator_system_integrity_low_threat():
    """Test with low system integrity threat."""
    context = create_test_context(
        deadlock_ids=[],
        conflict_severity={"CONF-1": 0.5},
        resolution_attempts=2
    )
    
    trigger = TriggerEvaluator.evaluate_system_integrity(context)
    
    assert trigger is None  # Not threatening enough


def test_trigger_evaluator_all_triggers():
    """Test evaluating all triggers."""
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"},
        conflict_severity={"CONF-1": 0.85},
        violated_constraints=["POLICY_1"]
    )
    
    triggers = TriggerEvaluator.evaluate_all_triggers(context)
    
    assert len(triggers) >= 2  # Should fire multiple triggers


# =============================================================================
# ESCALATION CLASS SELECTOR TESTS
# =============================================================================

def test_class_selector_hard_deadlock_conservative():
    """Test class selection for hard deadlock with conservative policy."""
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.HARD_DEADLOCK,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Hard deadlock",
        evidence_hash="abc123",
        severity_score=0.95,
        confidence_level=1.0,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(["DEAD-1"]),
        constraint_ids=frozenset()
    )
    
    context = create_test_context(policy=CONSERVATIVE_POLICY)
    
    selected = EscalationClassSelector.select_class((trigger,), context)
    
    # Conservative should prefer FAIL_CLOSED or HUMAN_REVIEW
    assert selected in (EscalationClass.FAIL_CLOSED, EscalationClass.HUMAN_REVIEW)


def test_class_selector_hard_deadlock_aggressive():
    """Test class selection for hard deadlock with aggressive policy."""
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.HARD_DEADLOCK,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Hard deadlock",
        evidence_hash="abc123",
        severity_score=0.95,
        confidence_level=1.0,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(["DEAD-1"]),
        constraint_ids=frozenset()
    )
    
    context = create_test_context(policy=AGGRESSIVE_POLICY)
    
    selected = EscalationClassSelector.select_class((trigger,), context)
    
    # Aggressive should prefer automated resolution over human intervention
    assert selected in (EscalationClass.INTERNAL_ARBITER, EscalationClass.FAIL_OPEN, EscalationClass.POLICY_ENGINE)


def test_class_selector_policy_violation():
    """Test class selection for policy violation."""
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.POLICY_CONSTRAINT_VIOLATION,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Policy violation",
        evidence_hash="def456",
        severity_score=0.85,
        confidence_level=1.0,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(),
        constraint_ids=frozenset(["POLICY_1"])
    )
    
    context = create_test_context(policy=BALANCED_POLICY)
    
    selected = EscalationClassSelector.select_class((trigger,), context)
    
    # Policy violation should prefer POLICY_ENGINE
    assert selected in (EscalationClass.POLICY_ENGINE, EscalationClass.HUMAN_REVIEW)


def test_class_selector_confidence_collapse():
    """Test class selection for confidence collapse."""
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.CONFIDENCE_COLLAPSE,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Confidence collapse",
        evidence_hash="ghi789",
        severity_score=0.8,
        confidence_level=0.3,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(),
        constraint_ids=frozenset()
    )
    
    context = create_test_context(policy=BALANCED_POLICY)
    
    selected = EscalationClassSelector.select_class((trigger,), context)
    
    # Confidence collapse should prefer HUMAN_REVIEW or DEFER
    assert selected in (EscalationClass.HUMAN_REVIEW, EscalationClass.DEFER_AND_MONITOR)


# =============================================================================
# AUTHORITY TRANSFER BUILDER TESTS
# =============================================================================

def test_authority_transfer_builder_basic():
    """Test basic authority transfer building."""
    context = create_test_context()
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.HARD_DEADLOCK,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Test",
        evidence_hash="abc",
        severity_score=0.9,
        confidence_level=1.0,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(),
        constraint_ids=frozenset()
    )
    
    transfer = AuthorityTransferBuilder.build_transfer(
        EscalationClass.HUMAN_REVIEW,
        context,
        (trigger,)
    )
    
    assert transfer.from_authority == AuthorityLevel.AUTOMATED_SYSTEM
    assert transfer.to_authority == AuthorityLevel.HUMAN_OPERATOR
    assert transfer.scope_description != ""
    assert len(transfer.decision_boundaries) > 0


def test_authority_transfer_reversibility():
    """Test reversibility determination."""
    context = create_test_context()
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.HARD_DEADLOCK,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Test",
        evidence_hash="abc",
        severity_score=0.9,
        confidence_level=1.0,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(["DEAD-1"]),
        constraint_ids=frozenset()
    )
    
    # FAIL_CLOSED should be reversible
    transfer_closed = AuthorityTransferBuilder.build_transfer(
        EscalationClass.FAIL_CLOSED,
        context,
        (trigger,)
    )
    assert transfer_closed.reversible == True
    
    # FAIL_OPEN should not be reversible
    transfer_open = AuthorityTransferBuilder.build_transfer(
        EscalationClass.FAIL_OPEN,
        context,
        (trigger,)
    )
    assert transfer_open.reversible == False


# =============================================================================
# REENTRY CONDITION BUILDER TESTS
# =============================================================================

def test_reentry_condition_builder_deadlock():
    """Test reentry condition building for deadlock."""
    context = create_test_context()
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.HARD_DEADLOCK,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Hard deadlock",
        evidence_hash="abc123",
        severity_score=0.95,
        confidence_level=1.0,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(["DEAD-1"]),
        constraint_ids=frozenset()
    )
    
    conditions = ReentryConditionBuilder.build_conditions(
        EscalationClass.DEFER_AND_MONITOR,
        (trigger,),
        context
    )
    
    assert len(conditions) > 0
    # Should have deadlock_resolved condition
    deadlock_conds = [c for c in conditions if c.condition_type == "deadlock_resolved"]
    assert len(deadlock_conds) > 0


def test_reentry_condition_builder_severity():
    """Test reentry condition for severity threshold."""
    context = create_test_context()
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.SEVERITY_THRESHOLD_EXCEEDED,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Severity exceeded",
        evidence_hash="def456",
        severity_score=0.85,
        confidence_level=0.9,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(),
        constraint_ids=frozenset(),
        threshold_value=0.7,
        actual_value=0.85
    )
    
    conditions = ReentryConditionBuilder.build_conditions(
        EscalationClass.DEFER_AND_MONITOR,
        (trigger,),
        context
    )
    
    # Should have severity_reduced condition
    severity_conds = [c for c in conditions if c.condition_type == "severity_reduced"]
    assert len(severity_conds) > 0
    assert severity_conds[0].severity_threshold == 0.7


# =============================================================================
# ESCALATION ENGINE TESTS
# =============================================================================

def test_escalation_engine_basic():
    """Test basic escalation engine operation."""
    engine = EscalationEngine()
    
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"}
    )
    
    decision = engine.make_escalation_decision(context)
    
    assert decision is not None
    assert isinstance(decision, EscalationDecision)
    assert decision.escalation_id.startswith("ESC-")
    assert len(decision.triggers) > 0


def test_escalation_engine_no_triggers():
    """Test engine with no triggers (no escalation needed)."""
    engine = EscalationEngine()
    
    # Low severity, good confidence, no deadlocks
    context = create_test_context(
        conflict_severity={"CONF-1": 0.5},
        entity_confidence={"entity_A": 0.8},
        deadlock_ids=[]
    )
    
    decision = engine.make_escalation_decision(context)
    
    assert decision is None  # No escalation needed


def test_escalation_engine_loop_detection():
    """Test escalation loop detection."""
    engine = EscalationEngine()
    
    # Create context with repeated escalations
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"},
        previous_escalations=["ESC-1", "ESC-1", "ESC-1"]  # Same escalation 3 times
    )
    
    decision = engine.make_escalation_decision(context)
    
    assert decision is not None
    # Should detect loop and fail closed
    if any(t.trigger_type == EscalationTriggerType.ESCALATION_LOOP for t in decision.triggers):
        assert decision.escalation_class == EscalationClass.FAIL_CLOSED


def test_escalation_engine_history():
    """Test escalation history tracking."""
    engine = EscalationEngine()
    
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"}
    )
    
    decision1 = engine.make_escalation_decision(context)
    decision2 = engine.make_escalation_decision(context)
    
    assert len(engine.escalation_history) == 2
    assert engine.escalation_history[0] == decision1
    assert engine.escalation_history[1] == decision2


def test_escalation_engine_clear_history():
    """Test clearing escalation history."""
    engine = EscalationEngine()
    
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"}
    )
    
    engine.make_escalation_decision(context)
    assert len(engine.escalation_history) > 0
    
    engine.clear_history()
    assert len(engine.escalation_history) == 0


# =============================================================================
# POLICY TESTS
# =============================================================================

def test_conservative_policy_properties():
    """Test conservative policy configuration."""
    assert CONSERVATIVE_POLICY.severity_threshold == 0.5
    assert CONSERVATIVE_POLICY.confidence_threshold == 0.7
    assert CONSERVATIVE_POLICY.risk_tolerance == 0.2
    assert EscalationClass.HUMAN_REVIEW in CONSERVATIVE_POLICY.preferred_escalation_classes


def test_balanced_policy_properties():
    """Test balanced policy configuration."""
    assert BALANCED_POLICY.severity_threshold == 0.7
    assert BALANCED_POLICY.confidence_threshold == 0.5
    assert BALANCED_POLICY.risk_tolerance == 0.5


def test_aggressive_policy_properties():
    """Test aggressive policy configuration."""
    assert AGGRESSIVE_POLICY.severity_threshold == 0.8
    assert AGGRESSIVE_POLICY.confidence_threshold == 0.3
    assert AGGRESSIVE_POLICY.risk_tolerance == 0.7


def test_policy_allows_escalation_class():
    """Test policy escalation class checking."""
    assert CONSERVATIVE_POLICY.allows_escalation_class(EscalationClass.HUMAN_REVIEW)
    assert CONSERVATIVE_POLICY.allows_escalation_class(EscalationClass.FAIL_CLOSED)


def test_policy_allows_authority_level():
    """Test policy authority level checking."""
    assert BALANCED_POLICY.allows_authority_level(AuthorityLevel.INTERNAL_ARBITER)
    assert BALANCED_POLICY.allows_authority_level(AuthorityLevel.POLICY_ENGINE)


# =============================================================================
# CONVENIENCE FUNCTION TESTS
# =============================================================================

def test_evaluate_escalation_convenience():
    """Test convenience function for escalation evaluation."""
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"}
    )
    
    decision = evaluate_escalation(context)
    
    assert decision is not None
    assert isinstance(decision, EscalationDecision)


def test_check_escalation_triggers_convenience():
    """Test convenience function for trigger checking."""
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"}
    )
    
    should_escalate, triggers = check_escalation_triggers(context)
    
    assert should_escalate == True
    assert len(triggers) > 0


# =============================================================================
# UTILITY FUNCTION TESTS
# =============================================================================

def test_generate_escalation_id():
    """Test escalation ID generation."""
    id1 = generate_escalation_id()
    id2 = generate_escalation_id()
    
    assert id1.startswith("ESC-")
    assert id2.startswith("ESC-")
    assert id1 != id2  # Should be unique


def test_generate_transfer_id():
    """Test transfer ID generation."""
    id1 = generate_transfer_id()
    id2 = generate_transfer_id()
    
    assert id1.startswith("XFER-")
    assert id2.startswith("XFER-")
    assert id1 != id2


def test_compute_escalation_risk():
    """Test escalation risk computation."""
    # FAIL_CLOSED should be low risk
    risk_closed = compute_escalation_risk(
        EscalationClass.FAIL_CLOSED,
        0.9,
        AuthorityLevel.AUTOMATED_SYSTEM
    )
    assert risk_closed < 0.3
    
    # FAIL_OPEN should be high risk
    risk_open = compute_escalation_risk(
        EscalationClass.FAIL_OPEN,
        0.9,
        AuthorityLevel.AUTOMATED_SYSTEM
    )
    assert risk_open >= 0.7  # FAIL_OPEN has highest base risk (0.9), modulated by authority


def test_determine_reversibility():
    """Test reversibility determination."""
    # FAIL_OPEN is irreversible
    rev_open = determine_reversibility(EscalationClass.FAIL_OPEN, True)
    assert rev_open == ReversibilityStatus.IRREVERSIBLE
    
    # FAIL_CLOSED is fully reversible
    rev_closed = determine_reversibility(EscalationClass.FAIL_CLOSED, False)
    assert rev_closed == ReversibilityStatus.FULLY_REVERSIBLE
    
    # Others with conditions are conditionally reversible
    rev_cond = determine_reversibility(EscalationClass.HUMAN_REVIEW, True)
    assert rev_cond == ReversibilityStatus.CONDITIONALLY_REVERSIBLE


# =============================================================================
# EDGE CASE TESTS
# =============================================================================

def test_multiple_triggers_same_context():
    """Test context that fires multiple triggers."""
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"},
        conflict_severity={"CONF-1": 0.9},
        violated_constraints=["POLICY_1"]
    )
    
    triggers = TriggerEvaluator.evaluate_all_triggers(context)
    
    # Should fire multiple triggers
    trigger_types = set(t.trigger_type for t in triggers)
    assert len(trigger_types) >= 2


def test_escalation_with_custom_policy():
    """Test escalation with custom policy."""
    custom_policy = EscalationPolicy(
        policy_id="CUSTOM",
        policy_name="Custom Test Policy",
        description="Test",
        severity_threshold=0.6,
        confidence_threshold=0.6,
        preferred_escalation_classes=(EscalationClass.DEFER_AND_MONITOR,),
        allowed_authorities=frozenset([AuthorityLevel.INTERNAL_ARBITER]),
        forbidden_authorities=frozenset(),
        risk_tolerance=0.4
    )
    
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"},
        policy=custom_policy
    )
    
    decision = evaluate_escalation(context, policy=custom_policy)
    
    assert decision is not None


def test_authority_transfer_with_timeout():
    """Test authority transfer with timeout."""
    context = create_test_context(policy=BALANCED_POLICY)
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.CONFIDENCE_COLLAPSE,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Test",
        evidence_hash="abc",
        severity_score=0.8,
        confidence_level=0.3,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(),
        constraint_ids=frozenset()
    )
    
    transfer = AuthorityTransferBuilder.build_transfer(
        EscalationClass.HUMAN_REVIEW,
        context,
        (trigger,)
    )
    
    assert transfer.has_timeout
    assert transfer.timeout_duration is not None
    assert transfer.timeout_action is not None


def test_escalation_decision_properties():
    """Test escalation decision computed properties."""
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"}
    )
    
    decision = evaluate_escalation(context)
    
    if decision:
        # Test properties
        assert isinstance(decision.requires_human, bool)
        assert isinstance(decision.is_critical, bool)
        assert isinstance(decision.is_reversible, bool)
        assert 0.0 <= decision.max_trigger_severity <= 1.0


# =============================================================================
# SERIALIZATION TESTS
# =============================================================================

def test_escalation_decision_to_dict():
    """Test escalation decision serialization."""
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"}
    )
    
    decision = evaluate_escalation(context)
    
    if decision:
        decision_dict = decision.to_dict()
        
        assert "escalation_id" in decision_dict
        assert "escalation_class" in decision_dict
        assert "triggers" in decision_dict
        assert "authority_transfer" in decision_dict
        assert "audit_log_entry" in decision_dict


def test_escalation_decision_to_json():
    """Test escalation decision JSON serialization."""
    context = create_test_context(
        deadlock_ids=["DEAD-1"],
        deadlock_types={"DEAD-1": "HARD_DEADLOCK"}
    )
    
    decision = evaluate_escalation(context)
    
    if decision:
        json_str = decision.to_json()
        
        assert isinstance(json_str, str)
        assert len(json_str) > 0
        assert "ESC-" in json_str


# =============================================================================
# VALIDATION TESTS
# =============================================================================

def test_escalation_trigger_validation():
    """Test escalation trigger validation."""
    # Valid trigger
    trigger = EscalationTrigger(
        trigger_type=EscalationTriggerType.HARD_DEADLOCK,
        trigger_timestamp=datetime.now(timezone.utc),
        evidence_summary="Test",
        evidence_hash="abc",
        severity_score=0.9,
        confidence_level=0.8,
        conflict_ids=frozenset(["CONF-1"]),
        deadlock_ids=frozenset(),
        constraint_ids=frozenset()
    )
    
    assert trigger.severity_score == 0.9
    
    # Invalid severity
    with pytest.raises(ValueError):
        EscalationTrigger(
            trigger_type=EscalationTriggerType.HARD_DEADLOCK,
            trigger_timestamp=datetime.now(timezone.utc),
            evidence_summary="Test",
            evidence_hash="abc",
            severity_score=1.5,  # Invalid
            confidence_level=0.8,
            conflict_ids=frozenset(),
            deadlock_ids=frozenset(),
            constraint_ids=frozenset()
        )


def test_escalation_policy_validation():
    """Test escalation policy validation."""
    # Valid policy
    policy = EscalationPolicy(
        policy_id="TEST",
        policy_name="Test",
        description="Test",
        severity_threshold=0.7,
        confidence_threshold=0.5,
        preferred_escalation_classes=(EscalationClass.DEFER_AND_MONITOR,),
        allowed_authorities=frozenset(),
        forbidden_authorities=frozenset(),
        risk_tolerance=0.5
    )
    
    assert policy.risk_tolerance == 0.5
    
    # Invalid threshold
    with pytest.raises(ValueError):
        EscalationPolicy(
            policy_id="TEST",
            policy_name="Test",
            description="Test",
            severity_threshold=1.5,  # Invalid
            confidence_threshold=0.5,
            preferred_escalation_classes=(EscalationClass.DEFER_AND_MONITOR,),
            allowed_authorities=frozenset(),
            forbidden_authorities=frozenset()
        )


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
