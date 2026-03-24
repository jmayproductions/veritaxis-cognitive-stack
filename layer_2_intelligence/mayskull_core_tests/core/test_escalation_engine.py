"""
Test Suite for Escalation Engine
==================================

Tests escalation triggers, authority transfer, and integration with governance.
"""

import pytest
from datetime import datetime, timezone
from mayskull.core.governance import (
    EscalationEngine,
    EscalationClass,
    AuthorityLevel,
    EscalationTriggerType,
    ReversibilityStatus,
    EscalationContext,
    EscalationTrigger,
    EscalationDecision,
    AuthorityTransfer,
    ReentryCondition,
    EscalationPolicy,
    BALANCED_POLICY,
    CONSERVATIVE_POLICY,
    AGGRESSIVE_POLICY,
    TriggerEvaluator,
    EscalationClassSelector,
    AuthorityTransferBuilder,
    compute_escalation_risk,
    determine_reversibility,
)


class TestEscalationEnums:
    """Test escalation enumerations."""
    
    def test_escalation_classes(self):
        """Test all escalation class values."""
        classes = list(EscalationClass)
        assert len(classes) == 6
        assert EscalationClass.INTERNAL_ARBITER in classes
        assert EscalationClass.POLICY_ENGINE in classes
        assert EscalationClass.HUMAN_REVIEW in classes
        assert EscalationClass.DEFER_AND_MONITOR in classes
        assert EscalationClass.FAIL_CLOSED in classes
        assert EscalationClass.FAIL_OPEN in classes
    
    def test_authority_levels(self):
        """Test authority level hierarchy."""
        levels = list(AuthorityLevel)
        assert len(levels) == 7
        assert AuthorityLevel.AUTOMATED_SYSTEM in levels
        assert AuthorityLevel.INTERNAL_ARBITER in levels
        assert AuthorityLevel.POLICY_ENGINE in levels
        assert AuthorityLevel.HUMAN_OPERATOR in levels
        assert AuthorityLevel.HUMAN_MANAGER in levels
        assert AuthorityLevel.HUMAN_EXECUTIVE in levels
        assert AuthorityLevel.EXTERNAL_AUTHORITY in levels
    
    def test_trigger_types(self):
        """Test escalation trigger types."""
        trigger_types = list(EscalationTriggerType)
        assert EscalationTriggerType.HARD_DEADLOCK in trigger_types
        assert EscalationTriggerType.HIGH_SEVERITY_CONFLICT in trigger_types
        assert EscalationTriggerType.UNRESOLVABLE_CONFLICT in trigger_types
        assert EscalationTriggerType.POLICY_VIOLATION in trigger_types
    
    def test_reversibility_status(self):
        """Test reversibility status values."""
        statuses = list(ReversibilityStatus)
        assert ReversibilityStatus.FULLY_REVERSIBLE in statuses
        assert ReversibilityStatus.CONDITIONALLY_REVERSIBLE in statuses
        assert ReversibilityStatus.IRREVERSIBLE in statuses


class TestEscalationPolicies:
    """Test pre-defined escalation policies."""
    
    def test_balanced_policy(self):
        """Test balanced policy configuration."""
        assert BALANCED_POLICY is not None
        assert isinstance(BALANCED_POLICY, EscalationPolicy)
        assert BALANCED_POLICY.policy_name == "BALANCED"
        assert 0.0 <= BALANCED_POLICY.hard_deadlock_threshold <= 1.0
        assert 0.0 <= BALANCED_POLICY.high_severity_threshold <= 1.0
    
    def test_conservative_policy(self):
        """Test conservative policy (escalates more readily)."""
        assert CONSERVATIVE_POLICY is not None
        assert CONSERVATIVE_POLICY.policy_name == "CONSERVATIVE"
        # Conservative should have lower thresholds
        assert CONSERVATIVE_POLICY.high_severity_threshold < BALANCED_POLICY.high_severity_threshold
    
    def test_aggressive_policy(self):
        """Test aggressive policy (avoids escalation)."""
        assert AGGRESSIVE_POLICY is not None
        assert AGGRESSIVE_POLICY.policy_name == "AGGRESSIVE"
        # Aggressive should have higher thresholds
        assert AGGRESSIVE_POLICY.high_severity_threshold > BALANCED_POLICY.high_severity_threshold


class TestEscalationContext:
    """Test escalation context creation."""
    
    def test_context_creation(self):
        """Test creating an escalation context."""
        context = EscalationContext(
            request_id="test-001",
            timestamp=datetime.now(timezone.utc),
            conflict_ids=frozenset(["conflict-1", "conflict-2"]),
            conflict_types={"conflict-1": "RULE_CONTRADICTION", "conflict-2": "PRIORITY_INVERSION"},
            severity_scores={"conflict-1": 0.8, "conflict-2": 0.6},
            has_hard_deadlock=False,
            deadlock_ids=frozenset(),
            deadlock_types={},
            previous_escalations=0,
            current_authority_level=AuthorityLevel.AUTOMATED_SYSTEM,
            available_authority_levels=frozenset([AuthorityLevel.INTERNAL_ARBITER, AuthorityLevel.HUMAN_OPERATOR]),
        )
        
        assert context.request_id == "test-001"
        assert len(context.conflict_ids) == 2
        assert context.previous_escalations == 0
        assert context.current_authority_level == AuthorityLevel.AUTOMATED_SYSTEM
    
    def test_context_with_deadlock(self):
        """Test context with deadlock."""
        context = EscalationContext(
            request_id="test-002",
            timestamp=datetime.now(timezone.utc),
            conflict_ids=frozenset(["conflict-1"]),
            conflict_types={"conflict-1": "CIRCULAR_DEPENDENCY"},
            severity_scores={"conflict-1": 0.95},
            has_hard_deadlock=True,
            deadlock_ids=frozenset(["deadlock-1"]),
            deadlock_types={"deadlock-1": "HARD_DEADLOCK_CYCLE"},
            previous_escalations=0,
            current_authority_level=AuthorityLevel.AUTOMATED_SYSTEM,
            available_authority_levels=frozenset([AuthorityLevel.INTERNAL_ARBITER]),
        )
        
        assert context.has_hard_deadlock
        assert len(context.deadlock_ids) == 1


class TestTriggerEvaluator:
    """Test trigger evaluation logic."""
    
    def test_evaluate_hard_deadlock(self):
        """Test hard deadlock trigger evaluation."""
        context = EscalationContext(
            request_id="test-deadlock",
            timestamp=datetime.now(timezone.utc),
            conflict_ids=frozenset(["conflict-1"]),
            conflict_types={"conflict-1": "CIRCULAR_DEPENDENCY"},
            severity_scores={"conflict-1": 0.95},
            has_hard_deadlock=True,
            deadlock_ids=frozenset(["deadlock-1"]),
            deadlock_types={"deadlock-1": "HARD_DEADLOCK_CYCLE"},
            previous_escalations=0,
            current_authority_level=AuthorityLevel.AUTOMATED_SYSTEM,
            available_authority_levels=frozenset([AuthorityLevel.INTERNAL_ARBITER]),
        )
        
        trigger = TriggerEvaluator.evaluate_hard_deadlock(context)
        assert trigger is not None
        assert trigger.trigger_type == EscalationTriggerType.HARD_DEADLOCK
        assert trigger.severity_score > 0.9
        assert trigger.confidence_level == 1.0  # Deadlock is deterministic
    
    def test_evaluate_high_severity(self):
        """Test high severity trigger evaluation."""
        context = EscalationContext(
            request_id="test-severity",
            timestamp=datetime.now(timezone.utc),
            conflict_ids=frozenset(["conflict-1", "conflict-2"]),
            conflict_types={"conflict-1": "RULE_CONTRADICTION", "conflict-2": "PRIORITY_INVERSION"},
            severity_scores={"conflict-1": 0.9, "conflict-2": 0.85},
            has_hard_deadlock=False,
            deadlock_ids=frozenset(),
            deadlock_types={},
            previous_escalations=0,
            current_authority_level=AuthorityLevel.AUTOMATED_SYSTEM,
            available_authority_levels=frozenset([AuthorityLevel.HUMAN_OPERATOR]),
        )
        
        trigger = TriggerEvaluator.evaluate_high_severity(context)
        assert trigger is not None
        assert trigger.trigger_type == EscalationTriggerType.HIGH_SEVERITY_CONFLICT
        assert trigger.severity_score > 0.8


class TestEscalationEngine:
    """Test escalation engine core functionality."""
    
    def test_engine_creation(self):
        """Test creating an escalation engine."""
        engine = EscalationEngine(policy=BALANCED_POLICY)
        assert engine is not None
        assert engine.policy == BALANCED_POLICY
    
    def test_engine_with_different_policies(self):
        """Test engine with different policies."""
        balanced_engine = EscalationEngine(policy=BALANCED_POLICY)
        conservative_engine = EscalationEngine(policy=CONSERVATIVE_POLICY)
        aggressive_engine = EscalationEngine(policy=AGGRESSIVE_POLICY)
        
        assert balanced_engine.policy.policy_name == "BALANCED"
        assert conservative_engine.policy.policy_name == "CONSERVATIVE"
        assert aggressive_engine.policy.policy_name == "AGGRESSIVE"
    
    def test_evaluate_triggers(self):
        """Test trigger evaluation through engine."""
        engine = EscalationEngine(policy=BALANCED_POLICY)
        
        context = EscalationContext(
            request_id="test-triggers",
            timestamp=datetime.now(timezone.utc),
            conflict_ids=frozenset(["conflict-1"]),
            conflict_types={"conflict-1": "RULE_CONTRADICTION"},
            severity_scores={"conflict-1": 0.85},
            has_hard_deadlock=False,
            deadlock_ids=frozenset(),
            deadlock_types={},
            previous_escalations=0,
            current_authority_level=AuthorityLevel.AUTOMATED_SYSTEM,
            available_authority_levels=frozenset([AuthorityLevel.HUMAN_OPERATOR]),
        )
        
        triggers = engine.evaluate_triggers(context)
        assert isinstance(triggers, list)
    
    def test_decide_escalation(self):
        """Test full escalation decision process."""
        engine = EscalationEngine(policy=BALANCED_POLICY)
        
        context = EscalationContext(
            request_id="test-decision",
            timestamp=datetime.now(timezone.utc),
            conflict_ids=frozenset(["conflict-1"]),
            conflict_types={"conflict-1": "RULE_CONTRADICTION"},
            severity_scores={"conflict-1": 0.9},
            has_hard_deadlock=False,
            deadlock_ids=frozenset(),
            deadlock_types={},
            previous_escalations=0,
            current_authority_level=AuthorityLevel.AUTOMATED_SYSTEM,
            available_authority_levels=frozenset([AuthorityLevel.HUMAN_OPERATOR, AuthorityLevel.INTERNAL_ARBITER]),
        )
        
        decision = engine.decide_escalation(context)
        assert isinstance(decision, EscalationDecision)
        assert decision.escalation_id is not None
        assert isinstance(decision.escalation_class, EscalationClass)


class TestUtilityFunctions:
    """Test utility functions."""
    
    def test_compute_escalation_risk(self):
        """Test risk computation."""
        risk = compute_escalation_risk(
            severity_scores={"conflict-1": 0.8, "conflict-2": 0.6},
            has_deadlock=False,
            previous_escalations=0
        )
        assert 0.0 <= risk <= 1.0
    
    def test_compute_escalation_risk_with_deadlock(self):
        """Test risk computation with deadlock."""
        risk_with_deadlock = compute_escalation_risk(
            severity_scores={"conflict-1": 0.5},
            has_deadlock=True,
            previous_escalations=0
        )
        risk_without_deadlock = compute_escalation_risk(
            severity_scores={"conflict-1": 0.5},
            has_deadlock=False,
            previous_escalations=0
        )
        # Deadlock should increase risk
        assert risk_with_deadlock > risk_without_deadlock
    
    def test_determine_reversibility(self):
        """Test reversibility determination."""
        reversibility = determine_reversibility(
            escalation_class=EscalationClass.HUMAN_REVIEW,
            has_side_effects=False
        )
        assert isinstance(reversibility, ReversibilityStatus)


class TestIntegrationWithDecisionOS:
    """Test integration with DecisionOS."""
    
    def test_escalation_engine_in_decision_os(self):
        """Test that DecisionOS can use escalation engine."""
        from mayskull.core.governance import DecisionEngine, ConfigBuilder
        
        config = ConfigBuilder().build()
        engine = DecisionEngine(config)
        engine.initialize()
        
        # Check that escalation engine is initialized
        assert engine._escalation_engine is not None
        assert isinstance(engine._escalation_engine, EscalationEngine)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
