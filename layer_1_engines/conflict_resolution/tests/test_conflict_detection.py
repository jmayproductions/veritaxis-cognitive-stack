"""
Conflict Detection Engine — Test Suite & Examples
==================================================
Exhaustive test cases demonstrating all conflict types and edge cases.

This file serves as:
1. Executable test suite
2. Living documentation of expected behavior
3. Edge case coverage proof

Run with: python -m pytest test_conflict_detection.py -v
"""

from __future__ import annotations

import unittest
from datetime import datetime, timezone, timedelta
from typing import Dict

from conflict_models import (
    AgentOutput,
    ConflictType,
    EntityReference,
    EntityType,
    Override,
    ResolutionClass,
    RuleDecision,
    SeverityLevel,
    SignalValue,
    compute_reproducibility_hash,
    generate_conflict_id,
)
from conflict_detector import (
    AgentDisagreementDetector,
    AgentFailureDetector,
    AmbiguousStateDetector,
    ConflictDetectionEngine,
    DeadlockDetector,
    DetectionInput,
    OverrideLoopDetector,
    PriorityCollisionDetector,
    RuleContradictionDetector,
    SignalConflictDetector,
    TemporalConflictDetector,
    detect_conflicts,
)


# =============================================================================
# TEST FIXTURES
# =============================================================================

def make_timestamp(offset_seconds: int = 0) -> datetime:
    """Create a test timestamp with optional offset."""
    return datetime.now(timezone.utc) + timedelta(seconds=offset_seconds)


def make_entity_ref(entity_type: EntityType, entity_id: str) -> EntityReference:
    """Create a test entity reference."""
    return EntityReference(
        entity_type=entity_type,
        entity_id=entity_id,
        version="1.0",
        timestamp=make_timestamp(),
        source="test"
    )


def make_signal(name: str, value, confidence: float = 0.95, source_id: str = "src1") -> SignalValue:
    """Create a test signal."""
    return SignalValue(
        signal_name=name,
        value=value,
        confidence=confidence,
        source=make_entity_ref(EntityType.DATA_SOURCE, source_id),
        timestamp=make_timestamp()
    )


def make_rule(rule_id: str, decision: str, priority: int = 10, ctx_hash: str = "ctx1") -> RuleDecision:
    """Create a test rule decision."""
    return RuleDecision(
        rule_id=rule_id,
        decision=decision,
        priority=priority,
        conditions_met=frozenset(["cond1"]),
        timestamp=make_timestamp(),
        context_hash=ctx_hash
    )


def make_agent(agent_id: str, decision: str, confidence: float = 0.9, success: bool = True, error: str = None) -> AgentOutput:
    """Create a test agent output."""
    return AgentOutput(
        agent_id=agent_id,
        decision=decision,
        confidence=confidence,
        reasoning="test reasoning",
        timestamp=make_timestamp(),
        execution_time_ms=100,
        success=success,
        error=error
    )


def make_override(override_id: str, source_id: str, target_id: str, priority: int = 10) -> Override:
    """Create a test override."""
    return Override(
        override_id=override_id,
        source_entity=make_entity_ref(EntityType.RULE, source_id),
        target_entity=make_entity_ref(EntityType.RULE, target_id),
        override_value="overridden",
        priority=priority,
        valid_from=make_timestamp(-3600),
        valid_until=make_timestamp(3600)
    )


def make_context():
    """Create a minimal test context."""
    from conflict_models import ConflictContext
    return ConflictContext(
        input_state={"test": True},
        active_rules=(),
        active_agents=(),
        active_overrides=(),
        timestamp=make_timestamp(),
        trace_id="TEST-001"
    )


# =============================================================================
# TEST CASES: SIGNAL CONFLICTS
# =============================================================================

class TestSignalConflictDetector(unittest.TestCase):
    """Tests for SIGNAL_CONFLICT detection."""
    
    def test_no_conflict_single_signal(self):
        """Single signal should produce no conflict."""
        signals = (make_signal("verified", True),)
        context = make_context()
        
        conflicts = SignalConflictDetector.detect(signals, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_no_conflict_same_values(self):
        """Multiple signals with same value should not conflict."""
        signals = (
            make_signal("verified", True, source_id="src1"),
            make_signal("verified", True, source_id="src2"),
        )
        context = make_context()
        
        conflicts = SignalConflictDetector.detect(signals, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_conflict_different_values(self):
        """Signals with different values for same name MUST conflict."""
        signals = (
            make_signal("verified", True, source_id="src1"),
            make_signal("verified", False, source_id="src2"),
        )
        context = make_context()
        
        conflicts = SignalConflictDetector.detect(signals, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.SIGNAL_CONFLICT)
        self.assertEqual(len(conflicts[0].involved_entities), 2)
    
    def test_n_way_conflict(self):
        """More than 2 signals in conflict (edge case)."""
        signals = (
            make_signal("status", "active", source_id="src1"),
            make_signal("status", "pending", source_id="src2"),
            make_signal("status", "suspended", source_id="src3"),
        )
        context = make_context()
        
        conflicts = SignalConflictDetector.detect(signals, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(len(conflicts[0].involved_entities), 3)
        self.assertTrue(conflicts[0].is_multi_party)
    
    def test_different_signal_names_no_conflict(self):
        """Different signal names should not conflict."""
        signals = (
            make_signal("verified", True),
            make_signal("active", False),
        )
        context = make_context()
        
        conflicts = SignalConflictDetector.detect(signals, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_reproducibility_hash_deterministic(self):
        """Same conflict should produce same hash."""
        signals = (
            make_signal("verified", True, source_id="src1"),
            make_signal("verified", False, source_id="src2"),
        )
        context = make_context()
        
        conflicts1 = SignalConflictDetector.detect(signals, context)
        conflicts2 = SignalConflictDetector.detect(signals, context)
        
        self.assertEqual(
            conflicts1[0].reproducibility_hash,
            conflicts2[0].reproducibility_hash
        )


# =============================================================================
# TEST CASES: RULE CONTRADICTIONS
# =============================================================================

class TestRuleContradictionDetector(unittest.TestCase):
    """Tests for RULE_CONTRADICTION detection."""
    
    def test_no_conflict_single_rule(self):
        """Single rule should produce no conflict."""
        rules = (make_rule("r1", "APPROVE"),)
        context = make_context()
        
        conflicts = RuleContradictionDetector.detect(rules, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_no_conflict_same_decision(self):
        """Rules with same decision should not conflict."""
        rules = (
            make_rule("r1", "APPROVE", ctx_hash="ctx1"),
            make_rule("r2", "APPROVE", ctx_hash="ctx1"),
        )
        context = make_context()
        
        conflicts = RuleContradictionDetector.detect(rules, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_conflict_different_decisions_same_context(self):
        """Different decisions for same context MUST conflict."""
        rules = (
            make_rule("r1", "APPROVE", ctx_hash="ctx1"),
            make_rule("r2", "DENY", ctx_hash="ctx1"),
        )
        context = make_context()
        
        conflicts = RuleContradictionDetector.detect(rules, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.RULE_CONTRADICTION)
        self.assertTrue(conflicts[0].blocking)
    
    def test_no_conflict_different_contexts(self):
        """Different contexts should not conflict."""
        rules = (
            make_rule("r1", "APPROVE", ctx_hash="ctx1"),
            make_rule("r2", "DENY", ctx_hash="ctx2"),
        )
        context = make_context()
        
        conflicts = RuleContradictionDetector.detect(rules, context)
        
        self.assertEqual(len(conflicts), 0)


# =============================================================================
# TEST CASES: PRIORITY COLLISIONS
# =============================================================================

class TestPriorityCollisionDetector(unittest.TestCase):
    """Tests for PRIORITY_COLLISION detection."""
    
    def test_no_collision_different_priorities(self):
        """Different priorities should not collide."""
        rules = (
            make_rule("r1", "APPROVE", priority=10, ctx_hash="ctx1"),
            make_rule("r2", "DENY", priority=20, ctx_hash="ctx1"),
        )
        context = make_context()
        
        conflicts = PriorityCollisionDetector.detect(rules, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_collision_same_priority_different_decisions(self):
        """Same priority with different decisions MUST collide."""
        rules = (
            make_rule("r1", "APPROVE", priority=10, ctx_hash="ctx1"),
            make_rule("r2", "DENY", priority=10, ctx_hash="ctx1"),
        )
        context = make_context()
        
        conflicts = PriorityCollisionDetector.detect(rules, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.PRIORITY_COLLISION)
        self.assertEqual(conflicts[0].recommended_resolution_class, ResolutionClass.VOTING)
    
    def test_no_collision_same_priority_same_decision(self):
        """Same priority with same decision should not collide."""
        rules = (
            make_rule("r1", "APPROVE", priority=10, ctx_hash="ctx1"),
            make_rule("r2", "APPROVE", priority=10, ctx_hash="ctx1"),
        )
        context = make_context()
        
        conflicts = PriorityCollisionDetector.detect(rules, context)
        
        self.assertEqual(len(conflicts), 0)


# =============================================================================
# TEST CASES: AGENT DISAGREEMENTS
# =============================================================================

class TestAgentDisagreementDetector(unittest.TestCase):
    """Tests for AGENT_DISAGREEMENT detection."""
    
    def test_no_disagreement_single_agent(self):
        """Single agent cannot disagree."""
        agents = (make_agent("a1", "APPROVE"),)
        context = make_context()
        
        conflicts = AgentDisagreementDetector.detect(agents, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_disagreement_different_decisions(self):
        """Agents with different decisions MUST disagree."""
        agents = (
            make_agent("a1", "APPROVE"),
            make_agent("a2", "DENY"),
        )
        context = make_context()
        
        conflicts = AgentDisagreementDetector.detect(agents, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.AGENT_DISAGREEMENT)
    
    def test_no_disagreement_failed_agents_excluded(self):
        """Failed agents should not count toward disagreement."""
        agents = (
            make_agent("a1", "APPROVE", success=True),
            make_agent("a2", "DENY", success=False, error="timeout"),
        )
        context = make_context()
        
        conflicts = AgentDisagreementDetector.detect(agents, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_n_way_disagreement(self):
        """More than 2 agents disagreeing (edge case)."""
        agents = (
            make_agent("a1", "APPROVE"),
            make_agent("a2", "DENY"),
            make_agent("a3", "ESCALATE"),
        )
        context = make_context()
        
        conflicts = AgentDisagreementDetector.detect(agents, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(len(conflicts[0].involved_entities), 3)


# =============================================================================
# TEST CASES: OVERRIDE LOOPS
# =============================================================================

class TestOverrideLoopDetector(unittest.TestCase):
    """Tests for OVERRIDE_LOOP detection."""
    
    def test_no_loop_linear_chain(self):
        """Linear override chain should not loop."""
        overrides = (
            make_override("o1", "a", "b"),
            make_override("o2", "b", "c"),
        )
        context = make_context()
        
        conflicts = OverrideLoopDetector.detect(overrides, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_simple_loop_detected(self):
        """Simple A→B→A loop MUST be detected."""
        overrides = (
            make_override("o1", "a", "b"),
            make_override("o2", "b", "a"),
        )
        context = make_context()
        
        conflicts = OverrideLoopDetector.detect(overrides, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.OVERRIDE_LOOP)
        self.assertTrue(conflicts[0].blocking)
        self.assertEqual(conflicts[0].recommended_resolution_class, ResolutionClass.CYCLE_BREAKING)
    
    def test_three_way_loop_detected(self):
        """A→B→C→A loop MUST be detected."""
        overrides = (
            make_override("o1", "a", "b"),
            make_override("o2", "b", "c"),
            make_override("o3", "c", "a"),
        )
        context = make_context()
        
        conflicts = OverrideLoopDetector.detect(overrides, context)
        
        self.assertEqual(len(conflicts), 1)


# =============================================================================
# TEST CASES: DEADLOCKS
# =============================================================================

class TestDeadlockDetector(unittest.TestCase):
    """Tests for DEADLOCK detection."""
    
    def test_no_deadlock_valid_path_exists(self):
        """When a valid decision exists, no deadlock."""
        rules = (
            make_rule("r1", "APPROVE"),
            make_rule("r2", "DENY"),
        )
        constraints = {
            "allow_approve": lambda s: True,  # Always passes
        }
        context = make_context()
        
        conflicts = DeadlockDetector.detect(rules, constraints, {}, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_deadlock_no_valid_decision(self):
        """When no decision satisfies constraints, DEADLOCK."""
        rules = (
            make_rule("r1", "APPROVE"),
            make_rule("r2", "DENY"),
        )
        constraints = {
            "no_approve": lambda s: s.get("decision") != "APPROVE",
            "no_deny": lambda s: s.get("decision") != "DENY",
        }
        context = make_context()
        
        conflicts = DeadlockDetector.detect(rules, constraints, {}, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.DEADLOCK)
        self.assertEqual(conflicts[0].severity_score, 0.95)
        self.assertEqual(conflicts[0].recommended_resolution_class, ResolutionClass.SYSTEM_HALT)
    
    def test_no_deadlock_empty_rules(self):
        """Empty rules should not deadlock."""
        rules = ()
        constraints = {"always_fail": lambda s: False}
        context = make_context()
        
        conflicts = DeadlockDetector.detect(rules, constraints, {}, context)
        
        self.assertEqual(len(conflicts), 0)


# =============================================================================
# TEST CASES: AMBIGUOUS STATE
# =============================================================================

class TestAmbiguousStateDetector(unittest.TestCase):
    """Tests for AMBIGUOUS_STATE and DATA_ABSENCE detection."""
    
    def test_missing_required_signals(self):
        """Missing required signals MUST trigger DATA_ABSENCE."""
        signals = (make_signal("status", "active"),)
        agents = ()
        required = {"status", "verified", "score"}  # verified & score missing
        context = make_context()
        
        conflicts = AmbiguousStateDetector.detect(signals, agents, required, context)
        
        # Should have DATA_ABSENCE conflict
        data_absence = [c for c in conflicts if c.conflict_type == ConflictType.DATA_ABSENCE]
        self.assertEqual(len(data_absence), 1)
        self.assertTrue(data_absence[0].blocking)
    
    def test_low_confidence_signals(self):
        """Low confidence signals MUST trigger AMBIGUOUS_STATE."""
        signals = (
            make_signal("status", "active", confidence=0.5),  # Below 0.7 threshold
        )
        agents = ()
        required = set()
        context = make_context()
        
        conflicts = AmbiguousStateDetector.detect(signals, agents, required, context)
        
        ambiguous = [c for c in conflicts if c.conflict_type == ConflictType.AMBIGUOUS_STATE]
        self.assertEqual(len(ambiguous), 1)
    
    def test_low_confidence_agents(self):
        """Low confidence agents MUST trigger AMBIGUOUS_STATE."""
        signals = ()
        agents = (
            make_agent("a1", "APPROVE", confidence=0.5),  # Below threshold
        )
        required = set()
        context = make_context()
        
        conflicts = AmbiguousStateDetector.detect(signals, agents, required, context)
        
        ambiguous = [c for c in conflicts if c.conflict_type == ConflictType.AMBIGUOUS_STATE]
        self.assertEqual(len(ambiguous), 1)


# =============================================================================
# TEST CASES: TEMPORAL CONFLICTS
# =============================================================================

class TestTemporalConflictDetector(unittest.TestCase):
    """Tests for TEMPORAL_CONFLICT detection."""
    
    def test_no_conflict_no_previous_state(self):
        """No previous state means no temporal conflict."""
        current = {"balance": 100}
        previous = None
        invariants = {}
        context = make_context()
        
        conflicts = TemporalConflictDetector.detect(current, previous, invariants, context)
        
        self.assertEqual(len(conflicts), 0)
    
    def test_invariant_violation_detected(self):
        """Invariant violation MUST be detected."""
        current = {"balance": -50}  # Negative balance
        previous = {"balance": 100}
        invariants = {
            "balance_non_negative": lambda prev, curr: curr.get("balance", 0) >= 0,
        }
        context = make_context()
        
        conflicts = TemporalConflictDetector.detect(current, previous, invariants, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.TEMPORAL_CONFLICT)
    
    def test_invariant_satisfied_no_conflict(self):
        """Satisfied invariant should not conflict."""
        current = {"balance": 50}
        previous = {"balance": 100}
        invariants = {
            "balance_non_negative": lambda prev, curr: curr.get("balance", 0) >= 0,
        }
        context = make_context()
        
        conflicts = TemporalConflictDetector.detect(current, previous, invariants, context)
        
        self.assertEqual(len(conflicts), 0)


# =============================================================================
# TEST CASES: AGENT FAILURES
# =============================================================================

class TestAgentFailureDetector(unittest.TestCase):
    """Tests for AGENT_FAILURE detection."""
    
    def test_failed_agent_detected(self):
        """Failed agent MUST be detected."""
        agents = (
            make_agent("a1", "APPROVE", success=True),
            make_agent("a2", "", success=False, error="timeout"),
        )
        required = set()
        context = make_context()
        
        conflicts = AgentFailureDetector.detect(agents, required, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].conflict_type, ConflictType.AGENT_FAILURE)
        self.assertEqual(conflicts[0].recommended_resolution_class, ResolutionClass.AGENT_RETRY)
    
    def test_missing_required_agent_detected(self):
        """Missing required agent MUST be detected."""
        agents = (make_agent("a1", "APPROVE"),)
        required = {"a1", "a2", "a3"}  # a2, a3 missing
        context = make_context()
        
        conflicts = AgentFailureDetector.detect(agents, required, context)
        
        self.assertEqual(len(conflicts), 1)


# =============================================================================
# TEST CASES: FULL ENGINE INTEGRATION
# =============================================================================

class TestConflictDetectionEngine(unittest.TestCase):
    """Integration tests for the full detection engine."""
    
    def test_empty_input_no_conflicts(self):
        """Empty input should produce no conflicts."""
        engine = ConflictDetectionEngine()
        detection_input = DetectionInput(
            signals=(),
            rules=(),
            agents=(),
            overrides=(),
            constraints={},
            state={},
            trace_id="TEST"
        )
        
        batch = engine.detect_all(detection_input)
        
        self.assertEqual(batch.total_conflicts, 0)
        self.assertFalse(batch.has_blocking)
    
    def test_multiple_conflict_types_detected(self):
        """Engine should detect multiple conflict types in one pass."""
        engine = ConflictDetectionEngine(required_signals={"missing_signal"})
        
        detection_input = DetectionInput(
            signals=(
                make_signal("verified", True, source_id="s1"),
                make_signal("verified", False, source_id="s2"),
            ),
            rules=(
                make_rule("r1", "APPROVE", priority=10, ctx_hash="c1"),
                make_rule("r2", "DENY", priority=10, ctx_hash="c1"),
            ),
            agents=(),
            overrides=(),
            constraints={},
            state={},
            trace_id="TEST"
        )
        
        batch = engine.detect_all(detection_input)
        
        # Should have: SIGNAL_CONFLICT, RULE_CONTRADICTION, PRIORITY_COLLISION, DATA_ABSENCE
        self.assertGreaterEqual(batch.total_conflicts, 3)
        
        conflict_types = {c.conflict_type for c in batch.conflicts}
        self.assertIn(ConflictType.SIGNAL_CONFLICT, conflict_types)
        self.assertIn(ConflictType.PRIORITY_COLLISION, conflict_types)
    
    def test_batch_reproducibility(self):
        """Same input should produce same batch hash."""
        engine = ConflictDetectionEngine()
        
        detection_input = DetectionInput(
            signals=(make_signal("test", True),),
            rules=(),
            agents=(),
            overrides=(),
            constraints={},
            state={"key": "value"},
            trace_id="TEST"
        )
        
        batch1 = engine.detect_all(detection_input)
        batch2 = engine.detect_all(detection_input)
        
        self.assertEqual(batch1.input_hash, batch2.input_hash)
    
    def test_diagnostics_available(self):
        """Diagnostics should be available after detection."""
        engine = ConflictDetectionEngine()
        detection_input = DetectionInput(
            signals=(),
            rules=(),
            agents=(),
            overrides=(),
            constraints={},
            state={},
            trace_id="TEST"
        )
        
        engine.detect_all(detection_input)
        diag = engine.get_detection_diagnostics()
        
        self.assertIn("detectors_run", diag)
        self.assertIn("all_successful", diag)
        self.assertTrue(diag["all_successful"])


# =============================================================================
# TEST CASES: EDGE CASES
# =============================================================================

class TestEdgeCases(unittest.TestCase):
    """Tests for documented edge cases."""
    
    def test_conflict_with_more_than_2_entities(self):
        """N-way conflicts should be handled correctly."""
        signals = tuple(
            make_signal("status", f"value_{i}", source_id=f"src_{i}")
            for i in range(5)
        )
        context = make_context()
        
        conflicts = SignalConflictDetector.detect(signals, context)
        
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(len(conflicts[0].involved_entities), 5)
        self.assertTrue(conflicts[0].is_multi_party)
    
    def test_severity_increases_with_entity_count(self):
        """Multi-party conflicts should have higher severity."""
        # 2-party conflict
        signals_2 = (
            make_signal("x", "a", source_id="s1"),
            make_signal("x", "b", source_id="s2"),
        )
        
        # 5-party conflict
        signals_5 = tuple(
            make_signal("y", f"v{i}", source_id=f"s{i}")
            for i in range(5)
        )
        
        context = make_context()
        
        conflict_2 = SignalConflictDetector.detect(signals_2, context)[0]
        conflict_5 = SignalConflictDetector.detect(signals_5, context)[0]
        
        self.assertGreater(conflict_5.severity_score, conflict_2.severity_score)
    
    def test_constraint_exception_handling(self):
        """Constraint exceptions should be captured, not silently ignored."""
        rules = (make_rule("r1", "TEST"),)
        constraints = {
            "bad_constraint": lambda s: 1/0,  # Will raise ZeroDivisionError
        }
        context = make_context()
        
        # Should detect as deadlock (constraint failed = not satisfied)
        conflicts = DeadlockDetector.detect(rules, constraints, {}, context)
        
        # Constraint that throws is treated as violated
        self.assertEqual(len(conflicts), 1)


# =============================================================================
# TEST CASES: CONVENIENCE FUNCTION
# =============================================================================

class TestConvenienceFunction(unittest.TestCase):
    """Tests for the detect_conflicts convenience function."""
    
    def test_basic_usage(self):
        """Basic usage of detect_conflicts should work."""
        batch = detect_conflicts(
            signals=(
                make_signal("x", True, source_id="a"),
                make_signal("x", False, source_id="b"),
            ),
            state={"test": True}
        )
        
        self.assertIsNotNone(batch)
        self.assertGreater(batch.total_conflicts, 0)
    
    def test_empty_call(self):
        """Calling with no arguments should work."""
        batch = detect_conflicts()
        
        self.assertEqual(batch.total_conflicts, 0)


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
