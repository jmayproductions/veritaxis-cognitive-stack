"""CDES — Civilizational Dynamics & Evolution System
Models: temporal state tracking, trajectory vectors, instability accumulation, feedback loops, phase detection.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ── Dimensions & Phases ───────────────────────────────────────────────────────

class CivilizationalDimension(Enum):
    ECONOMIC_STABILITY   = "Economic Stability"
    INSTITUTIONAL_TRUST  = "Institutional Trust"
    NARRATIVE_COHESION   = "Narrative Cohesion"
    TECHNOLOGICAL_STATE  = "Technological State"
    CULTURAL_IDENTITY    = "Cultural Identity"
    POWER_DISTRIBUTION   = "Power Distribution"


class CulturalPhase(Enum):
    EXPANSION       = "Expansion"
    STABILITY       = "Stability"
    FRAGMENTATION   = "Fragmentation"
    CRISIS          = "Crisis"
    TRANSFORMATION  = "Transformation"


class TrajectoryDirection(Enum):
    STABLE    = "Stable"
    RISING    = "Rising"
    DECLINING = "Declining"
    VOLATILE  = "Volatile"


class InstabilityLevel(Enum):
    LOW      = "Low"
    MODERATE = "Moderate"
    HIGH     = "High"
    CRITICAL = "Critical"


class FeedbackLoopType(Enum):
    REINFORCING = "Reinforcing"  # amplifies change
    BALANCING   = "Balancing"    # stabilizes system
    OSCILLATING = "Oscillating"  # creates cycles


# ── Level helpers ─────────────────────────────────────────────────────────────

def _trajectory_direction(velocity: float) -> TrajectoryDirection:
    """Classify trajectory direction from velocity."""
    if abs(velocity) < 2.0:
        return TrajectoryDirection.STABLE
    if abs(velocity) > 10.0:
        return TrajectoryDirection.VOLATILE
    if velocity > 0:
        return TrajectoryDirection.RISING
    return TrajectoryDirection.DECLINING


def _instability_level(score: float) -> InstabilityLevel:
    if score < 25:
        return InstabilityLevel.LOW
    if score < 50:
        return InstabilityLevel.MODERATE
    if score < 75:
        return InstabilityLevel.HIGH
    return InstabilityLevel.CRITICAL


def _cultural_phase(
    stability: float,
    cohesion: float,
    trust: float,
    instability: float
) -> CulturalPhase:
    """Infer cultural phase from multiple signals."""
    if instability > 75:
        return CulturalPhase.CRISIS
    if cohesion < 30 or trust < 30:
        return CulturalPhase.FRAGMENTATION
    if stability > 70 and cohesion > 65:
        return CulturalPhase.STABILITY
    if stability > 60 and trust > 60:
        return CulturalPhase.EXPANSION
    return CulturalPhase.TRANSFORMATION


# ── State & Snapshot Records ──────────────────────────────────────────────────

@dataclass
class CivilizationalStateSnapshot:
    """CSM — Civilizational State Model at a single point in time."""
    timestamp:             str
    dimension_scores:      Dict[str, float]  # dimension.value → 0–100
    aggregate_health:      float             # 0–100 composite
    phase:                 CulturalPhase
    dominant_narratives:   List[str]
    key_institutions:      List[str]
    power_centers:         List[str]
    technological_markers: List[str]


@dataclass
class TrajectoryVector:
    """CTV — Civilizational Trajectory Vector (direction + velocity)."""
    dimension:  CivilizationalDimension
    velocity:   float             # points/month (+ = improving, - = declining)
    direction:  TrajectoryDirection
    confidence: float             # 0.0–1.0


@dataclass
class InstabilitySignal:
    """Single pressure signal contributing to IAI."""
    signal_id:   str
    label:       str
    source:      str              # e.g. "RFPWS", "DCDS", "CMES"
    severity:    float            # 0–100
    trend:       str              # "increasing" | "stable" | "decreasing"
    evidence:    List[str]
    half_life:   int = 90         # days until pressure dissipates


@dataclass
class FeedbackLoop:
    """Single identified feedback loop in the civilizational system."""
    loop_id:     str
    label:       str
    loop_type:   FeedbackLoopType
    nodes:       List[str]        # ordered list of system elements in the loop
    strength:    float            # 0.0–1.0 (loop impact intensity)
    cycle_time:  int              # days for one full cycle
    description: str


@dataclass
class NarrativeEvolutionRecord:
    """Tracks how a dominant narrative shifts over time."""
    narrative_id:    str
    label:           str
    emergence_date:  str
    peak_influence:  float        # 0–100 at peak
    current_influence: float      # 0–100 now
    trajectory:      str          # "rising" | "stable" | "declining" | "dead"
    key_mutations:   List[str]    # major shifts in the narrative


@dataclass
class HistoricalAnalog:
    """Historical pattern reference for pattern matching."""
    analog_id:       str
    label:           str
    civilization:    str          # e.g. "Rome", "Weimar", "Ming"
    phase:           CulturalPhase
    state_signature: Dict[str, float]  # dimension → score at this phase
    outcome:         str
    lessons:         List[str]


# ── Computed Scores ───────────────────────────────────────────────────────────

@dataclass
class InstabilityAccumulationIndex:
    """IAI — measures accumulated pressure across all signals."""
    composite:       float            # 0–100
    level:           InstabilityLevel
    signal_count:    int
    top_pressures:   List[str]
    dissipation_rate: float           # rate at which pressure naturally decays
    critical_threshold: float = 75.0


@dataclass
class FeedbackLoopAnalysis:
    """FLE — Feedback Loop Engine output."""
    loop_count:         int
    reinforcing_count:  int
    balancing_count:    int
    oscillating_count:  int
    dominant_loops:     List[str]     # top-3 by strength
    system_stability:   float         # 0–100 (high = stable)


@dataclass
class CulturalPhaseAnalysis:
    """CPD — Cultural Phase Detection output."""
    current_phase:         CulturalPhase
    phase_duration_days:   int
    phase_stability:       float      # 0–1 (likelihood of staying in phase)
    transition_risk:       float      # 0–100 (risk of phase shift)
    likely_next_phase:     Optional[CulturalPhase]


@dataclass
class ForecastScenario:
    """Single forecast scenario from ForecastAgent."""
    scenario_id:      str
    label:            str
    probability:      float           # 0.0–1.0
    time_horizon:     str             # e.g. "6 months", "2 years"
    predicted_state:  Dict[str, float]  # dimension → predicted score
    key_drivers:      List[str]
    confidence_band:  float           # ± points


# ── Registry ──────────────────────────────────────────────────────────────────

@dataclass
class CDESRegistry:
    """Central in-memory store for CDES temporal data."""
    snapshots:           List[CivilizationalStateSnapshot] = field(default_factory=list)
    trajectories:        Dict[str, TrajectoryVector]       = field(default_factory=dict)
    instability_signals: Dict[str, InstabilitySignal]      = field(default_factory=dict)
    feedback_loops:      Dict[str, FeedbackLoop]           = field(default_factory=dict)
    narrative_records:   Dict[str, NarrativeEvolutionRecord] = field(default_factory=dict)
    historical_analogs:  Dict[str, HistoricalAnalog]       = field(default_factory=dict)


# ── Final Report ──────────────────────────────────────────────────────────────

@dataclass
class CDESReport:
    """Full CDES output: current state, trajectory, instability, loops, phase, forecast."""
    current_state:     CivilizationalStateSnapshot
    trajectories:      Dict[str, TrajectoryVector]
    iai:               InstabilityAccumulationIndex
    feedback_analysis: FeedbackLoopAnalysis
    phase_analysis:    CulturalPhaseAnalysis
    narrative_trends:  List[NarrativeEvolutionRecord]
    forecast_scenarios: List[ForecastScenario]
    historical_match:  Optional[HistoricalAnalog]
    provenance:        str = "CDES v1.0 | Long-term civilizational modeling"
