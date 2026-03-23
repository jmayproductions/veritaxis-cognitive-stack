"""
Reality Convergence & Consensus Engineering System (RCCES) - Schemas
Dataclasses for all scoring, analysis, and reporting types.

Engineers reality convergence paths, cross-reality bridge narratives, consensus zones,
belief transition models, and conflict minimization logic across fractured populations.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum


class ConvergencePathType(Enum):
    """How two reality clusters can be brought toward alignment."""
    DIRECT = "direct"                              # Groups can engage directly (RCS ≥ 0.7)
    NARRATIVE_BRIDGE = "narrative_bridge"          # Need shared narrative frame (RCS 0.5–0.7)
    MEDIATED = "mediated"                          # Need neutral mediator (RCS 0.3–0.5)
    INCENTIVE_ALIGNMENT = "incentive_alignment"    # Align on shared material interests
    IMPOSSIBLE = "impossible"                      # Realities too fractured for direct convergence


class EscalationRisk(Enum):
    """Risk levels for conflict escalation on intervening with a group."""
    LOW = "low"          # escalation_risk < 0.40
    MODERATE = "moderate"  # 0.40–0.60
    HIGH = "high"          # 0.60–0.80
    CRITICAL = "critical"  # ≥ 0.80


# === Core Metric Scores ===

@dataclass
class RealityConvergenceScore:
    """
    RCS — measures how close two groups are to shared understanding.
    Inverse of combined RFI + CRTG scores.

    Formula: RCS = 1.0 - (rfi_score + crtg_score) / 2
    Higher = easier to align. Lower = deeply fractured.
    """
    rcs_score: float                      # 0.0–1.0 (higher is easier)
    group_a_id: str
    group_b_id: str
    rfi_component: float                  # Inverted RFI contribution: (1 - rfi)
    crtg_component: float                 # Inverted CRTG contribution: (1 - crtg)
    alignment_difficulty: str             # "trivial" | "moderate" | "hard" | "extreme"
    convergence_path: ConvergencePathType


@dataclass
class BridgeNarrativeViability:
    """
    BNV — can a message connect two groups without triggering rejection?
    Formula: BNV = (SharedValues + EmotionalNeutrality + TrustOverlap) / 3
    """
    bnv_score: float            # 0.0–1.0
    shared_values: float        # Degree of overlapping foundational values
    emotional_neutrality: float # How emotionally neutral the framing is
    trust_overlap: float        # Baseline trust between groups
    viable: bool                # True if bnv_score ≥ 0.5


@dataclass
class BridgeNarrative:
    """A narrative designed to be acceptable across two reality clusters."""
    group_a_id: str
    group_b_id: str
    narrative_text: str
    bnv: BridgeNarrativeViability
    anchor_points: List[str] = field(default_factory=list)  # Shared elements used as hooks


@dataclass
class ConsensusSurface:
    """
    CSM — where two groups already agree. This is where real alignment starts.
    Maps shared facts, shared concerns, and shared incentives.
    """
    group_a_id: str
    group_b_id: str
    shared_facts: List[str]        # Overlapping beliefs
    shared_concerns: List[str]     # Overlapping concerns
    shared_incentives: List[str]   # Overlapping material interests
    consensus_score: float         # 0.0–1.0: fraction of all items that are shared


@dataclass
class BeliefTransitionProbability:
    """
    BTP — probability that a group shifts toward a target belief given an intervention.
    Built from CIBFS + CIVWS + RFPWS patterns.
    """
    group_id: str
    target_belief: str
    transition_probability: float    # 0.0–1.0
    receptivity_score: float         # How open this group is to new information
    resistance_factors: List[str] = field(default_factory=list)
    transition_window: str = "unlikely"  # "immediate" | "short_term" | "long_term" | "unlikely"


@dataclass
class ConflictEscalationRisk:
    """
    CER — detects when a convergence attempt will backfire.
    Identifies messaging that triggers identity defense and deepens fracture.
    """
    group_id: str
    escalation_risk: float        # 0.0–1.0 (higher = more dangerous to intervene)
    risk_level: EscalationRisk
    identity_threat_score: float  # How much the message triggers identity defense
    trigger_factors: List[str] = field(default_factory=list)


# === Agent Analysis Outputs ===

@dataclass
class ConvergenceAnalysis:
    """Output of ConvergenceAgent — RCS per group pair + alignment paths."""
    pairwise_rcs: List[RealityConvergenceScore]
    average_rcs: float
    best_convergence_pair: Optional[Tuple[str, str]]  # Most alignable group pair
    convergence_paths: Dict[str, str]                  # "group_a|group_b" → path type value


@dataclass
class BridgeAnalysis:
    """Output of BridgeAgent — cross-reality narratives + viability."""
    narratives: List[BridgeNarrative]
    viable_narratives: int
    best_narrative: Optional[str]


@dataclass
class ConsensusAnalysis:
    """Output of ConsensusAgent — mapped shared ground between all group pairs."""
    consensus_surfaces: List[ConsensusSurface]
    global_consensus_topics: List[str]   # Topics that appear in multiple surfaces
    average_consensus_score: float


@dataclass
class TransitionAnalysis:
    """Output of TransitionAgent — per-group belief transition probabilities."""
    per_group_btp: Dict[str, BeliefTransitionProbability]
    most_receptive_group: str
    least_receptive_group: str


@dataclass
class RiskAnalysis:
    """Output of RiskAgent — per-group escalation risks."""
    per_group_cer: Dict[str, ConflictEscalationRisk]
    highest_risk_group: str
    overall_escalation_risk: float


@dataclass
class StrategyReport:
    """Output of StrategyAgent — recommended convergence strategy."""
    recommended_strategy: str   # "de_escalation_first" | "consensus_first" |
                                # "narrative_bridge" | "incentive_alignment" | "long_term_exposure"
    priority_actions: List[str]
    estimated_difficulty: str   # "trivial" | "moderate" | "hard" | "extreme" | "critical"


# === Final Report ===

@dataclass
class ConvergenceReport:
    """
    Reality Convergence Intelligence Report (RCIR) — final RCCES output.

    The complete convergence battlefield map:
    - How close groups are to alignment (RCS)
    - What narratives can bridge them (BNV)
    - Where they already agree (CSM)
    - Who can be moved and how quickly (BTP)
    - What will trigger escalation (CER)
    - The engineered convergence strategy
    """
    query: str
    overall_rcs: float                    # Average RCS across all group pairs
    convergence_feasibility: str          # "high" | "moderate" | "low" | "critical"
    convergence: ConvergenceAnalysis
    bridge: BridgeAnalysis
    consensus: ConsensusAnalysis
    transition: TransitionAnalysis
    risk: RiskAnalysis
    strategy: StrategyReport
    top_findings: List[str]
    convergence_roadmap: List[str]        # Priority-ordered action plan
    timestamp: str


@dataclass
class RCCESConfig:
    """Configuration for the RCCES engine."""
    convergence_threshold: float = 0.5    # RCS above this = feasible convergence
    enable_bridge_generation: bool = True
    enable_transition_modeling: bool = True
    enable_risk_analysis: bool = True
    # Cross-system integration flags
    use_rfpws_data: bool = True           # Accept RFI/CRTG from RFPWS
    use_civws_data: bool = True           # Pull validated signals from CIVWS
    use_cibfs_data: bool = True           # Pull belief models from CIBFS
