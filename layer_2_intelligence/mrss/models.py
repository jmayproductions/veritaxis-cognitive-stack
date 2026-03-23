"""
MRSS Models — Meta-Reality Simulation System

Data structures for probabilistic future simulation.

This module provides the foundation for running "what-if" scenarios
across the full intelligence stack.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ── Enums ─────────────────────────────────────────────────────────────────────

class SimulationMode(Enum):
    """Type of simulation to run."""
    BASELINE = "baseline"
    SHOCK = "shock"
    INTERVENTION = "intervention"
    ADVERSARIAL = "adversarial"
    MONTE_CARLO = "monte_carlo"


class ScenarioLikelihood(Enum):
    """Likelihood classification for scenarios."""
    CERTAIN = "certain"           # >90% probability
    HIGHLY_LIKELY = "highly_likely"  # 70-90%
    LIKELY = "likely"             # 50-70%
    POSSIBLE = "possible"         # 25-50%
    UNLIKELY = "unlikely"         # 10-25%
    REMOTE = "remote"             # <10%


class TriggerType(Enum):
    """Types of leverage points."""
    NARRATIVE_SHIFT = "narrative_shift"
    POLICY_CHANGE = "policy_change"
    ECONOMIC_SHOCK = "economic_shock"
    INSTITUTIONAL_FAILURE = "institutional_failure"
    TECHNOLOGICAL_BREAKTHROUGH = "technological_breakthrough"
    SOCIAL_MOVEMENT = "social_movement"
    EXTERNAL_EVENT = "external_event"


class DivergencePoint(Enum):
    """Where futures branch."""
    CRITICAL_JUNCTURE = "critical_juncture"
    PHASE_TRANSITION = "phase_transition"
    FEEDBACK_AMPLIFICATION = "feedback_amplification"
    CASCADE_FAILURE = "cascade_failure"
    EMERGENT_BEHAVIOR = "emergent_behavior"


class TimeHorizon(Enum):
    """Simulation time windows."""
    SHORT = "3_months"
    MEDIUM = "12_months"
    LONG = "24_months"
    EXTENDED = "60_months"


# ── World State Snapshot ──────────────────────────────────────────────────────

@dataclass
class WorldStateSnapshot:
    """
    WSC — World State Constructor output
    
    Complete snapshot of reality at t=0 for simulation.
    """
    timestamp: str
    
    # Economic state (from DCDS, FMGS)
    economic_stability: float         # 0-100
    financial_stress: float           # 0-100
    resource_availability: float      # 0-100
    
    # Institutional state (from IPMSIS, MTCDS)
    institutional_trust: float        # 0-100
    governance_capacity: float        # 0-100
    regulatory_coherence: float       # 0-100
    
    # Information environment (from CISS, GTRVS)
    information_integrity: float      # 0-100
    media_trust: float                # 0-100
    narrative_coherence: float        # 0-100
    
    # Social cohesion (from CIVWS, RFPWS, CMES)
    social_cohesion: float            # 0-100
    belief_fragmentation: float       # 0-100 (higher = more fractured)
    reality_convergence: float        # 0-100 (from RCCES)
    
    # Power dynamics (from CDES, AIDDS)
    power_concentration: float        # 0-100
    adversarial_pressure: float       # 0-100
    institutional_stability: float    # 0-100
    
    # Metadata
    data_quality: float               # 0-1 (confidence in snapshot)
    source_systems: List[str]         # Which systems contributed data
    uncertainties: Dict[str, float]   # Dimension → uncertainty band


@dataclass
class SimulationParameters:
    """Configuration for simulation runs."""
    mode: SimulationMode
    time_horizon: TimeHorizon
    timestep_days: int = 30           # Granularity of simulation
    monte_carlo_runs: int = 1000      # For probabilistic mode
    seed: Optional[int] = None        # For reproducibility
    
    # What to vary
    shock_events: List[str] = field(default_factory=list)
    interventions: List[str] = field(default_factory=list)
    adversarial_actions: List[str] = field(default_factory=list)
    
    # Constraints
    allow_phase_transitions: bool = True
    allow_catastrophic_failure: bool = True
    allow_emergent_behavior: bool = True


# ── Future Scenarios ──────────────────────────────────────────────────────────

@dataclass
class FutureScenario:
    """
    SG — Scenario Generator output
    
    One possible future pathway.
    """
    scenario_id: str
    label: str
    description: str
    
    # Probability
    probability: float                # 0.0-1.0
    likelihood: ScenarioLikelihood
    confidence_interval: Tuple[float, float]  # (low, high)
    
    # Future state
    time_horizon: str                 # e.g., "12 months"
    end_state: WorldStateSnapshot
    
    # Pathway
    key_events: List[str]             # Critical events along path
    triggers_required: List[str]      # What must happen for this scenario
    divergence_points: List[str]      # Where this path splits from others
    
    # Analysis
    stability: float                  # 0-1 (how robust is this path)
    desirability: float               # 0-100 (normative assessment)
    controllability: float            # 0-1 (can we influence this)
    
    # Metadata
    generated_at: str
    simulation_mode: SimulationMode
    monte_carlo_frequency: Optional[float] = None  # % of runs reaching this


@dataclass
class ScenarioComparison:
    """Compare multiple scenarios."""
    baseline: FutureScenario
    alternatives: List[FutureScenario]
    
    # Divergence analysis
    first_divergence_point: str       # When paths split
    key_differentiators: List[str]    # What makes scenarios different
    
    # Risk assessment
    best_case_probability: float
    worst_case_probability: float
    most_likely_outcome: str


# ── Simulation Trajectories ───────────────────────────────────────────────────

@dataclass
class TimeStep:
    """Single step in simulation."""
    step_number: int
    timestamp: str
    state: WorldStateSnapshot
    events: List[str]                 # What happened this step
    phase: str                        # Current phase (from CDES)


@dataclass
class SimulationTrajectory:
    """
    SE — Simulation Engine output
    
    Complete timeline from t=0 to t=end.
    """
    trajectory_id: str
    initial_state: WorldStateSnapshot
    parameters: SimulationParameters
    
    # Timeline
    steps: List[TimeStep]
    total_duration_days: int
    
    # Outcome
    final_state: WorldStateSnapshot
    outcome_label: str                # Classification of endpoint
    
    # Dynamics
    stability_over_time: List[float]  # Track stability at each step
    pressure_points: List[str]        # When system was stressed
    feedback_activations: List[str]   # Which loops triggered
    
    # Metadata
    simulation_time_seconds: float
    convergence_achieved: bool


# ── Probability & Triggers ────────────────────────────────────────────────────

@dataclass
class ProbabilityDistribution:
    """
    OPM — Outcome Probability Model output
    
    Statistical distribution over futures.
    """
    scenarios: List[FutureScenario]
    
    # Distribution stats
    mode: str                         # Most likely scenario
    median_outcome: str               # 50th percentile
    confidence_95_interval: Tuple[str, str]  # 95% of outcomes fall here
    
    # Probability mass
    baseline_continuation: float      # Prob of no major change
    shock_scenario: float             # Prob of disruption
    transformation: float             # Prob of phase shift
    
    # Uncertainty
    entropy: float                    # 0-1 (higher = more uncertain)
    known_unknowns: List[str]         # Identified uncertainties
    black_swan_risk: float            # 0-1 (unmodeled tail risk)


@dataclass
class LeveragePoint:
    """
    TSE — Trigger Sensitivity Engine output
    
    Small change with large impact.
    """
    trigger_id: str
    label: str
    trigger_type: TriggerType
    
    # Impact
    affected_scenarios: List[str]     # Which futures this changes
    probability_shift: float          # How much it shifts outcomes
    cascading_effects: List[str]      # What else it triggers
    
    # Timing
    window_of_opportunity: Tuple[str, str]  # (start, end) when this matters
    decay_rate: float                 # How quickly opportunity closes
    
    # Feasibility
    controllability: float            # 0-1 (can we pull this lever)
    cost: str                         # Resource requirement
    risk: str                         # Danger of pulling lever


@dataclass
class TriggerSensitivityMap:
    """Complete map of all leverage points."""
    leverage_points: List[LeveragePoint]
    
    # Rankings
    highest_impact: List[str]         # Top 5 by probability shift
    most_controllable: List[str]      # Top 5 by feasibility
    lowest_cost: List[str]            # Top 5 by resource requirement
    
    # Network effects
    trigger_interactions: Dict[str, List[str]]  # Which triggers affect each other
    positive_feedback_loops: List[Tuple[str, str]]  # Amplifying combinations
    negative_feedback_loops: List[Tuple[str, str]]  # Dampening combinations


# ── Divergence & Branching ────────────────────────────────────────────────────

@dataclass
class DivergenceBranch:
    """
    DMS — Divergence Mapping System output
    
    Point where one future becomes many.
    """
    branch_id: str
    timestamp: str                    # When divergence occurs
    parent_scenario: str              # What came before
    child_scenarios: List[str]        # What branches after
    
    # Divergence analysis
    divergence_type: DivergencePoint
    stability: float                  # 0-1 (how stable is this branch point)
    predictability: float             # 0-1 (how far ahead we saw this)
    
    # Triggers
    critical_event: str               # What caused the split
    sensitivity: float                # 0-1 (how small was the trigger)
    reversibility: float              # 0-1 (can we go back)
    
    # Scenario space
    outcome_variance: float           # How different are child scenarios
    entropy_increase: float           # How much uncertainty added


@dataclass
class DivergenceTree:
    """Complete tree of all branching futures."""
    root_state: WorldStateSnapshot
    branches: List[DivergenceBranch]
    terminal_scenarios: List[FutureScenario]
    
    # Tree statistics
    max_depth: int                    # Longest path to terminal
    branching_factor: float           # Avg children per node
    pruned_branches: int              # Removed low-probability paths
    
    # Critical junctures
    most_consequential_divergence: str  # Branch with most variance
    earliest_divergence: str          # First branch point
    latest_point_of_no_return: str    # Last chance to change course


# ── Stress Testing ────────────────────────────────────────────────────────────

@dataclass
class StressTestResult:
    """
    RST — Reality Stress Test output
    
    System behavior under extreme conditions.
    """
    test_id: str
    test_type: str                    # "worst_case", "black_swan", "adversarial"
    description: str
    
    # Shock
    shock_magnitude: float            # 0-100 (severity)
    shock_timing: str                 # When applied
    affected_dimensions: List[str]    # What was stressed
    
    # Response
    initial_impact: float             # Immediate effect
    recovery_time: Optional[int]      # Days to stabilize (None = no recovery)
    final_state: WorldStateSnapshot
    
    # Fragility
    breaking_points: List[str]        # What failed
    resilience_factors: List[str]     # What held
    cascade_failures: List[str]       # Secondary failures
    
    # Probability
    likelihood: ScenarioLikelihood    # How likely is this shock
    preparedness: float               # 0-1 (are we ready)


@dataclass
class StressTestSuite:
    """Complete stress test battery."""
    tests: List[StressTestResult]
    
    # Overall resilience
    system_fragility: float           # 0-100 (higher = more fragile)
    worst_case_scenario: StressTestResult
    most_likely_shock: StressTestResult
    
    # Vulnerabilities
    critical_vulnerabilities: List[str]
    single_points_of_failure: List[str]
    unmitigated_risks: List[str]


# ── Registry ──────────────────────────────────────────────────────────────────

@dataclass
class MRSSRegistry:
    """Central registry for MRSS simulation data."""
    
    # World state
    current_state: Optional[WorldStateSnapshot] = None
    historical_states: List[WorldStateSnapshot] = field(default_factory=list)
    
    # Simulations
    trajectories: Dict[str, SimulationTrajectory] = field(default_factory=dict)
    scenarios: Dict[str, FutureScenario] = field(default_factory=dict)
    
    # Probability & triggers
    probability_distributions: List[ProbabilityDistribution] = field(default_factory=list)
    leverage_points: Dict[str, LeveragePoint] = field(default_factory=dict)
    trigger_sensitivity_maps: List[TriggerSensitivityMap] = field(default_factory=list)
    
    # Divergence
    divergence_trees: List[DivergenceTree] = field(default_factory=list)
    
    # Stress tests
    stress_test_suites: List[StressTestSuite] = field(default_factory=list)
    
    # Metadata
    simulation_runs: int = 0
    last_updated: str = ""
    data_quality: float = 0.0
