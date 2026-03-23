"""
Reality Fracture & Perception Warfare System (RFPWS) - Schemas
Dataclasses for all scoring, analysis, and reporting types.

Maps parallel realities, belief bubbles, and perception segmentation
across populations. Measures when groups operate under fundamentally
different versions of reality.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Tuple
from enum import Enum


class PerceptionWarfareArchetype(Enum):
    """Patterns of reality manipulation and perception warfare."""
    ECHO_CHAMBER_LOCK = "echo_chamber_lock"
    PARALLEL_NARRATIVE_UNIVERSES = "parallel_narrative_universes"
    POLARIZATION_AMPLIFICATION = "polarization_amplification"
    IDENTITY_REALITY_SPLIT = "identity_reality_split"
    ALGORITHMIC_SEGMENTATION = "algorithmic_segmentation"
    TRUTH_FRAGMENTATION = "truth_fragmentation"


class RealityFractureLevel(Enum):
    """Severity levels for reality fracture (maps to RFI 0–100 range)."""
    UNIFIED = "unified"                          # RFI 0–20   (0.0–0.20)
    MODERATE_DIVERGENCE = "moderate_divergence"  # RFI 21–50  (0.21–0.50)
    HIGH_FRACTURE = "high_fracture"              # RFI 51–80  (0.51–0.80)
    PARALLEL_REALITIES = "parallel_realities"    # RFI 81–100 (0.81–1.00)


# === Core Metric Scores (all stored as 0.0–1.0; multiply ×100 for display) ===

@dataclass
class RealityFractureIndex:
    """
    RFI — measures total population reality fracture.
    Formula: (BeliefDivergence + NarrativeDistance + EmotionalPolarization + InformationIsolation) / 4
    """
    rfi_score: float                  # 0.0–1.0 (×100 = display value)
    belief_divergence: float          # BDS average across groups
    narrative_distance: float         # How differently narratives frame events
    emotional_polarization: float     # Emotional charge separating groups
    information_isolation: float      # Cross-group information flow blockage
    fracture_level: RealityFractureLevel
    interpretation: str


@dataclass
class BeliefDivergenceScore:
    """
    BDS — Jaccard-based distance between two group belief clusters.
    Higher score = groups believe fundamentally different things.
    """
    bds_score: float                  # 0.0–1.0 (×100 = display value)
    group_a_id: str
    group_b_id: str
    divergent_topics: List[str] = field(default_factory=list)
    shared_beliefs: List[str] = field(default_factory=list)


@dataclass
class InformationIsolationScore:
    """
    IIS — how siloed a group is from the broader information ecosystem.
    Formula: (PlatformSeparation + SourceHomogeneity + EchoChamberDensity) / 3
    """
    iis_score: float                  # 0.0–1.0 (×100 = display value)
    group_id: str
    platform_separation: float        # How distinct group's platforms are from others
    source_homogeneity: float         # How uniform their information sources are
    echo_chamber_density: float       # How strongly views reinforce each other
    isolation_factors: List[str] = field(default_factory=list)


@dataclass
class PerceptionManipulationScore:
    """
    PMS — detects targeted shaping of group perception.
    Formula: (NarrativeAlignment + EmotionalTargeting + AlgorithmicBias + RepetitionIntensity) / 4
    Built from AAPBS + CIBFS patterns.
    """
    pms_score: float                  # 0.0–1.0 (×100 = display value)
    group_id: str
    narrative_alignment: float        # How coordinated the narrative push is
    emotional_targeting: float        # Precision of emotional manipulation
    algorithmic_bias: float           # Platform algorithm skew toward this group
    repetition_intensity: float       # How many times key messages are hammered
    manipulation_vectors: List[str] = field(default_factory=list)


@dataclass
class CrossRealityTranslationGap:
    """
    CRTG — inability of two groups to understand each other.
    Formula: (LanguageMismatch + FrameMismatch + ValueMismatch + TrustGap) / 4
    Explains why debates fail catastrophically.
    """
    crtg_score: float                 # 0.0–1.0 (×100 = display value)
    group_a_id: str
    group_b_id: str
    language_mismatch: float          # Different words for same concepts
    frame_mismatch: float             # Different conceptual frames
    value_mismatch: float             # Different foundational values
    trust_gap: float                  # Baseline distrust between groups
    communication_breakdown_reason: str = ""


@dataclass
class RealityStabilityScore:
    """
    RSS_reality — how stable a group's perceived reality is.
    Formula: (InternalConsistency + ReinforcementLoops + LowContradictionExposure) / 3
    CRITICAL: Stable ≠ True. A group can have stable but false reality.
    """
    rss_score: float                  # 0.0–1.0 (×100 = display value)
    group_id: str
    internal_consistency: float       # How internally coherent the belief system is
    reinforcement_loops: float        # Self-reinforcing feedback strength
    low_contradiction_exposure: float # How insulated from contradicting information
    is_stable: bool                   # True if rss_score ≥ 0.6


# === Cluster Types ===

@dataclass
class BeliefCluster:
    """A detected group operating under a distinct shared reality."""
    cluster_id: str
    label: str
    size: int
    core_beliefs: List[str] = field(default_factory=list)
    platform_distribution: Dict[str, float] = field(default_factory=dict)
    dominant_emotions: List[str] = field(default_factory=list)
    ideology_tags: List[str] = field(default_factory=list)


# === Agent Analysis Outputs ===

@dataclass
class ClusterAnalysis:
    """Output of ClusterAgent — identified belief groups."""
    clusters: List[BeliefCluster]
    total_groups_detected: int
    largest_cluster_id: str
    fragmentation_score: float        # 0–1: how fragmented the landscape is


@dataclass
class DivergenceAnalysis:
    """Output of DivergenceAgent — RFI + pairwise BDS."""
    rfi: RealityFractureIndex
    pairwise_bds: List[BeliefDivergenceScore]
    most_divergent_pair: Optional[Tuple[str, str]]
    divergence_topics: List[str]


@dataclass
class IsolationAnalysis:
    """Output of IsolationAgent — per-cluster IIS scores."""
    per_cluster_iis: Dict[str, InformationIsolationScore]
    most_isolated_cluster: str
    average_isolation: float
    isolation_warning: str


@dataclass
class ManipulationAnalysis:
    """Output of ManipulationAgent — per-cluster PMS + archetype detection."""
    per_cluster_pms: Dict[str, PerceptionManipulationScore]
    active_archetypes: List[PerceptionWarfareArchetype]
    highest_manipulation_cluster: str
    total_manipulation_intensity: float


@dataclass
class TranslationAnalysis:
    """Output of TranslationAgent — pairwise CRTG scores."""
    pairwise_crtg: List[CrossRealityTranslationGap]
    average_gap: float
    full_communication_breakdown: bool


@dataclass
class StabilityAnalysis:
    """Output of StabilityAgent — per-cluster RSS_reality scores."""
    per_cluster_rss: Dict[str, RealityStabilityScore]
    most_stable_cluster: str
    least_stable_cluster: str
    stability_warning: str


@dataclass
class RealityFractureReport:
    """
    Reality Fracture Intelligence Report (RFIR) — final output of RFPWS.

    Maps the entire perception battlefield:
    - How many realities exist
    - How far apart they are
    - How stable they are
    - How they are being weaponized
    - Whether cross-group communication is possible
    """
    query: str
    overall_rfi: float                             # 0.0–1.0 (×100 = display)
    fracture_level: RealityFractureLevel
    clusters: ClusterAnalysis
    divergence: DivergenceAnalysis
    isolation: IsolationAnalysis
    manipulation: ManipulationAnalysis
    translation: TranslationAnalysis
    stability: StabilityAnalysis
    detected_archetypes: List[PerceptionWarfareArchetype]
    reality_map: Dict[str, Any]                    # Visualization data for Reality Map Engine
    top_findings: List[str]
    intervention_opportunities: List[str]
    timestamp: str


@dataclass
class RFPWSConfig:
    """Configuration for the RFPWS engine."""
    fracture_threshold: float = 0.5           # RFI above this = significant fracture
    min_cluster_size: int = 2                 # Minimum group size to include
    enable_manipulation_detection: bool = True
    enable_translation_analysis: bool = True
    enable_stability_analysis: bool = True
    integration_mode: str = "full"            # "full" | "lite"
    # Cross-system integration flags
    use_civws_signals: bool = True            # Pull validated signals from CIVWS
    use_cibfs_beliefs: bool = True            # Pull belief models from CIBFS
    use_gtrvs_truth: bool = True              # Anchor against GTRVS ground truth
    use_aidds_deception: bool = True          # Layer in AIDDS deception detection
    use_cmes_narratives: bool = True          # Pull narrative competition from CMES
