"""
MSIS Models — MediaSphere Intelligence System type system.
Covers MSIS-001 (ontology) through MSIS-014 (schemas) + composite MIC.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ── Enumerations ─────────────────────────────────────────────────────────────

class SignalType(Enum):
    ARTICLE        = "article"
    TWEET          = "tweet"
    THREAD         = "thread"
    VIDEO          = "video"
    PODCAST        = "podcast"
    PRESS_RELEASE  = "press_release"
    SPEECH         = "speech"
    DATASET        = "dataset"


class PlatformType(Enum):
    X          = "x"
    YOUTUBE    = "youtube"
    TIKTOK     = "tiktok"
    REDDIT     = "reddit"
    RSS        = "rss"
    NEWS_API   = "news_api"
    PODCAST    = "podcast"
    WEB        = "web"
    WIRE       = "wire"


class RelationshipType(Enum):
    PUBLISHES    = "publishes"
    AUTHORED_BY  = "authored_by"
    DISTRIBUTED_ON = "distributed_on"
    CITES        = "cites"
    ECHOES       = "echoes"
    CONTRADICTS  = "contradicts"
    FUNDED_BY    = "funded_by"
    ADVERTISED_BY = "advertised_by"
    TARGETS      = "targets"
    OWNED_BY     = "owned_by"
    BOARD_OVERLAP = "board_overlap"


class IntentClass(Enum):
    INFORM               = "inform"
    PERSUADE             = "persuade"
    MOBILIZE             = "mobilize"
    ENTERTAIN            = "entertain"
    COMMERCIAL           = "commercial"
    REPUTATION_MANAGEMENT = "reputation_management"


class ClaimStance(Enum):
    SUPPORT    = "support"
    CONTRADICT = "contradict"
    UNCERTAIN  = "uncertain"


class NCISeverity(Enum):
    FRAGMENTED    = "fragmented"    # 0–20
    LOOSE         = "loose"         # 21–50
    COHERENT      = "coherent"      # 51–80
    SYNCHRONIZED  = "synchronized"  # 81–100


class NASSeverity(Enum):
    ATYPICAL        = "atypical"        # 0–20
    MIXED           = "mixed"           # 21–50
    ALIGNED         = "aligned"         # 51–80
    STRONGLY_ALIGNED = "strongly_aligned" # 81–100


class CredibilityBand(Enum):
    VERY_LOW  = "very_low"   # 0–25
    LOW       = "low"        # 26–50
    MODERATE  = "moderate"   # 51–75
    HIGH      = "high"       # 76–100


# ── MSIS-001: Media Ontology entities ─────────────────────────────────────────

@dataclass
class Outlet:
    outlet_id:        str
    name:             str
    platform:         PlatformType
    geo:              str = "global"
    language:         str = "en"
    parent_id:        Optional[str] = None   # ownership chain
    notes:            str = ""


@dataclass
class Signal:
    """A single media signal (article, post, video, etc)."""
    signal_id:        str
    source_id:        str              # Outlet or user ID
    platform:         PlatformType
    signal_type:      SignalType
    timestamp:        str              # ISO-8601
    content_snippet:  str
    reach_estimate:   float = 0.0
    engagement:       float = 0.0
    geo:              str   = "global"
    language:         str   = "en"
    provenance_url:   str   = ""
    notes:            str   = ""


@dataclass
class Claim:
    """Sentence-level claim extracted from a signal."""
    claim_id:       str
    signal_id:      str
    text:           str
    canonical_form: str
    entities:       List[str]          = field(default_factory=list)
    cluster_id:     Optional[str]      = None
    stance:         ClaimStance        = ClaimStance.UNCERTAIN
    source_ids:     List[str]          = field(default_factory=list)
    notes:          str                = ""


@dataclass
class ClaimCluster:
    """Cluster of semantically related claims (MSIS-004 CGCE)."""
    cluster_id:             str
    topic:                  str
    claim_ids:              List[str]
    claim_support_ratio:    float      # supporting / total edges
    contradiction_ratio:    float      # contradicting / total edges
    source_diversity:       float      # unique_sources / cluster_size (0–1)
    dominant_stance:        ClaimStance
    time_window_start:      str
    time_window_end:        str
    notes:                  str = ""


# ── MSIS-003: Source Profile & Alignment Vector ───────────────────────────────

@dataclass
class SPAVVector:
    """5D continuous alignment vector per source (MSIS-003)."""
    source_id:               str
    economic_policy_axis:    float   # –100 (interventionist) → +100 (market)
    governance_axis:         float   # –100 (authoritarian) → +100 (liberal)
    cultural_axis:           float   # –100 (progressive) → +100 (conservative)
    foreign_policy_axis:     float   # –100 (isolationist) → +100 (interventionist)
    institutional_trust_axis: float  # –100 (anti-institution) → +100 (pro-institution)
    confidence:              float   # 0–1 confidence in vector estimate
    last_updated:            str     = ""
    notes:                   str     = ""

    def magnitude(self) -> float:
        import math
        return round(math.sqrt(
            self.economic_policy_axis**2 + self.governance_axis**2
            + self.cultural_axis**2 + self.foreign_policy_axis**2
            + self.institutional_trust_axis**2
        ), 2)


# ── MSIS-005: Narrative Cohesion Index ────────────────────────────────────────

@dataclass
class NCIScore:
    """NCI = (MessageSimilarity + TimingSynchronicity + SourceAlignment + AmplificationIntensity) / 4"""
    cluster_id:              str
    topic:                   str
    message_similarity:      float   # 0–100 cosine sim across embeddings
    timing_synchronicity:    float   # 0–100 temporal clustering
    source_alignment:        float   # 0–100 SPAV proximity
    amplification_intensity: float   # 0–100 weighted reach × engagement
    raw_nci:                 float
    severity:                NCISeverity
    time_window_start:       str = ""
    time_window_end:         str = ""
    notes:                   str = ""

    @property
    def nci(self) -> float:
        return round(self.raw_nci, 2)


# ── MSIS-006: Intent Likelihood Model ─────────────────────────────────────────

@dataclass
class ILMScore:
    """Probabilistic intent distribution per signal (MSIS-006)."""
    signal_id:       str
    source_id:       str
    probabilities:   Dict[str, float]   # IntentClass.value → probability
    dominant_intent: IntentClass
    confidence:      float
    flags:           List[str] = field(default_factory=list)
    notes:           str       = ""

    @property
    def mobilize_prob(self) -> float:
        return self.probabilities.get(IntentClass.MOBILIZE.value, 0.0)

    @property
    def persuade_prob(self) -> float:
        return self.probabilities.get(IntentClass.PERSUADE.value, 0.0)


# ── MSIS-007: Amplification & Network Flow ────────────────────────────────────

@dataclass
class ANFEMetrics:
    """Propagation metrics for a narrative cluster (MSIS-007)."""
    cluster_id:              str
    topic:                   str
    cascade_depth:           int     # longest repost chain
    cascade_breadth:         int     # unique nodes reached
    velocity:                float   # events per hour
    influencer_centrality:   float   # PageRank-style 0–100
    cross_platform_transfer: float   # 0–100 platform-hop rate
    key_amplifiers:          List[str] = field(default_factory=list)
    notes:                   str       = ""


# ── MSIS-008: Funding & Affiliation Mapper ────────────────────────────────────

@dataclass
class FAMAffiliation:
    """Financial and structural affiliation profile (MSIS-008)."""
    entity_id:               str
    entity_name:             str
    owned_by:                List[str]   = field(default_factory=list)
    funded_by:               List[str]   = field(default_factory=list)
    advertised_by:           List[str]   = field(default_factory=list)
    board_overlap:           List[str]   = field(default_factory=list)
    ownership_concentration: float       = 0.0   # HHI 0–100
    ad_dependency:           float       = 0.0   # ad_revenue / total
    donor_exposure:          float       = 0.0   # donor-linked funding share
    notes:                   str         = ""


# ── MSIS-009: Narrative Alignment Score ───────────────────────────────────────

@dataclass
class NASScore:
    """NAS = (ContentAlignment + HistoricalConsistency + AffiliationCorrelation) / 3"""
    source_id:                str
    topic:                    str
    content_alignment:        float   # 0–100
    historical_consistency:   float   # 0–100 (high = consistent, low = abrupt shift)
    affiliation_correlation:  float   # 0–100 correlation with FAM interests
    raw_nas:                  float
    severity:                 NASSeverity
    flags:                    List[str] = field(default_factory=list)
    notes:                    str       = ""

    @property
    def nas(self) -> float:
        return round(self.raw_nas, 2)


# ── MSIS-010: Credibility & Evidence Weighting ───────────────────────────────

@dataclass
class CEWScore:
    """Bayesian credibility weighting per claim (MSIS-010)."""
    claim_id:                str
    source_id:               str
    evidence_presence:       float   # 0–100 documents/data/primary sources
    citation_quality:        float   # 0–100
    corroboration_count:     int
    historical_accuracy:     float   # 0–100 source track record
    corrections_history:     float   # 0–100 (high = clean record)
    credibility_score:       float   # 0–100 Bayesian composite
    band:                    CredibilityBand
    confidence:              float   # 0–1
    notes:                   str     = ""


# ── MSIS-013: Media Influence Composite ───────────────────────────────────────

@dataclass
class MICScore:
    """MIC = weighted(NCI, NAS, CEW, ILM_mobilize, ANFE_centrality)."""
    topic:             str
    nci:               float
    nas:               float
    cew:               float
    ilm_mobilize:      float   # P(mobilize) × 100
    anfe_centrality:   float
    raw_mic:           float
    flags:             List[str] = field(default_factory=list)
    time_window:       str       = ""
    notes:             str       = ""

    @property
    def mic(self) -> float:
        return round(self.raw_mic, 2)


# ── Registry ─────────────────────────────────────────────────────────────────

@dataclass
class MSISRegistry:
    outlets:        Dict[str, Outlet]          = field(default_factory=dict)
    signals:        Dict[str, Signal]          = field(default_factory=dict)
    claims:         Dict[str, Claim]           = field(default_factory=dict)
    clusters:       Dict[str, ClaimCluster]    = field(default_factory=dict)
    spav_vectors:   Dict[str, SPAVVector]      = field(default_factory=dict)
    nci_scores:     Dict[str, NCIScore]        = field(default_factory=dict)
    ilm_scores:     Dict[str, ILMScore]        = field(default_factory=dict)
    anfe_metrics:   Dict[str, ANFEMetrics]     = field(default_factory=dict)
    affiliations:   Dict[str, FAMAffiliation]  = field(default_factory=dict)
    nas_scores:     Dict[str, NASScore]        = field(default_factory=dict)
    cew_scores:     Dict[str, CEWScore]        = field(default_factory=dict)
    mic_scores:     Dict[str, MICScore]        = field(default_factory=dict)

    def summary(self) -> Dict:
        return {
            "outlets":      len(self.outlets),
            "signals":      len(self.signals),
            "claims":       len(self.claims),
            "clusters":     len(self.clusters),
            "spav_vectors": len(self.spav_vectors),
            "nci_scores":   len(self.nci_scores),
            "ilm_scores":   len(self.ilm_scores),
            "anfe_metrics": len(self.anfe_metrics),
            "affiliations": len(self.affiliations),
            "nas_scores":   len(self.nas_scores),
            "cew_scores":   len(self.cew_scores),
            "mic_scores":   len(self.mic_scores),
        }

    def get_outlets_by_platform(self, platform: PlatformType) -> List[Outlet]:
        return [o for o in self.outlets.values() if o.platform == platform]

    def get_signals_by_source(self, source_id: str) -> List[Signal]:
        return [s for s in self.signals.values() if s.source_id == source_id]

    def get_claims_by_cluster(self, cluster_id: str) -> List[Claim]:
        return [c for c in self.claims.values() if c.cluster_id == cluster_id]
