"""
SEIS — Self-Evolving Intelligence System
Scoring Engine

Implements all 8 SEIS computational components:

  PEE   Performance Evaluation Engine    → system-wide scoring
  FIS   Feedback Ingestion System        → real-world outcome tracking
  ALE   Adaptive Learning Engine         → weight/parameter adjustment
  SOE   Strategy Optimization Engine     → structural improvements
  MMTS  Model Mutation & Testing System  → variant creation & testing
  VSL   Validation & Safety Layer        → safety gating
  UDE   Upgrade Deployment Engine        → shipping validated improvements
  SES   System Evolution Score           → long-term growth tracking
"""

from typing import Dict, List, Tuple
from .models import (
    SEISRegistry, SEISReport, SystemMetrics, FeedbackSignal, LearningAdjustment,
    StrategyOptimization, ModelMutation, ValidationResult, UpgradeRecord,
    EvolutionScore, PerformanceTier, FeedbackType, ValidationStatus, UpgradeStatus,
    EvolutionCycleStatus, MutationType,
)


class SEISEngine:
    """
    Core computation engine for the Self-Evolving Intelligence System.

    Each method corresponds to one SEIS component (PEE/FIS/ALE/SOE/MMTS/VSL/UDE/SES).
    Call generate_report() for the full consolidated output.
    """

    def __init__(self, registry: SEISRegistry):
        self.registry = registry

    # ── PEE — Performance Evaluation Engine ──────────────────────────────────

    def evaluate_performance(self) -> SystemMetrics:
        """
        Score all stack components and return current SystemMetrics.

        Pulls from registry.current_metrics (seeded by data_loader).
        Recomputes tier from overall_score.
        """
        m = self.registry.current_metrics
        if m is None:
            raise RuntimeError("No system metrics in registry. Run data_loader first.")

        # Recompute composite from component scores to ensure consistency
        scores = m.component_scores
        if scores:
            weighted = (
                scores.get("mrss_prediction", m.mrss_prediction_accuracy) * 0.30
                + scores.get("truth_accuracy", m.truth_accuracy) * 0.20
                + scores.get("detection", m.detection_accuracy) * 0.20
                + scores.get("crowd_alignment", m.crowd_alignment) * 0.15
                + scores.get("data_completeness", m.data_completeness) * 0.10
                + scores.get("agent_coherence", m.agent_coherence) * 0.05
            )
            m.overall_score = round(weighted, 4)

        m.performance_tier = self._score_to_tier(m.overall_score)
        return m

    def _score_to_tier(self, score: float) -> PerformanceTier:
        if score >= 0.90:
            return PerformanceTier.EXCELLENT
        if score >= 0.75:
            return PerformanceTier.GOOD
        if score >= 0.55:
            return PerformanceTier.FAIR
        if score >= 0.35:
            return PerformanceTier.POOR
        return PerformanceTier.CRITICAL

    def identify_bottlenecks(self) -> List[Tuple[str, float]]:
        """Return components ranked by how far below target they are."""
        m = self.registry.current_metrics
        if m is None:
            return []
        target = 0.80
        gaps = [
            (name, round(target - score, 3))
            for name, score in m.component_scores.items()
            if score < target
        ]
        return sorted(gaps, key=lambda x: x[1], reverse=True)

    # ── FIS — Feedback Ingestion System ──────────────────────────────────────

    def ingest_feedback(self) -> Dict[str, List[FeedbackSignal]]:
        """
        Categorize feedback signals into confirmed / pending / refuted.

        Returns dict with keys: 'confirmed', 'pending', 'refuted'
        """
        signals = list(self.registry.feedback_signals.values())
        confirmed = [s for s in signals if s.confirmed is True]
        pending = [s for s in signals if s.confirmed is None]
        refuted = [s for s in signals if s.confirmed is False]
        return {
            "confirmed": sorted(confirmed, key=lambda s: s.impact_score, reverse=True),
            "pending": sorted(pending, key=lambda s: s.impact_score, reverse=True),
            "refuted": sorted(refuted, key=lambda s: s.impact_score, reverse=True),
        }

    def compute_confirmation_rate(self) -> float:
        """Return fraction of resolved signals that were confirmed."""
        signals = list(self.registry.feedback_signals.values())
        resolved = [s for s in signals if s.confirmed is not None]
        if not resolved:
            return 0.0
        confirmed = sum(1 for s in resolved if s.confirmed is True)
        return round(confirmed / len(resolved), 3)

    def compute_feedback_pressure(self) -> float:
        """
        Weighted pressure from all signals.

        High-impact confirmed signals → highest pressure.
        Pending signals → partial pressure.
        Refuted → negative pressure (system was wrong).
        """
        total, weight_sum = 0.0, 0.0
        for s in self.registry.feedback_signals.values():
            w = s.impact_score / 100.0
            if s.confirmed is True:
                total += w * s.confidence
            elif s.confirmed is None:
                total += w * s.confidence * 0.5
            else:
                total -= w * (1 - s.confidence)
            weight_sum += w
        if weight_sum == 0:
            return 0.0
        return round((total / weight_sum) * 100, 1)

    # ── ALE — Adaptive Learning Engine ───────────────────────────────────────

    def generate_adjustments(self) -> List[LearningAdjustment]:
        """Return all learning adjustments, sorted by expected improvement."""
        adjustments = list(self.registry.learning_adjustments.values())
        return sorted(adjustments, key=lambda a: a.expected_improvement, reverse=True)

    def bayesian_weight_update(
        self,
        prior: float,
        confirmation_rate: float,
        impact: float,
    ) -> float:
        """
        Bayesian weight update given new evidence.

        Uses simplified likelihood ratio update:
            posterior = prior × (1 + lr × impact)
        where lr is derived from confirmation rate vs 0.5 base.
        """
        lr = (confirmation_rate - 0.5) * 2.0    # -1.0 to +1.0
        adjustment = 1.0 + (lr * impact * 0.2)  # max ±20% shift
        return round(min(1.0, max(0.0, prior * adjustment)), 4)

    def compute_expected_total_improvement(self) -> float:
        """Sum expected improvement across applied/pending adjustments."""
        return round(
            sum(
                a.expected_improvement
                for a in self.registry.learning_adjustments.values()
                if a.status in ("applied", "pending")
            ),
            2,
        )

    # ── SOE — Strategy Optimization Engine ───────────────────────────────────

    def rank_strategy_optimizations(self) -> List[StrategyOptimization]:
        """Return proposed optimizations ranked by efficiency gain."""
        return sorted(
            self.registry.strategy_optimizations.values(),
            key=lambda o: o.efficiency_gain,
            reverse=True,
        )

    def compute_optimization_potential(self) -> float:
        """Total efficiency gain if all proposed optimizations are deployed."""
        return round(
            sum(
                o.efficiency_gain
                for o in self.registry.strategy_optimizations.values()
                if o.status == "proposed"
            ),
            1,
        )

    # ── MMTS — Model Mutation & Testing System ────────────────────────────────

    def rank_mutations(self) -> List[ModelMutation]:
        """Return mutations ranked by improvement_pct (winners first)."""
        return sorted(
            self.registry.model_mutations.values(),
            key=lambda m: m.improvement_pct,
            reverse=True,
        )

    def get_passing_mutations(self) -> List[ModelMutation]:
        """Return mutations that passed validation."""
        return [
            m for m in self.registry.model_mutations.values()
            if m.validation_status == ValidationStatus.PASS
        ]

    def get_failing_mutations(self) -> List[ModelMutation]:
        """Return mutations that failed validation."""
        return [
            m for m in self.registry.model_mutations.values()
            if m.validation_status == ValidationStatus.FAIL
        ]

    def compute_mutation_hit_rate(self) -> float:
        """Fraction of tested mutations that produced improvements."""
        total = len(self.registry.model_mutations)
        if total == 0:
            return 0.0
        passing = len(self.get_passing_mutations())
        return round(passing / total, 3)

    def compute_avg_improvement(self) -> float:
        """Average improvement across passing mutations only."""
        passing = self.get_passing_mutations()
        if not passing:
            return 0.0
        return round(sum(m.improvement_pct for m in passing) / len(passing), 2)

    # ── VSL — Validation & Safety Layer ──────────────────────────────────────

    def get_validated_results(self) -> List[ValidationResult]:
        """Return all validation results that passed."""
        return [
            v for v in self.registry.validation_results.values()
            if v.passed
        ]

    def get_rejected_results(self) -> List[ValidationResult]:
        """Return all validation results that failed."""
        return [
            v for v in self.registry.validation_results.values()
            if not v.passed
        ]

    def is_drift_detected(self) -> bool:
        """True if any validation flagged model drift."""
        return any(
            v.drift_detected
            for v in self.registry.validation_results.values()
        )

    def compute_safety_score(self) -> float:
        """
        Safety score (0–100). Penalized by:
        - Drift detections (−20 each)
        - Failed truth checks on passing mutations (−15 each)
        - Low mutation hit rate (if < 50%)
        """
        score = 100.0
        for v in self.registry.validation_results.values():
            if v.drift_detected:
                score -= 20.0
            if v.passed and not v.truth_check_passed:
                score -= 15.0
        if self.compute_mutation_hit_rate() < 0.50:
            score -= 10.0
        return max(0.0, round(score, 1))

    # ── UDE — Upgrade Deployment Engine ──────────────────────────────────────

    def get_deployed_upgrades(self) -> List[UpgradeRecord]:
        """Return deployed upgrades sorted newest first."""
        deployed = [
            u for u in self.registry.upgrade_records.values()
            if u.status == UpgradeStatus.DEPLOYED
        ]
        return sorted(deployed, key=lambda u: u.deployed_at, reverse=True)

    def compute_cumulative_performance_gain(self) -> float:
        """Total performance gain from all deployed upgrades."""
        return round(
            sum(
                u.performance_delta
                for u in self.registry.upgrade_records.values()
                if u.status == UpgradeStatus.DEPLOYED
            ),
            2,
        )

    def get_current_version(self) -> str:
        """Return version string of the most recent deployed upgrade."""
        deployed = self.get_deployed_upgrades()
        if not deployed:
            return "v1.0"
        return deployed[0].version

    # ── SES — System Evolution Score ─────────────────────────────────────────

    def compute_evolution_score(self) -> EvolutionScore:
        """Return current evolution score from registry."""
        ses = self.registry.current_evolution_score
        if ses is None:
            raise RuntimeError("No evolution score in registry.")

        # Recompute trend from cycle deltas
        recent_deltas = [c.ses_delta for c in self.registry.evolution_cycles[-3:] if c.ses_delta > 0]
        if len(recent_deltas) >= 2:
            if recent_deltas[-1] > recent_deltas[0]:
                ses.trend = "Improving"
            elif recent_deltas[-1] < recent_deltas[0] * 0.5:
                ses.trend = "Slowing"
            else:
                ses.trend = "Stable"
        elif ses.delta > 0:
            ses.trend = "Improving"
        else:
            ses.trend = "Declining"

        # Recompute compounding rate
        completed = [c for c in self.registry.evolution_cycles if c.ses_delta > 0]
        if completed:
            ses.compounding_rate = round(
                sum(c.ses_delta for c in completed) / len(completed), 2
            )

        return ses

    def compute_adaptation_velocity(self) -> float:
        """SES points gained per completed cycle."""
        completed = [
            c for c in self.registry.evolution_cycles
            if c.status == EvolutionCycleStatus.COMPLETE
        ]
        if not completed:
            return 0.0
        total_delta = sum(c.ses_delta for c in completed)
        return round(total_delta / len(completed), 2)

    # ── Report Generation ─────────────────────────────────────────────────────

    def generate_report(self) -> SEISReport:
        """Assemble the full SEIS report from all component engines."""
        from .models import EvolutionCycleStatus

        # PEE
        metrics = self.evaluate_performance()

        # FIS
        feedback = self.ingest_feedback()

        # ALE
        adjustments = self.generate_adjustments()
        pending_adj = [a for a in adjustments if a.status == "pending"]

        # MMTS
        all_mutations = self.rank_mutations()
        recent_mutations = all_mutations[:4]

        # UDE
        deployed = self.get_deployed_upgrades()

        # SES
        ses = self.compute_evolution_score()
        cycles_done = len([
            c for c in self.registry.evolution_cycles
            if c.status == EvolutionCycleStatus.COMPLETE
        ])

        # Bottlenecks → recommendations
        bottlenecks = self.identify_bottlenecks()
        recommendations = [
            f"Improve {comp}: {gap*100:.0f}pp below target"
            for comp, gap in bottlenecks[:3]
        ]

        # Add strategy optimizations to recommendations
        for opt in self.rank_strategy_optimizations()[:2]:
            recommendations.append(
                f"{opt.description} (+{opt.efficiency_gain:.1f}% efficiency)"
            )

        # System health assessment
        safety = self.compute_safety_score()
        gain = self.compute_cumulative_performance_gain()
        tier = metrics.performance_tier.value.upper()
        health = (
            f"{tier} — {gain:.1f}% cumulative improvement deployed | "
            f"Safety: {safety:.0f}/100 | "
            f"SES: {ses.current_ses:.1f} (+{ses.delta:.1f} from baseline)"
        )

        # Next focus
        if bottlenecks:
            next_focus = f"Target: {bottlenecks[0][0]} ({bottlenecks[0][1]*100:.0f}pp gap)"
        else:
            next_focus = "Maintain gains. Expand MRSS MC depth."

        return SEISReport(
            current_metrics=metrics,
            performance_tier=metrics.performance_tier,
            confirmed_signals=feedback["confirmed"],
            pending_signals=feedback["pending"],
            refuted_signals=feedback["refuted"],
            pending_adjustments=pending_adj,
            recent_mutations=recent_mutations,
            deployed_upgrades=deployed,
            evolution_score=ses,
            cycles_completed=cycles_done,
            system_health_assessment=health,
            top_recommendations=recommendations,
            adaptation_velocity=self.compute_adaptation_velocity(),
            next_evolution_focus=next_focus,
        )
