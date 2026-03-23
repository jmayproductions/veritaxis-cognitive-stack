"""
Adaptive Evolution Engine (AEE v1.0)

Domain: Self-Improving Agent Systems

Continuously optimizes agents, swarm configurations, and extraction logic
based on real execution performance, failure patterns, and feedback.

Usage:
    from layer_1_engines.adaptive_evolution_engine import AdaptiveEvolutionEngine

    aee = AdaptiveEvolutionEngine(learning_mode="autonomous")
    result = aee.evolve(swarm_result, agent_pool=mine_result.agents)

    # Evolved agents feed back into ASC on the next run
    improved_swarm = asc.compose(query, agent_pool=result.updated_agents)
"""
from __future__ import annotations

import copy
import logging
import time
import uuid
from typing import Any, Dict, List, Optional

from .models import (
    AgentScore,
    EvolutionResult,
    LearningMode,
    Mutation,
    MutationType,
)
from .core import (
    EvolutionMemory,
    FailureDiagnoser,
    MutationEngine,
    ScoringEngine,
    SwarmOptimizer,
    TraceAnalyzer,
    VersionControl,
    WeightAdjuster,
)

__version__ = "1.0.0"
logger = logging.getLogger(__name__)


def _get(agent: Any, field: str, default: Any = None) -> Any:
    if isinstance(agent, dict):
        return agent.get(field, default)
    return getattr(agent, field, default)


class AdaptiveEvolutionEngine:
    """
    8-stage Self-Improvement Pipeline.

    Stages:
        1. Trace Analysis    — decompose execution trace into performance signals
        2. Scoring Engine    — score each agent (accuracy/coherence/usefulness/efficiency)
        3. Failure Diagnosis — classify WHY agents underperformed
        4. Mutation Engine   — generate improvements for weak agents
        5. Swarm Optimizer   — propose topology improvements
        6. Weight Adjuster   — update selection weights for ASC
        7. Memory Update     — persist learnings
        8. Evolution Commit  — version, rollback-guard, finalize

    Learning modes:
        passive    — analyze only, no changes applied
        assisted   — propose mutations, flag requires_approval=True
        autonomous — auto-apply mutations with version control + regression guard
    """

    def __init__(
        self,
        learning_mode: str = "assisted",
        mutation_threshold: float = 0.60,
        regression_guard_delta: float = 0.05,
        memory_path: Optional[str] = None,
    ) -> None:
        self._mode      = LearningMode(learning_mode)
        self._threshold = mutation_threshold
        self._reg_delta = regression_guard_delta

        self.analyzer  = TraceAnalyzer()
        self.scorer    = ScoringEngine()
        self.diagnoser = FailureDiagnoser()
        self.mutator   = MutationEngine()
        self.optimizer = SwarmOptimizer()
        self.adjuster  = WeightAdjuster()
        self.memory    = EvolutionMemory(persist_path=memory_path)
        self.vc        = VersionControl()
        self._weights: Dict[str, float] = {}

    # ── Main entry point ──────────────────────────────────────────────────────

    def evolve(
        self,
        swarm_result: Any,
        agent_pool: List[Any],
        ground_truth: Optional[str] = None,
        user_feedback: Optional[Dict[str, Any]] = None,
    ) -> EvolutionResult:
        """
        Run the full AEE pipeline on a completed swarm run.

        Args:
            swarm_result:  SwarmResult from AgentSwarmComposer.compose()
            agent_pool:    The agent pool used in that swarm
            ground_truth:  Optional expected output string for accuracy scoring
            user_feedback: Optional dict {agent_name → 0.0-1.0} or {"overall": 0.8}

        Returns:
            EvolutionResult with updated_agents, weights, logs, and deltas
        """
        t0     = time.perf_counter()
        run_id = str(uuid.uuid4())[:8]
        query  = getattr(swarm_result, "query", "")
        trace  = getattr(swarm_result, "execution_trace", [])
        evo_log: List[Dict[str, Any]] = []

        logger.info(
            "AEE [%s]: evolving swarm mode=%s agents=%d trace=%d",
            run_id, self._mode.value, len(agent_pool), len(trace),
        )

        # ── Stage 1: Trace Analysis ───────────────────────────────────────────
        analysis = self.analyzer.analyze(trace)
        evo_log.append({"stage": "trace_analysis", "bottlenecks": analysis.bottlenecks,
                        "redundant_pairs": analysis.redundant_pairs,
                        "failure_points": analysis.failure_points})

        # ── Stage 2: Scoring ─────────────────────────────────────────────────
        swarm_score = self.scorer.score(trace, analysis, ground_truth, user_feedback)
        evo_log.append({"stage": "scoring", "overall": swarm_score.overall,
                        "weak_agents": swarm_score.weak_agents})

        # ── Stage 3: Failure Diagnosis ────────────────────────────────────────
        failures = self.diagnoser.diagnose(trace, analysis, swarm_score.agent_scores, agent_pool)
        evo_log.append({"stage": "failure_diagnosis",
                        "failures": [{"type": f.failure_type.value,
                                      "agents": f.affected_agents,
                                      "severity": f.severity} for f in failures]})

        # ── Stage 4: Mutation Engine ──────────────────────────────────────────
        mutations = self.mutator.mutate(
            swarm_score.agent_scores, agent_pool, failures, self._mode.value
        )
        evo_log.append({"stage": "mutation", "count": len(mutations),
                        "types": [m.mutation_type.value for m in mutations]})

        # ── Stage 5: Swarm Optimization ───────────────────────────────────────
        opt = self.optimizer.optimize(trace, analysis, swarm_score)
        evo_log.append({"stage": "swarm_optimization", "suggestions": opt.summary})

        # ── Stage 6: Weight Adjustment ────────────────────────────────────────
        new_weights, weight_updates = self.adjuster.adjust(
            swarm_score.agent_scores, self._weights, agent_pool
        )
        self._weights = new_weights
        evo_log.append({"stage": "weight_adjustment",
                        "updates": [{"agent": u.agent_name, "delta": u.delta}
                                    for u in weight_updates]})

        # ── Stage 7: Memory Update ────────────────────────────────────────────
        for sc in swarm_score.agent_scores:
            self.memory.record_agent(sc.agent_name, sc.composite)
        self.memory.record_failures(failures)
        self.memory.record_swarm(
            query, analysis.agent_sequence, swarm_score.overall
        )
        evo_log.append({"stage": "memory_update", "summary": self.memory.summary()})

        # ── Stage 8: Evolution Commit ─────────────────────────────────────────
        updated_agents, deltas = self._commit(
            agent_pool, mutations, swarm_score.agent_scores
        )
        evo_log.append({"stage": "evolution_commit",
                        "versions": [self.vc.current(
                            _get(a, "agent_name", "??")
                        ) for a in updated_agents if self.vc.current(
                            _get(a, "agent_name", "??")
                        )]})

        self.memory.save()

        duration_ms = int((time.perf_counter() - t0) * 1000)
        stats = {
            "run_id":          run_id,
            "duration_ms":     duration_ms,
            "learning_mode":   self._mode.value,
            "agents_scored":   len(swarm_score.agent_scores),
            "mutations":       len(mutations),
            "failures":        len(failures),
            "weight_updates":  len(weight_updates),
            "swarm_score":     swarm_score.overall,
        }

        logger.info(
            "AEE [%s]: done in %dms — score=%.2f mutations=%d failures=%d",
            run_id, duration_ms, swarm_score.overall, len(mutations), len(failures),
        )

        return EvolutionResult(
            run_id=run_id,
            learning_mode=self._mode,
            swarm_score=swarm_score,
            failure_reports=failures,
            mutations=mutations,
            updated_agents=updated_agents,
            updated_weights=new_weights,
            evolution_log=evo_log,
            performance_deltas=deltas,
            stats=stats,
        )

    # ── Convenience: direct trace input (no SwarmResult object needed) ────────

    def evolve_trace(
        self,
        trace: List[Dict[str, Any]],
        agent_pool: List[Any],
        query: str = "",
        ground_truth: Optional[str] = None,
        user_feedback: Optional[Dict[str, Any]] = None,
    ) -> EvolutionResult:
        """Run AEE on a raw trace list (useful for testing or standalone use)."""
        class _FakeResult:
            pass
        r = _FakeResult()
        r.query = query                   # type: ignore[attr-defined]
        r.execution_trace = trace         # type: ignore[attr-defined]
        return self.evolve(r, agent_pool, ground_truth, user_feedback)

    # ── Stage 8 implementation ────────────────────────────────────────────────

    def _commit(
        self,
        agent_pool: List[Any],
        mutations: List[Mutation],
        agent_scores: List[AgentScore],
    ) -> tuple[List[Any], Dict[str, float]]:
        """Apply mutations (if autonomous), version-commit, regression-guard."""
        score_map   = {s.agent_name: s.composite for s in agent_scores}
        mut_map: Dict[str, List[Mutation]] = {}
        for m in mutations:
            mut_map.setdefault(m.agent_name, []).append(m)

        updated: List[Any] = []
        deltas: Dict[str, float] = {}

        for agent in agent_pool:
            name = _get(agent, "agent_name", "??")
            score = score_map.get(name, 0.75)
            agent_mutations = mut_map.get(name, [])

            if self._mode == LearningMode.AUTONOMOUS and agent_mutations:
                # Apply the last (most comprehensive) mutation
                final = agent_mutations[-1].mutated
                updated.append(final)
                committed = self.vc.commit(final, score, agent_mutations)
            else:
                # Passive/assisted: keep original, still version-track
                updated.append(copy.deepcopy(agent))
                committed = self.vc.commit(agent, score, [])

            # Regression guard
            if self.vc.regression_detected(name, self._reg_delta):
                rolled = self.vc.rollback(name)
                if rolled:
                    logger.warning(
                        "AEE: regression guard triggered for '%s' — rolled back to v%s",
                        name, rolled.version,
                    )
                    # Replace updated agent with rolled-back version
                    for i, a in enumerate(updated):
                        if _get(a, "agent_name", "??") == name:
                            updated[i] = copy.deepcopy(rolled.agent_spec)
                            break

            prev = self.vc.get_history(name)
            if len(prev) >= 2:
                deltas[name] = round(prev[-1].score - prev[-2].score, 4)

        return updated, deltas

    # ── Utilities ─────────────────────────────────────────────────────────────

    def get_agent_history(self, agent_name: str) -> List[Dict[str, Any]]:
        return [
            {"version": v.version, "score": v.score,
             "mutations": v.mutation_history, "created_at": v.created_at}
            for v in self.vc.get_history(agent_name)
        ]

    def report(self, result: EvolutionResult) -> str:
        """Render a human-readable evolution report."""
        lines = [
            f"EVOLUTION REPORT — run_id={result.run_id}",
            f"Mode: {result.learning_mode.value}  |  "
            f"Swarm score: {result.swarm_score.overall:.2f}",
            "",
            "AGENT SCORES:",
        ]
        for sc in result.swarm_score.agent_scores:
            tag = " ← WEAK" if sc.composite < self._threshold else ""
            lines.append(
                f"  {sc.agent_name:<35} composite={sc.composite:.2f} "
                f"(acc={sc.accuracy:.2f} coh={sc.coherence:.2f} "
                f"use={sc.usefulness:.2f} eff={sc.efficiency:.2f}){tag}"
            )
        if result.failure_reports:
            lines += ["", "FAILURES:"]
            for f in result.failure_reports:
                lines.append(
                    f"  [{f.failure_type.value}] {f.affected_agents} "
                    f"severity={f.severity:.1f} — {f.description[:80]}"
                )
        if result.mutations:
            lines += ["", "MUTATIONS:"]
            for m in result.mutations:
                tag = " (pending approval)" if m.requires_approval else " (applied)"
                lines.append(
                    f"  {m.agent_name} [{m.mutation_type.value}]{tag}"
                    f" — {m.rationale[:80]}"
                )
        if result.performance_deltas:
            lines += ["", "DELTAS (score change vs previous run):"]
            for name, delta in result.performance_deltas.items():
                sign = "+" if delta >= 0 else ""
                lines.append(f"  {name:<35} {sign}{delta:.4f}")
        lines += ["", f"Duration: {result.stats['duration_ms']}ms"]
        return "\n".join(lines)


__all__ = [
    "AdaptiveEvolutionEngine",
    "LearningMode",
    "EvolutionResult",
    "Mutation",
    "MutationType",
]


def get_aee_agent() -> Dict[str, Any]:
    return {
        "id": "adaptive_evolution_engine",
        "name": "Adaptive Evolution Engine",
        "version": __version__,
        "capabilities": [
            "trace_analysis", "agent_scoring", "failure_diagnosis",
            "agent_mutation", "swarm_optimization", "weight_adjustment",
            "version_control", "regression_guard",
        ],
        "engine": AdaptiveEvolutionEngine,
    }
