"""
MRSS Scoring Engine — Core computation for all 7 MRSS components.

Implements:
- WSC (World State Constructor): Build current reality snapshot
- SE  (Simulation Engine): Run probabilistic forward timelines
- SG  (Scenario Generator): Generate alternative futures
- OPM (Outcome Probability Model): Score scenario likelihoods
- TSE (Trigger Sensitivity Engine): Find leverage points
- DMS (Divergence Mapping System): Map where futures split
- RST (Reality Stress Test): Test system limits
- INS (Insight Engine): Extract actionable patterns
"""

from __future__ import annotations

import math
import random
from statistics import mean, stdev
from typing import Dict, List, Tuple

from .models import (
    MRSSRegistry, MRSSReport, WorldStateSnapshot,
    Scenario, TriggerPoint, DivergencePoint, StressTestResult, SimulationInsight,
    ScenarioType, OutcomeType, ConfidenceLevel, TriggerType,
)


class MRSSEngine:
    """
    Core computation engine for Meta-Reality Simulation System.

    Each method corresponds to one MRSS component (WSC, SE, SG, OPM, TSE,
    DMS, RST). Call generate_report() to produce a full MRSSReport.

    Usage:
        engine = MRSSEngine(registry)
        report = engine.generate_report()
    """

    def __init__(self, registry: MRSSRegistry):
        self.registry = registry

    # ── WSC — World State Constructor ─────────────────────────────────────────

    def compute_world_state_quality(self) -> Dict[str, float]:
        """
        Assess quality and completeness of the current world state snapshot.

        Returns:
            Dict with completeness, confidence, risk_density, and pressure_index.
        """
        ws = self.registry.current_world_state
        if ws is None:
            return {"completeness": 0.0, "confidence": 0.0, "risk_density": 0.0, "pressure_index": 0.0}

        # Count how many metrics are in elevated-risk zone
        risk_metrics = [
            ws.risk_severity,
            ws.instability_index,
            ws.economic_stress,
            ws.reality_fracture_index,
            ws.cognitive_influence_level,
        ]
        low_metrics = [
            ws.civilizational_health,
            ws.information_clarity,
            ws.trust_cohesion,
            ws.system_stability,
            ws.narrative_coherence,
            ws.belief_stability,
            ws.institutional_trust,
            ws.financial_stability,
        ]

        # Risk density: % of tracked metrics in danger zone
        risk_elevated = sum(1 for m in risk_metrics if m > 60)
        health_depressed = sum(1 for m in low_metrics if m < 50)
        risk_density = round((risk_elevated + health_depressed) / (len(risk_metrics) + len(low_metrics)) * 100, 1)

        # Overall pressure index (higher = more stressed)
        all_normed = risk_metrics + [100 - m for m in low_metrics]
        pressure_index = round(mean(all_normed), 1)

        return {
            "completeness": round(ws.completeness * 100, 1),
            "confidence": round(ws.confidence * 100, 1),
            "risk_density": risk_density,
            "pressure_index": pressure_index,
        }

    # ── OPM — Outcome Probability Model ───────────────────────────────────────

    def compute_scenario_probabilities(self) -> List[Tuple[str, float, str]]:
        """
        Score and rank all scenarios by probability.

        Applies Bayesian adjustment: scenarios more consistent with current
        world state get upward pressure on probability.

        Returns:
            List of (scenario_id, adjusted_probability, confidence_label) sorted by prob.
        """
        ws = self.registry.current_world_state
        if ws is None:
            return []

        results = []

        for sid, scenario in self.registry.scenarios.items():
            base_prob = scenario.probability

            # Bayesian adjustment based on world state alignment
            # High instability + fragmentation → boosts crisis scenarios
            instability_factor = (ws.instability_index - 50) / 200  # -0.25 to +0.25
            trust_factor = (50 - ws.institutional_trust) / 200

            if scenario.scenario_type in (ScenarioType.SHOCK_EVENT, ScenarioType.BASELINE):
                adj = base_prob + (instability_factor * 0.3) + (trust_factor * 0.2)
            elif scenario.scenario_type == ScenarioType.POLICY_CHANGE:
                # Stabilization less likely when instability is high
                adj = base_prob - (instability_factor * 0.4)
            else:
                adj = base_prob

            adj = max(0.02, min(0.98, round(adj, 3)))

            conf_label = scenario.confidence_level.value
            results.append((sid, adj, conf_label))

        # Normalize so probabilities sum to 1.0
        total = sum(p for _, p, _ in results)
        normalized = [(sid, round(p / total, 3), conf) for sid, p, conf in results]

        return sorted(normalized, key=lambda x: x[1], reverse=True)

    # ── TSE — Trigger Sensitivity Engine ─────────────────────────────────────

    def rank_triggers_by_leverage(self) -> List[TriggerPoint]:
        """
        Rank trigger points by leverage score, weighted by proximity to threshold.

        The closer a trigger is to its threshold, the more urgent it becomes.

        Returns:
            TriggerPoints sorted by urgency-weighted leverage score.
        """
        triggers = list(self.registry.trigger_points.values())

        def urgency_score(t: TriggerPoint) -> float:
            proximity_factor = 1 + (1.0 / max(1.0, t.distance_to_threshold))
            return t.leverage_score * proximity_factor

        return sorted(triggers, key=urgency_score, reverse=True)

    def compute_sensitivity_analysis(self) -> Dict[str, Dict]:
        """
        For each trigger, compute what percentage shift in probability
        it would cause across all affected scenarios.

        Returns:
            Dict mapping trigger_id to impact analysis.
        """
        analysis = {}
        scenario_probs = {sid: p for sid, p, _ in self.compute_scenario_probabilities()}

        for tid, trigger in self.registry.trigger_points.items():
            affected_shift = {}
            for scen_id in trigger.affected_scenarios:
                if scen_id in scenario_probs:
                    current_prob = scenario_probs[scen_id]
                    shift = trigger.outcome_shift / 100.0
                    new_prob = min(0.98, current_prob * (1 + shift))
                    affected_shift[scen_id] = round(new_prob - current_prob, 3)

            analysis[tid] = {
                "label": trigger.label,
                "leverage_score": trigger.leverage_score,
                "current_value": trigger.current_value,
                "threshold_value": trigger.threshold_value,
                "distance": trigger.distance_to_threshold,
                "controllable": trigger.controllable,
                "predicted_shifts": affected_shift,
                "urgency": "CRITICAL" if trigger.distance_to_threshold < 10 else
                           "HIGH"     if trigger.distance_to_threshold < 20 else "MEDIUM",
            }

        return analysis

    # ── DMS — Divergence Mapping System ──────────────────────────────────────

    def compute_divergence_timeline(self) -> List[Dict]:
        """
        Build ordered timeline of divergence points showing when futures split.

        Returns:
            List of divergence events ordered by timestamp.
        """
        divergences = sorted(
            self.registry.divergence_points.values(),
            key=lambda d: d.timestamp
        )

        timeline = []
        for div in divergences:
            scenario_labels = []
            for sid in div.branch_scenarios:
                scen = self.registry.scenarios.get(sid)
                scenario_labels.append(scen.label if scen else sid)

            timeline.append({
                "divergence_id":   div.divergence_id,
                "timestamp":       div.timestamp,
                "branch_count":    div.branch_count,
                "branches":        scenario_labels,
                "primary_driver":  div.primary_driver,
                "speed":           div.divergence_speed,
                "reversibility":   div.reversibility,
                "prob_spread":     div.probability_spread,
                "status":          (
                    "APPROACHING" if div.probability_spread > 0.4 else
                    "FORMING"     if div.probability_spread > 0.2 else "EARLY"
                ),
            })

        return timeline

    # ── RST — Reality Stress Test ─────────────────────────────────────────────

    def compute_system_resilience(self) -> Dict[str, float]:
        """
        Aggregate resilience score across all stress tests.

        Returns:
            Dict with overall_resilience, worst_case_resilience,
            average_recovery_time, and breaking_point.
        """
        tests = list(self.registry.stress_test_results.values())
        if not tests:
            return {}

        resilience_scores = [t.resilience_score for t in tests]
        recovery_times = [t.recovery_time_months for t in tests if t.recovery_time_months is not None]
        breaking_points = [t.breaking_point for t in tests if t.breaking_point is not None]

        return {
            "overall_resilience":    round(mean(resilience_scores), 1),
            "worst_case_resilience": round(min(resilience_scores), 1),
            "average_recovery_months": round(mean(recovery_times), 0) if recovery_times else None,
            "minimum_breaking_point": round(min(breaking_points), 1) if breaking_points else None,
            "stress_test_count":     len(tests),
        }

    def identify_systemic_vulnerabilities(self) -> List[str]:
        """
        Aggregate all systemic vulnerabilities across stress tests, deduplicated.

        Returns:
            Unique list of systemic vulnerabilities sorted by recurrence.
        """
        from collections import Counter

        all_vulns = []
        for test in self.registry.stress_test_results.values():
            all_vulns.extend(test.systemic_vulnerabilities)

        counts = Counter(all_vulns)
        return [v for v, _ in counts.most_common()]

    # ── SE — Simulation Engine ────────────────────────────────────────────────

    def simulate_forward(self, months: int = 24, noise: float = 0.15) -> List[Dict]:
        """
        Fast analytical forward simulation from current world state.

        Uses exponential decay / growth model with stochastic noise.
        More accurate simulation requires full Monte Carlo (see data_loader).

        Args:
            months: Simulation horizon in months
            noise:  Stochastic noise level (0-1)

        Returns:
            Timeline of predicted world state dicts.
        """
        ws = self.registry.current_world_state
        if ws is None:
            return []

        # Baseline drift rates (per month, in points)
        # Negative = declining, positive = improving
        drift_rates = {
            "health":           -0.4,  # CHI declining
            "instability":      +0.5,  # IAI increasing
            "trust":            -0.3,  # trust eroding
            "narrative_coherence": -0.5,  # coherence degrading
            "economic_stress":  +0.3,  # stress building
        }

        # Feedback amplification (instability above 70 accelerates decline)
        feedback_multiplier = 1.0 + max(0, (ws.instability_index - 70) / 100)

        timeline = [{
            "month": 0,
            "health": ws.civilizational_health,
            "instability": ws.instability_index,
            "trust": ws.trust_cohesion,
            "narrative_coherence": ws.narrative_coherence,
            "economic_stress": ws.economic_stress,
        }]

        state = dict(timeline[0])

        random.seed(42)  # Reproducible simulation

        for m in range(1, months + 1):
            new_state = {"month": m}
            for key, rate in drift_rates.items():
                prev = state[key]
                noisy_rate = rate * feedback_multiplier * (1 + random.gauss(0, noise))
                new_val = max(0.0, min(100.0, prev + noisy_rate))
                new_state[key] = round(new_val, 1)

                # Feedback: if instability rises, it amplifies next step
                if key == "instability":
                    feedback_multiplier = 1.0 + max(0, (new_val - 70) / 100)

            state = new_state
            timeline.append(new_state)

        return timeline

    # ── INS — Insight Engine ──────────────────────────────────────────────────

    def extract_top_insights(self, n: int = 4) -> List[SimulationInsight]:
        """
        Return top N insights ranked by importance × confidence.

        Args:
            n: Number of insights to return

        Returns:
            Top N SimulationInsight objects.
        """
        insights = list(self.registry.insights.values())
        return sorted(
            insights,
            key=lambda i: i.importance * i.confidence,
            reverse=True
        )[:n]

    def extract_inevitabilities(self) -> List[str]:
        """
        Extract outcomes with >85% scenario probability (near-inevitable).

        Returns:
            List of inevitable outcome descriptions.
        """
        probs = self.compute_scenario_probabilities()
        inevitabilities = []

        for sid, prob, _ in probs:
            if prob >= 0.85:
                scen = self.registry.scenarios.get(sid)
                if scen:
                    inevitabilities.append(
                        f"{scen.label} ({prob:.0%}): {scen.description[:80]}..."
                    )

        # Add insight-based inevitabilities
        for ins in self.registry.insights.values():
            if ins.insight_type == "Inevitability" and ins.confidence >= 85:
                inevitabilities.append(ins.title)

        return inevitabilities

    def extract_blind_spots(self) -> List[str]:
        """
        Identify low-probability, high-impact scenarios (blind spots).

        Returns:
            List of blind spot descriptions.
        """
        blind_spots = []

        for scen in self.registry.scenarios.values():
            # Low probability but catastrophic outcome
            if scen.probability <= 0.12 and scen.outcome_type in (
                OutcomeType.COLLAPSE, OutcomeType.TRANSFORMATION
            ):
                blind_spots.append(
                    f"{scen.label} ({scen.probability:.0%}): {scen.description[:80]}..."
                )

        # Add insight-type blind spots
        for ins in self.registry.insights.values():
            if ins.insight_type == "Blind Spot":
                blind_spots.append(ins.title)

        return blind_spots

    def extract_leverage_opportunities(self) -> List[str]:
        """
        Identify controllable triggers with high leverage.

        Returns:
            List of leverage opportunity descriptions.
        """
        ranked = self.rank_triggers_by_leverage()
        opportunities = []

        for trigger in ranked:
            if trigger.controllable and trigger.leverage_score >= 65:
                urgency = (
                    "CRITICAL" if trigger.distance_to_threshold < 10 else
                    "HIGH"     if trigger.distance_to_threshold < 20 else "MEDIUM"
                )
                opportunities.append(
                    f"[{urgency}] {trigger.label} — "
                    f"leverage {trigger.leverage_score:.0f}, "
                    f"{trigger.distance_to_threshold:.0f} pts from threshold"
                )

        return opportunities

    # ── Full Report ────────────────────────────────────────────────────────────

    def generate_report(self) -> MRSSReport:
        """
        Assemble complete MRSSReport from all computed components.

        Returns:
            MRSSReport with world state, scenarios, triggers, insights,
            stress test summary, inevitabilities, and blind spots.
        """
        ws = self.registry.current_world_state

        # Scenarios in probability order
        prob_ranking = self.compute_scenario_probabilities()
        ordered_scenarios = [
            self.registry.scenarios[sid]
            for sid, _, _ in prob_ranking
            if sid in self.registry.scenarios
        ]

        # Baseline and worst-case
        baseline = self.registry.scenarios.get(
            self.registry.baseline_scenario_id or prob_ranking[0][0]
        )
        worst_case = min(
            self.registry.scenarios.values(),
            key=lambda s: s.predicted_health
        )

        # Triggers ranked by leverage
        top_triggers = self.rank_triggers_by_leverage()[:5]

        # Divergence points ordered
        divergence_timeline = self.compute_divergence_timeline()
        divergences = [
            self.registry.divergence_points[d["divergence_id"]]
            for d in divergence_timeline
            if d["divergence_id"] in self.registry.divergence_points
        ]

        # Resilience summary
        resilience = self.compute_system_resilience()
        resilience_score = resilience.get("worst_case_resilience", 50.0)
        stress_summary = (
            f"System resilience: {resilience.get('overall_resilience', 0):.0f}/100 | "
            f"Worst-case resilience: {resilience.get('worst_case_resilience', 0):.0f}/100 | "
            f"Breaking point: CHI {resilience.get('minimum_breaking_point', 'N/A')} | "
            f"Recovery: {resilience.get('average_recovery_months', 'N/A')} months avg"
        )

        # Insights
        top_insights = self.extract_top_insights(4)
        inevitabilities = self.extract_inevitabilities()
        blind_spots = self.extract_blind_spots()
        leverage = self.extract_leverage_opportunities()

        # Overall confidence
        scenario_confidences = [s.confidence_level for s in ordered_scenarios]
        if all(c == ConfidenceLevel.HIGH for c in scenario_confidences):
            overall_confidence = ConfidenceLevel.HIGH
        elif any(c == ConfidenceLevel.LOW for c in scenario_confidences):
            overall_confidence = ConfidenceLevel.LOW
        else:
            overall_confidence = ConfidenceLevel.MEDIUM

        return MRSSReport(
            timestamp="2026-03-22",
            world_state=ws,
            scenarios=ordered_scenarios,
            baseline_scenario=baseline,
            top_triggers=top_triggers,
            divergence_points=divergences,
            worst_case_scenario=worst_case,
            stress_test_summary=stress_summary,
            resilience_score=resilience_score,
            key_insights=top_insights,
            inevitabilities=inevitabilities,
            blind_spots=blind_spots,
            leverage_opportunities=leverage,
            total_simulations=self.registry.total_monte_carlo_runs,
            confidence=overall_confidence,
        )
