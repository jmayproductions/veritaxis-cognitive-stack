"""ipmsis/models.py — Independent Press vs Mainstream Media Intelligence System data models.

Quantifies structural, incentive, and narrative differences between independent creator
ecosystems and institutional mainstream media. Probabilistic, evidence-weighted comparisons.

NOT normative. Differences represent system dynamics, not truth judgments.

7 algorithms: NFSI, VVS, NDI, NCD, OJCS, ISI, SAB
9 comparison topics | 12 entities | 6 agents | Output: MEIR
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ── Ecosystem enum ────────────────────────────────────────────────────────────

class MediaEcosystem(str, Enum):
    """Two primary media ecosystems under analysis."""
    INDEPENDENT = "Independent Press"
    MAINSTREAM  = "Mainstream Media"


# ── Archetype enums ───────────────────────────────────────────────────────────

class IndependentArchetype(str, Enum):
    """Recurring behavioral patterns in independent creator ecosystems (IPMSIS-010)."""
    RAPID_NARRATIVE_EXPLORATION      = "Rapid Narrative Exploration"
    AUDIENCE_FEEDBACK_LOOP           = "Audience Feedback Loop"
    SPECULATIVE_FRAMING              = "Speculative Framing"
    LONG_FORM_CONVERSATIONAL_ANALYSIS = "Long-form Conversational Analysis"


class MainstreamArchetype(str, Enum):
    """Recurring behavioral patterns in institutional mainstream media (IPMSIS-010)."""
    EDITORIAL_GATEKEEPING         = "Editorial Gatekeeping"
    CONSENSUS_FRAMING             = "Consensus Framing"
    RISK_MITIGATION_REPORTING     = "Risk Mitigation Reporting"
    INSTITUTIONAL_NARRATIVE_ALIGNMENT = "Institutional Narrative Alignment"


# ── Algorithm level enums ─────────────────────────────────────────────────────

class NFSILevel(str, Enum):
    """Narrative Formation Speed Index level (IPMSIS-003). 0–100."""
    LOW      = "Low"       # 0–25   — slow, curated pipeline
    MODERATE = "Moderate"  # 26–50  — deliberate pace
    HIGH     = "High"      # 51–75  — fast iteration
    RAPID    = "Rapid"     # 76–100 — very fast, iterative


class VVSLevel(str, Enum):
    """Verification vs Velocity Score level (IPMSIS-004). -100 to +100.

    Negative = speed-dominated; Positive = verification-dominated.
    """
    EXTREME_SPEED         = "Extreme Speed"          # < -50
    SPEED_WEIGHTED        = "Speed-Weighted"         # -50 to -1
    VERIFICATION_WEIGHTED = "Verification-Weighted"  # 1 to 60
    DEEPLY_VERIFIED       = "Deeply Verified"        # > 60


class NDILevel(str, Enum):
    """Narrative Divergence Index level (IPMSIS-005). 0–100."""
    ALIGNED              = "Aligned"             # 0–20
    MODERATE_DIVERGENCE  = "Moderate Divergence" # 21–50
    HIGH_DIVERGENCE      = "High Divergence"     # 51–80
    OPPOSITIONAL         = "Oppositional"        # 81–100


class NCDLevel(str, Enum):
    """Narrative Cohesion Differential level (IPMSIS-008).

    Positive = mainstream more cohesive; Negative = independent more cohesive.
    """
    STRONGLY_INDEPENDENT = "Strongly Independent Cohesive"  # < -20
    SLIGHTLY_INDEPENDENT = "Slightly Independent Cohesive"  # -20 to -1
    EQUAL_COHESION       = "Equal Cohesion"                 # 0
    SLIGHTLY_MAINSTREAM  = "Slightly Mainstream Cohesive"   # 1 to 20
    STRONGLY_MAINSTREAM  = "Strongly Mainstream Cohesive"   # > 20


class OJCSLevel(str, Enum):
    """OSINT Journalism Capability Score level (IPMSIS-006). 0–100."""
    LOW      = "Low"      # 0–33
    MODERATE = "Moderate" # 34–55
    HIGH     = "High"     # 56–75
    EXPERT   = "Expert"   # 76–100


class ISILevel(str, Enum):
    """Incentive Structure Index level (IPMSIS-007). 0–100."""
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    EXTREME  = "Extreme"  # 76–100


class SABLevel(str, Enum):
    """Suppression vs Amplification Balance level (IPMSIS-009). -100 to +100.

    Positive = independent amplifies relative to mainstream; Negative = mainstream dominant.
    """
    MAINSTREAM_DOMINANT  = "Mainstream Dominant"   # -100 to -50
    MAINSTREAM_LEANING   = "Mainstream Leaning"    # -49 to -1
    BALANCED             = "Balanced"              # 0
    INDEPENDENT_LEANING  = "Independent Leaning"   # 1 to 49
    INDEPENDENT_DOMINANT = "Independent Dominant"  # 50 to 100


# ── Entity registry dataclasses ───────────────────────────────────────────────

@dataclass
class MediaEntityRecord:
    """A single media voice or outlet registered in the ecosystem (IPMSIS-002)."""
    entity_id: str
    name: str
    ecosystem: MediaEcosystem
    reach_estimate: str           # qualitative e.g. "2M monthly listeners"
    engagement_rate: float        # 0–100 relative engagement intensity
    platform_mix: List[str]
    content_format: List[str]
    archetype: str                # IndependentArchetype.value or MainstreamArchetype.value
    notes: str = ""


@dataclass
class MediaTopicRecord:
    """A media topic used as the primary comparison unit across ecosystems."""
    topic_id: str
    name: str
    description: str
    category: str
    notes: str = ""


# ── Algorithm record dataclasses ──────────────────────────────────────────────

@dataclass
class NFSIRecord:
    """Narrative Formation Speed Index — one record per topic, both ecosystems (IPMSIS-003).

    Formula: NFSI = (TimeToFirstSignal + IterationFrequency + CrossPlatformLatency) / 3
    """
    topic_id: str
    # Independent ecosystem components
    independent_time_to_first_signal: float
    independent_iteration_frequency: float
    independent_cross_platform_latency: float
    independent_nfsi: float
    independent_nfsi_level: NFSILevel
    # Mainstream components
    mainstream_time_to_first_signal: float
    mainstream_iteration_frequency: float
    mainstream_cross_platform_latency: float
    mainstream_nfsi: float
    mainstream_nfsi_level: NFSILevel

    @property
    def nfsi_gap(self) -> float:
        """How much faster the independent ecosystem reacts (positive = independent faster)."""
        return round(self.independent_nfsi - self.mainstream_nfsi, 2)


@dataclass
class VVSRecord:
    """Verification vs Velocity Score — one record per topic, both ecosystems (IPMSIS-004).

    Formula: VVS = VerificationDepth - PublicationSpeedVariance
    Range: -100 to +100 (negative = speed-weighted, positive = verification-weighted)
    """
    topic_id: str
    # Independent ecosystem components
    independent_verification_depth: float
    independent_speed_variance: float
    independent_vvs: float
    independent_vvs_level: VVSLevel
    # Mainstream components
    mainstream_verification_depth: float
    mainstream_speed_variance: float
    mainstream_vvs: float
    mainstream_vvs_level: VVSLevel


@dataclass
class NDIRecord:
    """Narrative Divergence Index — distance between ecosystem clusters (IPMSIS-005).

    Formula: NDI = (ClaimEmbeddingDistance + TopicDistributionGap + FramingVectorDistance) / 3
    Range: 0–100
    """
    topic_id: str
    claim_embedding_distance: float
    topic_distribution_gap: float
    framing_vector_distance: float
    raw_ndi: float
    ndi_level: NDILevel

    @property
    def ndi_score(self) -> float:
        return round(self.raw_ndi, 2)


@dataclass
class NCDRecord:
    """Narrative Cohesion Differential — compares internal cohesion (IPMSIS-008).

    Formula: NCD = NCI_mainstream - NCI_independent
    Positive = mainstream more cohesive; Negative = independent more cohesive.
    """
    topic_id: str
    mainstream_nci: float    # Narrative Cohesion Index for mainstream (0–100)
    independent_nci: float   # NCI for independent ecosystem
    raw_ncd: float           # = mainstream_nci - independent_nci
    ncd_level: NCDLevel

    @property
    def ncd_score(self) -> float:
        return round(self.raw_ncd, 2)


@dataclass
class OJCSRecord:
    """OSINT Journalism Capability Score — per ecosystem (IPMSIS-006).

    Formula: OJCS = (primary_source + data_analysis + cross_source + audience_sourced + transparency) / 5
    Range: 0–100
    """
    ecosystem_id: str    # "INDEPENDENT" or "MAINSTREAM"
    ecosystem: MediaEcosystem
    primary_source_usage: float
    data_analysis_depth: float
    cross_source_synthesis: float
    audience_sourced_investigation: float
    transparency_of_evidence: float
    raw_ojcs: float
    ojcs_level: OJCSLevel

    @property
    def ojcs_score(self) -> float:
        return round(self.raw_ojcs, 2)


@dataclass
class ISIRecord:
    """Incentive Structure Index — per ecosystem (IPMSIS-007).

    Formula: ISI = (RevenueDependence + AudienceSensitivity + InstitutionalConstraint) / 3
    Range: 0–100. Both ecosystems highly incentive-driven, by different incentive types.
    """
    ecosystem_id: str    # "INDEPENDENT" or "MAINSTREAM"
    ecosystem: MediaEcosystem
    revenue_dependence: float
    audience_sensitivity: float
    institutional_constraint: float
    raw_isi: float
    isi_level: ISILevel

    @property
    def isi_score(self) -> float:
        return round(self.raw_isi, 2)


@dataclass
class SABRecord:
    """Suppression vs Amplification Balance — per topic (IPMSIS-009).

    Formula: SAB = Coverage_independent - Coverage_mainstream
    Range: -100 to +100 (positive = independent dominates coverage)
    """
    topic_id: str
    independent_coverage: float
    mainstream_coverage: float
    raw_sab: float
    sab_level: SABLevel

    @property
    def sab_score(self) -> float:
        return round(self.raw_sab, 2)


# ── Central registry ──────────────────────────────────────────────────────────

@dataclass
class IPMSISRegistry:
    """Central registry for all IPMSIS data tables (9 tables)."""
    entities: Dict[str, MediaEntityRecord] = field(default_factory=dict)
    topics: Dict[str, MediaTopicRecord] = field(default_factory=dict)
    nfsi_records: Dict[str, NFSIRecord] = field(default_factory=dict)
    vvs_records: Dict[str, VVSRecord] = field(default_factory=dict)
    ndi_records: Dict[str, NDIRecord] = field(default_factory=dict)
    ncd_records: Dict[str, NCDRecord] = field(default_factory=dict)
    ojcs_records: Dict[str, OJCSRecord] = field(default_factory=dict)  # keyed "INDEPENDENT"/"MAINSTREAM"
    isi_records: Dict[str, ISIRecord] = field(default_factory=dict)    # keyed "INDEPENDENT"/"MAINSTREAM"
    sab_records: Dict[str, SABRecord] = field(default_factory=dict)

    # ── Classification helpers ────────────────────────────────────────────────

    def get_oppositional_topics(self) -> List[str]:
        """Topics where NDI level == OPPOSITIONAL (> 80)."""
        return [tid for tid, r in self.ndi_records.items()
                if r.ndi_level == NDILevel.OPPOSITIONAL]

    def get_high_ndi_topics(self) -> List[str]:
        """Topics where NDI > 50 (HIGH_DIVERGENCE or OPPOSITIONAL)."""
        return [tid for tid, r in self.ndi_records.items()
                if r.ndi_level in (NDILevel.HIGH_DIVERGENCE, NDILevel.OPPOSITIONAL)]

    def get_independent_dominant_topics(self) -> List[str]:
        """Topics where SAB level == INDEPENDENT_DOMINANT (≥ 50)."""
        return [tid for tid, r in self.sab_records.items()
                if r.sab_level == SABLevel.INDEPENDENT_DOMINANT]

    def get_mainstream_leaning_topics(self) -> List[str]:
        """Topics where SAB < 0 (mainstream covers more)."""
        return [tid for tid, r in self.sab_records.items()
                if r.sab_level in (SABLevel.MAINSTREAM_LEANING, SABLevel.MAINSTREAM_DOMINANT)]

    def get_independent_entities(self) -> List[MediaEntityRecord]:
        return [e for e in self.entities.values() if e.ecosystem == MediaEcosystem.INDEPENDENT]

    def get_mainstream_entities(self) -> List[MediaEntityRecord]:
        return [e for e in self.entities.values() if e.ecosystem == MediaEcosystem.MAINSTREAM]
