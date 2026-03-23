"""
Meta Intelligence Orchestrator (MIO v1.0)

Domain: Cross-System AI Governance & Routing

Routes queries, allocates resources, chains AME → ASC → AEE (and specialist
systems), monitors execution, and synthesizes multi-system outputs.

Usage:
    from layer_1_engines.meta_intelligence_orchestrator import MetaIntelligenceOrchestrator

    mio = MetaIntelligenceOrchestrator(mode="builder")
    result = mio.orchestrate(
        "Build a culinary SaaS pricing system using 5 PDFs + optimize for profit"
    )
    print(mio.report(result))

    # Attach real engines
    from layer_1_engines.agent_mining_engine import AgentMiningEngine
    ame = AgentMiningEngine()
    mio.attach_executor("AME", lambda sys_id, q, ctx, budget: ame.run_string(q).__dict__)
"""
from __future__ import annotations

import copy
import logging
import time
import uuid
from typing import Any, Callable, Dict, List, Optional

from .models import (
    ExecutionPlan, FailSafeAction, OrchestratorMode, OrchestratorResult,
    SystemSpec,
)
from .core import (
    ContextInjector, ExecutionMonitor, MIOMemory, OutputSynthesizer,
    PipelineBuilder, QueryClassifier, ResourceAllocator,
    StrategyPlanner, SystemSelector,
)

__version__ = "1.0.0"
logger = logging.getLogger(__name__)

# ── Default system registry ────────────────────────────────────────────────────

_DEFAULT_REGISTRY: Dict[str, SystemSpec] = {
    "AME":         SystemSpec("AME",         "document mining",          domains=["extraction", "general"]),
    "ASC":         SystemSpec("ASC",         "swarm composition",        domains=["analysis", "generation", "general"]),
    "AEE":         SystemSpec("AEE",         "evolution",                domains=["optimization", "general"]),
    "Veritaxis":   SystemSpec("Veritaxis",   "OSINT + narrative",        domains=["geopolitics", "security"]),
    "Culinarius":  SystemSpec("Culinarius",  "culinary intelligence",    domains=["culinary"]),
    "StructureOps":SystemSpec("StructureOps","construction intelligence", domains=["dev", "general"]),
}


class MetaIntelligenceOrchestrator:
    """
    8-stage Cross-System Intelligence Orchestrator.

    Stages:
        1. Query Classification   — task type, domain, complexity, urgency
        2. System Selection       — choose AME / ASC / AEE / specialist systems
        3. Strategy Planning      — fast_path / deep_path / hybrid_path
        4. Resource Allocation    — token budgets, model tiers per system
        5. Pipeline Building      — topologically-ordered multi-layer DAG
        6. Context Injection      — shared intent into every system
        7. Execution Monitor      — run + track + fail-safe
        8. Final Synthesis        — merge all outputs into a single result

    Modes:
        production — speed and reliability; AEE mutations disabled
        builder    — deep exploration; AEE always enabled
        research   — heavy AME extraction; expanded depth
    """

    def __init__(
        self,
        mode: str = "production",
        memory_path: Optional[str] = None,
        compute_budget: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._mode   = OrchestratorMode(mode)
        self._budget = compute_budget or {"tokens": 50_000, "max_latency_ms": 30_000}

        # Deep-copy default registry so instance mutations don't affect class state
        self._registry: Dict[str, SystemSpec] = {
            k: SystemSpec(
                system_id=v.system_id,
                role=v.role,
                domains=list(v.domains),
                executor=v.executor,
                priority=v.priority,
                enabled=v.enabled,
            )
            for k, v in _DEFAULT_REGISTRY.items()
        }

        self.classifier  = QueryClassifier()
        self.selector    = SystemSelector()
        self.planner     = StrategyPlanner()
        self.allocator   = ResourceAllocator()
        self.builder     = PipelineBuilder()
        self.injector    = ContextInjector()
        self.monitor     = ExecutionMonitor()
        self.synthesizer = OutputSynthesizer()
        self.memory      = MIOMemory(persist_path=memory_path)

    # ── Main entry point ───────────────────────────────────────────────────────

    def orchestrate(
        self,
        query: str,
        user_context: Optional[Dict[str, Any]] = None,
        compute_budget: Optional[Dict[str, Any]] = None,
    ) -> OrchestratorResult:
        """
        Run the full 8-stage MIO pipeline.

        Args:
            query:          Natural language query
            user_context:   {goals, domain, urgency, output_format, constraints,
                             user_id, formatting}
            compute_budget: {tokens, max_latency_ms}

        Returns:
            OrchestratorResult with plan, system_results, final_output, stats
        """
        t0     = time.perf_counter()
        run_id = str(uuid.uuid4())[:8]
        ctx    = user_context or {}
        budget = compute_budget or self._budget

        logger.info(
            "MIO [%s]: orchestrating mode=%s query=%s",
            run_id, self._mode.value, query[:60],
        )

        # Stage 1 — Query Classification
        classification = self.classifier.classify(query, ctx)

        # Stage 2 — System Selection
        selection = self.selector.select(classification, self._registry, self._mode)

        # Stage 3 — Strategy Planning
        strategy = self.planner.plan(classification, self._mode)

        # Stage 4 — Resource Allocation
        allocation = self.allocator.allocate(selection, strategy, self._mode, budget)

        # Stage 5 — Pipeline Building
        pipeline_batches = self.builder.build(selection, allocation)
        allocation.execution_order = pipeline_batches

        # Stage 6 — Context Injection
        injected = self.injector.inject(query, classification, ctx, budget)

        plan = ExecutionPlan(
            query=query,
            classification=classification,
            selection=selection,
            strategy=strategy,
            allocation=allocation,
            injected_context=injected,
        )

        # Stage 7 — Execution Monitor
        system_results, failsafe_events = self.monitor.run(
            pipeline_batches=pipeline_batches,
            registry=self._registry,
            query=query,
            injected_context=injected,
            allocation=allocation,
            strategy=strategy,
        )

        # Stage 8 — Final Synthesis
        final_output = self.synthesizer.synthesize(
            system_results, strategy, classification.domain
        )

        # Update memory
        for r in system_results:
            self.memory.record_system(
                r.system_name, r.status, r.latency_ms,
                classification.domain.value,
            )
        if ctx.get("user_id"):
            for tt in classification.task_types:
                self.memory.record_user_task(
                    ctx["user_id"], tt.value,
                    ctx.get("output_format", "structured"),
                )
        overall_score = final_output.get("confidence", 0.5)
        self.memory.record_workflow(selection.pipeline_chain, overall_score)
        self.memory.save()

        duration_ms = int((time.perf_counter() - t0) * 1_000)
        stats = {
            "run_id":             run_id,
            "mode":               self._mode.value,
            "strategy":           strategy.value,
            "duration_ms":        duration_ms,
            "systems_run":        len(system_results),
            "failsafe_events":    len(failsafe_events),
            "overall_confidence": final_output.get("confidence", 0.0),
            "pipeline_chain":     selection.pipeline_chain,
        }

        logger.info(
            "MIO [%s]: done in %dms — strategy=%s systems=%d failsafes=%d",
            run_id, duration_ms, strategy.value,
            len(system_results), len(failsafe_events),
        )

        return OrchestratorResult(
            run_id=run_id,
            query=query,
            mode=self._mode,
            plan=plan,
            system_results=system_results,
            failsafe_events=failsafe_events,
            final_output=final_output,
            stats=stats,
        )

    # ── Registry management ────────────────────────────────────────────────────

    def register_system(
        self,
        system_id: str,
        role: str,
        domains: Optional[List[str]] = None,
        executor: Optional[Callable] = None,
        priority: float = 1.0,
    ) -> None:
        """Add or replace a system in the registry."""
        self._registry[system_id] = SystemSpec(
            system_id=system_id,
            role=role,
            domains=domains or [],
            executor=executor,
            priority=priority,
            enabled=True,
        )

    def enable_system(self, system_id: str) -> None:
        if system_id in self._registry:
            self._registry[system_id].enabled = True

    def disable_system(self, system_id: str) -> None:
        if system_id in self._registry:
            self._registry[system_id].enabled = False

    def attach_executor(self, system_id: str, executor: Callable) -> None:
        """Plug a real engine callable into a registered system."""
        if system_id in self._registry:
            self._registry[system_id].executor = executor

    # ── Reporting ──────────────────────────────────────────────────────────────

    def report(self, result: OrchestratorResult) -> str:
        """Render a human-readable orchestration report."""
        plan  = result.plan
        lines = [
            f"MIO ORCHESTRATION REPORT — run_id={result.run_id}",
            f"Mode: {result.mode.value}  |  Strategy: {plan.strategy.value}",
            f"Query: {result.query[:80]}",
            "",
            "CLASSIFICATION:",
            f"  task_types = {[t.value for t in plan.classification.task_types]}",
            f"  domain     = {plan.classification.domain.value}",
            f"  complexity = {plan.classification.complexity.value}",
            f"  urgency    = {plan.classification.urgency.value}",
            "",
            "PIPELINE:",
            f"  chain      = {' → '.join(plan.selection.pipeline_chain)}",
            f"  rationale  = {plan.selection.rationale}",
            "",
            "RESOURCE ALLOCATION:",
        ]
        for sys_id, tokens in plan.allocation.token_budget_per_system.items():
            tier = plan.allocation.model_tier_per_system.get(sys_id, "standard")
            lines.append(f"  {sys_id:<20} tokens={tokens:,}  tier={tier}")

        lines += ["", "SYSTEM RESULTS:"]
        for r in result.system_results:
            tag = "" if r.status == "done" else " ← FAILED"
            lines.append(
                f"  {r.system_name:<20} conf={r.confidence:.2f} "
                f"latency={r.latency_ms:.0f}ms  status={r.status}{tag}"
            )

        if result.failsafe_events:
            lines += ["", "FAIL-SAFE EVENTS:"]
            for e in result.failsafe_events:
                lines.append(
                    f"  [{e.action.value}] {e.affected} — {e.description[:80]}"
                )

        lines += [
            "",
            f"FINAL OUTPUT  confidence={result.final_output.get('confidence', 0.0):.2f}"
            f"  source={result.final_output.get('source', '?')}",
            f"Duration: {result.stats['duration_ms']}ms",
        ]
        return "\n".join(lines)


__all__ = [
    "MetaIntelligenceOrchestrator",
    "OrchestratorMode",
    "OrchestratorResult",
    "SystemSpec",
]


def get_mio_agent() -> Dict[str, Any]:
    return {
        "id":      "meta_intelligence_orchestrator",
        "name":    "Meta Intelligence Orchestrator",
        "version": __version__,
        "capabilities": [
            "query_classification", "system_selection", "strategy_planning",
            "resource_allocation", "pipeline_building", "context_injection",
            "execution_monitoring", "output_synthesis", "fail_safe_handling",
            "cross_system_orchestration",
        ],
        "engine": MetaIntelligenceOrchestrator,
    }
