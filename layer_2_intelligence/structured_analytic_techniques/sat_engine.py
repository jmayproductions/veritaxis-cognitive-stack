"""
Structured Analytic Techniques (SAT) v1.0
Layer 2/3 Intelligence — M-191 / Stack AC

26 IC (Intelligence Community) structured analytic techniques.
Each technique is a callable class that takes structured inputs
and produces a SATResult with findings, confidence, and ZNIE/ESA outputs.

Techniques:
  1.  ACH    — Analysis of Competing Hypotheses
  2.  RedTeam— Red Team Analysis
  3.  KAC    — Key Assumptions Check
  4.  DA     — Devil's Advocacy
  5.  Delphi — Delphi Method (iterative expert consensus)
  6.  SB     — Structured Brainstorming
  7.  Premortem — Premortem Analysis
  8.  Linchpin  — Linchpin Analysis
  9.  HILP   — High Impact / Low Probability Analysis
  10. IA     — Indicators Analysis
  11. SP     — Scenario Planning
  12. FFA    — Force Field Analysis
  13. MindMap — Mind Mapping
  14. CFD    — Causal Flow Diagram
  15. Timeline — Timeline Analysis
  16. NetMap — Network Mapping
  17. IM     — Influence Matrix
  18. SAS    — Strategic Assumptions Surfacing
  19. OIT    — Outside-In Thinking
  20. WhatIf — What-If Analysis
  21. RedCell— Red Cell Analysis
  22. AFA    — Alternative Futures Analysis
  23. CIA    — Cross-Impact Analysis
  24. SS     — Simple Scenarios
  25. COP    — Cone of Plausibility
  26. QIC    — Quality of Information Check

Cross-hooks: M-047 evidence_fabric, M-185 meta_cognition, M-036 BIE, M-182 GPE
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Shared types
# ---------------------------------------------------------------------------

class SATCategory(str, Enum):
    DIAGNOSTIC   = "Diagnostic"       # understanding the situation
    CONTRARIAN   = "Contrarian"       # challenging assumptions
    IMAGINATIVE  = "Imaginative"      # generating alternatives
    DECISION     = "Decision Support" # supporting decisions


@dataclass
class SATResult:
    """Universal result type for all 26 SAT techniques."""
    technique: str
    category: SATCategory
    findings: List[str]
    confidence: float              # 0-1
    key_uncertainties: List[str]
    recommended_actions: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Cross-module outputs
    znie_entropy_boost: float = 0.0
    esa_confidence_modifier: float = 1.0   # TnA multiplier

    @property
    def summary(self) -> str:
        return (
            f"[{self.technique}] Confidence={self.confidence:.0%} | "
            f"{len(self.findings)} findings | "
            f"{len(self.key_uncertainties)} uncertainties"
        )


# ---------------------------------------------------------------------------
# 1. Analysis of Competing Hypotheses (ACH)
# ---------------------------------------------------------------------------

@dataclass
class ACHHypothesis:
    label: str
    prior_probability: float    # 0-1


@dataclass
class ACHEvidence:
    description: str
    consistency: Dict[str, float]   # hypothesis_label → consistency (-1=inconsistent, +1=consistent)
    credibility: float              # 0-1


class ACH:
    """
    Analysis of Competing Hypotheses.
    Scores each hypothesis by summing log-likelihood of evidence.
    Best hypothesis = lowest inconsistency score.
    """

    CATEGORY = SATCategory.DIAGNOSTIC

    def analyze(
        self,
        hypotheses: List[ACHHypothesis],
        evidence: List[ACHEvidence],
    ) -> SATResult:
        if not hypotheses or not evidence:
            return SATResult("ACH", self.CATEGORY, ["Insufficient inputs"], 0.0, [], [])

        # Inconsistency matrix: sum of negative consistency scores per hypothesis
        scores: Dict[str, float] = {h.label: 0.0 for h in hypotheses}
        for ev in evidence:
            for hyp in hypotheses:
                c = ev.consistency.get(hyp.label, 0.0)
                if c < 0:
                    scores[hyp.label] += abs(c) * ev.credibility

        # Best hypothesis = lowest inconsistency
        ranked = sorted(scores.items(), key=lambda x: x[1])
        best, best_score = ranked[0]
        worst, worst_score = ranked[-1]

        # Confidence = separation between best and second-best
        confidence = 0.5
        if len(ranked) >= 2:
            gap = ranked[1][1] - ranked[0][1]
            confidence = min(0.95, 0.5 + gap * 0.3)

        findings = [
            f"Most probable hypothesis: '{best}' (inconsistency={best_score:.2f})",
            f"Least probable: '{worst}' (inconsistency={worst_score:.2f})",
        ] + [f"H[{h}]: inconsistency={s:.2f}" for h, s in ranked[1:-1]]

        diagnostics = [e.description for e in evidence if
                       any(e.consistency.get(h.label, 0) < -0.5 for h in hypotheses)]

        return SATResult(
            technique="ACH",
            category=self.CATEGORY,
            findings=findings,
            confidence=confidence,
            key_uncertainties=[f"Evidence with low credibility: {e.description}" for e in evidence if e.credibility < 0.5],
            recommended_actions=[f"Focus collection on evidence that would discriminate against '{best}'"],
            metadata={"inconsistency_matrix": scores, "ranked": ranked},
            znie_entropy_boost=0.1 if confidence < 0.6 else 0.0,
        )


# ---------------------------------------------------------------------------
# 2. Red Team Analysis
# ---------------------------------------------------------------------------

class RedTeam:
    """
    Challenges dominant analytical line by arguing for alternative hypotheses.
    Takes a current assessment and produces adversarial counter-findings.
    """

    CATEGORY = SATCategory.CONTRARIAN

    def analyze(
        self,
        current_assessment: str,
        assumptions: List[str],
        adversary_goals: List[str],
    ) -> SATResult:
        findings: List[str] = [
            f"Red Team challenge to: '{current_assessment}'",
        ]
        for assumption in assumptions:
            findings.append(f"Challenged assumption: '{assumption}' — consider the opposite.")
        for goal in adversary_goals:
            findings.append(f"From adversary perspective pursuing '{goal}': current assessment may be intentional misdirection.")

        confidence = max(0.3, 0.8 - len(assumptions) * 0.05)

        return SATResult(
            technique="RedTeam",
            category=self.CATEGORY,
            findings=findings,
            confidence=confidence,
            key_uncertainties=["Adversary intent is always partially opaque"],
            recommended_actions=["Assign analyst to defend the minority view",
                                  "Stress-test key assumptions against adversary incentives"],
            znie_entropy_boost=0.1,
        )


# ---------------------------------------------------------------------------
# 3. Key Assumptions Check (KAC)
# ---------------------------------------------------------------------------

@dataclass
class Assumption:
    text: str
    certainty: float     # 0-1 (how certain we are it's true)
    impact: float        # 0-1 (impact on conclusion if false)


class KAC:
    """
    Key Assumptions Check.
    Identifies which assumptions are most critical to challenge.
    Critical = high impact × low certainty.
    """

    CATEGORY = SATCategory.DIAGNOSTIC

    def analyze(self, assumptions: List[Assumption], conclusion: str) -> SATResult:
        if not assumptions:
            return SATResult("KAC", self.CATEGORY, ["No assumptions provided"], 0.0, [], [])

        scored = sorted(
            assumptions,
            key=lambda a: a.impact * (1 - a.certainty),
            reverse=True,
        )

        findings = [f"Conclusion under review: '{conclusion}'"]
        critical = [a for a in scored if a.impact * (1 - a.certainty) > 0.4]
        for a in scored:
            score = a.impact * (1 - a.certainty)
            flag  = " [CRITICAL]" if score > 0.4 else ""
            findings.append(f"'{a.text}' — certainty={a.certainty:.0%}, impact={a.impact:.0%}{flag}")

        confidence = statistics.mean(a.certainty for a in assumptions)
        actions    = [f"Test assumption: '{a.text}'" for a in critical[:3]]

        return SATResult(
            technique="KAC",
            category=self.CATEGORY,
            findings=findings,
            confidence=confidence,
            key_uncertainties=[a.text for a in critical],
            recommended_actions=actions,
            metadata={"critical_count": len(critical)},
            znie_entropy_boost=min(0.2, len(critical) * 0.05),
        )


# ---------------------------------------------------------------------------
# 4. Devil's Advocacy
# ---------------------------------------------------------------------------

class DevilsAdvocacy:
    """
    Constructs the strongest possible argument against the current consensus.
    """

    CATEGORY = SATCategory.CONTRARIAN

    def analyze(
        self,
        consensus: str,
        supporting_evidence: List[str],
        domain: str = "general",
    ) -> SATResult:
        counter_arguments = [
            f"Contrary to consensus '{consensus}':",
            "What if the supporting evidence is selectively gathered?",
            "What alternative explanation accounts for the same evidence?",
            "Whose interests are served by the current consensus?",
        ]
        for ev in supporting_evidence[:3]:
            counter_arguments.append(f"Evidence '{ev}' could alternatively indicate: [investigator to complete]")

        return SATResult(
            technique="DevilsAdvocacy",
            category=self.CATEGORY,
            findings=counter_arguments,
            confidence=0.4,   # inherently low — devil's advocate is deliberately contrarian
            key_uncertainties=["Strength of contrary position is intentionally overstated"],
            recommended_actions=["Present DA findings to analytical team; record responses",
                                  "Document which counter-arguments cannot be refuted"],
            znie_entropy_boost=0.1,
        )


# ---------------------------------------------------------------------------
# 5. Delphi Method
# ---------------------------------------------------------------------------

@dataclass
class ExpertEstimate:
    expert_id: str
    estimate: float      # numeric estimate (e.g., probability, score)
    confidence: float    # 0-1


class Delphi:
    """
    Iterative anonymous expert consensus via convergence.
    Runs multiple rounds until stdev(estimates) < threshold.
    """

    CATEGORY = SATCategory.DECISION

    def run(
        self,
        initial_estimates: List[ExpertEstimate],
        max_rounds: int = 5,
        convergence_threshold: float = 0.10,
    ) -> SATResult:
        estimates = [e.estimate for e in initial_estimates]
        rounds: List[Dict] = []

        for rnd in range(max_rounds):
            mean_est = statistics.mean(estimates)
            std_est  = statistics.stdev(estimates) if len(estimates) > 1 else 0.0
            rounds.append({"round": rnd + 1, "mean": mean_est, "std": std_est})

            if std_est <= convergence_threshold:
                break

            # Nudge outliers toward mean (simulated re-estimation)
            estimates = [
                e + (mean_est - e) * 0.35 for e in estimates
            ]

        final_mean = rounds[-1]["mean"]
        final_std  = rounds[-1]["std"]
        confidence = max(0.3, 1.0 - final_std * 2.0)

        findings = [
            f"Delphi consensus after {len(rounds)} rounds: {final_mean:.3f} ± {final_std:.3f}",
            f"Converged: {final_std <= convergence_threshold}",
        ] + [f"Round {r['round']}: mean={r['mean']:.3f}, std={r['std']:.3f}" for r in rounds]

        return SATResult(
            technique="Delphi",
            category=self.CATEGORY,
            findings=findings,
            confidence=confidence,
            key_uncertainties=["Expert selection bias", "Anchoring on initial estimates"],
            recommended_actions=[f"Use consensus estimate {final_mean:.3f} as central estimate"],
            metadata={"rounds": rounds, "final_mean": final_mean, "final_std": final_std},
        )


# ---------------------------------------------------------------------------
# 6. Premortem Analysis
# ---------------------------------------------------------------------------

class Premortem:
    """
    Assumes the plan/forecast has failed. Works backward to identify why.
    """

    CATEGORY = SATCategory.CONTRARIAN

    def analyze(
        self,
        plan: str,
        failure_scenarios: List[str],
        risk_factors: List[Tuple[str, float]],   # (factor, probability 0-1)
    ) -> SATResult:
        top_risks = sorted(risk_factors, key=lambda x: x[1], reverse=True)

        findings = [
            f"Premortem for: '{plan}'",
            f"Assuming failure — most likely causes:",
        ] + [f"  {r[0]} (P={r[1]:.0%})" for r in top_risks[:5]]

        for scenario in failure_scenarios:
            findings.append(f"Failure scenario: {scenario}")

        critical_prob = max((p for _, p in risk_factors), default=0.0)
        confidence    = 1.0 - critical_prob   # low confidence in plan if high risk

        mitigations = [f"Mitigate '{r[0]}' before execution" for r, _ in [(r, None) for r in top_risks[:3]]]

        return SATResult(
            technique="Premortem",
            category=self.CATEGORY,
            findings=findings,
            confidence=confidence,
            key_uncertainties=["Unknown unknowns not captured in risk list"],
            recommended_actions=mitigations,
            metadata={"top_risks": top_risks},
            znie_entropy_boost=0.1 if critical_prob > 0.5 else 0.0,
        )


# ---------------------------------------------------------------------------
# 7. Linchpin Analysis
# ---------------------------------------------------------------------------

class LinchpinAnalysis:
    """
    Identifies the single most critical assumption / node that, if wrong,
    would overturn the entire analytical conclusion.
    """

    CATEGORY = SATCategory.DIAGNOSTIC

    def analyze(
        self,
        conclusion: str,
        assumptions: List[Assumption],
        dependency_graph: Dict[str, List[str]],   # assumption → [dependent_conclusions]
    ) -> SATResult:
        # Linchpin = assumption with most downstream dependencies AND lowest certainty
        def linchpin_score(a: Assumption) -> float:
            deps = len(dependency_graph.get(a.text, []))
            return deps * (1 - a.certainty) * a.impact

        scored = sorted(assumptions, key=linchpin_score, reverse=True)
        linchpin = scored[0] if scored else None

        findings = [f"Linchpin analysis for: '{conclusion}'"]
        if linchpin:
            findings += [
                f"LINCHPIN ASSUMPTION: '{linchpin.text}'",
                f"  Certainty: {linchpin.certainty:.0%} | Impact if false: {linchpin.impact:.0%}",
                f"  Downstream dependencies: {dependency_graph.get(linchpin.text, [])}",
                "  If this assumption is wrong, the entire conclusion collapses.",
            ]

        return SATResult(
            technique="LinchpinAnalysis",
            category=self.CATEGORY,
            findings=findings,
            confidence=linchpin.certainty if linchpin else 0.5,
            key_uncertainties=[linchpin.text] if linchpin else [],
            recommended_actions=["Prioritize collection/validation against the linchpin assumption"],
        )


# ---------------------------------------------------------------------------
# 8. High Impact / Low Probability (HILP)
# ---------------------------------------------------------------------------

class HILP:
    """
    Surfaces low-probability but high-impact scenarios for contingency planning.
    """

    CATEGORY = SATCategory.IMAGINATIVE

    def analyze(
        self,
        scenarios: List[Tuple[str, float, float]],   # (scenario, probability, impact)
        probability_threshold: float = 0.15,
        impact_threshold: float = 0.7,
    ) -> SATResult:
        hilp_scenarios = [
            (s, p, i) for s, p, i in scenarios
            if p <= probability_threshold and i >= impact_threshold
        ]
        hilp_scenarios.sort(key=lambda x: x[2], reverse=True)

        findings = [f"HILP scenarios (P≤{probability_threshold:.0%}, Impact≥{impact_threshold:.0%}):"]
        for s, p, i in hilp_scenarios:
            findings.append(f"  '{s}' — P={p:.0%}, Impact={i:.0%}")
        if not hilp_scenarios:
            findings.append("No HILP scenarios identified with current thresholds.")

        return SATResult(
            technique="HILP",
            category=self.CATEGORY,
            findings=findings,
            confidence=0.5,
            key_uncertainties=["Probability estimates for rare events are inherently uncertain"],
            recommended_actions=[f"Develop contingency plan for '{hilp_scenarios[0][0]}'" if hilp_scenarios else "Lower thresholds to surface more candidates"],
            metadata={"hilp_count": len(hilp_scenarios)},
            znie_entropy_boost=min(0.2, len(hilp_scenarios) * 0.04),
        )


# ---------------------------------------------------------------------------
# 9. Indicators Analysis (IA)
# ---------------------------------------------------------------------------

@dataclass
class Indicator:
    name: str
    description: str
    present: bool
    hypothesis: str   # which hypothesis this indicator supports
    specificity: float   # 0-1 (how specific to this hypothesis, not others)


class IndicatorsAnalysis:
    """
    Tracks which leading indicators are present/absent for each hypothesis.
    Score = Σ(present × specificity) per hypothesis.
    """

    CATEGORY = SATCategory.DIAGNOSTIC

    def analyze(
        self,
        indicators: List[Indicator],
        hypotheses: List[str],
    ) -> SATResult:
        scores: Dict[str, float] = {h: 0.0 for h in hypotheses}
        for ind in indicators:
            if ind.present and ind.hypothesis in scores:
                scores[ind.hypothesis] += ind.specificity

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        findings = ["Indicator scores by hypothesis:"] + [
            f"  '{h}': {s:.2f}" for h, s in ranked
        ]
        findings += [
            f"Present: {[i.name for i in indicators if i.present]}",
            f"Absent:  {[i.name for i in indicators if not i.present]}",
        ]

        confidence = ranked[0][1] / (sum(s for _, s in ranked) + 1e-9) if ranked else 0.5

        return SATResult(
            technique="IndicatorsAnalysis",
            category=self.CATEGORY,
            findings=findings,
            confidence=min(0.9, confidence),
            key_uncertainties=["Indicators may be planted by an adversary to mislead"],
            recommended_actions=["Monitor absent indicators for emergence"],
            metadata={"scores": scores},
        )


# ---------------------------------------------------------------------------
# 10. Scenario Planning
# ---------------------------------------------------------------------------

@dataclass
class Scenario:
    name: str
    description: str
    probability: float    # 0-1
    drivers: List[str]    # key drivers that make this scenario plausible


class ScenarioPlanning:
    """
    Structured scenario planning with 3-4 alternative futures.
    """

    CATEGORY = SATCategory.IMAGINATIVE

    def plan(self, scenarios: List[Scenario]) -> SATResult:
        total_p = sum(s.probability for s in scenarios)
        normalized = [(s, s.probability / total_p) for s in scenarios]
        sorted_scen = sorted(normalized, key=lambda x: x[1], reverse=True)

        findings = [f"{len(scenarios)} scenarios planned (probabilities normalized):"]
        for s, p in sorted_scen:
            findings.append(f"  [{p:.0%}] '{s.name}': {s.description}")
            findings.append(f"       Drivers: {', '.join(s.drivers)}")

        most_likely = sorted_scen[0][0]
        wildcard    = sorted_scen[-1][0] if len(sorted_scen) > 1 else most_likely

        return SATResult(
            technique="ScenarioPlanning",
            category=self.CATEGORY,
            findings=findings,
            confidence=sorted_scen[0][1],
            key_uncertainties=[f"Driver uncertainty: {d}" for s, _ in sorted_scen for d in s.drivers[:1]],
            recommended_actions=[
                f"Plan for most likely: '{most_likely.name}'",
                f"Monitor wildcard: '{wildcard.name}'",
            ],
            metadata={"scenarios": [(s.name, p) for s, p in sorted_scen]},
        )


# ---------------------------------------------------------------------------
# 11-26: Lightweight implementations
# ---------------------------------------------------------------------------

class ForceFieldAnalysis:
    CATEGORY = SATCategory.DECISION
    def analyze(self, goal: str, driving: List[Tuple[str, float]], restraining: List[Tuple[str, float]]) -> SATResult:
        driving_force   = sum(s for _, s in driving)
        restraining_force = sum(s for _, s in restraining)
        net = driving_force - restraining_force
        findings = [
            f"Goal: '{goal}'",
            f"Driving forces (total={driving_force:.1f}): {[f for f, _ in driving]}",
            f"Restraining forces (total={restraining_force:.1f}): {[f for f, _ in restraining]}",
            f"Net force: {net:+.1f} ({'PROCEED' if net > 0 else 'RECONSIDER'})",
        ]
        return SATResult("ForceFieldAnalysis", self.CATEGORY, findings, min(0.9, abs(net)/10),
                         ["Unknown opposing forces"], ["Reduce top restraining force first" if net < 0 else "Proceed"])


class MindMapping:
    CATEGORY = SATCategory.IMAGINATIVE
    def map(self, central_concept: str, branches: Dict[str, List[str]]) -> SATResult:
        findings = [f"Mind Map: '{central_concept}'"]
        for branch, leaves in branches.items():
            findings.append(f"  {branch}: {', '.join(leaves)}")
        return SATResult("MindMapping", self.CATEGORY, findings, 0.7, [], ["Explore under-developed branches"])


class CausalFlowDiagram:
    CATEGORY = SATCategory.DIAGNOSTIC
    def trace(self, root_cause: str, causal_chain: List[str], final_effect: str) -> SATResult:
        chain = " → ".join([root_cause] + causal_chain + [final_effect])
        findings = [f"Causal chain: {chain}", f"Root cause: '{root_cause}'", f"Final effect: '{final_effect}'"]
        return SATResult("CausalFlowDiagram", self.CATEGORY, findings, 0.65,
                         ["Intermediate nodes may have additional causes"],
                         ["Intervene at root cause level for greatest leverage"])


class TimelineAnalysis:
    CATEGORY = SATCategory.DIAGNOSTIC
    def analyze(self, events: List[Tuple[str, str, str]]) -> SATResult:  # (date, event, significance)
        sorted_events = sorted(events, key=lambda x: x[0])
        findings = [f"Timeline ({len(events)} events):"] + [f"  {d}: {e} [{s}]" for d, e, s in sorted_events]
        return SATResult("TimelineAnalysis", self.CATEGORY, findings, 0.8,
                         ["Events may be misdated or missing"], ["Identify inflection points in timeline"])


class NetworkMapping:
    CATEGORY = SATCategory.DIAGNOSTIC
    def map(self, nodes: List[str], edges: List[Tuple[str, str, str]]) -> SATResult:
        degree = {n: 0 for n in nodes}
        for s, t, _ in edges:
            degree[s] = degree.get(s, 0) + 1
            degree[t] = degree.get(t, 0) + 1
        hubs = sorted(degree.items(), key=lambda x: x[1], reverse=True)[:3]
        findings = [f"Network: {len(nodes)} nodes, {len(edges)} edges", f"Top hubs: {hubs}"]
        return SATResult("NetworkMapping", self.CATEGORY, findings, 0.75,
                         ["Hidden edges not captured"], ["Focus monitoring on hub nodes"])


class InfluenceMatrix:
    CATEGORY = SATCategory.DIAGNOSTIC
    def analyze(self, actors: List[str], influence_scores: Dict[Tuple[str, str], float]) -> SATResult:
        total_influence = {a: sum(v for (s, t), v in influence_scores.items() if s == a) for a in actors}
        ranked = sorted(total_influence.items(), key=lambda x: x[1], reverse=True)
        findings = [f"Influence Matrix ({len(actors)} actors):"] + [f"  {a}: outflow={s:.2f}" for a, s in ranked]
        return SATResult("InfluenceMatrix", self.CATEGORY, findings, 0.7,
                         ["Informal influence channels not captured"],
                         [f"Monitor high-influence actor: '{ranked[0][0]}'" if ranked else "Add more actors"])


class StrategicAssumptionsSurfacing:
    CATEGORY = SATCategory.DIAGNOSTIC
    def surface(self, strategy: str, domain: str, stakeholders: List[str]) -> SATResult:
        template_assumptions = [
            f"Stakeholders ({', '.join(stakeholders)}) will behave rationally.",
            "The operating environment is stable enough to execute the strategy.",
            "Resources allocated are sufficient.",
            "Intelligence on adversary intent is accurate.",
            f"Domain conditions ({domain}) will not fundamentally shift.",
        ]
        findings = [f"Strategy: '{strategy}'", "Surfaced assumptions:"] + [f"  {a}" for a in template_assumptions]
        return SATResult("StrategicAssumptionsSurfacing", self.CATEGORY, findings, 0.6,
                         template_assumptions, ["Test each assumption before committing to strategy"])


class OutsideInThinking:
    CATEGORY = SATCategory.IMAGINATIVE
    def analyze(self, focal_issue: str, external_trends: List[str]) -> SATResult:
        findings = [f"Outside-In view of: '{focal_issue}'"] + [f"  External trend: {t}" for t in external_trends]
        findings.append("How do these external forces reshape the focal issue?")
        return SATResult("OutsideInThinking", self.CATEGORY, findings, 0.65,
                         ["Trend selection may be biased toward familiar forces"],
                         ["Map each trend's impact on focal issue systematically"])


class WhatIfAnalysis:
    CATEGORY = SATCategory.IMAGINATIVE
    def analyze(self, baseline: str, what_ifs: List[Tuple[str, float]]) -> SATResult:
        findings = [f"Baseline: '{baseline}'", "What-If scenarios:"]
        for scenario, impact in sorted(what_ifs, key=lambda x: abs(x[1]), reverse=True):
            findings.append(f"  If '{scenario}': expected impact = {impact:+.2f}")
        return SATResult("WhatIfAnalysis", self.CATEGORY, findings, 0.6,
                         ["Interactions between what-ifs not modeled"],
                         ["Develop contingencies for highest-impact what-ifs"])


class RedCellAnalysis:
    CATEGORY = SATCategory.CONTRARIAN
    def analyze(self, target: str, adversary_profile: Dict[str, Any], adversary_objective: str) -> SATResult:
        findings = [
            f"Red Cell: Adversary targeting '{target}'",
            f"Adversary objective: '{adversary_objective}'",
            f"Adversary profile: {adversary_profile}",
            "From adversary perspective — most attractive attack vectors:",
            "  1. Exploit institutional blind spots",
            "  2. Exploit timing windows (transitions, distractions)",
            "  3. Exploit insider access or supply chain",
        ]
        return SATResult("RedCellAnalysis", self.CATEGORY, findings, 0.5,
                         ["Adversary capabilities may exceed assessed level"],
                         ["Harden against identified attack vectors; rotate procedures"])


class AlternativeFuturesAnalysis:
    CATEGORY = SATCategory.IMAGINATIVE
    def analyze(self, domain: str, key_uncertainties: List[str], time_horizon: str) -> SATResult:
        futures = [
            f"Future A (best case): All uncertainties resolve favorably",
            f"Future B (status quo): Trends continue unchanged",
            f"Future C (disruption): One major uncertainty resolves adversely",
            f"Future D (worst case): Multiple uncertainties compound negatively",
        ]
        findings = [f"Alternative Futures for '{domain}' over {time_horizon}:"] + futures
        findings += [f"Key uncertainty: {u}" for u in key_uncertainties[:3]]
        return SATResult("AlternativeFuturesAnalysis", self.CATEGORY, findings, 0.55,
                         key_uncertainties, ["Develop indicators for each future; monitor for bifurcations"])


class CrossImpactAnalysis:
    CATEGORY = SATCategory.DIAGNOSTIC
    def analyze(self, events: List[str], impact_matrix: Dict[Tuple[str, str], float]) -> SATResult:
        # Row sums = how much event i impacts others
        impact_out = {e: sum(abs(impact_matrix.get((e, other), 0)) for other in events if other != e) for e in events}
        ranked = sorted(impact_out.items(), key=lambda x: x[1], reverse=True)
        findings = ["Cross-Impact Matrix summary:"] + [f"  '{e}': total impact={s:.2f}" for e, s in ranked]
        return SATResult("CrossImpactAnalysis", self.CATEGORY, findings, 0.65,
                         ["Non-linear interactions not captured"],
                         [f"Monitor '{ranked[0][0]}' most closely — highest cross-impact"])


class SimpleScenarios:
    CATEGORY = SATCategory.IMAGINATIVE
    def build(self, issue: str, optimistic: str, pessimistic: str, baseline: str) -> SATResult:
        findings = [
            f"Issue: '{issue}'",
            f"[Optimistic] {optimistic}",
            f"[Baseline]   {baseline}",
            f"[Pessimistic]{pessimistic}",
        ]
        return SATResult("SimpleScenarios", self.CATEGORY, findings, 0.6,
                         ["Scenarios may not span full outcome space"],
                         ["Plan for baseline; hedge against pessimistic"])


class ConeOfPlausibility:
    CATEGORY = SATCategory.IMAGINATIVE
    def project(
        self,
        current_state: float,
        steps: int = 5,
        growth_rate: float = 0.0,
        uncertainty_growth: float = 0.1,
    ) -> SATResult:
        cone: List[Dict] = []
        center, half_width = current_state, 0.0
        for t in range(1, steps + 1):
            center     += growth_rate
            half_width += uncertainty_growth
            cone.append({"t": t, "center": center, "low": center - half_width, "high": center + half_width})
        findings = ["Cone of Plausibility projection:"] + [
            f"  t={c['t']}: [{c['low']:.2f}, {c['high']:.2f}] center={c['center']:.2f}" for c in cone
        ]
        return SATResult("ConeOfPlausibility", self.CATEGORY, findings, 0.5 - uncertainty_growth * steps * 0.1,
                         ["Model assumes linear uncertainty growth"],
                         ["Narrow cone by reducing key uncertainties"])


class QualityOfInformationCheck:
    CATEGORY = SATCategory.DIAGNOSTIC
    def check(
        self,
        sources: List[Dict],   # each: {name, reliability, objectivity, timeliness, completeness}
    ) -> SATResult:
        if not sources:
            return SATResult("QIC", self.CATEGORY, ["No sources provided"], 0.0, [], [])
        scores = []
        findings = ["Quality of Information Check:"]
        for s in sources:
            score = (s.get("reliability", 0.5) + s.get("objectivity", 0.5) +
                     s.get("timeliness", 0.5) + s.get("completeness", 0.5)) / 4
            scores.append(score)
            findings.append(f"  {s.get('name', '?')}: QIC={score:.2f}")
        overall = statistics.mean(scores)
        findings.append(f"Overall QIC: {overall:.2f} ({'ADEQUATE' if overall >= 0.6 else 'INADEQUATE'})")
        return SATResult("QIC", self.CATEGORY, findings, overall,
                         [f"Low QIC source: {sources[i].get('name', '?')}" for i, s in enumerate(scores) if s < 0.5],
                         ["Seek higher-quality sources for low-QIC items" if overall < 0.6 else "Source quality acceptable"])


class StructuredBrainstorming:
    CATEGORY = SATCategory.IMAGINATIVE
    def run(self, prompt: str, participant_ideas: List[str]) -> SATResult:
        findings = [f"Structured Brainstorm: '{prompt}'",
                    f"{len(participant_ideas)} ideas generated:"] + [f"  {i}" for i in participant_ideas]
        return SATResult("StructuredBrainstorming", self.CATEGORY, findings, 0.5,
                         ["Groupthink may have suppressed outliers"],
                         ["Cluster ideas; assign owner for each cluster"])


# ---------------------------------------------------------------------------
# SAT Master Orchestrator
# ---------------------------------------------------------------------------

# Technique registry
SAT_REGISTRY: Dict[str, Any] = {
    "ACH":          ACH(),
    "RedTeam":      RedTeam(),
    "KAC":          KAC(),
    "DevilsAdvocacy": DevilsAdvocacy(),
    "Delphi":       Delphi(),
    "StructuredBrainstorming": StructuredBrainstorming(),
    "Premortem":    Premortem(),
    "LinchpinAnalysis": LinchpinAnalysis(),
    "HILP":         HILP(),
    "IndicatorsAnalysis": IndicatorsAnalysis(),
    "ScenarioPlanning":  ScenarioPlanning(),
    "ForceFieldAnalysis": ForceFieldAnalysis(),
    "MindMapping":  MindMapping(),
    "CausalFlowDiagram": CausalFlowDiagram(),
    "TimelineAnalysis":  TimelineAnalysis(),
    "NetworkMapping": NetworkMapping(),
    "InfluenceMatrix": InfluenceMatrix(),
    "StrategicAssumptionsSurfacing": StrategicAssumptionsSurfacing(),
    "OutsideInThinking": OutsideInThinking(),
    "WhatIfAnalysis": WhatIfAnalysis(),
    "RedCellAnalysis": RedCellAnalysis(),
    "AlternativeFuturesAnalysis": AlternativeFuturesAnalysis(),
    "CrossImpactAnalysis": CrossImpactAnalysis(),
    "SimpleScenarios": SimpleScenarios(),
    "ConeOfPlausibility": ConeOfPlausibility(),
    "QIC": QualityOfInformationCheck(),
}

assert len(SAT_REGISTRY) == 26, f"Expected 26 SATs, got {len(SAT_REGISTRY)}"


class SATOrchestrator:
    """
    Stack AC SAT stage — provides access to all 26 IC analytic techniques.
    Recommends technique selection based on analytical problem type.
    """

    PROBLEM_TECHNIQUE_MAP: Dict[str, List[str]] = {
        "hypothesis_testing":  ["ACH", "IndicatorsAnalysis", "KAC"],
        "alternative_views":   ["RedTeam", "DevilsAdvocacy", "RedCellAnalysis"],
        "assumption_audit":    ["KAC", "LinchpinAnalysis", "StrategicAssumptionsSurfacing"],
        "future_planning":     ["ScenarioPlanning", "AlternativeFuturesAnalysis", "ConeOfPlausibility", "SimpleScenarios"],
        "risk_analysis":       ["Premortem", "HILP", "WhatIfAnalysis", "ForceFieldAnalysis"],
        "network_analysis":    ["NetworkMapping", "InfluenceMatrix", "CrossImpactAnalysis"],
        "source_quality":      ["QIC", "IndicatorsAnalysis"],
        "brainstorm":          ["StructuredBrainstorming", "MindMapping", "OutsideInThinking"],
        "causal_analysis":     ["CausalFlowDiagram", "CrossImpactAnalysis", "TimelineAnalysis"],
        "consensus_building":  ["Delphi", "ForceFieldAnalysis"],
    }

    def recommend_techniques(self, problem_type: str) -> List[str]:
        return self.PROBLEM_TECHNIQUE_MAP.get(problem_type, list(SAT_REGISTRY.keys())[:3])

    def get_technique(self, name: str) -> Any:
        tech = SAT_REGISTRY.get(name)
        if tech is None:
            raise ValueError(f"Unknown SAT technique: {name!r}. Available: {list(SAT_REGISTRY)}")
        return tech

    @property
    def technique_names(self) -> List[str]:
        return list(SAT_REGISTRY.keys())

    @property
    def technique_count(self) -> int:
        return len(SAT_REGISTRY)


def create_sat_orchestrator() -> SATOrchestrator:
    return SATOrchestrator()
