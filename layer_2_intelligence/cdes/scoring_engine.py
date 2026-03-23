"""CDES scoring engine — computes IAI, FLE, CPD, forecasts, and assembles CDESReport."""
from __future__ import annotations
from dataclasses import dataclass
from statistics import mean
from typing import Dict, List, Optional

from .models import (
    CDESRegistry,
    CivilizationalStateSnapshot,
    TrajectoryVector,
    InstabilityAccumulationIndex,
    FeedbackLoopAnalysis,
    CulturalPhaseAnalysis,
    ForecastScenario,
    HistoricalAnalog,
    CDESReport,
    CulturalPhase,
    FeedbackLoopType,
    _instability_level,
    _cultural_phase,
)


@dataclass
class CDESEngine:
    registry: CDESRegistry

    # ── Current state accessor ────────────────────────────────────────────────

    def current_state(self) -> CivilizationalStateSnapshot:
        """Return the most recent state snapshot."""
        if not self.registry.snapshots:
            raise ValueError("No state snapshots in registry")
        return max(self.registry.snapshots, key=lambda s: s.timestamp)

    # ── IAI — Instability Accumulation Index ──────────────────────────────────

    def compute_iai(self) -> InstabilityAccumulationIndex:
        """Aggregate all instability signals into composite IAI."""
        signals = list(self.registry.instability_signals.values())
        if not signals:
            return InstabilityAccumulationIndex(
                composite=0.0,
                level=_instability_level(0.0),
                signal_count=0,
                top_pressures=[],
                dissipation_rate=0.0,
            )

        # Weight by severity and trend
        weighted_sum = sum(
            sig.severity * (1.2 if sig.trend == "increasing" else 1.0)
            for sig in signals
        )
        composite = round(weighted_sum / len(signals), 1)

        top = sorted(signals, key=lambda s: s.severity, reverse=True)[:3]

        # Compute natural dissipation rate from half-lives
        avg_half_life = mean(sig.half_life for sig in signals)
        dissipation_rate = round(1.0 / (avg_half_life / 30.0), 3)  # per month

        return InstabilityAccumulationIndex(
            composite=composite,
            level=_instability_level(composite),
            signal_count=len(signals),
            top_pressures=[s.label for s in top],
            dissipation_rate=dissipation_rate,
        )

    # ── FLE — Feedback Loop Engine ────────────────────────────────────────────

    def compute_feedback_analysis(self) -> FeedbackLoopAnalysis:
        """Analyze all feedback loops and compute system stability."""
        loops = list(self.registry.feedback_loops.values())
        if not loops:
            return FeedbackLoopAnalysis(
                loop_count=0,
                reinforcing_count=0,
                balancing_count=0,
                oscillating_count=0,
                dominant_loops=[],
                system_stability=50.0,
            )

        reinforcing = [l for l in loops if l.loop_type == FeedbackLoopType.REINFORCING]
        balancing = [l for l in loops if l.loop_type == FeedbackLoopType.BALANCING]
        oscillating = [l for l in loops if l.loop_type == FeedbackLoopType.OSCILLATING]

        # System stability inversely proportional to reinforcing loop strength
        reinforcing_strength = sum(l.strength for l in reinforcing)
        balancing_strength = sum(l.strength for l in balancing)
        stability = max(0.0, min(100.0, 50 + (balancing_strength * 30) - (reinforcing_strength * 20)))

        top = sorted(loops, key=lambda l: l.strength, reverse=True)[:3]

        return FeedbackLoopAnalysis(
            loop_count=len(loops),
            reinforcing_count=len(reinforcing),
            balancing_count=len(balancing),
            oscillating_count=len(oscillating),
            dominant_loops=[l.label for l in top],
            system_stability=round(stability, 1),
        )

    # ── CPD — Cultural Phase Detection ────────────────────────────────────────

    def compute_phase_analysis(self) -> CulturalPhaseAnalysis:
        """Detect current cultural phase and transition risk."""
        state = self.current_state()
        iai = self.compute_iai()

        current_phase = state.phase

        # Infer phase duration from snapshots
        snapshots = sorted(self.registry.snapshots, key=lambda s: s.timestamp)
        phase_start_idx = len(snapshots) - 1
        for i in range(len(snapshots) - 1, -1, -1):
            if snapshots[i].phase != current_phase:
                phase_start_idx = i + 1
                break
        phase_duration_days = (len(snapshots) - phase_start_idx) * 30  # assume monthly snapshots

        # Phase stability: inverse of trajectory volatility + instability
        avg_velocity = mean(abs(tv.velocity) for tv in self.registry.trajectories.values())
        phase_stability = max(0.0, min(1.0, 1.0 - (avg_velocity / 10.0) - (iai.composite / 200.0)))

        # Transition risk
        transition_risk = round((1.0 - phase_stability) * 100, 1)

        # Likely next phase (simplified heuristic)
        if current_phase == CulturalPhase.STABILITY and iai.composite > 50:
            likely_next = CulturalPhase.FRAGMENTATION
        elif current_phase == CulturalPhase.FRAGMENTATION and iai.composite > 70:
            likely_next = CulturalPhase.CRISIS
        elif current_phase == CulturalPhase.CRISIS:
            likely_next = CulturalPhase.TRANSFORMATION
        elif current_phase == CulturalPhase.TRANSFORMATION and iai.composite < 40:
            likely_next = CulturalPhase.STABILITY
        else:
            likely_next = None

        return CulturalPhaseAnalysis(
            current_phase=current_phase,
            phase_duration_days=phase_duration_days,
            phase_stability=round(phase_stability, 2),
            transition_risk=transition_risk,
            likely_next_phase=likely_next,
        )

    # ── Forecast scenarios ────────────────────────────────────────────────────

    def generate_forecast_scenarios(self) -> List[ForecastScenario]:
        """Generate probabilistic forecast scenarios based on trajectories + loops."""
        state = self.current_state()
        trajectories = self.registry.trajectories

        scenarios: List[ForecastScenario] = []

        # Baseline scenario: continue current trajectories
        baseline_predicted = {
            dim: state.dimension_scores[dim] + (trajectories[dim].velocity * 6)  # 6 months
            for dim in state.dimension_scores
        }
        scenarios.append(ForecastScenario(
            scenario_id="FORECAST-001",
            label="Baseline (trajectory continuation)",
            probability=0.45,
            time_horizon="6 months",
            predicted_state={k: round(max(0, min(100, v)), 1) for k, v in baseline_predicted.items()},
            key_drivers=["Current momentum", "No major shocks"],
            confidence_band=8.0,
        ))

        # Crisis scenario: reinforcing loops accelerate decline
        crisis_predicted = {
            dim: baseline_predicted[dim] - 12 if trajectories[dim].velocity < 0 else baseline_predicted[dim]
            for dim in baseline_predicted
        }
        scenarios.append(ForecastScenario(
            scenario_id="FORECAST-002",
            label="Crisis acceleration (feedback loops)",
            probability=0.28,
            time_horizon="6 months",
            predicted_state={k: round(max(0, min(100, v)), 1) for k, v in crisis_predicted.items()},
            key_drivers=["Reinforcing loops LOOP-001, LOOP-002", "Instability cascade"],
            confidence_band=14.0,
        ))

        # Stabilization scenario: intervention or exogenous shock
        stabilization_predicted = {
            dim: baseline_predicted[dim] + 5
            for dim in baseline_predicted
        }
        scenarios.append(ForecastScenario(
            scenario_id="FORECAST-003",
            label="Stabilization (intervention or shock)",
            probability=0.18,
            time_horizon="6 months",
            predicted_state={k: round(max(0, min(100, v)), 1) for k, v in stabilization_predicted.items()},
            key_drivers=["Policy intervention", "External economic relief", "Narrative shift"],
            confidence_band=12.0,
        ))

        # Transformation scenario: phase shift
        transformation_predicted = {
            dim: 50.0  # radical reconfiguration resets to neutral
            for dim in baseline_predicted
        }
        scenarios.append(ForecastScenario(
            scenario_id="FORECAST-004",
            label="Transformation (phase shift)",
            probability=0.09,
            time_horizon="12 months",
            predicted_state=transformation_predicted,
            key_drivers=["System collapse and reconstitution", "Major institutional reform"],
            confidence_band=22.0,
        ))

        return scenarios

    # ── Historical matching ───────────────────────────────────────────────────

    def find_historical_match(self) -> Optional[HistoricalAnalog]:
        """Find closest historical analog by state signature similarity."""
        state = self.current_state()
        analogs = list(self.registry.historical_analogs.values())
        if not analogs:
            return None

        def similarity(analog: HistoricalAnalog) -> float:
            """Compute L2 distance between current state and analog."""
            common_dims = set(state.dimension_scores.keys()) & set(analog.state_signature.keys())
            if not common_dims:
                return float('inf')
            squared_diffs = [
                (state.dimension_scores[dim] - analog.state_signature[dim]) ** 2
                for dim in common_dims
            ]
            return sum(squared_diffs) ** 0.5

        best_match = min(analogs, key=similarity)
        return best_match

    # ── Full report ────────────────────────────────────────────────────────────

    def generate_report(self) -> CDESReport:
        """Assemble a complete CDESReport from all computed analyses."""
        state = self.current_state()
        trajectories = dict(self.registry.trajectories)
        iai = self.compute_iai()
        feedback = self.compute_feedback_analysis()
        phase = self.compute_phase_analysis()
        narratives = list(self.registry.narrative_records.values())
        forecasts = self.generate_forecast_scenarios()
        historical = self.find_historical_match()

        return CDESReport(
            current_state=state,
            trajectories=trajectories,
            iai=iai,
            feedback_analysis=feedback,
            phase_analysis=phase,
            narrative_trends=narratives,
            forecast_scenarios=forecasts,
            historical_match=historical,
            provenance="CDES v1.0 | Long-term civilizational modeling | RCCES + CIVWS + RFPWS + DCDS integration",
        )

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_dimensions_by_trajectory(self) -> List[tuple]:
        """Rank dimensions by velocity (most declining first)."""
        return sorted(
            ((dim, tv.velocity) for dim, tv in self.registry.trajectories.items()),
            key=lambda x: x[1],
        )

    def rank_instability_signals(self) -> List[tuple]:
        """Rank instability signals by severity."""
        return sorted(
            ((sid, sig.severity) for sid, sig in self.registry.instability_signals.items()),
            key=lambda x: x[1],
            reverse=True,
        )

    def strongest_feedback_loops(self) -> List[tuple]:
        """Return feedback loops ranked by strength."""
        return sorted(
            ((lid, loop.strength) for lid, loop in self.registry.feedback_loops.items()),
            key=lambda x: x[1],
            reverse=True,
        )
