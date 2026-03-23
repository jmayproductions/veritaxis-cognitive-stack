"""
CDES — Civilizational Dynamics & Evolution System
==================================================

Purpose
-------
Long-term civilizational modeling and trajectory forecasting. Answers:
  - How do entire societies evolve over time?
  - What forces drive large-scale change?
  - Where is this civilization going, and why?

Core Analyses
-------------
CSM  — Civilizational State Model          (6-dimension snapshot at point in time)
CTV  — Civilizational Trajectory Vector    (velocity + direction per dimension)
IAI  — Instability Accumulation Index      (pressure build-up across system)
FLE  — Feedback Loop Engine                (reinforcing / balancing / oscillating loops)
CPD  — Cultural Phase Detection            (Expansion / Stability / Fragmentation / Crisis / Transformation)
NEE  — Narrative Evolution Engine          (how dominant beliefs shift over time)
Forecasting — Probabilistic scenario generation (baseline / crisis / stabilization / transformation)

Agent Swarm
-----------
StateAgent              → builds current CSM snapshot
TrajectoryAgent         → computes CTV velocity per dimension
InstabilityAgent        → tracks IAI pressure signals
FeedbackAgent           → maps FLE loops and system stability
CultureAgent            → detects CPD phase and transition risk
NarrativeEvolutionAgent → tracks NEE narrative trends
ForecastAgent           → generates probabilistic future scenarios

Stack Integration
-----------------
This is the temporal lens that integrates:
  RCCES   — convergence paths (short-term)
  CIVWS   — validated crowd signal (real-time)
  RFPWS   — fractured realities (current)
  CMES    — narrative instability (concurrent)
  DCDS    — economic stress (present)
  IPMSIS  — institutional trust (now)
  
CDES adds TIME + SCALE:
  - What's the 6-month / 12-month / 24-month trajectory?
  - How do feedback loops amplify or stabilize change?
  - What historical patterns match current state?
  - What phase transitions are coming?

Hard Design Principles
----------------------
1. Pure modeling — no intervention recommendations
2. Uncertainty explicit in all forecasts
3. Historical analogs for pattern matching
4. Full provenance on all trajectory calculations
5. Separation of observation from interpretation

Quick Start
-----------
    from layer_2_intelligence.cdes import CDESSystem

    system = CDESSystem.load()
    report = system.report()

    # Current state
    print(report.current_state.aggregate_health)  # e.g. 51.7
    print(report.current_state.phase.value)       # "Fragmentation"

    # Trajectories
    for dim, tv in report.trajectories.items():
        print(f"{dim}: {tv.velocity:.2f} pts/month ({tv.direction.value})")

    # Instability
    print(report.iai.composite)                   # e.g. 69.7
    print(report.iai.level.value)                 # "High"

    # Feedback loops
    print(report.feedback_analysis.system_stability)  # e.g. 32.4

    # Phase
    print(report.phase_analysis.transition_risk)  # e.g. 68.2

    # Forecasts
    for scenario in report.forecast_scenarios:
        print(f"{scenario.label}: {scenario.probability:.0%}")

    # Historical match
    if report.historical_match:
        print(f"Closest analog: {report.historical_match.label}")

    # Per-agent results
    agents = system.run_agents()
    for result in agents:
        print(result["agent"], result)
"""
from __future__ import annotations
from typing import Any, Dict, List

from .models import (
    CDESRegistry,
    CivilizationalStateSnapshot,
    TrajectoryVector,
    InstabilitySignal,
    FeedbackLoop,
    NarrativeEvolutionRecord,
    HistoricalAnalog,
    InstabilityAccumulationIndex,
    FeedbackLoopAnalysis,
    CulturalPhaseAnalysis,
    ForecastScenario,
    CDESReport,
    CivilizationalDimension,
    CulturalPhase,
    TrajectoryDirection,
    InstabilityLevel,
    FeedbackLoopType,
)
from .data_loader import populate_cdes_registry
from .scoring_engine import CDESEngine
from .agents import build_agents, run_all_agents


class CDESSystem:
    """
    Civilizational Dynamics & Evolution System — public facade.

    Use CDESSystem.load() to instantiate with baseline temporal data.
    Pass a pre-populated CDESRegistry for custom scenarios.
    """

    def __init__(self, registry: CDESRegistry, engine: CDESEngine) -> None:
        self.registry = registry
        self.engine = engine

    @classmethod
    def load(cls) -> "CDESSystem":
        """Load with baseline temporal data from CDES data loader."""
        r = CDESRegistry()
        populate_cdes_registry(r)
        e = CDESEngine(r)
        return cls(r, e)

    # ── Full report ───────────────────────────────────────────────────────────

    def report(self) -> CDESReport:
        """Generate a complete CDESReport with all analyses."""
        return self.engine.generate_report()

    # ── Individual analysis accessors ─────────────────────────────────────────

    def current_state(self) -> CivilizationalStateSnapshot:
        return self.engine.current_state()

    def trajectories(self) -> Dict[str, TrajectoryVector]:
        return dict(self.engine.registry.trajectories)

    def iai(self) -> InstabilityAccumulationIndex:
        return self.engine.compute_iai()

    def feedback_analysis(self) -> FeedbackLoopAnalysis:
        return self.engine.compute_feedback_analysis()

    def phase_analysis(self) -> CulturalPhaseAnalysis:
        return self.engine.compute_phase_analysis()

    def forecast_scenarios(self) -> List[ForecastScenario]:
        return self.engine.generate_forecast_scenarios()

    def historical_match(self) -> HistoricalAnalog:
        return self.engine.find_historical_match()

    # ── Agent access ──────────────────────────────────────────────────────────

    def agents(self) -> Dict[str, Any]:
        """Return a dict of instantiated agents keyed by name."""
        return build_agents(self.engine)

    def run_agents(self) -> List[Dict[str, Any]]:
        """Run all 7 agents in sequence and return their result dicts."""
        return run_all_agents(self.engine)

    # ── Registry convenience ──────────────────────────────────────────────────

    def snapshots(self) -> List[CivilizationalStateSnapshot]:
        return self.registry.snapshots

    def instability_signals(self) -> Dict[str, InstabilitySignal]:
        return self.registry.instability_signals

    def feedback_loops(self) -> Dict[str, FeedbackLoop]:
        return self.registry.feedback_loops

    def narrative_records(self) -> Dict[str, NarrativeEvolutionRecord]:
        return self.registry.narrative_records

    def historical_analogs(self) -> Dict[str, HistoricalAnalog]:
        return self.registry.historical_analogs


__all__ = [
    # Facade
    "CDESSystem",
    # Engine
    "CDESEngine",
    # Registry
    "CDESRegistry",
    # Report
    "CDESReport",
    # Record types
    "CivilizationalStateSnapshot",
    "TrajectoryVector",
    "InstabilitySignal",
    "FeedbackLoop",
    "NarrativeEvolutionRecord",
    "HistoricalAnalog",
    # Computed scores
    "InstabilityAccumulationIndex",
    "FeedbackLoopAnalysis",
    "CulturalPhaseAnalysis",
    "ForecastScenario",
    # Enums
    "CivilizationalDimension",
    "CulturalPhase",
    "TrajectoryDirection",
    "InstabilityLevel",
    "FeedbackLoopType",
]
