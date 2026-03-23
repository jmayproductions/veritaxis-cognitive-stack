"""
Test suite for Meta Intelligence Orchestrator (MIO v1.0).

Coverage:
  Stage 1 — QueryClassifier (task types, domain, complexity, urgency)
  Stage 2 — SystemSelector (mappings, mode adjustments, cross-domain)
  Stage 3 — StrategyPlanner (all mode × complexity × urgency combos)
  Stage 4 — ResourceAllocator (budget distribution, model tiers)
  Stage 5 — PipelineBuilder (DAG construction, topological order)
  Stage 6 — ContextInjector (field presence)
  Stage 7 — ExecutionMonitor (normal, crash, low-confidence, cascade)
  Stage 8 — OutputSynthesizer (all 3 strategies)
  Memory  — MIOMemory (all 3 layers, persistence)
  Pipeline — MetaIntelligenceOrchestrator.orchestrate() + modes + report()
"""
import pytest
from typing import Any, Dict


# ── Inline test helpers ────────────────────────────────────────────────────────

def _make_executor(confidence: float = 0.80, status: str = "done"):
    """Factory: returns a stub executor with controllable confidence/status."""
    def _executor(system_id: str, query: str, ctx: Dict, budget: int) -> Dict[str, Any]:
        return {
            "system":      system_id,
            "output":      f"{system_id} result",
            "confidence":  confidence,
            "tokens_used": 500,
            "status":      status,
        }
    return _executor


def _crashing_executor(system_id, query, ctx, budget):
    raise RuntimeError("intentional crash")


# ══════════════════════════════════════════════════════════════════════════════
# Stage 1 — QueryClassifier
# ══════════════════════════════════════════════════════════════════════════════

class TestQueryClassifier:
    def setup_method(self):
        from layer_1_engines.meta_intelligence_orchestrator.core import QueryClassifier
        from layer_1_engines.meta_intelligence_orchestrator.models import TaskType, DomainType
        self.clf        = QueryClassifier()
        self.TaskType   = TaskType
        self.DomainType = DomainType

    def test_extraction_task_type(self):
        r = self.clf.classify("extract all pricing strategies from this PDF")
        assert self.TaskType.EXTRACTION in r.task_types

    def test_generation_task_type(self):
        r = self.clf.classify("build a pricing engine for SaaS")
        assert self.TaskType.GENERATION in r.task_types

    def test_analysis_task_type(self):
        r = self.clf.classify("analyze geopolitical risk in the Middle East")
        assert self.TaskType.ANALYSIS in r.task_types

    def test_simulation_task_type(self):
        r = self.clf.classify("predict market movements for Q3")
        assert self.TaskType.SIMULATION in r.task_types

    def test_multi_step_task_type(self):
        r = self.clf.classify("optimize pricing strategy and improve agent efficiency")
        assert self.TaskType.MULTI_STEP in r.task_types

    def test_multiple_task_types_detected(self):
        r = self.clf.classify("extract and analyze financial data then build a report")
        assert len(r.task_types) >= 2

    def test_default_analysis_when_no_verb(self):
        r = self.clf.classify("geopolitical situation in Ukraine")
        assert self.TaskType.ANALYSIS in r.task_types

    def test_domain_culinary(self):
        r = self.clf.classify("build a recipe recommendation engine")
        assert r.domain == self.DomainType.CULINARY

    def test_domain_geopolitics(self):
        r = self.clf.classify("analyze geopolitical risk in the Middle East")
        assert r.domain == self.DomainType.GEOPOLITICS

    def test_domain_ml(self):
        r = self.clf.classify("train a machine learning model for classification")
        assert r.domain == self.DomainType.ML

    def test_domain_finance(self):
        r = self.clf.classify("analyze market trading patterns")
        assert r.domain == self.DomainType.FINANCE

    def test_domain_security(self):
        r = self.clf.classify("assess cyber threat vectors")
        assert r.domain == self.DomainType.SECURITY

    def test_domain_general_fallback(self):
        r = self.clf.classify("do something interesting")
        assert r.domain == self.DomainType.GENERAL

    def test_domain_from_user_context(self):
        r = self.clf.classify("process this data", user_context={"domain": "legal"})
        assert r.domain == self.DomainType.LEGAL

    def test_high_complexity_signal(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import Complexity
        r = self.clf.classify("run a complex multi-step pipeline for cross-domain analysis")
        assert r.complexity == Complexity.HIGH

    def test_low_complexity_signal(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import Complexity
        r = self.clf.classify("just extract this simple file")
        assert r.complexity == Complexity.LOW

    def test_urgency_realtime_keyword(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import Urgency
        r = self.clf.classify("analyze this quickly and urgently")
        assert r.urgency == Urgency.REALTIME

    def test_urgency_realtime_from_context(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import Urgency
        r = self.clf.classify("analyze this", user_context={"urgency": "realtime"})
        assert r.urgency == Urgency.REALTIME

    def test_urgency_batch_default(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import Urgency
        r = self.clf.classify("analyze historical patterns")
        assert r.urgency == Urgency.BATCH

    def test_keywords_extracted(self):
        r = self.clf.classify("extract pricing strategies from PDF documents")
        assert len(r.keywords) > 0


# ══════════════════════════════════════════════════════════════════════════════
# Stage 2 — SystemSelector
# ══════════════════════════════════════════════════════════════════════════════

class TestSystemSelector:
    def setup_method(self):
        from layer_1_engines.meta_intelligence_orchestrator.core import (
            QueryClassifier, SystemSelector,
        )
        from layer_1_engines.meta_intelligence_orchestrator.models import OrchestratorMode
        self.clf      = QueryClassifier()
        self.selector = SystemSelector()
        self.Mode     = OrchestratorMode

    def test_extraction_selects_ame(self, default_registry):
        clf = self.clf.classify("extract data from documents")
        sel = self.selector.select(clf, default_registry, self.Mode.PRODUCTION)
        assert "AME" in sel.primary_systems

    def test_generation_selects_asc(self, default_registry):
        clf = self.clf.classify("build an agent system")
        sel = self.selector.select(clf, default_registry, self.Mode.PRODUCTION)
        assert "ASC" in sel.primary_systems

    def test_multi_step_includes_full_pipeline(self, default_registry):
        clf = self.clf.classify("extract, build, and optimize iteratively")
        sel = self.selector.select(clf, default_registry, self.Mode.BUILDER)
        assert "AME" in sel.primary_systems
        assert "ASC" in sel.primary_systems

    def test_production_mode_removes_aee(self, default_registry):
        clf = self.clf.classify("optimize and iterate the pipeline")
        sel = self.selector.select(clf, default_registry, self.Mode.PRODUCTION)
        assert "AEE" not in sel.primary_systems

    def test_builder_mode_forces_aee(self, default_registry):
        clf = self.clf.classify("build an extraction system")
        sel = self.selector.select(clf, default_registry, self.Mode.BUILDER)
        assert "AEE" in sel.primary_systems

    def test_research_mode_forces_ame(self, default_registry):
        clf = self.clf.classify("analyze patterns in the data")
        sel = self.selector.select(clf, default_registry, self.Mode.RESEARCH)
        assert "AME" in sel.primary_systems

    def test_pipeline_chain_canonical_order(self, default_registry):
        clf = self.clf.classify("extract and then build agents")
        sel = self.selector.select(clf, default_registry, self.Mode.BUILDER)
        chain = sel.pipeline_chain
        # AME must come before ASC and AEE
        if "AME" in chain and "ASC" in chain:
            assert chain.index("AME") < chain.index("ASC")
        if "ASC" in chain and "AEE" in chain:
            assert chain.index("ASC") < chain.index("AEE")

    def test_disabled_system_excluded(self, default_registry):
        default_registry["AME"].enabled = False
        clf = self.clf.classify("extract data from PDFs")
        sel = self.selector.select(clf, default_registry, self.Mode.PRODUCTION)
        assert "AME" not in sel.primary_systems

    def test_rationale_populated(self, default_registry):
        clf = self.clf.classify("build something")
        sel = self.selector.select(clf, default_registry, self.Mode.PRODUCTION)
        assert sel.rationale != ""


# ══════════════════════════════════════════════════════════════════════════════
# Stage 3 — StrategyPlanner
# ══════════════════════════════════════════════════════════════════════════════

class TestStrategyPlanner:
    def setup_method(self):
        from layer_1_engines.meta_intelligence_orchestrator.core import (
            QueryClassifier, StrategyPlanner,
        )
        from layer_1_engines.meta_intelligence_orchestrator.models import (
            OrchestratorMode, ExecutionMode,
        )
        self.clf     = QueryClassifier()
        self.planner = StrategyPlanner()
        self.Mode    = OrchestratorMode
        self.ExMode  = ExecutionMode

    def test_builder_mode_always_deep(self):
        clf    = self.clf.classify("just extract this simple file")
        result = self.planner.plan(clf, self.Mode.BUILDER)
        assert result == self.ExMode.DEEP_PATH

    def test_production_realtime_is_fast(self):
        clf    = self.clf.classify("analyze this urgently")
        result = self.planner.plan(clf, self.Mode.PRODUCTION)
        assert result == self.ExMode.FAST_PATH

    def test_research_high_complexity_is_deep(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import Complexity
        clf = self.clf.classify("run a complex multi-step cross-domain analysis pipeline")
        assert clf.complexity == Complexity.HIGH
        result = self.planner.plan(clf, self.Mode.RESEARCH)
        assert result == self.ExMode.DEEP_PATH

    def test_research_medium_complexity_is_hybrid(self):
        clf    = self.clf.classify("build a pricing system")
        result = self.planner.plan(clf, self.Mode.RESEARCH)
        assert result == self.ExMode.HYBRID_PATH

    def test_production_low_complexity_is_fast(self):
        clf    = self.clf.classify("just extract this simple file")
        result = self.planner.plan(clf, self.Mode.PRODUCTION)
        assert result == self.ExMode.FAST_PATH

    def test_production_high_complexity_is_deep(self):
        clf    = self.clf.classify("run a complex multi-step cross-domain analysis pipeline")
        result = self.planner.plan(clf, self.Mode.PRODUCTION)
        assert result == self.ExMode.DEEP_PATH


# ══════════════════════════════════════════════════════════════════════════════
# Stage 4 — ResourceAllocator
# ══════════════════════════════════════════════════════════════════════════════

class TestResourceAllocator:
    def setup_method(self):
        from layer_1_engines.meta_intelligence_orchestrator.core import (
            QueryClassifier, SystemSelector, StrategyPlanner, ResourceAllocator,
        )
        from layer_1_engines.meta_intelligence_orchestrator.models import OrchestratorMode
        self.clf       = QueryClassifier()
        self.selector  = SystemSelector()
        self.planner   = StrategyPlanner()
        self.allocator = ResourceAllocator()
        self.Mode      = OrchestratorMode

    def _get_allocation(self, query, mode_str, budget=None):
        from layer_1_engines.meta_intelligence_orchestrator.models import OrchestratorMode
        mode = OrchestratorMode(mode_str)
        clf  = self.clf.classify(query)
        sel  = self.selector.select(clf, {
            "AME": __import__(
                "layer_1_engines.meta_intelligence_orchestrator.models",
                fromlist=["SystemSpec"]
            ).SystemSpec("AME", "mining"),
            "ASC": __import__(
                "layer_1_engines.meta_intelligence_orchestrator.models",
                fromlist=["SystemSpec"]
            ).SystemSpec("ASC", "composition"),
        }, mode)
        strat = self.planner.plan(clf, mode)
        return self.allocator.allocate(sel, strat, mode, budget or {"tokens": 10_000})

    def test_budgets_sum_to_total(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import SystemSpec, OrchestratorMode, ExecutionMode
        sel_obj = type("Sel", (), {
            "pipeline_chain":  ["AME", "ASC", "AEE"],
            "primary_systems": ["AME", "ASC", "AEE"],
        })()
        from layer_1_engines.meta_intelligence_orchestrator.core import ResourceAllocator
        alloc = ResourceAllocator().allocate(
            sel_obj, ExecutionMode.DEEP_PATH, OrchestratorMode.BUILDER,
            {"tokens": 10_000},
        )
        total_allocated = sum(alloc.token_budget_per_system.values())
        # Should be close to 10_000 (rounding might cause small diff)
        assert abs(total_allocated - 10_000) <= 10

    def test_fast_path_uses_fast_tier(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import (
            SystemSpec, OrchestratorMode, ExecutionMode,
        )
        from layer_1_engines.meta_intelligence_orchestrator.core import ResourceAllocator
        sel = type("S", (), {"pipeline_chain": ["AME", "ASC"], "primary_systems": ["AME", "ASC"]})()
        alloc = ResourceAllocator().allocate(sel, ExecutionMode.FAST_PATH, OrchestratorMode.PRODUCTION)
        assert alloc.model_tier_per_system["ASC"] == "fast"

    def test_deep_path_asc_uses_premium_tier(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import (
            OrchestratorMode, ExecutionMode,
        )
        from layer_1_engines.meta_intelligence_orchestrator.core import ResourceAllocator
        sel = type("S", (), {"pipeline_chain": ["AME", "ASC"], "primary_systems": ["AME", "ASC"]})()
        alloc = ResourceAllocator().allocate(sel, ExecutionMode.DEEP_PATH, OrchestratorMode.BUILDER)
        assert alloc.model_tier_per_system["ASC"] == "premium"

    def test_each_system_has_token_budget(self):
        from layer_1_engines.meta_intelligence_orchestrator.models import (
            OrchestratorMode, ExecutionMode,
        )
        from layer_1_engines.meta_intelligence_orchestrator.core import ResourceAllocator
        sel = type("S", (), {"pipeline_chain": ["AME", "ASC", "AEE"], "primary_systems": ["AME", "ASC", "AEE"]})()
        alloc = ResourceAllocator().allocate(sel, ExecutionMode.HYBRID_PATH, OrchestratorMode.RESEARCH)
        for s in ["AME", "ASC", "AEE"]:
            assert alloc.token_budget_per_system[s] > 0


# ══════════════════════════════════════════════════════════════════════════════
# Stage 5 — PipelineBuilder
# ══════════════════════════════════════════════════════════════════════════════

class TestPipelineBuilder:
    def setup_method(self):
        from layer_1_engines.meta_intelligence_orchestrator.core import PipelineBuilder
        self.builder = PipelineBuilder()

    def _build(self, chain):
        sel   = type("S", (), {"pipeline_chain": chain, "primary_systems": chain})()
        alloc = type("A", (), {})()
        return self.builder.build(sel, alloc)

    def test_ame_before_asc(self):
        batches = self._build(["AME", "ASC"])
        flat    = [s for b in batches for s in b]
        assert flat.index("AME") < flat.index("ASC")

    def test_asc_before_aee(self):
        batches = self._build(["AME", "ASC", "AEE"])
        flat    = [s for b in batches for s in b]
        assert flat.index("ASC") < flat.index("AEE")

    def test_full_chain_correct_order(self):
        batches = self._build(["AME", "ASC", "AEE"])
        flat    = [s for b in batches for s in b]
        assert flat == ["AME", "ASC", "AEE"]

    def test_independent_systems_can_batch(self):
        # Two independent systems (no declared dependencies between them)
        batches = self._build(["AME", "Veritaxis"])
        # Both should appear in first batch (neither depends on the other)
        first_batch = batches[0]
        assert "AME" in first_batch and "Veritaxis" in first_batch

    def test_single_system_one_batch(self):
        batches = self._build(["ASC"])
        assert len(batches) == 1
        assert batches[0] == ["ASC"]

    def test_all_systems_placed(self):
        chain   = ["AME", "ASC", "AEE"]
        batches = self._build(chain)
        placed  = {s for b in batches for s in b}
        assert placed == set(chain)


# ══════════════════════════════════════════════════════════════════════════════
# Stage 6 — ContextInjector
# ══════════════════════════════════════════════════════════════════════════════

class TestContextInjector:
    def setup_method(self):
        from layer_1_engines.meta_intelligence_orchestrator.core import (
            QueryClassifier, ContextInjector,
        )
        self.clf      = QueryClassifier()
        self.injector = ContextInjector()

    def test_required_fields_present(self):
        clf  = self.clf.classify("extract pricing data")
        ctx  = self.injector.inject("extract pricing data", clf, {}, {"tokens": 20_000})
        for key in ("original_query", "task_types", "domain", "complexity",
                    "urgency", "token_budget"):
            assert key in ctx

    def test_user_goals_injected(self):
        clf  = self.clf.classify("analyze data")
        ctx  = self.injector.inject("analyze data", clf,
                                    {"goals": ["maximize profit"]}, {})
        assert "maximize profit" in ctx["user_goals"]

    def test_output_format_injected(self):
        clf  = self.clf.classify("analyze data")
        ctx  = self.injector.inject("analyze data", clf,
                                    {"output_format": "markdown"}, {})
        assert ctx["output_format"] == "markdown"

    def test_token_budget_from_compute_budget(self):
        clf  = self.clf.classify("extract data")
        ctx  = self.injector.inject("extract data", clf, {}, {"tokens": 99_000})
        assert ctx["token_budget"] == 99_000


# ══════════════════════════════════════════════════════════════════════════════
# Stage 7 — ExecutionMonitor
# ══════════════════════════════════════════════════════════════════════════════

class TestExecutionMonitor:
    def setup_method(self):
        from layer_1_engines.meta_intelligence_orchestrator.core import ExecutionMonitor
        from layer_1_engines.meta_intelligence_orchestrator.models import (
            ExecutionMode, ResourceAllocation, SystemSpec,
        )
        self.monitor  = ExecutionMonitor()
        self.ExMode   = ExecutionMode
        self.ResAlloc = ResourceAllocation
        self.SysSpec  = SystemSpec

    def _run(self, batches, registry, budget=None):
        alloc = self.ResAlloc(
            token_budget_per_system={s: 5_000 for b in batches for s in b},
            execution_order=batches,
            model_tier_per_system={s: "fast" for b in batches for s in b},
            total_budget=budget or 50_000,
        )
        return self.monitor.run(
            batches, registry, "test query", {}, alloc, self.ExMode.FAST_PATH
        )

    def test_normal_execution_produces_results(self, default_registry):
        results, events = self._run([["AME"], ["ASC"]], default_registry)
        names = [r.system_name for r in results]
        assert "AME" in names and "ASC" in names

    def test_all_results_done(self, default_registry):
        results, _ = self._run([["AME"], ["ASC"]], default_registry)
        assert all(r.status == "done" for r in results)

    def test_crash_caught_as_failed(self, default_registry):
        default_registry["AME"].executor = _crashing_executor
        results, events = self._run([["AME"]], default_registry)
        assert results[0].status == "failed"

    def test_crash_generates_reroute_event(self, default_registry):
        from layer_1_engines.meta_intelligence_orchestrator.models import FailSafeAction
        default_registry["AME"].executor = _crashing_executor
        _, events = self._run([["AME"]], default_registry)
        actions = {e.action for e in events}
        assert FailSafeAction.REROUTE in actions

    def test_low_confidence_triggers_rerun_flag(self, default_registry):
        from layer_1_engines.meta_intelligence_orchestrator.models import FailSafeAction
        default_registry["AME"].executor = _make_executor(confidence=0.20)
        _, events = self._run([["AME"]], default_registry)
        actions = {e.action for e in events}
        assert FailSafeAction.RERUN in actions

    def test_cascade_failure_skips_later_batch(self, default_registry):
        from layer_1_engines.meta_intelligence_orchestrator.models import FailSafeAction
        default_registry["AME"].executor = _crashing_executor
        default_registry["ASC"].executor = _crashing_executor
        results, events = self._run([["AME"], ["ASC"], ["AEE"]], default_registry)
        # AEE batch should be skipped due to cascade failure
        names = [r.system_name for r in results]
        assert "AEE" not in names
        actions = {e.action for e in events}
        assert FailSafeAction.SIMPLIFY in actions

    def test_upstream_output_passed_to_next_system(self, default_registry):
        received_ctx = {}

        def capturing_executor(system_id, query, ctx, budget):
            received_ctx.update(ctx)
            return {"confidence": 0.9, "status": "done", "tokens_used": 100}

        default_registry["ASC"].executor = capturing_executor
        self._run([["AME"], ["ASC"]], default_registry)
        assert "upstream_outputs" in received_ctx
        assert "AME" in received_ctx["upstream_outputs"]


# ══════════════════════════════════════════════════════════════════════════════
# Stage 8 — OutputSynthesizer
# ══════════════════════════════════════════════════════════════════════════════

class TestOutputSynthesizer:
    def setup_method(self):
        from layer_1_engines.meta_intelligence_orchestrator.core import OutputSynthesizer
        from layer_1_engines.meta_intelligence_orchestrator.models import (
            ExecutionMode, DomainType, SystemResult,
        )
        self.synth   = OutputSynthesizer()
        self.ExMode  = ExecutionMode
        self.Domain  = DomainType
        self.SR      = SystemResult

    def _make_result(self, name, conf, status="done"):
        return self.SR(name, {"data": name}, conf, 100.0, status)

    def test_empty_results_returns_none(self):
        out = self.synth.synthesize([], self.ExMode.FAST_PATH)
        assert out["output"] is None

    def test_all_failed_returns_degraded(self):
        results = [self._make_result("AME", 0.2, "failed")]
        out     = self.synth.synthesize(results, self.ExMode.FAST_PATH)
        assert out["status"] == "degraded"

    def test_fast_path_hierarchical(self):
        results = [
            self._make_result("AME", 0.7),
            self._make_result("ASC", 0.9),
        ]
        out = self.synth.synthesize(results, self.ExMode.FAST_PATH)
        assert out["strategy"] == "hierarchical"
        assert out["source"] == "ASC"  # last system

    def test_deep_path_confidence_weighted(self):
        results = [
            self._make_result("AME", 0.6),
            self._make_result("ASC", 0.95),
        ]
        out = self.synth.synthesize(results, self.ExMode.DEEP_PATH)
        assert out["strategy"] == "confidence_weighted"
        assert out["source"] == "ASC"  # highest confidence

    def test_hybrid_path_domain_aware(self):
        results = [
            self._make_result("AME", 0.6),
            self._make_result("ASC", 0.8),
        ]
        out = self.synth.synthesize(
            results, self.ExMode.HYBRID_PATH, self.Domain.CULINARY
        )
        assert out["strategy"] == "domain_aware"

    def test_confidence_in_output(self):
        results = [self._make_result("ASC", 0.85)]
        out     = self.synth.synthesize(results, self.ExMode.FAST_PATH)
        assert "confidence" in out
        assert 0.0 <= out["confidence"] <= 1.0

    def test_all_outputs_included_in_deep(self):
        results = [
            self._make_result("AME", 0.6),
            self._make_result("ASC", 0.8),
        ]
        out = self.synth.synthesize(results, self.ExMode.DEEP_PATH)
        assert "AME" in out["all_outputs"]
        assert "ASC" in out["all_outputs"]


# ══════════════════════════════════════════════════════════════════════════════
# MIOMemory
# ══════════════════════════════════════════════════════════════════════════════

class TestMIOMemory:
    def setup_method(self):
        from layer_1_engines.meta_intelligence_orchestrator.core import MIOMemory
        self.memory = MIOMemory()

    def test_system_performance_record(self):
        self.memory.record_system("AME", "done", 120.0, "extraction")
        stats = self.memory.system_stats("AME")
        assert stats["total_runs"] == 1
        assert stats["success_rate"] == 1.0

    def test_system_failure_lowers_success_rate(self):
        self.memory.record_system("AME", "done",   100.0)
        self.memory.record_system("AME", "failed",  50.0)
        stats = self.memory.system_stats("AME")
        assert stats["success_rate"] == 0.5

    def test_top_systems_sorted(self):
        self.memory.record_system("AME", "done", 100.0)
        self.memory.record_system("AME", "done", 100.0)
        self.memory.record_system("ASC", "failed", 50.0)
        tops = self.memory.top_systems(2)
        assert tops[0][0] == "AME"

    def test_user_behavior_preferred_format(self):
        self.memory.record_user_task("u1", "extraction", "json")
        self.memory.record_user_task("u1", "analysis",   "json")
        self.memory.record_user_task("u1", "analysis",   "markdown")
        assert self.memory.preferred_format("u1") == "json"

    def test_user_behavior_common_tasks(self):
        for _ in range(5):
            self.memory.record_user_task("u2", "extraction")
        for _ in range(2):
            self.memory.record_user_task("u2", "analysis")
        tasks = self.memory.common_tasks("u2")
        assert tasks[0] == "extraction"

    def test_workflow_best_chain(self):
        self.memory.record_workflow(["AME", "ASC", "AEE"], 0.90)
        self.memory.record_workflow(["ASC"], 0.60)
        best = self.memory.best_workflow()
        assert best == ["AME", "ASC", "AEE"]

    def test_workflow_score_retrieval(self):
        self.memory.record_workflow(["AME", "ASC"], 0.80)
        self.memory.record_workflow(["AME", "ASC"], 0.90)
        score = self.memory.workflow_score(["AME", "ASC"])
        assert score == pytest.approx(0.85, abs=0.01)

    def test_workflow_score_none_for_unknown(self):
        assert self.memory.workflow_score(["Unknown"]) is None

    def test_summary_counts(self):
        self.memory.record_system("AME", "done", 100.0)
        self.memory.record_workflow(["AME"], 0.8)
        s = self.memory.summary()
        assert s["systems_tracked"]   == 1
        assert s["workflow_patterns"] == 1

    def test_json_persistence(self, tmp_path):
        from layer_1_engines.meta_intelligence_orchestrator.core import MIOMemory
        p    = tmp_path / "mio_mem.json"
        mem1 = MIOMemory(persist_path=str(p))
        mem1.record_system("ASC", "done", 200.0, "analysis")
        mem1.save()

        mem2  = MIOMemory(persist_path=str(p))
        stats = mem2.system_stats("ASC")
        assert stats["total_runs"] == 1


# ══════════════════════════════════════════════════════════════════════════════
# Full Pipeline — MetaIntelligenceOrchestrator
# ══════════════════════════════════════════════════════════════════════════════

class TestMetaIntelligenceOrchestrator:

    def test_orchestrate_returns_result(self, mio_production):
        result = mio_production.orchestrate("analyze geopolitical risk")
        assert result.run_id
        assert result.final_output

    def test_run_id_is_string(self, mio_production):
        result = mio_production.orchestrate("build a pricing model")
        assert isinstance(result.run_id, str)

    def test_all_8_stages_reflected_in_result(self, mio_production):
        result = mio_production.orchestrate("extract data from PDF then optimize")
        # Classification
        assert result.plan.classification.task_types
        # Selection
        assert result.plan.selection.pipeline_chain
        # Strategy
        assert result.plan.strategy
        # Allocation
        assert result.plan.allocation.token_budget_per_system
        # DAG
        assert result.plan.allocation.execution_order
        # Context
        assert result.plan.injected_context
        # System results
        assert result.system_results
        # Final output
        assert result.final_output

    def test_production_mode_no_aee(self, mio_production):
        result = mio_production.orchestrate("optimize the pricing strategy")
        chain  = result.plan.selection.pipeline_chain
        assert "AEE" not in chain

    def test_builder_mode_includes_aee(self, mio_builder):
        result = mio_builder.orchestrate("build a pricing engine")
        chain  = result.plan.selection.pipeline_chain
        assert "AEE" in chain

    def test_research_mode_includes_ame(self, mio_research):
        result = mio_research.orchestrate("analyze historical patterns")
        chain  = result.plan.selection.pipeline_chain
        assert "AME" in chain

    def test_culinary_query_routes_correctly(self, mio_production):
        result = mio_production.orchestrate(
            "Build a culinary SaaS pricing system using 5 PDFs and optimize for profit"
        )
        assert result.plan.classification.domain.value == "culinary"

    def test_stats_populated(self, mio_production):
        result = mio_production.orchestrate("analyze data")
        for key in ("run_id", "mode", "strategy", "duration_ms", "systems_run"):
            assert key in result.stats

    def test_stats_systems_run_count(self, mio_production):
        result = mio_production.orchestrate("extract data from documents")
        assert result.stats["systems_run"] == len(result.system_results)

    def test_memory_updated_after_orchestrate(self, mio_production):
        mio_production.orchestrate("analyze geopolitical data")
        s = mio_production.memory.summary()
        assert s["systems_tracked"] >= 1
        assert s["workflow_patterns"] >= 1

    def test_register_system_appears_in_registry(self, mio_production):
        mio_production.register_system("MySystem", "custom analysis")
        assert "MySystem" in mio_production._registry

    def test_disable_system_excludes_from_results(self, mio_production):
        mio_production.disable_system("AME")
        result = mio_production.orchestrate("extract data from documents")
        names  = [r.system_name for r in result.system_results]
        assert "AME" not in names

    def test_enable_system_reactivates(self, mio_production):
        mio_production.disable_system("ASC")
        mio_production.enable_system("ASC")
        assert mio_production._registry["ASC"].enabled is True

    def test_attach_executor_called(self, mio_production):
        called = []

        def custom_executor(sys_id, query, ctx, budget):
            called.append(sys_id)
            return {"confidence": 0.9, "status": "done", "tokens_used": 100}

        mio_production.attach_executor("ASC", custom_executor)
        mio_production.orchestrate("analyze this data")
        assert "ASC" in called

    def test_system_failure_captured(self, mio_production):
        mio_production.attach_executor("AME", _crashing_executor)
        # Disable ASC/AEE to force AME to run alone
        mio_production.disable_system("ASC")
        mio_production.disable_system("AEE")
        result = mio_production.orchestrate("extract data from documents")
        statuses = {r.system_name: r.status for r in result.system_results}
        assert statuses.get("AME") == "failed"

    def test_fail_safe_events_populated_on_crash(self, mio_production):
        mio_production.attach_executor("AME", _crashing_executor)
        mio_production.disable_system("ASC")
        mio_production.disable_system("AEE")
        result = mio_production.orchestrate("extract data")
        assert len(result.failsafe_events) >= 1

    def test_report_is_string(self, mio_production):
        result = mio_production.orchestrate("analyze this data")
        report = mio_production.report(result)
        assert isinstance(report, str)

    def test_report_contains_key_sections(self, mio_production):
        result = mio_production.orchestrate("analyze this data")
        report = mio_production.report(result)
        assert "MIO ORCHESTRATION REPORT" in report
        assert "CLASSIFICATION" in report
        assert "PIPELINE" in report
        assert "SYSTEM RESULTS" in report

    def test_report_contains_run_id(self, mio_production):
        result = mio_production.orchestrate("analyze this data")
        report = mio_production.report(result)
        assert result.run_id in report

    def test_multi_run_memory_accumulates(self, mio_production):
        for q in [
            "extract pricing data",
            "analyze market trends",
            "build a recommendation engine",
        ]:
            mio_production.orchestrate(q)
        s = mio_production.memory.summary()
        assert s["workflow_patterns"] >= 1

    def test_full_stack_scenario(self, mio_builder):
        """
        Scenario from spec:
        'Build a culinary SaaS pricing system using 5 PDFs + optimize for profit'
        → extraction + generation + multi_step
        → AME → ASC → AEE (builder mode)
        """
        result = mio_builder.orchestrate(
            "Build a culinary SaaS pricing system using 5 PDFs + optimize for profit",
            user_context={"goals": ["maximize profit"], "output_format": "json"},
        )
        chain = result.plan.selection.pipeline_chain
        # builder mode forces AEE, generation/extraction/multi_step → AME + ASC
        assert "ASC" in chain
        assert "AEE" in chain
        assert result.final_output["confidence"] >= 0.0


# ══════════════════════════════════════════════════════════════════════════════
# Registry entry
# ══════════════════════════════════════════════════════════════════════════════

class TestRegistryEntry:
    def test_get_mio_agent_structure(self):
        from layer_1_engines.meta_intelligence_orchestrator import get_mio_agent
        entry = get_mio_agent()
        assert entry["id"] == "meta_intelligence_orchestrator"
        assert "cross_system_orchestration" in entry["capabilities"]
        assert "fail_safe_handling" in entry["capabilities"]
        assert entry["version"] == "1.0.0"
