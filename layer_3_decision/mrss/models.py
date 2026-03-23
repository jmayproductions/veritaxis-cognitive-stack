"""
MRSS (Meta-Reality Simulation System) — Data Models

Core data structures for probabilistic scenario simulation and future forecasting.

Architecture:
- WorldStateSnapshot: Current reality at t=0
- SimulationRun: Forward simulation with parameters
- Scenario: Possible future with probability
- TriggerPoint: Leverage points that change outcomes
- DivergenceMap: Where timelines split
- StressTestResult: Extreme scenario testing
- MRSSRegistry: Central data store
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple
from datetime import datetime


# ── Enumerations ──────────────────────────────────────────────────────────────

class ScenarioType(Enum):
    """Types of simulated scenarios."""
    BASELINE = "baseline"                 # Current trajectory continuation
    OPTIMISTIC = "optimistic"             # Best-case outcomes
    PESSIMISTIC = "pessimistic"           # Worst-case outcomes
    SHOCK_EVENT = "shock_event"           # Black swan / sudden disruption
    NARRATIVE_SHIFT = "narrative_shift"   # Major belief/narrative change
    POLICY_CHANGE = "policy_change"       # Structural policy intervention
    ECONOMIC_CRISIS = "economic_crisis"   # Financial system stress
    TECHNOLOGICAL = "technological"       # Tech breakthrough/disruption
    GEOPOLITICAL = "geopolitical"         # Major power shift


class OutcomeType(Enum):
    """Classification of simulation outcomes."""
    CONVERGENCE = "convergence"           # Systems stabilize
    FRAGMENTATION = "fragmentation"       # Systems diverge
    COLLAPSE = "collapse"                 # System failure
    TRANSFORMATION = "transformation"     # Phase shift to new equilibrium
    OSCILLATION = "oscillation"           # Cyclic instability


class ConfidenceLevel(Enum):
    """Confidence in probability estimates."""
    HIGH = "high"           # >80% confidence in probability estimate
    MEDIUM = "medium"       # 50-80% confidence
    LOW = "low"             # <50% confidence (high uncertainty)


class TriggerType(Enum):
    """Types of trigger points."""
    NARRATIVE = "narrative"               # Belief/narrative shift
    ECONOMIC = "economic"                 # Financial threshold
    INSTITUTIONAL = "institutional"       # Trust/legitimacy change
    TECHNOLOGICAL = "technological"       # Tech adoption/disruption
    ENVIRONMENTAL = "environmental"       # Climate/resource stress
    SOCIAL = "social"                     # Social cohesion change
    POLITICAL = "political"               # Power structure shift


# ── Core Data Structures ──────────────────────────────────────────────────────

@dataclass
class WorldStateSnapshot:
    """
    WSC — World State Constructor output.
    
    Full snapshot of reality at simulation start (t=0).
    Aggregates data from: CISS, CDES, RFPWS, CMES, CIBFS, DCDS, etc.
    """
    timestamp: str
    
    # Aggregate health metrics (from CISS)
    civilizational_health: float          # 0-100
    risk_severity: float                  # 0-100
    information_clarity: float            # 0-100
    trust_cohesion: float                 # 0-100
    
    # Temporal dynamics (from CDES)
    current_phase: str                    # Stability, Fragmentation, Crisis, etc.
    instability_index: float              # 0-100
    system_stability: float               # 0-100
    transition_risk: float                # 0-100
    
    # Economic state (from DCDS, FMGS)
    economic_stress: float                # 0-100
    financial_stability: float            # 0-100
    
    # Information environment (from RFPWS, CMES)
    reality_fracture_index: float         # 0-100
    narrative_coherence: float            # 0-100
    
    # Belief systems (from BSEWS, CIBFS)
    belief_stability: float               # 0-100
    cognitive_influence_level: float      # 0-100
    
    # Institutional trust (from IPMSIS)
    institutional_trust: float            # 0-100
    
    # Metadata
    data_sources: List[str] = field(default_factory=list)
    confidence: float = 0.75              # Overall state confidence
    completeness: float = 0.85            # % of required data present


@dataclass
class SimulationParameters:
    """Configuration for a single simulation run."""
    scenario_type: ScenarioType
    time_horizon_months: int              # How far forward to simulate
    time_step_days: int = 30              # Granularity of simulation
    monte_carlo_runs: int = 1000          # Number of Monte Carlo paths
    stochastic_noise: float = 0.15        # Random variation (0-1)
    feedback_loop_strength: float = 1.0   # Multiplier for feedback effects
    intervention_active: bool = False     # Whether to simulate interventions
    intervention_ids: List[str] = field(default_factory=list)
    
    # Scenario-specific triggers
    shock_event: Optional[str] = None
    narrative_shift: Optional[str] = None
    policy_change: Optional[str] = None


@dataclass
class SimulationRun:
    """SE — Simulation Engine output for a single run."""
    run_id: str
    initial_state: WorldStateSnapshot
    parameters: SimulationParameters
    
    # Trajectory over time
    timeline: List[Dict[str, float]]      # [{timestamp, metrics...}, ...]
    
    # End state
    final_health: float                   # 0-100
    final_phase: str                      # Outcome phase
    outcome_type: OutcomeType
    
    # Path characteristics
    volatility: float                     # 0-100 (stability of path)
    irreversibility: float                # 0-100 (hard to reverse this path)
    critical_junctions: List[str]         # Key decision points along path


@dataclass
class Scenario:
    """
    SG — Scenario Generator output.
    
    A possible future with probability, drivers, and characteristics.
    """
    scenario_id: str
    label: str
    scenario_type: ScenarioType
    
    # Probability
    probability: float                    # 0-1 (relative likelihood)
    confidence_level: ConfidenceLevel
    confidence_band: float                # ± percentage points
    
    # Outcome
    outcome_type: OutcomeType
    predicted_health: float               # 0-100 final state
    time_horizon_months: int
    
    # Drivers
    key_drivers: List[str]                # Top factors driving this scenario
    trigger_events: List[str]             # Events that activate this path
    
    # Narrative
    description: str                      # Plain-language summary
    implications: List[str]               # Consequences if this occurs
    
    # Supporting data
    simulation_runs: int                  # How many runs produced this scenario
    baseline_divergence: float            # Distance from baseline scenario


@dataclass
class TriggerPoint:
    """
    TSE — Trigger Sensitivity Engine output.
    
    Leverage points where small changes flip outcomes.
    """
    trigger_id: str
    label: str
    trigger_type: TriggerType
    
    # Sensitivity
    leverage_score: float                 # 0-100 (how much this matters)
    outcome_shift: float                  # % change in scenario probability
    
    # Context
    current_value: float                  # Current state of this variable
    threshold_value: float                # Where outcome flips
    distance_to_threshold: float          # How close we are
    
    # Impact
    affected_scenarios: List[str]          # Which scenarios does this trigger?
    impact_magnitude: float               # Size of effect (0-100)
    
    # Actionability
    controllable: bool                    # Can this be influenced?
    intervention_cost: str                # "Low", "Medium", "High", "Unknown"


@dataclass
class DivergencePoint:
    """
    DMS — Divergence Mapping System output.
    
    Where timelines split into multiple futures.
    """
    divergence_id: str
    timestamp: str                        # When this divergence occurs
    
    # Branching
    branch_count: int                     # How many paths emerge
    branch_scenarios: List[str]           # Scenario IDs that diverge here
    
    # Characteristics
    divergence_speed: str                 # "Slow", "Medium", "Fast"
    reversibility: float                  # 0-100 (can paths re-converge?)
    
    # Causes
    primary_driver: str                   # Main factor causing split
    contributing_factors: List[str]
    
    # Probability distribution
    probability_spread: float             # Variance in outcome probabilities


@dataclass
class StressTestResult:
    """
    RST — Reality Stress Test output.
    
    What happens under extreme conditions.
    """
    test_id: str
    test_type: str                        # "Worst-case", "Black Swan", "Adversarial"
    
    # Stress conditions
    stress_factors: List[str]             # What was pushed to extremes
    stress_magnitude: float               # 0-100 (severity of stress)
    
    # System response
    breaking_point: Optional[float]       # Where system collapses (if any)
    resilience_score: float               # 0-100 (ability to withstand stress)
    recovery_time_months: Optional[int]   # Time to return to baseline
    
    # Failure modes
    failure_cascade: List[str]            # Sequence of failures
    systemic_vulnerabilities: List[str]   # Weaknesses exposed
    
    # Mitigation
    effective_dampers: List[str]          # What prevents collapse
    ineffective_interventions: List[str]  # What doesn't help


@dataclass
class SimulationInsight:
    """
    InsightAgent output — extracted meaning from simulations.
    """
    insight_id: str
    insight_type: str                     # "Pattern", "Inevitability", "Leverage", "Blind Spot"
    
    # Content
    title: str
    description: str
    evidence: List[str]                   # Supporting data
    
    # Significance
    importance: float                     # 0-100
    confidence: float                     # 0-100
    
    # Actionability
    actionable: bool
    recommended_actions: List[str]


# ── Registry ──────────────────────────────────────────────────────────────────

@dataclass
class MRSSRegistry:
    """
    Central registry for all MRSS data.
    
    Stores: world states, simulations, scenarios, triggers, divergences, stress tests.
    """
    # Current state
    current_world_state: Optional[WorldStateSnapshot] = None
    
    # Simulations
    simulation_runs: Dict[str, SimulationRun] = field(default_factory=dict)
    
    # Scenarios
    scenarios: Dict[str, Scenario] = field(default_factory=dict)
    baseline_scenario_id: Optional[str] = None
    
    # Analysis
    trigger_points: Dict[str, TriggerPoint] = field(default_factory=dict)
    divergence_points: Dict[str, DivergencePoint] = field(default_factory=dict)
    stress_test_results: Dict[str, StressTestResult] = field(default_factory=dict)
    insights: Dict[str, SimulationInsight] = field(default_factory=dict)
    
    # Metadata
    last_simulation_timestamp: Optional[str] = None
    total_monte_carlo_runs: int = 0


# ── Report Structures ─────────────────────────────────────────────────────────

@dataclass
class MRSSReport:
    """
    Full MRSS output: scenarios, probabilities, triggers, insights.
    """
    timestamp: str
    world_state: WorldStateSnapshot
    
    # Scenarios
    scenarios: List[Scenario]             # All generated scenarios
    baseline_scenario: Scenario           # Most likely future
    
    # Analysis
    top_triggers: List[TriggerPoint]      # Most impactful leverage points
    divergence_points: List[DivergencePoint]  # Where futures split
    
    # Stress testing
    worst_case_scenario: Scenario
    stress_test_summary: str
    resilience_score: float               # 0-100
    
    # Insights
    key_insights: List[SimulationInsight]
    inevitabilities: List[str]            # Outcomes with >90% probability
    blind_spots: List[str]                # Low-probability, high-impact scenarios
    leverage_opportunities: List[str]      # Where small changes matter most
    
    # Metadata
    total_simulations: int
    confidence: ConfidenceLevel
    provenance: str = "MRSS v1.0 | Probabilistic Scenario Simulation | Ethics: No manipulation"
