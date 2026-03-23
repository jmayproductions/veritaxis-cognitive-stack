"""
CSIADS — Crowd Signal Intelligence & Authenticity Detection System
Stack position 25 | final_output = "Crowd Intelligence Report (CIR)"

Algorithms: AS, TPS, BCDS, CSV, TCS, CHG
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Enums ─────────────────────────────────────────────────────────────────────

class Platform(Enum):
    YOUTUBE   = "youtube"
    REDDIT    = "reddit"
    TWITTER_X = "twitter_x"
    FACEBOOK  = "facebook"
    NEWS_SITE = "news_site"
    FORUMS    = "forums"


class CommentArchetype(Enum):
    ORGANIC_CONSENSUS   = "organic_consensus"
    POLARIZED_DEBATE    = "polarized_debate"
    BOT_AMPLIFICATION   = "bot_amplification"
    TROLL_FLOODING      = "troll_flooding"
    NARRATIVE_SEEDING   = "narrative_seeding"
    SUPPRESSED_DISCUSSION = "suppressed_discussion"


class ASLevel(Enum):
    """Authenticity Score levels (spec-defined boundaries)."""
    BOT_FAKE    = "bot_fake"    # 0–20
    SUSPICIOUS  = "suspicious"  # 21–50
    LIKELY_REAL = "likely_real" # 51–80
    AUTHENTIC   = "authentic"   # 81–100


class TPSLevel(Enum):
    MINIMAL      = "minimal"       # 0–25
    LOW          = "low"           # 26–50
    MODERATE     = "moderate"      # 51–74
    HIGH         = "high"          # 75–89
    EXTREME_TROLL = "extreme_troll" # 90+


class BCDSLevel(Enum):
    ORGANIC               = "organic"               # 0–25
    LOW_COORDINATION      = "low_coordination"      # 26–50
    MODERATE_COORDINATION = "moderate_coordination" # 51–74
    HIGH_COORDINATION     = "high_coordination"     # 75–89
    CONFIRMED_BOT         = "confirmed_bot"         # 90+


class TCSLevel(Enum):
    DISPERSED            = "dispersed"            # 0–25
    WEAK_CONVERGENCE     = "weak_convergence"     # 26–50
    MODERATE_CONVERGENCE = "moderate_convergence" # 51–74
    STRONG_CONVERGENCE   = "strong_convergence"   # 75–89
    DOMINANT_NARRATIVE   = "dominant_narrative"   # 90+


# ── Level helpers ──────────────────────────────────────────────────────────────

def _as_level(v: float) -> ASLevel:
    if v <= 20: return ASLevel.BOT_FAKE
    if v <= 50: return ASLevel.SUSPICIOUS
    if v <= 80: return ASLevel.LIKELY_REAL
    return ASLevel.AUTHENTIC


def _tps_level(v: float) -> TPSLevel:
    if v <= 25: return TPSLevel.MINIMAL
    if v <= 50: return TPSLevel.LOW
    if v <= 74: return TPSLevel.MODERATE
    if v <= 89: return TPSLevel.HIGH
    return TPSLevel.EXTREME_TROLL


def _bcds_level(v: float) -> BCDSLevel:
    if v <= 25: return BCDSLevel.ORGANIC
    if v <= 50: return BCDSLevel.LOW_COORDINATION
    if v <= 74: return BCDSLevel.MODERATE_COORDINATION
    if v <= 89: return BCDSLevel.HIGH_COORDINATION
    return BCDSLevel.CONFIRMED_BOT


def _tcs_level(v: float) -> TCSLevel:
    if v <= 25: return TCSLevel.DISPERSED
    if v <= 50: return TCSLevel.WEAK_CONVERGENCE
    if v <= 74: return TCSLevel.MODERATE_CONVERGENCE
    if v <= 89: return TCSLevel.STRONG_CONVERGENCE
    return TCSLevel.DOMINANT_NARRATIVE


# ── Dataclasses ────────────────────────────────────────────────────────────────

@dataclass
class EcosystemRecord:
    eco_id:      str
    name:        str
    platform:    Platform
    archetype:   CommentArchetype
    description: str
    total_comments: int = 0


@dataclass
class ASRecord:
    """Authenticity Score.
    AS = max(0, min(100,
        (BehaviorConsistency + LinguisticNaturalness + AccountHistory
         + InteractionPattern - BotSignals - CoordinationSignals) / 6))
    """
    eco_id:                 str
    behavior_consistency:   float  # 0–100
    linguistic_naturalness: float  # 0–100
    account_history:        float  # 0–100
    interaction_pattern:    float  # 0–100
    bot_signals:            float  # 0–100 (detractor)
    coordination_signals:   float  # 0–100 (detractor)
    as_score: float   = field(init=False)
    as_level: ASLevel = field(init=False)

    def __post_init__(self) -> None:
        raw = (
            self.behavior_consistency
            + self.linguistic_naturalness
            + self.account_history
            + self.interaction_pattern
            - self.bot_signals
            - self.coordination_signals
        ) / 6.0
        self.as_score = max(0.0, min(100.0, raw))
        self.as_level = _as_level(self.as_score)


@dataclass
class TPSRecord:
    """Troll/Provocation Score.
    TPS = EEL*0.25 + RaT*0.20 + EB*0.20 + OTI*0.15 + PT*0.20
    """
    eco_id:                      str
    extreme_emotional_language:  float  # 0–100
    repetition_across_threads:   float  # 0–100
    engagement_baiting:          float  # 0–100
    off_topic_injection:         float  # 0–100
    polarization_triggers:       float  # 0–100
    tps:       float    = field(init=False)
    tps_level: TPSLevel = field(init=False)

    def __post_init__(self) -> None:
        self.tps = (
            self.extreme_emotional_language * 0.25
            + self.repetition_across_threads  * 0.20
            + self.engagement_baiting          * 0.20
            + self.off_topic_injection         * 0.15
            + self.polarization_triggers       * 0.20
        )
        self.tps_level = _tps_level(self.tps)


@dataclass
class BCDSRecord:
    """Bot & Coordination Detection Score.
    BCDS = PS*0.30 + TS*0.25 + ACP*0.25 + NGD*0.20
    """
    eco_id:                    str
    posting_synchronicity:     float  # 0–100
    text_similarity:           float  # 0–100
    account_creation_patterns: float  # 0–100
    network_graph_density:     float  # 0–100
    bcds:       float     = field(init=False)
    bcds_level: BCDSLevel = field(init=False)

    def __post_init__(self) -> None:
        self.bcds = (
            self.posting_synchronicity     * 0.30
            + self.text_similarity           * 0.25
            + self.account_creation_patterns * 0.25
            + self.network_graph_density     * 0.20
        )
        self.bcds_level = _bcds_level(self.bcds)


@dataclass
class CSVRecord:
    """Crowd Sentiment Vector — 4D, computed from AS-filtered comments only."""
    eco_id:           str
    positive_negative: float  # 0–100, 50 = neutral
    trust_distrust:    float  # 0–100, 0 = max distrust
    fear_confidence:   float  # 0–100, 0 = max fear
    agreement_dissent: float  # 0–100, 0 = max dissent

    @property
    def vector(self) -> List[float]:
        return [
            self.positive_negative,
            self.trust_distrust,
            self.fear_confidence,
            self.agreement_dissent,
        ]


@dataclass
class TCSRecord:
    """Theme Convergence Score.
    TCS = ClusterDensity * AuthenticityWeight / 100
    """
    eco_id:              str
    cluster_density:     float  # 0–100
    authenticity_weight: float  # 0–100
    tcs:       float    = field(init=False)
    tcs_level: TCSLevel = field(init=False)

    def __post_init__(self) -> None:
        self.tcs = (self.cluster_density * self.authenticity_weight) / 100.0
        self.tcs_level = _tcs_level(self.tcs)


@dataclass
class HypothesisRecord:
    """Output of CHG — a probabilistic signal, NEVER treated as truth."""
    source_eco_id: str
    hypothesis:    str
    support_score: float        # 0–100 (from TCS)
    confidence:    float        # 0–1 (from normalized AS)
    evidence_links: List[str]  = field(default_factory=list)
    is_validated:  bool        = False  # External validation only


@dataclass
class CSIADSRegistry:
    ecosystems:  Dict[str, EcosystemRecord] = field(default_factory=dict)
    as_records:  Dict[str, ASRecord]        = field(default_factory=dict)
    tps_records: Dict[str, TPSRecord]       = field(default_factory=dict)
    bcds_records: Dict[str, BCDSRecord]     = field(default_factory=dict)
    csv_records: Dict[str, CSVRecord]       = field(default_factory=dict)
    tcs_records: Dict[str, TCSRecord]       = field(default_factory=dict)

    def add(
        self,
        eco:  EcosystemRecord,
        as_r: ASRecord,
        tps_r: TPSRecord,
        bcds_r: BCDSRecord,
        csv_r: CSVRecord,
        tcs_r: TCSRecord,
    ) -> None:
        eid = eco.eco_id
        self.ecosystems[eid]  = eco
        self.as_records[eid]  = as_r
        self.tps_records[eid] = tps_r
        self.bcds_records[eid] = bcds_r
        self.csv_records[eid] = csv_r
        self.tcs_records[eid] = tcs_r

    def __len__(self) -> int:
        return len(self.ecosystems)
