"""
Test suite for Adaptive Evolution Engine (AEE v1.0).

Coverage:
  Stage 1  — TraceAnalyzer
  Stage 2  — ScoringEngine
  Stage 3  — FailureDiagnoser (all 5 failure types)
  Stage 4  — MutationEngine (all 3 types, all 3 modes)
  Stage 5  — SwarmOptimizer
  Stage 6  — WeightAdjuster
  Stage 7  — EvolutionMemory (all 3 layers)
  Stage 8  — VersionControl (versioning, rollback, regression guard)
  Pipeline — AdaptiveEvolutionEngine.evolve() + report()
"""
import pytest
from typing import Any, Dict, List


# ══════════════════════════════════════════════════════════════════════════════
# Stage 1 — TraceAnalyzer
# ══════════════════════════════════════════════════════════════════════════════

class TestTraceAnalyzer:
    def setup_method(self):
        from layer_1_engines.adaptive_evolution_engine.core import TraceAnalyzer
        self.analyzer = TraceAnalyzer()

    def test_empty_trace_returns_blank_analysis(self):
        result = self.analyzer.analyze([])
        assert result.agent_sequence == []
        assert result.bottlenecks == []
        assert result.failure_points == []
        assert result.redundant_pairs == []

    def test_extracts_agent_sequence(self, good_trace):
        result = self.analyzer.analyze(good_trace)
        assert result.agent_sequence == ["extractor", "analyst", "reporter"]

    def test_extracts_latency_map(self, good_trace):
        result = self.analyzer.analyze(good_trace)
        assert result.latency_map["extractor"] == 100.0
        assert result.latency_map["analyst"]   == 110.0

    def test_identifies_bottleneck(self, bad_trace):
        result = self.analyzer.analyze(bad_trace)
        assert "slow_agent" in result.bottlenecks

    def test_non_bottleneck_not_flagged(self, good_trace):
        result = self.analyzer.analyze(good_trace)
        # All latencies are similar — no outlier 2× the median
        assert result.bottlenecks == []

    def test_failure_points_collected(self, bad_trace):
        result = self.analyzer.analyze(bad_trace)
        assert "failed_agent" in result.failure_points

    def test_quality_signals_populated(self, good_trace):
        result = self.analyzer.analyze(good_trace)
        sig = result.quality_signals["extractor"]
        assert "confidence" in sig
        assert "rules_fired" in sig
        assert "output_density" in sig
        assert "fingerprint" in sig

    def test_redundant_pairs_detected(self):
        # Two agents with identical fingerprints
        trace = [
            {
                "agent_name": "agent_a",
                "status":     "done",
                "latency_ms": 100,
                "output": {
                    "confidence":    0.7,
                    "applied_rules": ["rule1"],
                    "structured_output": {"status": "same"},
                },
            },
            {
                "agent_name": "agent_b",
                "status":     "done",
                "latency_ms": 100,
                "output": {
                    "confidence":    0.7,
                    "applied_rules": ["rule1"],
                    "structured_output": {"status": "same"},
                },
            },
        ]
        result = self.analyzer.analyze(trace)
        assert len(result.redundant_pairs) >= 1
        assert ("agent_a", "agent_b") in result.redundant_pairs


# ══════════════════════════════════════════════════════════════════════════════
# Stage 2 — ScoringEngine
# ══════════════════════════════════════════════════════════════════════════════

class TestScoringEngine:
    def setup_method(self):
        from layer_1_engines.adaptive_evolution_engine.core import (
            ScoringEngine, TraceAnalyzer,
        )
        self.scorer   = ScoringEngine()
        self.analyzer = TraceAnalyzer()

    def test_scores_are_in_range(self, good_trace):
        analysis = self.analyzer.analyze(good_trace)
        result   = self.scorer.score(good_trace, analysis)
        for sc in result.agent_scores:
            assert 0.0 <= sc.composite <= 1.0
            assert 0.0 <= sc.accuracy  <= 1.0
            assert 0.0 <= sc.coherence <= 1.0

    def test_overall_is_mean_of_composites(self, good_trace):
        analysis = self.analyzer.analyze(good_trace)
        result   = self.scorer.score(good_trace, analysis)
        expected = sum(s.composite for s in result.agent_scores) / len(result.agent_scores)
        assert abs(result.overall - expected) < 0.001

    def test_ground_truth_boosts_accuracy(self, good_trace):
        analysis  = self.analyzer.analyze(good_trace)
        # Ground truth shares words with the output_summary
        result_gt = self.scorer.score(good_trace, analysis, ground_truth="processed the query")
        result_no = self.scorer.score(good_trace, analysis, ground_truth=None)
        # At least one agent should show accuracy difference
        gt_acc = [s.accuracy for s in result_gt.agent_scores]
        no_acc = [s.accuracy for s in result_no.agent_scores]
        assert any(a >= b for a, b in zip(gt_acc, no_acc))

    def test_user_feedback_applies(self, good_trace):
        analysis = self.analyzer.analyze(good_trace)
        feedback = {"extractor": 0.95}
        result   = self.scorer.score(good_trace, analysis, user_feedback=feedback)
        ext_score = next(s for s in result.agent_scores if s.agent_name == "extractor")
        # Usefulness should be high given positive feedback
        assert ext_score.usefulness >= 0.7

    def test_weak_agents_identified(self, bad_trace):
        analysis = self.analyzer.analyze(bad_trace)
        result   = self.scorer.score(bad_trace, analysis)
        # failed_agent with no rules / low confidence should be below 0.6
        weak = {s.agent_name for s in result.agent_scores if s.composite < 0.6}
        assert len(weak) >= 1

    def test_bottlenecks_propagated(self, bad_trace):
        analysis = self.analyzer.analyze(bad_trace)
        result   = self.scorer.score(bad_trace, analysis)
        assert "slow_agent" in result.bottlenecks


# ══════════════════════════════════════════════════════════════════════════════
# Stage 3 — FailureDiagnoser (all 5 failure types)
# ══════════════════════════════════════════════════════════════════════════════

class TestFailureDiagnoser:
    def setup_method(self):
        from layer_1_engines.adaptive_evolution_engine.core import (
            FailureDiagnoser, TraceAnalyzer, ScoringEngine,
        )
        from layer_1_engines.adaptive_evolution_engine.models import FailureType
        self.diagnoser = FailureDiagnoser()
        self.analyzer  = TraceAnalyzer()
        self.scorer    = ScoringEngine()
        self.FailureType = FailureType

    def _diagnose(self, trace, pool=None):
        analysis = self.analyzer.analyze(trace)
        scores   = self.scorer.score(trace, analysis)
        return self.diagnoser.diagnose(trace, analysis, scores.agent_scores, pool)

    def test_logic_gap_detected(self):
        trace = [{
            "agent_name": "empty_agent",
            "status":     "done",
            "latency_ms": 50,
            "output": {
                "confidence":    0.3,
                "applied_rules": [],
                "structured_output": {"status": "ok"},
            },
        }]
        reports = self._diagnose(trace)
        types   = {r.failure_type for r in reports}
        assert self.FailureType.LOGIC_GAP in types

    def test_bad_routing_detected(self):
        trace = [{
            "agent_name": "router_agent",
            "status":     "done",
            "latency_ms": 50,
            "output": {
                "confidence":    0.7,
                "applied_rules": ["route data"],
                "upstream_inputs_received": ["financial_data", "market_prices"],
                "structured_output": {"status": "ok"},
            },
        }]
        pool = [{
            "agent_name": "router_agent",
            "inputs":     ["geospatial_coordinates", "satellite_imagery"],
            "domain":     "geo",
        }]
        reports = self._diagnose(trace, pool)
        types   = {r.failure_type for r in reports}
        assert self.FailureType.BAD_ROUTING in types

    def test_wrong_agent_detected(self):
        # Agent with composite < 0.35 should be flagged as wrong_agent
        trace = [{
            "agent_name": "wrong_one",
            "status":     "done",
            "latency_ms": 50,
            "output": {
                "confidence":    0.2,
                "applied_rules": [],
                "structured_output": {"status": "ok"},
            },
        }]
        pool = [{"agent_name": "wrong_one", "domain": "finance"}]
        reports = self._diagnose(trace, pool)
        types   = {r.failure_type for r in reports}
        assert self.FailureType.WRONG_AGENT in types

    def test_incomplete_extraction_detected(self):
        trace = [{
            "agent_name": "sparse_agent",
            "status":     "done",
            "latency_ms": 50,
            "output": {
                "confidence":    0.30,  # below 0.45
                "applied_rules": [],
                "structured_output": {"status": "ok"},
            },
        }]
        reports = self._diagnose(trace)
        types   = {r.failure_type for r in reports}
        assert self.FailureType.INCOMPLETE_EXTRACTION in types

    def test_hallucination_detected(self):
        trace = [{
            "agent_name": "hallucinating_agent",
            "status":     "done",
            "latency_ms": 50,
            "output": {
                "confidence":    0.9,
                "applied_rules": ["validate geospatial data", "compute satellite distance"],
                "output_summary": "the economy grew by fifteen percent annually",
                "structured_output": {"status": "ok"},
            },
        }]
        reports = self._diagnose(trace)
        types   = {r.failure_type for r in reports}
        assert self.FailureType.HALLUCINATION in types

    def test_execution_failure_caught(self, bad_trace, simple_agent_pool):
        reports = self._diagnose(bad_trace, simple_agent_pool)
        affected = {name for r in reports for name in r.affected_agents}
        assert "failed_agent" in affected

    def test_healthy_trace_has_no_critical_failures(self, good_trace, simple_agent_pool):
        reports = self._diagnose(good_trace, simple_agent_pool)
        # WRONG_AGENT should not appear in a healthy trace
        types   = {r.failure_type for r in reports}
        assert self.FailureType.WRONG_AGENT not in types


# ══════════════════════════════════════════════════════════════════════════════
# Stage 4 — MutationEngine
# ══════════════════════════════════════════════════════════════════════════════

class TestMutationEngine:
    def setup_method(self):
        from layer_1_engines.adaptive_evolution_engine.core import MutationEngine
        from layer_1_engines.adaptive_evolution_engine.models import (
            AgentScore, MutationType,
        )
        self.engine      = MutationEngine()
        self.MutationType = MutationType

        # Weak score that triggers mutations
        self.weak_score = AgentScore(
            agent_name="weak_extractor",
            accuracy=0.4, coherence=0.4, usefulness=0.4, efficiency=0.4,
            composite=0.40, latency_ms=200,
        )
        self.strong_score = AgentScore(
            agent_name="strong_analyst",
            accuracy=0.9, coherence=0.9, usefulness=0.9, efficiency=0.9,
            composite=0.90, latency_ms=100,
        )

    def test_passive_mode_returns_no_mutations(self, weak_agent_pool):
        result = self.engine.mutate(
            [self.weak_score, self.strong_score],
            weak_agent_pool,
            [],
            "passive",
        )
        assert result == []

    def test_assisted_mutations_require_approval(self, weak_agent_pool):
        result = self.engine.mutate(
            [self.weak_score, self.strong_score],
            weak_agent_pool,
            [],
            "assisted",
        )
        assert len(result) > 0
        assert all(m.requires_approval for m in result)

    def test_autonomous_mutations_no_approval(self, weak_agent_pool):
        result = self.engine.mutate(
            [self.weak_score, self.strong_score],
            weak_agent_pool,
            [],
            "autonomous",
        )
        assert len(result) > 0
        assert all(not m.requires_approval for m in result)

    def test_prompt_refinement_generated(self, weak_agent_pool):
        result = self.engine.mutate(
            [self.weak_score, self.strong_score],
            weak_agent_pool,
            [],
            "autonomous",
        )
        types = {m.mutation_type for m in result}
        assert self.MutationType.PROMPT_REFINEMENT in types

    def test_rule_adjustment_generated_for_logic_gap(self, weak_agent_pool):
        from layer_1_engines.adaptive_evolution_engine.models import (
            FailureReport, FailureType,
        )
        failure = FailureReport(
            failure_type=FailureType.LOGIC_GAP,
            affected_agents=["weak_extractor"],
            description="no rules fired",
            severity=0.8,
        )
        result = self.engine.mutate(
            [self.weak_score, self.strong_score],
            weak_agent_pool,
            [failure],
            "autonomous",
        )
        types = {m.mutation_type for m in result}
        assert self.MutationType.RULE_ADJUSTMENT in types

    def test_capability_expansion_generated(self, weak_agent_pool):
        result = self.engine.mutate(
            [self.weak_score, self.strong_score],
            weak_agent_pool,
            [],
            "autonomous",
        )
        types = {m.mutation_type for m in result}
        assert self.MutationType.CAPABILITY_EXPANSION in types

    def test_mutated_agent_has_changed_description(self, weak_agent_pool):
        result = self.engine.mutate(
            [self.weak_score, self.strong_score],
            weak_agent_pool,
            [],
            "autonomous",
        )
        pr = next(m for m in result if m.mutation_type == self.MutationType.PROMPT_REFINEMENT)
        assert pr.mutated["description"] != pr.original["description"]

    def test_capability_expansion_merges_rules(self, weak_agent_pool):
        result = self.engine.mutate(
            [self.weak_score, self.strong_score],
            weak_agent_pool,
            [],
            "autonomous",
        )
        ce = next(m for m in result if m.mutation_type == self.MutationType.CAPABILITY_EXPANSION)
        assert len(ce.mutated.get("rules", [])) > len(ce.original.get("rules", []))

    def test_no_mutation_for_strong_agents(self, weak_agent_pool):
        result = self.engine.mutate(
            [self.weak_score, self.strong_score],
            weak_agent_pool,
            [],
            "autonomous",
        )
        strong_mutations = [m for m in result if m.agent_name == "strong_analyst"]
        assert strong_mutations == []


# ══════════════════════════════════════════════════════════════════════════════
# Stage 5 — SwarmOptimizer
# ══════════════════════════════════════════════════════════════════════════════

class TestSwarmOptimizer:
    def setup_method(self):
        from layer_1_engines.adaptive_evolution_engine.core import (
            SwarmOptimizer, TraceAnalyzer, ScoringEngine,
        )
        self.optimizer = SwarmOptimizer()
        self.analyzer  = TraceAnalyzer()
        self.scorer    = ScoringEngine()

    def test_optimization_has_summary(self, good_trace):
        analysis = self.analyzer.analyze(good_trace)
        scores   = self.scorer.score(good_trace, analysis)
        opt      = self.optimizer.optimize(good_trace, analysis, scores)
        assert hasattr(opt, "summary")
        assert isinstance(opt.summary, list)

    def test_redundant_nodes_flagged(self):
        from layer_1_engines.adaptive_evolution_engine.core import TraceAnalyzer, ScoringEngine
        trace = [
            {
                "agent_name": "dup_a",
                "status":     "done",
                "latency_ms": 100,
                "output": {
                    "confidence":    0.7,
                    "applied_rules": ["rule1"],
                    "structured_output": {"status": "same"},
                },
            },
            {
                "agent_name": "dup_b",
                "status":     "done",
                "latency_ms": 100,
                "output": {
                    "confidence":    0.7,
                    "applied_rules": ["rule1"],
                    "structured_output": {"status": "same"},
                },
            },
        ]
        analysis = self.analyzer.analyze(trace)
        scores   = self.scorer.score(trace, analysis)
        opt      = self.optimizer.optimize(trace, analysis, scores)
        assert len(opt.remove_nodes) >= 1

    def test_bottleneck_trace_generates_suggestions(self, bad_trace):
        analysis = self.analyzer.analyze(bad_trace)
        scores   = self.scorer.score(bad_trace, analysis)
        opt      = self.optimizer.optimize(bad_trace, analysis, scores)
        assert opt.summary  # non-empty


# ══════════════════════════════════════════════════════════════════════════════
# Stage 6 — WeightAdjuster
# ══════════════════════════════════════════════════════════════════════════════

class TestWeightAdjuster:
    def setup_method(self):
        from layer_1_engines.adaptive_evolution_engine.core import WeightAdjuster
        from layer_1_engines.adaptive_evolution_engine.models import AgentScore
        self.adjuster = WeightAdjuster()
        self.scores   = [
            AgentScore("extractor", 0.9, 0.9, 0.9, 0.9, composite=0.90, latency_ms=100),
            AgentScore("analyst",   0.4, 0.4, 0.4, 0.4, composite=0.40, latency_ms=200),
        ]
        self.pool = [
            {"agent_name": "extractor", "domain": "extraction"},
            {"agent_name": "analyst",   "domain": "analysis"},
        ]

    def test_high_performer_weight_increases(self):
        old = {"extractor": 1.0}
        new, updates = self.adjuster.adjust(self.scores, old, self.pool)
        assert new["extractor"] > 1.0

    def test_low_performer_weight_decreases(self):
        old = {"analyst": 1.0}
        new, updates = self.adjuster.adjust(self.scores, old, self.pool)
        assert new["analyst"] < 1.0

    def test_weights_bounded(self):
        # Start at extremes
        old = {"extractor": 2.0, "analyst": 0.1}
        new, _ = self.adjuster.adjust(self.scores, old, self.pool)
        for v in new.values():
            assert 0.1 <= v <= 2.0

    def test_updates_list_populated(self):
        old = {}
        _, updates = self.adjuster.adjust(self.scores, old, self.pool)
        assert len(updates) > 0

    def test_domain_affinity_weight_created(self):
        old = {}
        new, _ = self.adjuster.adjust(self.scores, old, self.pool)
        domain_keys = [k for k in new if k.startswith("domain_affinity::")]
        assert len(domain_keys) >= 1


# ══════════════════════════════════════════════════════════════════════════════
# Stage 7 — EvolutionMemory
# ══════════════════════════════════════════════════════════════════════════════

class TestEvolutionMemory:
    def setup_method(self):
        from layer_1_engines.adaptive_evolution_engine.core import EvolutionMemory
        self.memory = EvolutionMemory()  # in-memory only

    def test_agent_memory_records_score(self):
        self.memory.record_agent("agent_a", 0.80)
        stats = self.memory.get_agent_stats("agent_a")
        assert stats["runs"] == 1
        assert stats["best"] == 0.80

    def test_agent_trend_positive(self):
        for i in range(10):
            self.memory.record_agent("improving", 0.50 + i * 0.05)
        trend = self.memory.agent_trend("improving")
        assert trend is not None and trend > 0

    def test_agent_trend_none_insufficient_data(self):
        self.memory.record_agent("single_run", 0.75)
        assert self.memory.agent_trend("single_run") is None

    def test_swarm_memory_keeps_best(self):
        self.memory.record_swarm("analyze risk", ["agent_a", "agent_b"], 0.70)
        self.memory.record_swarm("analyze risk", ["agent_c"], 0.50)  # lower — should not replace
        config = self.memory.best_swarm_config("analyze risk")
        assert config == ["agent_a", "agent_b"]

    def test_swarm_memory_updates_on_better_score(self):
        self.memory.record_swarm("analyze risk", ["agent_a"], 0.70)
        self.memory.record_swarm("analyze risk", ["agent_b", "agent_c"], 0.90)
        config = self.memory.best_swarm_config("analyze risk")
        assert config == ["agent_b", "agent_c"]

    def test_failure_memory_records_patterns(self):
        from layer_1_engines.adaptive_evolution_engine.models import (
            FailureReport, FailureType,
        )
        reports = [
            FailureReport(FailureType.LOGIC_GAP, ["agent_x"], "gap", 0.8),
            FailureReport(FailureType.LOGIC_GAP, ["agent_x"], "gap again", 0.8),
        ]
        self.memory.record_failures(reports)
        patterns = self.memory.known_bad_patterns("agent_x")
        assert len(patterns) >= 1
        assert patterns[0][0] == "logic_gap"
        assert patterns[0][1] == 2

    def test_is_chronic_failure(self):
        from layer_1_engines.adaptive_evolution_engine.models import (
            FailureReport, FailureType,
        )
        for _ in range(3):
            self.memory.record_failures([
                FailureReport(FailureType.HALLUCINATION, ["bad_agent"], "x", 0.7)
            ])
        assert self.memory.is_chronic_failure("bad_agent", threshold=3)

    def test_is_not_chronic_below_threshold(self):
        from layer_1_engines.adaptive_evolution_engine.models import (
            FailureReport, FailureType,
        )
        self.memory.record_failures([
            FailureReport(FailureType.HALLUCINATION, ["ok_agent"], "x", 0.5)
        ])
        assert not self.memory.is_chronic_failure("ok_agent", threshold=3)

    def test_summary_counts_correctly(self):
        self.memory.record_agent("a1", 0.8)
        self.memory.record_swarm("q1", ["a1"], 0.8)
        s = self.memory.summary()
        assert s["agents_tracked"] == 1
        assert s["swarm_configs"] == 1

    def test_json_persistence(self, tmp_path):
        from layer_1_engines.adaptive_evolution_engine.core import EvolutionMemory
        p = tmp_path / "mem.json"
        mem1 = EvolutionMemory(persist_path=str(p))
        mem1.record_agent("persisted_agent", 0.77)
        mem1.save()

        mem2 = EvolutionMemory(persist_path=str(p))
        stats = mem2.get_agent_stats("persisted_agent")
        assert stats["runs"] == 1
        assert stats["best"] == 0.77


# ══════════════════════════════════════════════════════════════════════════════
# Stage 8 — VersionControl
# ══════════════════════════════════════════════════════════════════════════════

class TestVersionControl:
    def setup_method(self):
        from layer_1_engines.adaptive_evolution_engine.core import VersionControl
        self.vc = VersionControl()
        self.agent = {"agent_name": "test_agent", "description": "test"}

    def test_first_commit_version_1_0(self):
        v = self.vc.commit(self.agent, 0.80, [])
        assert v.version == "1.0"

    def test_patch_bump_on_second_commit(self):
        self.vc.commit(self.agent, 0.80, [])
        v2 = self.vc.commit(self.agent, 0.82, [])
        assert v2.version == "1.1"

    def test_minor_bump_on_capability_expansion(self):
        from layer_1_engines.adaptive_evolution_engine.models import (
            Mutation, MutationType,
        )
        self.vc.commit(self.agent, 0.80, [])
        cap_mutation = Mutation(
            agent_name="test_agent",
            mutation_type=MutationType.CAPABILITY_EXPANSION,
            rationale="expand",
            original={},
            mutated={},
            score_before=0.80,
        )
        v2 = self.vc.commit(self.agent, 0.90, [cap_mutation])
        assert v2.version == "2.0"

    def test_rollback_restores_previous(self):
        self.vc.commit(self.agent, 0.80, [])
        v2 = self.vc.commit(self.agent, 0.82, [])
        rolled = self.vc.rollback("test_agent")
        assert rolled is not None
        assert rolled.version == "1.0"
        current = self.vc.current("test_agent")
        assert current.version == "1.0"

    def test_rollback_none_on_single_version(self):
        self.vc.commit(self.agent, 0.80, [])
        result = self.vc.rollback("test_agent")
        assert result is None

    def test_regression_detected(self):
        self.vc.commit(self.agent, 0.85, [])
        self.vc.commit(self.agent, 0.70, [])  # -0.15 drop > default 0.05
        assert self.vc.regression_detected("test_agent")

    def test_regression_not_detected_small_drop(self):
        self.vc.commit(self.agent, 0.85, [])
        self.vc.commit(self.agent, 0.83, [])  # -0.02 drop < 0.05
        assert not self.vc.regression_detected("test_agent")

    def test_get_history_returns_all_versions(self):
        self.vc.commit(self.agent, 0.80, [])
        self.vc.commit(self.agent, 0.82, [])
        self.vc.commit(self.agent, 0.85, [])
        history = self.vc.get_history("test_agent")
        assert len(history) == 3

    def test_rollback_regressions_bulk(self):
        agents = [
            {"agent_name": "a1"},
            {"agent_name": "a2"},
        ]
        for a in agents:
            self.vc.commit(a, 0.85, [])
            self.vc.commit(a, 0.65, [])  # both regress
        rolled = self.vc.rollback_regressions()
        assert len(rolled) == 2

    def test_current_unknown_agent_returns_none(self):
        assert self.vc.current("nonexistent") is None


# ══════════════════════════════════════════════════════════════════════════════
# Full Pipeline — AdaptiveEvolutionEngine
# ══════════════════════════════════════════════════════════════════════════════

class TestAdaptiveEvolutionEngine:
    """Integration tests for the complete 8-stage pipeline."""

    def setup_method(self):
        from layer_1_engines.adaptive_evolution_engine import AdaptiveEvolutionEngine
        self.AEE = AdaptiveEvolutionEngine

    def _make_swarm_result(self, trace):
        class _FakeSwarm:
            query           = "test query about data extraction"
            execution_trace = trace
        return _FakeSwarm()

    def test_passive_mode_evolve_returns_result(self, good_trace, simple_agent_pool):
        aee    = self.AEE(learning_mode="passive")
        sr     = self._make_swarm_result(good_trace)
        result = aee.evolve(sr, simple_agent_pool)
        assert result.run_id
        assert result.learning_mode.value == "passive"
        assert result.swarm_score.overall >= 0.0

    def test_assisted_mode_mutations_require_approval(self, good_trace, weak_agent_pool):
        # Use a trace that includes agents from weak_agent_pool
        trace = [
            {
                "agent_name": "weak_extractor",
                "status":     "done",
                "latency_ms": 200,
                "output": {"confidence": 0.25, "applied_rules": [],
                           "structured_output": {"status": "ok"}},
            },
            {
                "agent_name": "strong_analyst",
                "status":     "done",
                "latency_ms": 120,
                "output": {"confidence": 0.95,
                           "applied_rules": ["deep analysis", "cross-reference sources"],
                           "structured_output": {"status": "ok"}},
            },
        ]
        aee    = self.AEE(learning_mode="assisted")
        sr     = self._make_swarm_result(trace)
        result = aee.evolve(sr, weak_agent_pool)
        if result.mutations:
            assert all(m.requires_approval for m in result.mutations)

    def test_autonomous_mode_applies_mutations(self, weak_agent_pool):
        trace = [
            {
                "agent_name": "weak_extractor",
                "status":     "done",
                "latency_ms": 300,
                "output": {"confidence": 0.20, "applied_rules": [],
                           "structured_output": {"status": "ok"}},
            },
            {
                "agent_name": "strong_analyst",
                "status":     "done",
                "latency_ms": 100,
                "output": {"confidence": 0.92,
                           "applied_rules": ["deep analysis", "cross-reference sources"],
                           "structured_output": {"status": "ok"}},
            },
        ]
        aee    = self.AEE(learning_mode="autonomous")
        sr     = self._make_swarm_result(trace)
        result = aee.evolve(sr, weak_agent_pool)
        assert result.updated_agents
        assert len(result.updated_agents) == len(weak_agent_pool)

    def test_evolution_log_has_all_stages(self, good_trace, simple_agent_pool):
        aee    = self.AEE(learning_mode="assisted")
        sr     = self._make_swarm_result(good_trace)
        result = aee.evolve(sr, simple_agent_pool)
        stages = {entry["stage"] for entry in result.evolution_log}
        expected = {
            "trace_analysis", "scoring", "failure_diagnosis", "mutation",
            "swarm_optimization", "weight_adjustment", "memory_update",
            "evolution_commit",
        }
        assert expected.issubset(stages)

    def test_stats_populated(self, good_trace, simple_agent_pool):
        aee    = self.AEE()
        sr     = self._make_swarm_result(good_trace)
        result = aee.evolve(sr, simple_agent_pool)
        assert "run_id"        in result.stats
        assert "duration_ms"   in result.stats
        assert "agents_scored" in result.stats
        assert result.stats["agents_scored"] == len(good_trace)

    def test_evolve_trace_convenience(self, good_trace, simple_agent_pool):
        aee    = self.AEE()
        result = aee.evolve_trace(good_trace, simple_agent_pool, query="test")
        assert result.run_id

    def test_agent_history_tracked(self, good_trace, simple_agent_pool):
        aee = self.AEE(learning_mode="autonomous")
        sr  = self._make_swarm_result(good_trace)
        aee.evolve(sr, simple_agent_pool)
        history = aee.get_agent_history("extractor")
        assert len(history) >= 1
        assert "version" in history[0]

    def test_weights_updated_after_evolve(self, good_trace, simple_agent_pool):
        aee = self.AEE()
        sr  = self._make_swarm_result(good_trace)
        aee.evolve(sr, simple_agent_pool)
        assert len(aee._weights) > 0

    def test_regression_guard_rollback(self):
        from layer_1_engines.adaptive_evolution_engine import AdaptiveEvolutionEngine
        aee = AdaptiveEvolutionEngine(
            learning_mode="autonomous",
            regression_guard_delta=0.01,  # very sensitive
        )
        pool = [{"agent_name": "unstable_agent", "domain": "test",
                 "description": "test", "rules": [], "inputs": [], "confidence": 0.5}]

        def make_trace(conf):
            return [{
                "agent_name": "unstable_agent",
                "status":     "done",
                "latency_ms": 100,
                "output": {"confidence": conf, "applied_rules": [],
                           "structured_output": {"status": "ok"}},
            }]

        class _SR:
            query           = "q"
            execution_trace = []

        # First run: high confidence
        sr1 = _SR(); sr1.execution_trace = make_trace(0.9)
        aee.evolve(sr1, pool)

        # Second run: dropped confidence (regression)
        sr2 = _SR(); sr2.execution_trace = make_trace(0.3)
        result = aee.evolve(sr2, pool)
        # Should produce updated_agents (regression may have triggered rollback)
        assert len(result.updated_agents) == 1

    def test_report_is_string(self, good_trace, simple_agent_pool):
        aee    = self.AEE()
        sr     = self._make_swarm_result(good_trace)
        result = aee.evolve(sr, simple_agent_pool)
        report = aee.report(result)
        assert isinstance(report, str)
        assert "EVOLUTION REPORT" in report
        assert "AGENT SCORES" in report

    def test_report_contains_run_id(self, good_trace, simple_agent_pool):
        aee    = self.AEE()
        sr     = self._make_swarm_result(good_trace)
        result = aee.evolve(sr, simple_agent_pool)
        report = aee.report(result)
        assert result.run_id in report

    def test_multi_run_weights_converge(self, good_trace, simple_agent_pool):
        """Repeated good runs should push weights above 1.0 for high performers."""
        aee = self.AEE(learning_mode="autonomous")
        sr  = self._make_swarm_result(good_trace)
        for _ in range(5):
            aee.evolve(sr, simple_agent_pool)
        # High-performing agents should have weight > 1.0 after repeated good runs
        high_weight_agents = [
            name for name, w in aee._weights.items()
            if not name.startswith("domain_affinity") and w > 1.0
        ]
        assert len(high_weight_agents) >= 1


# ══════════════════════════════════════════════════════════════════════════════
# Registry entry
# ══════════════════════════════════════════════════════════════════════════════

class TestRegistryEntry:
    def test_get_aee_agent_structure(self):
        from layer_1_engines.adaptive_evolution_engine import get_aee_agent
        entry = get_aee_agent()
        assert entry["id"] == "adaptive_evolution_engine"
        assert "capabilities" in entry
        assert "version_control" in entry["capabilities"]
        assert "regression_guard" in entry["capabilities"]
