"""
Tests for ITT++ Deterministic Decision Engine

Covers:
- Signal creation and validation
- Condition evaluation (all operators)
- Rule activation and confidence computation
- Conflict detection and resolution (all strategies)
- Override application
- Engine output structure
- Edge cases
"""

import pytest
import sys
import os
from datetime import datetime, timedelta
from typing import Dict

# Make the package importable
_here = os.path.dirname(os.path.abspath(__file__))
_pkg_root = os.path.abspath(os.path.join(_here, ".."))
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)

from itt_engine.models import (
    Signal,
    SignalType,
    Condition,
    ConditionOperator,
    ConditionSet,
    FallbackStrategy,
    Rule,
    Decision,
    DecisionType,
    Conflict,
    ConflictResolutionStrategy,
    Override,
    OverrideType,
    PriorityGroup,
    EvaluationContext,
    EngineOutput,
)
from itt_engine.engine import ITTPlusPlus
from itt_engine.resolvers import (
    PriorityWinsResolver,
    ConfidenceWinsResolver,
    WeightedResolver,
    MultiWinnerResolver,
    DomainSpecificResolver,
)


# ===========================================================================
# HELPERS / FACTORIES
# ===========================================================================

def make_signal(name: str, value, sig_type=SignalType.NUMBER, confidence=1.0) -> Signal:
    return Signal(name=name, value=value, signal_type=sig_type, confidence=confidence)


def make_condition(signal_name: str, op: ConditionOperator, threshold, **kwargs) -> Condition:
    return Condition(signal_name=signal_name, operator=op, threshold=threshold, **kwargs)


def make_rule(
    rule_id: str,
    name: str,
    conditions,
    decision_type="allow",
    priority=100,
    priority_group=PriorityGroup.OTHER,
    logic="AND",
    conflict_strategy=ConflictResolutionStrategy.PRIORITY_WINS,
) -> Rule:
    return Rule(
        id=rule_id,
        name=name,
        priority=priority,
        priority_group=priority_group,
        condition_set=ConditionSet(conditions=conditions, logic=logic),
        decision_template={"type": decision_type, "reason": name},
        conflict_strategy=conflict_strategy,
    )


def make_engine(rules) -> ITTPlusPlus:
    return ITTPlusPlus(rules=rules)


# ===========================================================================
# SIGNAL TESTS
# ===========================================================================

class TestSignal:
    def test_basic_creation(self):
        s = Signal(name="age", value=25, signal_type=SignalType.NUMBER)
        assert s.name == "age"
        assert s.value == 25
        assert s.confidence == 1.0

    def test_confidence_bounds_valid(self):
        s = Signal(name="x", value=1, signal_type=SignalType.NUMBER, confidence=0.5)
        assert s.confidence == 0.5

    def test_confidence_zero_valid(self):
        s = Signal(name="x", value=1, signal_type=SignalType.NUMBER, confidence=0.0)
        assert s.confidence == 0.0

    def test_confidence_one_valid(self):
        s = Signal(name="x", value=1, signal_type=SignalType.NUMBER, confidence=1.0)
        assert s.confidence == 1.0

    def test_confidence_negative_raises(self):
        with pytest.raises(ValueError):
            Signal(name="x", value=1, signal_type=SignalType.NUMBER, confidence=-0.1)

    def test_confidence_above_one_raises(self):
        with pytest.raises(ValueError):
            Signal(name="x", value=1, signal_type=SignalType.NUMBER, confidence=1.1)

    def test_string_signal(self):
        s = Signal(name="country", value="US", signal_type=SignalType.STRING)
        assert s.value == "US"

    def test_boolean_signal(self):
        s = Signal(name="premium", value=True, signal_type=SignalType.BOOLEAN)
        assert s.value is True

    def test_array_signal(self):
        s = Signal(name="tags", value=["a", "b"], signal_type=SignalType.ARRAY)
        assert len(s.value) == 2

    def test_source_default(self):
        s = Signal(name="x", value=1, signal_type=SignalType.NUMBER)
        assert s.source == "input"

    def test_custom_source(self):
        s = Signal(name="x", value=1, signal_type=SignalType.NUMBER, source="api")
        assert s.source == "api"


# ===========================================================================
# CONDITION TESTS
# ===========================================================================

class TestCondition:
    def test_weight_default(self):
        c = Condition(signal_name="x", operator=ConditionOperator.EQUALS, threshold=5)
        assert c.weight == 1.0

    def test_negative_weight_raises(self):
        with pytest.raises(ValueError):
            Condition(signal_name="x", operator=ConditionOperator.EQUALS, threshold=5, weight=-1)

    def test_fallback_default(self):
        c = Condition(signal_name="x", operator=ConditionOperator.EQUALS, threshold=5)
        assert c.fallback == FallbackStrategy.FAIL

    def test_is_soft_default(self):
        c = Condition(signal_name="x", operator=ConditionOperator.EQUALS, threshold=5)
        assert c.is_soft is False


class TestConditionSet:
    def test_and_logic_valid(self):
        cs = ConditionSet(conditions=[], logic="AND")
        assert cs.logic == "AND"

    def test_or_logic_valid(self):
        cs = ConditionSet(conditions=[], logic="OR")
        assert cs.logic == "OR"

    def test_not_logic_valid(self):
        cs = ConditionSet(conditions=[], logic="NOT")
        assert cs.logic == "NOT"

    def test_invalid_logic_raises(self):
        with pytest.raises(ValueError):
            ConditionSet(conditions=[], logic="XOR")


# ===========================================================================
# OPERATOR EVALUATION TESTS
# ===========================================================================

class TestOperatorEvaluation:
    """Test each operator through the engine."""

    def _eval(self, op, signal_value, threshold, fallback=FallbackStrategy.FAIL, signal_type=SignalType.NUMBER):
        rule = make_rule("r1", "test", [make_condition("x", op, threshold)])
        engine = make_engine([rule])
        signals = {"x": make_signal("x", signal_value, signal_type)}
        return engine.evaluate(signals)

    def test_equals_true(self):
        out = self._eval(ConditionOperator.EQUALS, 5, 5)
        assert "r1" in out.rules_triggered

    def test_equals_false(self):
        out = self._eval(ConditionOperator.EQUALS, 4, 5)
        assert "r1" not in out.rules_triggered

    def test_not_equals_true(self):
        out = self._eval(ConditionOperator.NOT_EQUALS, 4, 5)
        assert "r1" in out.rules_triggered

    def test_not_equals_false(self):
        out = self._eval(ConditionOperator.NOT_EQUALS, 5, 5)
        assert "r1" not in out.rules_triggered

    def test_greater_than_true(self):
        out = self._eval(ConditionOperator.GREATER_THAN, 10, 5)
        assert "r1" in out.rules_triggered

    def test_greater_than_false(self):
        out = self._eval(ConditionOperator.GREATER_THAN, 5, 5)
        assert "r1" not in out.rules_triggered

    def test_greater_than_or_equal_true(self):
        out = self._eval(ConditionOperator.GREATER_THAN_OR_EQUAL, 5, 5)
        assert "r1" in out.rules_triggered

    def test_less_than_true(self):
        out = self._eval(ConditionOperator.LESS_THAN, 3, 5)
        assert "r1" in out.rules_triggered

    def test_less_than_false(self):
        out = self._eval(ConditionOperator.LESS_THAN, 5, 5)
        assert "r1" not in out.rules_triggered

    def test_less_than_or_equal_true(self):
        out = self._eval(ConditionOperator.LESS_THAN_OR_EQUAL, 5, 5)
        assert "r1" in out.rules_triggered

    def test_in_operator_true(self):
        out = self._eval(ConditionOperator.IN, "US", ["US", "CA"], signal_type=SignalType.STRING)
        assert "r1" in out.rules_triggered

    def test_in_operator_false(self):
        out = self._eval(ConditionOperator.IN, "UK", ["US", "CA"], signal_type=SignalType.STRING)
        assert "r1" not in out.rules_triggered

    def test_not_in_operator_true(self):
        out = self._eval(ConditionOperator.NOT_IN, "UK", ["US", "CA"], signal_type=SignalType.STRING)
        assert "r1" in out.rules_triggered

    def test_contains_operator_true(self):
        out = self._eval(ConditionOperator.CONTAINS, "hello world", "world", signal_type=SignalType.STRING)
        assert "r1" in out.rules_triggered

    def test_contains_operator_false(self):
        out = self._eval(ConditionOperator.CONTAINS, "hello", "world", signal_type=SignalType.STRING)
        assert "r1" not in out.rules_triggered

    def test_matches_operator_true(self):
        out = self._eval(ConditionOperator.MATCHES, "abc123", r"[a-z]+\d+", signal_type=SignalType.STRING)
        assert "r1" in out.rules_triggered

    def test_matches_operator_false(self):
        out = self._eval(ConditionOperator.MATCHES, "xyz", r"\d+", signal_type=SignalType.STRING)
        assert "r1" not in out.rules_triggered

    def test_exists_operator_with_value(self):
        out = self._eval(ConditionOperator.EXISTS, "something", None, signal_type=SignalType.STRING)
        assert "r1" in out.rules_triggered

    def test_exists_operator_none_value(self):
        out = self._eval(ConditionOperator.EXISTS, None, None, signal_type=SignalType.STRING)
        assert "r1" not in out.rules_triggered


# ===========================================================================
# MISSING SIGNAL / FALLBACK TESTS
# ===========================================================================

class TestFallbackStrategies:
    def _eval_missing(self, fallback):
        rule = make_rule(
            "r1", "test",
            [make_condition("missing_signal", ConditionOperator.EQUALS, 5, fallback=fallback)]
        )
        engine = make_engine([rule])
        return engine.evaluate({})  # no signals

    def test_fail_on_missing(self):
        out = self._eval_missing(FallbackStrategy.FAIL)
        assert "r1" not in out.rules_triggered

    def test_skip_on_missing(self):
        # SKIP returns True (neutral), so with single condition, rule activates
        out = self._eval_missing(FallbackStrategy.SKIP)
        assert "r1" in out.rules_triggered

    def test_default_value(self):
        rule = make_rule(
            "r1", "test",
            [Condition(
                signal_name="x",
                operator=ConditionOperator.EQUALS,
                threshold=42,
                fallback=FallbackStrategy.DEFAULT,
                default_value=42,
            )]
        )
        engine = make_engine([rule])
        out = engine.evaluate({})
        assert "r1" in out.rules_triggered

    def test_default_value_mismatch(self):
        rule = make_rule(
            "r1", "test",
            [Condition(
                signal_name="x",
                operator=ConditionOperator.EQUALS,
                threshold=99,
                fallback=FallbackStrategy.DEFAULT,
                default_value=42,
            )]
        )
        engine = make_engine([rule])
        out = engine.evaluate({})
        assert "r1" not in out.rules_triggered


# ===========================================================================
# BOOLEAN LOGIC TESTS
# ===========================================================================

class TestBooleanLogic:
    def _make_two_condition_rule(self, logic, sig1_val, sig2_val, thresh=5):
        rule = Rule(
            id="r1",
            name="test",
            priority=100,
            priority_group=PriorityGroup.OTHER,
            condition_set=ConditionSet(
                conditions=[
                    make_condition("a", ConditionOperator.GREATER_THAN, thresh),
                    make_condition("b", ConditionOperator.GREATER_THAN, thresh),
                ],
                logic=logic,
            ),
            decision_template={"type": "allow"},
        )
        engine = make_engine([rule])
        signals = {
            "a": make_signal("a", sig1_val),
            "b": make_signal("b", sig2_val),
        }
        return engine.evaluate(signals)

    def test_and_both_true(self):
        out = self._make_two_condition_rule("AND", 10, 10)
        assert "r1" in out.rules_triggered

    def test_and_one_false(self):
        out = self._make_two_condition_rule("AND", 10, 1)
        assert "r1" not in out.rules_triggered

    def test_or_one_true(self):
        out = self._make_two_condition_rule("OR", 10, 1)
        assert "r1" in out.rules_triggered

    def test_or_both_false(self):
        out = self._make_two_condition_rule("OR", 1, 1)
        assert "r1" not in out.rules_triggered

    def test_not_all_true_negated(self):
        out = self._make_two_condition_rule("NOT", 10, 10)
        assert "r1" not in out.rules_triggered

    def test_not_with_false_activates(self):
        out = self._make_two_condition_rule("NOT", 1, 1)
        assert "r1" in out.rules_triggered


# ===========================================================================
# RULE CONFIDENCE TESTS
# ===========================================================================

class TestRuleConfidence:
    def test_confidence_equals_signal_confidence(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.GREATER_THAN, 5)])
        engine = make_engine([rule])
        signals = {"x": make_signal("x", 10, confidence=0.7)}
        out = engine.evaluate(signals)
        assert len(out.decisions) == 1
        assert out.decisions[0].confidence == pytest.approx(0.7, abs=0.01)

    def test_high_confidence_signal(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 1)])
        engine = make_engine([rule])
        signals = {"x": make_signal("x", 1, confidence=0.95)}
        out = engine.evaluate(signals)
        assert out.decisions[0].confidence == pytest.approx(0.95, abs=0.01)

    def test_no_rules_triggered_empty_decisions(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 99)])
        engine = make_engine([rule])
        signals = {"x": make_signal("x", 0)}
        out = engine.evaluate(signals)
        assert len(out.decisions) == 0

    def test_soft_condition_computes_strength(self):
        rule = make_rule("r1", "test", [
            make_condition("x", ConditionOperator.GREATER_THAN, 5, is_soft=True)
        ])
        engine = make_engine([rule])
        signals = {"x": make_signal("x", 8)}
        out = engine.evaluate(signals)
        # Should activate (8 > 5) and confidence derived from soft strength
        assert "r1" in out.rules_triggered


# ===========================================================================
# CONFLICT DETECTION TESTS
# ===========================================================================

class TestConflictDetection:
    def test_no_conflict_same_type(self):
        """Two ALLOW rules don't conflict."""
        rules = [
            make_rule("r1", "allow1", [make_condition("x", ConditionOperator.GREATER_THAN, 5)], "allow", priority=100),
            make_rule("r2", "allow2", [make_condition("x", ConditionOperator.GREATER_THAN, 3)], "allow", priority=50),
        ]
        engine = make_engine(rules)
        signals = {"x": make_signal("x", 10)}
        out = engine.evaluate(signals)
        assert len(out.conflicts_detected) == 0
        assert len(out.decisions) == 2

    def test_conflict_allow_vs_block(self):
        """ALLOW vs BLOCK triggers conflict."""
        rules = [
            make_rule("r1", "allow", [make_condition("x", ConditionOperator.GREATER_THAN, 5)], "allow", priority=100),
            make_rule("r2", "block", [make_condition("x", ConditionOperator.GREATER_THAN, 3)], "block", priority=50),
        ]
        engine = make_engine(rules)
        signals = {"x": make_signal("x", 10)}
        out = engine.evaluate(signals)
        assert len(out.conflicts_detected) == 1

    def test_single_rule_no_conflict(self):
        rules = [make_rule("r1", "only", [make_condition("x", ConditionOperator.EQUALS, 1)], "allow")]
        engine = make_engine(rules)
        out = engine.evaluate({"x": make_signal("x", 1)})
        assert len(out.conflicts_detected) == 0

    def test_no_activated_rules_no_conflict(self):
        rules = [make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 99)])]
        engine = make_engine(rules)
        out = engine.evaluate({"x": make_signal("x", 0)})
        assert len(out.conflicts_detected) == 0


# ===========================================================================
# CONFLICT RESOLUTION STRATEGY TESTS
# ===========================================================================

class TestResolvers:
    def _make_conflict_group(self, priorities, confidences, decision_types):
        group = []
        for i, (prio, conf, dtype) in enumerate(zip(priorities, confidences, decision_types)):
            rule = make_rule(f"r{i}", f"rule{i}", [], dtype, priority=prio)
            dec = Decision(
                decision_type=DecisionType(dtype),
                payload={"type": dtype},
                confidence=conf,
                rule_id=f"r{i}",
                rule_name=f"rule{i}",
            )
            group.append((rule, dec, conf))
        return group

    def test_priority_wins_highest_priority(self):
        group = self._make_conflict_group([200, 100, 50], [0.9, 0.9, 0.9], ["allow", "block", "allow"])
        resolver = PriorityWinsResolver()
        winner, losers = resolver.resolve(group)
        assert winner.rule_id == "r0"
        assert len(losers) == 2

    def test_confidence_wins_highest_confidence(self):
        group = self._make_conflict_group([100, 100, 100], [0.3, 0.9, 0.5], ["allow", "block", "review"])
        resolver = ConfidenceWinsResolver()
        winner, losers = resolver.resolve(group)
        assert winner.rule_id == "r1"

    def test_weighted_resolver_score(self):
        """Score = priority × confidence. r1: 100*0.9=90, r0: 200*0.3=60 → r1 wins."""
        group = self._make_conflict_group([200, 100], [0.3, 0.9], ["allow", "block"])
        resolver = WeightedResolver()
        winner, losers = resolver.resolve(group)
        assert winner.rule_id == "r1"

    def test_multi_winner_returns_no_losers(self):
        group = self._make_conflict_group([200, 100], [0.9, 0.8], ["allow", "block"])
        resolver = MultiWinnerResolver()
        winner, losers = resolver.resolve(group)
        assert len(losers) == 0  # multi-winner doesn't suppress

    def test_domain_specific_defaults_to_priority(self):
        group = self._make_conflict_group([200, 100], [0.9, 0.8], ["allow", "block"])
        resolver = DomainSpecificResolver()
        winner, losers = resolver.resolve(group)
        assert winner.rule_id == "r0"


class TestConflictResolutionThroughEngine:
    def test_priority_wins_strategy(self):
        """Higher priority rule wins ALLOW vs BLOCK conflict."""
        rules = [
            make_rule("r_allow", "allow", [make_condition("x", ConditionOperator.GREATER_THAN, 5)],
                      "allow", priority=200, conflict_strategy=ConflictResolutionStrategy.PRIORITY_WINS),
            make_rule("r_block", "block", [make_condition("x", ConditionOperator.GREATER_THAN, 3)],
                      "block", priority=50, conflict_strategy=ConflictResolutionStrategy.PRIORITY_WINS),
        ]
        engine = make_engine(rules)
        out = engine.evaluate({"x": make_signal("x", 10)})
        assert len(out.decisions) == 1
        assert out.decisions[0].decision_type == DecisionType.ALLOW

    def test_confidence_wins_strategy(self):
        """Higher confidence rule wins."""
        rules = [
            make_rule("r_allow", "allow", [make_condition("x", ConditionOperator.GREATER_THAN, 5)],
                      "allow", priority=50, conflict_strategy=ConflictResolutionStrategy.CONFIDENCE_WINS),
            make_rule("r_block", "block", [make_condition("x", ConditionOperator.GREATER_THAN, 3)],
                      "block", priority=200, conflict_strategy=ConflictResolutionStrategy.CONFIDENCE_WINS),
        ]
        engine = make_engine(rules)
        signals = {
            "x": Signal(name="x", value=10, signal_type=SignalType.NUMBER, confidence=0.95)
        }
        out = engine.evaluate(signals)
        # Both rules see same signal, same confidence, but allow has lower priority
        # With confidence_wins both get same confidence; falls back to first in sorted order
        assert len(out.decisions) == 1

    def test_suppressed_rules_recorded(self):
        rules = [
            make_rule("r1", "winner", [make_condition("x", ConditionOperator.GREATER_THAN, 5)],
                      "allow", priority=200),
            make_rule("r2", "loser", [make_condition("x", ConditionOperator.GREATER_THAN, 3)],
                      "block", priority=50),
        ]
        engine = make_engine(rules)
        out = engine.evaluate({"x": make_signal("x", 10)})
        assert len(out.rules_suppressed) >= 1
        assert out.rules_suppressed[0]["rule_id"] == "r2"


# ===========================================================================
# OVERRIDE TESTS
# ===========================================================================

class TestOverrides:
    def _make_override(self, scope, decision_type="allow", valid_from=None, valid_until=None):
        return Override(
            id="ov1",
            override_type=OverrideType.MANUAL,
            scope=scope,
            decision={"type": decision_type, "reason": "manual override"},
            reason="Test override",
            author="test_author",
            valid_from=valid_from or datetime.now() - timedelta(hours=1),
            valid_until=valid_until,
        )

    def test_override_matches_context(self):
        override = self._make_override({"user_type": "admin"})
        signals = {"user_type": make_signal("user_type", "admin", SignalType.STRING)}
        assert override.matches_context(signals) is True

    def test_override_no_match(self):
        override = self._make_override({"user_type": "admin"})
        signals = {"user_type": make_signal("user_type", "regular", SignalType.STRING)}
        assert override.matches_context(signals) is False

    def test_override_missing_signal(self):
        override = self._make_override({"user_type": "admin"})
        assert override.matches_context({}) is False

    def test_override_is_active_within_window(self):
        override = self._make_override({})
        assert override.is_active(datetime.now()) is True

    def test_override_expired(self):
        override = self._make_override(
            {},
            valid_until=datetime.now() - timedelta(hours=1)
        )
        assert override.is_active(datetime.now()) is False

    def test_override_not_yet_active(self):
        override = Override(
            id="ov1",
            override_type=OverrideType.SYSTEM,
            scope={},
            decision={"type": "allow"},
            reason="future",
            author="sys",
            valid_from=datetime.now() + timedelta(hours=1),
        )
        assert override.is_active(datetime.now()) is False

    def test_override_applied_through_engine(self):
        """Override short-circuits all rules."""
        rule = make_rule("r1", "normal", [make_condition("x", ConditionOperator.GREATER_THAN, 5)], "block")
        engine = make_engine([rule])

        override = self._make_override({"user_type": "admin"}, decision_type="allow")
        signals = {
            "x": make_signal("x", 10),
            "user_type": make_signal("user_type", "admin", SignalType.STRING),
        }
        out = engine.evaluate(signals, overrides=[override])
        assert out.override_applied is not None
        assert out.override_applied["author"] == "test_author"
        assert len(out.decisions) == 1
        assert out.decisions[0].confidence == 1.0

    def test_override_not_applied_when_no_match(self):
        rule = make_rule("r1", "normal", [make_condition("x", ConditionOperator.GREATER_THAN, 5)], "allow")
        engine = make_engine([rule])

        override = self._make_override({"user_type": "admin"}, decision_type="block")
        signals = {
            "x": make_signal("x", 10),
            "user_type": make_signal("user_type", "regular", SignalType.STRING),
        }
        out = engine.evaluate(signals, overrides=[override])
        assert out.override_applied is None
        assert out.decisions[0].decision_type == DecisionType.ALLOW


# ===========================================================================
# ENGINE OUTPUT STRUCTURE TESTS
# ===========================================================================

class TestEngineOutput:
    def test_output_has_decisions(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 1)])
        engine = make_engine([rule])
        out = engine.evaluate({"x": make_signal("x", 1)})
        assert isinstance(out, EngineOutput)
        assert isinstance(out.decisions, list)

    def test_output_signals_used(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 1)])
        engine = make_engine([rule])
        out = engine.evaluate({"x": make_signal("x", 1)})
        assert len(out.signals_used) == 1
        assert out.signals_used[0]["name"] == "x"

    def test_output_evaluation_time_ms(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 1)])
        engine = make_engine([rule])
        out = engine.evaluate({"x": make_signal("x", 1)})
        assert out.evaluation_time_ms >= 0

    def test_to_dict_serializable(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 1)])
        engine = make_engine([rule])
        out = engine.evaluate({"x": make_signal("x", 1)})
        d = out.to_dict()
        assert "decisions" in d
        assert "conflicts_detected" in d
        assert "rules_triggered" in d
        assert "evaluation_time_ms" in d
        assert "timestamp" in d

    def test_to_dict_decisions_have_type(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 1)], "allow")
        engine = make_engine([rule])
        out = engine.evaluate({"x": make_signal("x", 1)})
        d = out.to_dict()
        assert d["decisions"][0]["type"] == "allow"

    def test_rules_triggered_correct(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 1)])
        engine = make_engine([rule])
        out = engine.evaluate({"x": make_signal("x", 1)})
        assert "r1" in out.rules_triggered

    def test_no_rules_empty_output(self):
        engine = make_engine([])
        out = engine.evaluate({"x": make_signal("x", 1)})
        assert len(out.decisions) == 0
        assert len(out.rules_triggered) == 0


# ===========================================================================
# EDGE CASES
# ===========================================================================

class TestEdgeCases:
    def test_empty_signals(self):
        rule = make_rule("r1", "test", [
            make_condition("x", ConditionOperator.EQUALS, 5, fallback=FallbackStrategy.FAIL)
        ])
        engine = make_engine([rule])
        out = engine.evaluate({})
        assert len(out.decisions) == 0

    def test_multiple_rules_all_activate(self):
        rules = [
            make_rule("r1", "allow1", [make_condition("x", ConditionOperator.GREATER_THAN, 5)], "allow", 100),
            make_rule("r2", "allow2", [make_condition("y", ConditionOperator.GREATER_THAN, 3)], "allow", 50),
        ]
        engine = make_engine(rules)
        signals = {"x": make_signal("x", 10), "y": make_signal("y", 5)}
        out = engine.evaluate(signals)
        assert len(out.decisions) == 2  # no conflict, both ALLOW

    def test_multiple_rules_none_activate(self):
        rules = [
            make_rule("r1", "test1", [make_condition("x", ConditionOperator.EQUALS, 99)]),
            make_rule("r2", "test2", [make_condition("x", ConditionOperator.EQUALS, 100)]),
        ]
        engine = make_engine(rules)
        out = engine.evaluate({"x": make_signal("x", 0)})
        assert len(out.decisions) == 0

    def test_operator_exception_returns_false(self):
        """Type errors in comparison return False gracefully."""
        rule = make_rule("r1", "test", [
            make_condition("x", ConditionOperator.GREATER_THAN, "not_a_number")
        ])
        engine = make_engine([rule])
        out = engine.evaluate({"x": make_signal("x", 5)})
        # Operator fails due to type mismatch, rule should not trigger
        assert "r1" not in out.rules_triggered

    def test_metadata_passed_through(self):
        rule = make_rule("r1", "test", [make_condition("x", ConditionOperator.EQUALS, 1)])
        engine = make_engine([rule])
        out = engine.evaluate({"x": make_signal("x", 1)}, metadata={"session": "abc"})
        assert isinstance(out, EngineOutput)

    def test_decision_has_rule_info(self):
        rule = make_rule("my_rule", "My Rule Name", [make_condition("x", ConditionOperator.EQUALS, 1)], "review")
        engine = make_engine([rule])
        out = engine.evaluate({"x": make_signal("x", 1)})
        d = out.decisions[0]
        assert d.rule_id == "my_rule"
        assert d.rule_name == "My Rule Name"
        assert d.decision_type == DecisionType.REVIEW

    def test_priority_group_safety_wins(self):
        """SAFETY group beats MONETIZATION in priority wins."""
        rules = [
            make_rule("safety", "Safety Rule",
                      [make_condition("risk", ConditionOperator.GREATER_THAN, 0.5)],
                      "block", priority=100, priority_group=PriorityGroup.SAFETY,
                      conflict_strategy=ConflictResolutionStrategy.PRIORITY_WINS),
            make_rule("money", "Monetization Rule",
                      [make_condition("risk", ConditionOperator.GREATER_THAN, 0.1)],
                      "allow", priority=900, priority_group=PriorityGroup.MONETIZATION,
                      conflict_strategy=ConflictResolutionStrategy.PRIORITY_WINS),
        ]
        engine = make_engine(rules)
        out = engine.evaluate({"risk": make_signal("risk", 0.8)})
        # SAFETY group value=1000 beats MONETIZATION group value=400
        assert out.decisions[0].decision_type == DecisionType.BLOCK


# ===========================================================================
# INTEGRATION TESTS
# ===========================================================================

class TestIntegration:
    def test_ecommerce_scenario(self):
        """User with high risk score gets blocked, low-risk gets allowed."""
        rules = [
            make_rule(
                "fraud_block", "Block Fraudulent Users",
                [
                    make_condition("risk_score", ConditionOperator.GREATER_THAN, 0.8),
                    make_condition("account_age_days", ConditionOperator.LESS_THAN, 30),
                ],
                "block", priority=500, priority_group=PriorityGroup.COMPLIANCE,
                logic="AND",
            ),
            make_rule(
                "allow_trusted", "Allow Trusted Users",
                [make_condition("risk_score", ConditionOperator.LESS_THAN, 0.3)],
                "allow", priority=100,
            ),
        ]
        engine = make_engine(rules)

        # High risk + new account → block
        out_high_risk = engine.evaluate({
            "risk_score": make_signal("risk_score", 0.9),
            "account_age_days": make_signal("account_age_days", 5),
        })
        assert any(d.decision_type == DecisionType.BLOCK for d in out_high_risk.decisions)

        # Low risk → allow
        out_low_risk = engine.evaluate({
            "risk_score": make_signal("risk_score", 0.1),
            "account_age_days": make_signal("account_age_days", 365),
        })
        assert any(d.decision_type == DecisionType.ALLOW for d in out_low_risk.decisions)

    def test_content_moderation_scenario(self):
        """Emergency override bypasses moderation rules."""
        rules = [
            make_rule(
                "flag_content", "Flag Sensitive Content",
                [make_condition("toxicity_score", ConditionOperator.GREATER_THAN, 0.7)],
                "block", priority=300,
            ),
        ]
        engine = make_engine(rules)

        emergency_override = Override(
            id="emergency_1",
            override_type=OverrideType.EMERGENCY,
            scope={"admin_bypass": True},
            decision={"type": "allow", "reason": "Admin emergency bypass"},
            reason="Emergency content review",
            author="admin",
            valid_from=datetime.now() - timedelta(minutes=5),
        )

        signals = {
            "toxicity_score": make_signal("toxicity_score", 0.95),
            "admin_bypass": make_signal("admin_bypass", True, SignalType.BOOLEAN),
        }
        out = engine.evaluate(signals, overrides=[emergency_override])
        assert out.override_applied is not None
        assert out.decisions[0].decision_type == DecisionType.ALLOW

    def test_multi_rule_pipeline(self):
        """Multiple non-conflicting rules all fire."""
        rules = [
            make_rule("log", "Log Access", [make_condition("x", ConditionOperator.EXISTS, None)], "custom", 10),
            make_rule("recommend", "Add Recommendation",
                      [make_condition("premium", ConditionOperator.EQUALS, True)], "recommend", 20),
        ]
        engine = make_engine(rules)
        signals = {
            "x": make_signal("x", "anything", SignalType.STRING),
            "premium": make_signal("premium", True, SignalType.BOOLEAN),
        }
        out = engine.evaluate(signals)
        assert len(out.decisions) == 2
        types = {d.decision_type for d in out.decisions}
        assert DecisionType.CUSTOM in types
        assert DecisionType.RECOMMEND in types
