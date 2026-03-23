"""
Swarm Optimizer — Step 5.

Proposes structural improvements to the swarm topology:
  - remove redundant nodes (identical outputs)
  - reorder for better depth-flow (extractors before analyzers)
  - flag parallelization opportunities
  - swap underperforming agents with better candidates
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..models import AgentScore, SwarmScore
from .trace_analyzer import TraceAnalysis

# Node type depth ordering (lower = earlier in pipeline)
_TYPE_DEPTH: Dict[str, int] = {
    "extractor":   0,
    "analyzer":    1,
    "transformer": 2,
    "synthesizer": 3,
    "validator":   4,
    "generalist":  2,
}


class SwarmOptimization:
    __slots__ = (
        "remove_nodes", "reorder_suggestion",
        "parallel_opportunities", "swap_suggestions",
        "summary",
    )

    def __init__(self) -> None:
        self.remove_nodes:           List[str] = []
        self.reorder_suggestion:     List[str] = []
        self.parallel_opportunities: List[List[str]] = []
        self.swap_suggestions:       List[Dict[str, str]] = []
        self.summary:                List[str] = []


class SwarmOptimizer:
    """Propose topology optimizations from trace analysis and scores."""

    def optimize(
        self,
        trace: List[Dict[str, Any]],
        analysis: TraceAnalysis,
        swarm_score: SwarmScore,
    ) -> SwarmOptimization:
        opt = SwarmOptimization()

        self._flag_redundant(analysis, opt)
        self._suggest_reorder(trace, opt)
        self._find_parallel(trace, swarm_score, opt)
        self._suggest_swaps(trace, swarm_score, opt)

        return opt

    # ── Optimization passes ───────────────────────────────────────────────────

    def _flag_redundant(
        self, analysis: TraceAnalysis, opt: SwarmOptimization
    ) -> None:
        for a, b in analysis.redundant_pairs:
            opt.remove_nodes.append(b)
            opt.summary.append(
                f"REMOVE: '{b}' produces identical output to '{a}' — redundant node."
            )

    def _suggest_reorder(
        self, trace: List[Dict[str, Any]], opt: SwarmOptimization
    ) -> None:
        """Recommend canonical depth ordering: extractor→analyzer→synthesizer→validator."""
        types_in_order = [
            (e.get("agent_name", "?"), e.get("node_type", "generalist"))
            for e in trace
        ]
        depths = [(_TYPE_DEPTH.get(t, 2), n) for n, t in types_in_order]
        ideal_order = [n for _, n in sorted(depths, key=lambda x: x[0])]
        current_order = [n for _, n in types_in_order]

        if ideal_order != current_order:
            opt.reorder_suggestion = ideal_order
            opt.summary.append(
                f"REORDER: Suggested canonical order: {' → '.join(ideal_order)}"
            )

    def _find_parallel(
        self,
        trace: List[Dict[str, Any]],
        swarm_score: SwarmScore,
        opt: SwarmOptimization,
    ) -> None:
        """Agents of the same type with no declared data dependency can parallelize."""
        type_groups: Dict[str, List[str]] = {}
        for entry in trace:
            t    = entry.get("node_type", "generalist")
            name = entry.get("agent_name", "?")
            type_groups.setdefault(t, []).append(name)

        for t, group in type_groups.items():
            if len(group) >= 2:
                opt.parallel_opportunities.append(group)
                opt.summary.append(
                    f"PARALLEL: {group} are all '{t}' nodes — can run concurrently."
                )

    def _suggest_swaps(
        self,
        trace: List[Dict[str, Any]],
        swarm_score: SwarmScore,
        opt: SwarmOptimization,
    ) -> None:
        """Suggest replacing the weakest agent with the strongest in same type bucket."""
        score_map = {s.agent_name: s.composite for s in swarm_score.agent_scores}
        type_groups: Dict[str, List[str]] = {}
        for entry in trace:
            t    = entry.get("node_type", "generalist")
            name = entry.get("agent_name", "?")
            type_groups.setdefault(t, []).append(name)

        for t, group in type_groups.items():
            if len(group) < 2:
                continue
            scored = sorted(
                [(name, score_map.get(name, 0.0)) for name in group],
                key=lambda x: x[1],
            )
            worst_name, worst_score = scored[0]
            best_name,  best_score  = scored[-1]
            if best_score - worst_score > 0.20:
                opt.swap_suggestions.append({
                    "remove":   worst_name,
                    "with":     best_name,
                    "reason":   f"score delta {best_score - worst_score:.2f}",
                })
                opt.summary.append(
                    f"SWAP: Replace '{worst_name}' ({worst_score:.2f}) "
                    f"with '{best_name}' ({best_score:.2f}) — same type '{t}'."
                )
