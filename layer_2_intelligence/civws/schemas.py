"""
Collective Intelligence Validation & Weighting System (CIVWS) - Schemas
Dataclasses for all scoring, analysis, and reporting types.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum


class PerceptionDistortion(Enum):
    """Types of perception distortion detected."""
    EMOTIONAL_SKEW = "emotional_skew"
    IDENTITY_ALIGNMENT = "identity_alignment"
    ECHO_CHAMBER = "echo_chamber"
    PLATFORM_BIAS = "platform_bias"
    COORDINATION = "coordination"


class DivergenceType(Enum):
    """Types of crowd divergence."""
    REGIONAL = "regional"
    PLATFORM = "platform"
    POLITICAL = "political"
    ECONOMIC = "economic_class"
    GENERATIONAL = "generational"


class InsightQuality(Enum):
    """Quality levels for extracted insights."""
    ELITE = "elite"  # Expert-level, first-hand, technical
    HIGH = "high"  # Deep analysis, informed perspective
    MEDIUM = "medium"  # Useful signal, some value
    LOW = "low"  # Basic observation, minimal value


# === Core Scoring Types ===

@dataclass
class CrowdTruthAlignmentScore:
    """
    Measures how close crowd sentiment is to verified reality.
    High score → crowd is onto something real
    Low score → crowd is off track / misled
    """
    hypothesis: str
    alignment_score: float  # 0.0 to 1.0
    verified_evidence_count: int
    contradicting_evidence_count: int
    confidence: float  # How confident we are in this alignment
    ground_truth_sources: List[str] = field(default_factory=list)
    crowd_signal_strength: float = 0.5  # How strong the crowd signal is


@dataclass
class BiasDistortionIndex:
    """
    Detects how much cognitive/emotional bias is warping crowd perception.
    """
    overall_distortion: float  # 0.0 (clear) to 1.0 (heavily distorted)
    distortion_types: Dict[PerceptionDistortion, float] = field(default_factory=dict)
    emotional_skew_magnitude: float = 0.0  # How emotional vs rational
    echo_chamber_density: float = 0.0  # How insular the discussion is
    identity_alignment_bias: float = 0.0  # Tribal thinking strength
    platform_bias_factor: float = 0.0  # Platform-specific distortion
    mitigation_suggestions: List[str] = field(default_factory=list)


@dataclass
class SignalLegitimacy:
    """
    Separates useful intelligence from authentic-but-irrelevant noise.
    Key insight: Not all real comments are useful signals.
    """
    signal_id: str
    legitimacy_score: float  # 0.0 (useless) to 1.0 (highly useful)
    relevance_to_query: float
    information_density: float  # How much signal per word
    novelty_score: float  # Is this adding new information?
    actionability: float  # Can this inform decision-making?
    noise_level: float  # How much irrelevant content
    classification: str = "unknown"  # "insight", "noise", "spam", "tangent"


@dataclass
class CrowdDivergenceMap:
    """
    Tracks how different demographic/platform groups see the same event.
    Reveals where reality fractures.
    """
    event_id: str
    divergence_score: float  # 0.0 (consensus) to 1.0 (total fracture)
    group_perspectives: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    divergence_dimensions: Dict[DivergenceType, float] = field(default_factory=dict)
    fracture_points: List[str] = field(default_factory=list)  # Where views split
    consensus_clusters: List[Dict[str, Any]] = field(default_factory=list)
    outlier_perspectives: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class ConsensusReliability:
    """
    Measures: "If many people agree, how much does that actually matter?"
    Key: Consensus ≠ truth, but sometimes signals something real.
    """
    topic: str
    consensus_strength: float  # How many agree (0.0 to 1.0)
    reliability_score: float  # How much to trust this consensus
    evidence_support: float  # Does evidence back the consensus?
    historical_accuracy: float  # Has this crowd been right before?
    groupthink_risk: float  # Is this just herd mentality?
    contrarian_quality: float  # Quality of dissenting voices
    verdict: str = "unknown"  # "reliable", "unreliable", "uncertain"


@dataclass
class InsightDensity:
    """
    Finds rare high-value comments: deep analysis, first-hand experience,
    technical knowledge, insider-level signals.
    The "1 comment that matters in 10,000" detector.
    """
    comment_id: str
    density_score: float  # 0.0 to 1.0
    insight_quality: InsightQuality
    expertise_indicators: List[str] = field(default_factory=list)
    first_hand_signals: List[str] = field(default_factory=list)
    technical_depth: float = 0.0
    novelty: float = 0.0
    actionable_intelligence: bool = False
    extraction_confidence: float = 0.8


# === Agent Output Types ===

@dataclass
class AlignmentAnalysis:
    """Output from AlignmentAgent."""
    ctas: CrowdTruthAlignmentScore
    aligned_hypotheses: List[str] = field(default_factory=list)
    misaligned_hypotheses: List[str] = field(default_factory=list)
    uncertainty_areas: List[str] = field(default_factory=list)


@dataclass
class BiasAnalysis:
    """Output from BiasAgent."""
    bdi: BiasDistortionIndex
    primary_biases: List[PerceptionDistortion] = field(default_factory=list)
    bias_impact_severity: str = "moderate"  # "low", "moderate", "severe"
    debiasing_recommendations: List[str] = field(default_factory=list)


@dataclass
class LegitimacyAnalysis:
    """Output from LegitimacyAgent."""
    total_signals: int
    legitimate_signals: List[SignalLegitimacy] = field(default_factory=list)
    noise_signals: List[SignalLegitimacy] = field(default_factory=list)
    overall_signal_quality: float = 0.5
    filtering_summary: Dict[str, int] = field(default_factory=dict)


@dataclass
class DivergenceAnalysis:
    """Output from DivergenceAgent."""
    cdm: CrowdDivergenceMap
    major_fractures: List[str] = field(default_factory=list)
    consensus_strongholds: List[str] = field(default_factory=list)
    recommendation: str = ""  # How to interpret divergence


@dataclass
class InsightExtraction:
    """Output from InsightAgent."""
    elite_insights: List[InsightDensity] = field(default_factory=list)
    high_value_insights: List[InsightDensity] = field(default_factory=list)
    total_comments_analyzed: int = 0
    extraction_efficiency: float = 0.0  # insights / total comments


@dataclass
class ConsensusAnalysis:
    """Output from ConsensusAgent."""
    crs: ConsensusReliability
    consensus_topics: List[str] = field(default_factory=list)
    reliable_consensus: List[str] = field(default_factory=list)
    unreliable_consensus: List[str] = field(default_factory=list)
    contrarian_signals: List[str] = field(default_factory=list)


# === Final System Output ===

@dataclass
class CrowdIntelligenceVerdict:
    """
    Final output from CIVWS FusionAgent.
    The synthesized, validated, weighted crowd intelligence.
    """
    query: str
    verdict_summary: str
    overall_reliability: float  # 0.0 to 1.0
    
    # Component scores
    alignment: AlignmentAnalysis
    bias_analysis: BiasAnalysis
    legitimacy: LegitimacyAnalysis
    divergence: DivergenceAnalysis
    insights: InsightExtraction
    consensus: ConsensusAnalysis
    
    # Key findings
    crowd_is_right_about: List[str] = field(default_factory=list)
    crowd_is_wrong_about: List[str] = field(default_factory=list)
    crowd_is_uncertain_about: List[str] = field(default_factory=list)
    suppressed_truths: List[str] = field(default_factory=list)  # Low coverage + high CTAS
    engineered_narratives: List[str] = field(default_factory=list)  # High auth + low alignment
    elite_signals: List[InsightDensity] = field(default_factory=list)
    
    # Meta
    confidence: float = 0.8
    timestamp: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CIVWSConfig:
    """Configuration for CIVWS engine."""
    alignment_threshold: float = 0.7  # CTAS threshold for "aligned"
    bias_distortion_threshold: float = 0.6  # BDI threshold for "distorted"
    legitimacy_threshold: float = 0.5  # SLS threshold for "legitimate"
    consensus_reliability_threshold: float = 0.6  # CRS threshold
    insight_density_threshold: float = 0.7  # IDS threshold for "high value"
    
    enable_bias_mitigation: bool = True
    enable_divergence_mapping: bool = True
    enable_insight_extraction: bool = True
    
    max_insights_to_extract: int = 100
    min_crowd_signal_strength: float = 0.3
    
    # Integration toggles
    use_gtrvs: bool = True  # Ground Truth Resolution & Validation System
    use_cibfs: bool = True  # Cognitive & Ideological Bias Fingerprinting System
    use_aidds: bool = True  # AI-Driven Deception Detection System
