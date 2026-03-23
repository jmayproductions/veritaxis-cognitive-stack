"""
SLPPS v1.0 — Agent Layer
=========================
Seven-agent swarm that executes the SLPPS discovery pipeline.

Pipeline order:
  CandidateAgent  → select high-potential nodes from the graph
  ScenarioAgent   → generate neutral perturbation scenarios per target
  SimulationAgent → run GECSP propagation for each scenario
  ImpactAgent     → extract per-scenario cascade metrics
  ScoringAgent    → compute LS, ES, CAF, CDIS, LSI, CLI per target
  RankingAgent    → sort and filter the final result list
  InsightAgent    → produce the Leverage Report and key system insights
"""

from __future__ import annotations

import statistics
from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING

from .models import (
    LeverageResult,
    LeverageScenario,
    LeverageTarget,
    PerturbationType,
)
from .engine import LeverageEngine

if TYPE_CHECKING:
    from layer_2_intelligence.gecsp.models import CascadeResult


# ---------------------------------------------------------------------------
# CandidateAgent
# ---------------------------------------------------------------------------

class CandidateAgent:
    """
    Selects high-potential leverage targets from the TPINS graph.

    Uses LeverageEngine.select_candidates() which pre-scores all entities
    on centrality, dependency, fragility, and cross-domain reach, then
    returns the top-N by arithmetic mean of those scores.
    """

    def __init__(self, engine: LeverageEngine) -> None:
        self._engine = engine

    def select(self, top_n: int = 20) -> List[LeverageTarget]:
        """Return top-N LeverageTargets sorted by descending pre-score."""
        return self._engine.select_candidates(top_n)

    def filter_by_domain(
        self, targets: List[LeverageTarget], domain: str
    ) -> List[LeverageTarget]:
        """Narrow candidates to a single domain (e.g. 'financial')."""
        return [t for t in targets if t.domain == domain]

    def filter_min_centrality(
        self, targets: List[LeverageTarget], min_score: float
    ) -> List[LeverageTarget]:
        return [t for t in targets if t.centrality >= min_score]

    def report(self, targets: List[LeverageTarget]) -> str:
        lines = [f"CandidateAgent — {len(targets)} leverage targets selected:"]
        for t in targets[:15]:
            lines.append(
                f"  {t.id[:8]}…  domain:{t.domain:<20}"
                f"  C:{t.centrality:5.1f}  D:{t.dependency_load:5.1f}"
                f"  F:{t.fragility:5.1f}  CDR:{t.cross_domain_reach:5.1f}"
            )
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# ScenarioAgent
# ---------------------------------------------------------------------------

class ScenarioAgent:
    """
    Generates neutral perturbation scenarios for a LeverageTarget.

    Each combination of perturbation_type × magnitude produces one
    LeverageScenario.  No action is implied — these are analysis probes.
    """

    _DEFAULT_TYPES      = ["price_shock", "policy_change", "outage"]
    _DEFAULT_MAGNITUDES = [25.0, 50.0, 75.0]

    def generate(
        self,
        target:             LeverageTarget,
        perturbation_types: List[str]   = None,
        magnitudes:         List[float] = None,
        duration:           float       = 8.0,
    ) -> List[LeverageScenario]:
        """
        Cross-product of perturbation_types × magnitudes.
        Returns one LeverageScenario per combination.
        """
        ptypes = perturbation_types or self._DEFAULT_TYPES
        mags   = magnitudes         or self._DEFAULT_MAGNITUDES

        scenarios = []
        for ptype in ptypes:
            for mag in mags:
                scenarios.append(LeverageScenario(
                    scenario_id=f"{target.id[:16]}_{ptype}_{int(mag)}",
                    target_id=target.id,
                    perturbation_type=ptype,
                    magnitude=float(mag),
                    duration=float(duration),
                ))
        return scenarios

    def generate_batch(
        self,
        targets:            List[LeverageTarget],
        perturbation_types: List[str]   = None,
        magnitudes:         List[float] = None,
        duration:           float       = 8.0,
    ) -> List[LeverageScenario]:
        """Generate scenarios for a list of targets."""
        all_scenarios = []
        for target in targets:
            all_scenarios.extend(
                self.generate(target, perturbation_types, magnitudes, duration)
            )
        return all_scenarios


# ---------------------------------------------------------------------------
# SimulationAgent
# ---------------------------------------------------------------------------

class SimulationAgent:
    """
    Runs GECSP propagation for each LeverageScenario.

    Returns a dict mapping scenario_id → CascadeResult.
    Failed simulations are logged but do not halt execution.
    """

    def __init__(self, engine: LeverageEngine) -> None:
        self._engine = engine
        self._errors: List[str] = []

    def run_all(
        self,
        scenarios:  List[LeverageScenario],
        time_steps: int = 8,
    ) -> Dict[str, "CascadeResult"]:
        results: Dict[str, "CascadeResult"] = {}
        for sc in scenarios:
            try:
                sc.duration = float(time_steps)
                result = self._engine.run_simulation(sc, time_steps=time_steps)
                results[sc.scenario_id] = result
            except Exception as exc:
                self._errors.append(f"{sc.scenario_id}: {exc}")
                sc.simulated_outcomes = {"error": str(exc)}
        return results

    @property
    def errors(self) -> List[str]:
        return list(self._errors)


# ---------------------------------------------------------------------------
# ImpactAgent
# ---------------------------------------------------------------------------

class ImpactAgent:
    """
    Evaluates cascade metrics from raw CascadeResults and writes them
    back into each LeverageScenario.cascade_metrics.
    """

    def __init__(self, engine: LeverageEngine) -> None:
        self._engine = engine

    def evaluate_all(
        self,
        scenarios: List[LeverageScenario],
        results:   Dict[str, "CascadeResult"],
    ) -> List[dict]:
        """
        For each scenario that has a CascadeResult, compute aggregate metrics.
        Returns a flat list of outcome dicts (one per scenario).
        """
        outcomes: List[dict] = []
        for sc in scenarios:
            result = results.get(sc.scenario_id)
            if result is None:
                continue
            outcome = self._engine.evaluate_outcome(result, sc)
            sc.cascade_metrics = {k: v for k, v in outcome.items() if k != "scenario_id"}
            outcomes.append(outcome)
        return outcomes

    def domain_breakdown(self, outcomes: List[dict]) -> Dict[str, int]:
        """Count how many scenarios impacted each domain."""
        counts: Dict[str, int] = {}
        for o in outcomes:
            for d in o.get("affected_domains", []):
                counts[d] = counts.get(d, 0) + 1
        return counts


# ---------------------------------------------------------------------------
# ScoringAgent
# ---------------------------------------------------------------------------

class ScoringAgent:
    """
    Computes all six SLPPS scores for a target given its simulation outcomes.
    Produces a LeverageResult.
    """

    def __init__(self, engine: LeverageEngine) -> None:
        self._engine = engine

    def score(
        self,
        target:    LeverageTarget,
        outcomes:  List[dict],
        total_scenarios_expected: int = 0,
    ) -> LeverageResult:
        """
        Compute LS, ES, CAF, CDIS, LSI, CLI.
        Returns a LeverageResult with all six populated.
        """
        ls   = self._engine.compute_ls(target)
        es   = self._engine.compute_es(outcomes)
        caf  = self._engine.compute_caf(outcomes)
        cdis = self._engine.compute_cdis(outcomes)
        lsi  = self._engine.compute_lsi(outcomes)
        cli  = self._engine.compute_cli(ls, es, caf, cdis, lsi)

        n_exp    = total_scenarios_expected or max(len(outcomes), 1)
        conf     = len(outcomes) / n_exp
        avg_aff  = sum(o["total_affected"]    for o in outcomes) / max(len(outcomes), 1)
        avg_ctry = sum(o["affected_countries"] for o in outcomes) / max(len(outcomes), 1)

        entity = self._engine._graph._entities.get(target.id)
        return LeverageResult(
            target_id=target.id,
            target_name=entity.name if entity else target.id,
            domain=target.domain,
            leverage_score=round(ls, 3),
            efficiency_score=round(es, 3),
            cascade_amplification=round(caf, 3),
            cross_domain_influence=round(cdis, 3),
            leverage_stability=round(lsi, 3),
            composite_leverage_index=round(cli, 3),
            affected_entities=int(avg_aff),
            affected_countries=int(avg_ctry),
            confidence=round(conf, 3),
            scenarios_run=len(outcomes),
        )

    def score_batch(
        self,
        targets:              List[LeverageTarget],
        outcomes_by_target:   Dict[str, List[dict]],
        total_per_target:     int = 0,
    ) -> List[LeverageResult]:
        """Score a list of targets, skip any with no outcomes."""
        results = []
        for target in targets:
            outcomes = outcomes_by_target.get(target.id, [])
            if not outcomes:
                continue
            results.append(self.score(target, outcomes, total_per_target))
        return results


# ---------------------------------------------------------------------------
# RankingAgent
# ---------------------------------------------------------------------------

class RankingAgent:
    """
    Sorts, filters, and formats the final LeverageResult list.
    """

    def rank(
        self,
        results:        List[LeverageResult],
        top_n:          int   = 20,
        min_confidence: float = 0.0,
        min_cli:        float = 0.0,
    ) -> List[LeverageResult]:
        """Return top-N sorted by CLI descending, filtered by confidence and min_cli."""
        filtered = [
            r for r in results
            if r.confidence >= min_confidence and r.composite_leverage_index >= min_cli
        ]
        return sorted(filtered, key=lambda r: r.composite_leverage_index, reverse=True)[:top_n]

    def comparison_table(self, results: List[LeverageResult]) -> str:
        W = 80
        header = (
            f"{'Name':<30} {'CLI':>5} {'LS':>5} {'ES':>5}"
            f" {'CAF':>5} {'CDIS':>5} {'LSI':>5} {'Hit':>4} {'Conf':>5}"
        )
        sep = "-" * len(header)
        lines = ["\nSLPPS Leverage Ranking", sep, header, sep]
        for r in results:
            lines.append(
                f"{r.target_name:<30}"
                f" {r.composite_leverage_index:>5.1f}"
                f" {r.leverage_score:>5.1f}"
                f" {r.efficiency_score:>5.1f}"
                f" {r.cascade_amplification:>5.1f}"
                f" {r.cross_domain_influence:>5.1f}"
                f" {r.leverage_stability:>5.1f}"
                f" {r.affected_entities:>4}"
                f" {r.confidence:>5.2f}"
            )
        lines.append(sep)
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# InsightAgent
# ---------------------------------------------------------------------------

class InsightAgent:
    """
    Produces the full Leverage Report and system-level narrative insights.

    Answers:
      - Where are the highest leverage nodes?
      - Which domains dominate cascades?
      - Are leverage effects stable or noisy?
      - What does the efficiency distribution look like?
    """

    def __init__(self, engine: LeverageEngine) -> None:
        self._engine = engine

    def generate_report(
        self, results: List[LeverageResult], top_n: int = 10
    ) -> str:
        W   = 70
        sep = "=" * W
        thin = "-" * W
        top = results[:top_n]

        lines = [
            "",
            sep,
            "  SLPPS v1.0 — STRATEGIC LEVERAGE & PRESSURE POINT REPORT",
            sep,
            f"  Nodes evaluated:   {len(results)}",
            f"  Nodes shown:       {len(top)}",
            f"  Ranking metric:    Composite Leverage Index (CLI)",
            "",
            "  TOP LEVERAGE NODES",
            thin,
        ]

        for rank, r in enumerate(top, 1):
            lines.append(
                f"  {rank:2}. {r.target_name:<28}  CLI:{r.composite_leverage_index:5.1f}"
                f"  domain:{r.domain}"
            )
            lines.append(
                f"       LS:{r.leverage_score:5.1f}  ES:{r.efficiency_score:5.1f}"
                f"  CAF:{r.cascade_amplification:5.1f}  CDIS:{r.cross_domain_influence:5.1f}"
                f"  LSI:{r.leverage_stability:5.1f}"
            )
            lines.append(
                f"       affected:{r.affected_entities} entities"
                f"  {r.affected_countries} countries"
                f"  conf:{r.confidence:.2f}"
            )

        # Domain breakdown
        domain_counts: Dict[str, List[float]] = {}
        for r in results:
            domain_counts.setdefault(r.domain, []).append(r.composite_leverage_index)
        domain_ranked = sorted(
            [(d, sum(c)/len(c), len(c)) for d, c in domain_counts.items()],
            key=lambda x: x[1], reverse=True
        )
        lines += ["", "  DOMAIN LEVERAGE PROFILE", thin]
        for domain, avg_cli, count in domain_ranked:
            lines.append(f"  {domain:<25}  avg CLI:{avg_cli:5.1f}  nodes:{count}")

        lines += ["", "  SYSTEM INSIGHTS", thin]
        for insight in self.key_insights(results):
            lines.append(f"  • {insight}")

        lines += [sep]
        return "\n".join(lines)

    def key_insights(self, results: List[LeverageResult]) -> List[str]:
        if not results:
            return ["No results to analyse."]

        top = results[:3]
        insights: List[str] = []

        # Insight 1: highest leverage node
        best = results[0]
        insights.append(
            f"'{best.target_name}' ({best.domain}) is the highest leverage node "
            f"(CLI={best.composite_leverage_index:.1f}) — small changes here "
            f"ripple to ~{best.affected_entities} entities."
        )

        # Insight 2: dominant domain
        domain_clis: Dict[str, List[float]] = {}
        for r in results:
            domain_clis.setdefault(r.domain, []).append(r.composite_leverage_index)
        top_domain = max(domain_clis, key=lambda d: sum(domain_clis[d]) / len(domain_clis[d]))
        insights.append(
            f"'{top_domain}' nodes dominate the leverage landscape — "
            f"interventions targeting this domain produce the widest cascades."
        )

        # Insight 3: efficiency vs stability trade-off
        high_es  = [r for r in results if r.efficiency_score  > 50]
        high_lsi = [r for r in results if r.leverage_stability > 65]
        high_overlap = set(r.target_id for r in high_es) & set(r.target_id for r in high_lsi)
        overlap_label = "High overlap" if high_overlap else "Minimal overlap"
        stability_label = "reliable" if len(high_lsi) > len(results) // 2 else "noisy"
        insights.append(
            f"{len(high_es)} nodes show high efficiency (ES>50); "
            f"{len(high_lsi)} show stable leverage (LSI>65). "
            f"{overlap_label} suggests {stability_label} leverage landscape."
        )

        # Insight 4: CAF magnitude
        top_caf = max(results, key=lambda r: r.cascade_amplification)
        insights.append(
            f"Highest cascade amplification: '{top_caf.target_name}' "
            f"(CAF={top_caf.cascade_amplification:.1f}) — shocks entering "
            f"this node are amplified most strongly by the network topology."
        )

        return insights

    def heatmap_data(self, results: List[LeverageResult]) -> List[Dict[str, Any]]:
        """
        Returns a list of dicts suitable for graph overlay visualisation.
        Each entry: {entity_id, name, domain, cli, tier}
        tier: "critical" (CLI>70), "high" (>50), "medium" (>30), "low"
        """
        heatmap = []
        for r in results:
            if r.composite_leverage_index > 70:
                tier = "critical"
            elif r.composite_leverage_index > 50:
                tier = "high"
            elif r.composite_leverage_index > 30:
                tier = "medium"
            else:
                tier = "low"
            heatmap.append({
                "entity_id": r.target_id,
                "name":      r.target_name,
                "domain":    r.domain,
                "cli":       r.composite_leverage_index,
                "tier":      tier,
            })
        return heatmap
