"""
AIDDS — Adversarial Intelligence & Deception Detection System
Stack position 24 | final_output = "Adversarial Truth Intelligence Engine (ATIE)"

Algorithms: DPS_adv, FFLI, NPS_adv, MVS, ACI, ThreatScore
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ── Enums ─────────────────────────────────────────────────────────────────────

class DeceptionArchetype(Enum):
    FALSE_FLAG                   = "false_flag"
    NARRATIVE_FLOODING           = "narrative_flooding"
    CONTROLLED_OPPOSITION        = "controlled_opposition"
    SMEAR_CAMPAIGN               = "smear_campaign"
    STRATEGIC_LEAK               = "strategic_leak"
    INFORMATION_BLACKOUT         = "information_blackout"
    PLAUSIBLE_DENIABILITY_LAYERING = "plausible_deniability_layering"


class AdversarialDomain(Enum):
    MEDIA        = "media"
    FINANCE      = "finance"
    STATE        = "state"
    INTELLIGENCE = "intelligence"
    RELIGION     = "religion"
    PSYCHOLOGY   = "psychology"


class TeamSide(Enum):
    RED  = "red"
    BLUE = "blue"


class DPSLevel(Enum):
    ORGANIC            = "organic"           # 0–25
    LOW_DECEPTION      = "low_deception"     # 26–50
    SUSPECTED          = "suspected"         # 51–74
    LIKELY_DECEPTIVE   = "likely_deceptive"  # 75–89
    CONFIRMED_DECEPTIVE = "confirmed_deceptive"  # 90+


class FFLILevel(Enum):
    NO_INDICATOR = "no_indicator"  # 0–25
    WEAK         = "weak"          # 26–50
    MODERATE     = "moderate"      # 51–74
    STRONG       = "strong"        # 75–89
    DEFINITIVE   = "definitive"    # 90+


class NPSLevel(Enum):
    CLEAN               = "clean"               # 0–25
    LOW_POISONING       = "low_poisoning"       # 26–50
    MODERATE_POISONING  = "moderate_poisoning"  # 51–74
    HIGH_POISONING      = "high_poisoning"      # 75–89
    SATURATED           = "saturated"           # 90+


class MVSLevel(Enum):
    MINIMAL  = "minimal"   # 0–25
    LOW      = "low"       # 26–50
    MODERATE = "moderate"  # 51–74
    HIGH     = "high"      # 75–89
    CRITICAL = "critical"  # 90+


class ACILevel(Enum):
    PRIMITIVE           = "primitive"           # 0–25
    LOW_COMPLEXITY      = "low_complexity"      # 26–50
    MODERATE_COMPLEXITY = "moderate_complexity" # 51–74
    ADVANCED            = "advanced"            # 75–89
    SOPHISTICATED       = "sophisticated"       # 90+


class ThreatLevel(Enum):
    NEGLIGIBLE = "negligible"  # 0–25
    LOW        = "low"         # 26–50
    MODERATE   = "moderate"    # 51–74
    HIGH       = "high"        # 75–89
    CRITICAL   = "critical"    # 90+


# ── Level helpers ──────────────────────────────────────────────────────────────

def _dps_level(v: float) -> DPSLevel:
    if v <= 25: return DPSLevel.ORGANIC
    if v <= 50: return DPSLevel.LOW_DECEPTION
    if v <= 74: return DPSLevel.SUSPECTED
    if v <= 89: return DPSLevel.LIKELY_DECEPTIVE
    return DPSLevel.CONFIRMED_DECEPTIVE


def _ffli_level(v: float) -> FFLILevel:
    if v <= 25: return FFLILevel.NO_INDICATOR
    if v <= 50: return FFLILevel.WEAK
    if v <= 74: return FFLILevel.MODERATE
    if v <= 89: return FFLILevel.STRONG
    return FFLILevel.DEFINITIVE


def _nps_level(v: float) -> NPSLevel:
    if v <= 25: return NPSLevel.CLEAN
    if v <= 50: return NPSLevel.LOW_POISONING
    if v <= 74: return NPSLevel.MODERATE_POISONING
    if v <= 89: return NPSLevel.HIGH_POISONING
    return NPSLevel.SATURATED


def _mvs_level(v: float) -> MVSLevel:
    if v <= 25: return MVSLevel.MINIMAL
    if v <= 50: return MVSLevel.LOW
    if v <= 74: return MVSLevel.MODERATE
    if v <= 89: return MVSLevel.HIGH
    return MVSLevel.CRITICAL


def _aci_level(v: float) -> ACILevel:
    if v <= 25: return ACILevel.PRIMITIVE
    if v <= 50: return ACILevel.LOW_COMPLEXITY
    if v <= 74: return ACILevel.MODERATE_COMPLEXITY
    if v <= 89: return ACILevel.ADVANCED
    return ACILevel.SOPHISTICATED


def _threat_level(v: float) -> ThreatLevel:
    if v <= 25: return ThreatLevel.NEGLIGIBLE
    if v <= 50: return ThreatLevel.LOW
    if v <= 74: return ThreatLevel.MODERATE
    if v <= 89: return ThreatLevel.HIGH
    return ThreatLevel.CRITICAL


# ── Dataclasses ────────────────────────────────────────────────────────────────

@dataclass
class OperationRecord:
    op_id:      str
    name:       str
    domain:     AdversarialDomain
    archetype:  DeceptionArchetype
    description: str
    metadata:   Dict = field(default_factory=dict)


@dataclass
class DPSRecord:
    """Deception Probability Score.
    DPS_adv = max(0, min(100,
        (Inconsistency + StrategicBenefit + NarrativeTiming + SignalManipulation
         - VerifiedEvidence) / 5))
    """
    op_id:              str
    inconsistency:        float  # 0–100
    strategic_benefit:    float  # 0–100
    narrative_timing:     float  # 0–100
    signal_manipulation:  float  # 0–100
    verified_evidence:    float  # 0–100 (mitigator)
    dps:       float    = field(init=False)
    dps_level: DPSLevel = field(init=False)

    def __post_init__(self) -> None:
        raw = (
            self.inconsistency
            + self.strategic_benefit
            + self.narrative_timing
            + self.signal_manipulation
            - self.verified_evidence
        ) / 5.0
        self.dps = max(0.0, min(100.0, raw))
        self.dps_level = _dps_level(self.dps)


@dataclass
class FFLIRecord:
    """False Flag Likelihood Index.
    FFLI = mean(AttributionMismatch, BeneficiaryMismatch,
                CapabilityMismatch, NarrativeInconsistency)
    """
    op_id:                   str
    attribution_mismatch:    float  # 0–100
    beneficiary_mismatch:    float  # 0–100
    capability_mismatch:     float  # 0–100
    narrative_inconsistency: float  # 0–100
    ffli:       float     = field(init=False)
    ffli_level: FFLILevel = field(init=False)

    def __post_init__(self) -> None:
        self.ffli = statistics.mean([
            self.attribution_mismatch,
            self.beneficiary_mismatch,
            self.capability_mismatch,
            self.narrative_inconsistency,
        ])
        self.ffli_level = _ffli_level(self.ffli)


@dataclass
class NPSRecord:
    """Narrative Poisoning Score.
    NPS_adv = 0.30*contradictory_narratives + 0.20*high_volume_content
            + 0.25*confusion_amplification + 0.25*truth_dilution
    """
    op_id:                    str
    contradictory_narratives: float  # 0–100
    high_volume_content:      float  # 0–100
    confusion_amplification:  float  # 0–100
    truth_dilution:           float  # 0–100
    nps:       float    = field(init=False)
    nps_level: NPSLevel = field(init=False)

    def __post_init__(self) -> None:
        self.nps = (
            self.contradictory_narratives * 0.30
            + self.high_volume_content    * 0.20
            + self.confusion_amplification * 0.25
            + self.truth_dilution          * 0.25
        )
        self.nps_level = _nps_level(self.nps)


@dataclass
class MVSRecord:
    """Misdirection Vector Score.
    MVS = mean(AttentionShift, NarrativeCollision, SuppressionGap, DistractionPattern)
    """
    op_id:               str
    attention_shift:     float  # 0–100
    narrative_collision: float  # 0–100
    suppression_gap:     float  # 0–100
    distraction_pattern: float  # 0–100
    mvs:       float    = field(init=False)
    mvs_level: MVSLevel = field(init=False)

    def __post_init__(self) -> None:
        self.mvs = statistics.mean([
            self.attention_shift,
            self.narrative_collision,
            self.suppression_gap,
            self.distraction_pattern,
        ])
        self.mvs_level = _mvs_level(self.mvs)


@dataclass
class ACIRecord:
    """Adversarial Complexity Index.
    ACI = 0.30*multi_layer_coordination + 0.25*cross_domain_integration
        + 0.25*temporal_staging + 0.20*narrative_adaptability
    """
    op_id:                      str
    multi_layer_coordination:   float  # 0–100
    cross_domain_integration:   float  # 0–100
    temporal_staging:           float  # 0–100
    narrative_adaptability:     float  # 0–100
    aci:       float    = field(init=False)
    aci_level: ACILevel = field(init=False)

    def __post_init__(self) -> None:
        self.aci = (
            self.multi_layer_coordination * 0.30
            + self.cross_domain_integration * 0.25
            + self.temporal_staging         * 0.25
            + self.narrative_adaptability   * 0.20
        )
        self.aci_level = _aci_level(self.aci)


@dataclass
class ThreatScoreRecord:
    """Composite adversarial threat score.
    threat_score = mean(dps, ffli, nps, mvs, aci)
    """
    op_id:        str
    dps:          float
    ffli:         float
    nps:          float
    mvs:          float
    aci:          float
    threat_score: float       = field(init=False)
    threat_level: ThreatLevel = field(init=False)

    def __post_init__(self) -> None:
        self.threat_score = statistics.mean([
            self.dps, self.ffli, self.nps, self.mvs, self.aci
        ])
        self.threat_level = _threat_level(self.threat_score)


# ── Registry ───────────────────────────────────────────────────────────────────

@dataclass
class AIDDSRegistry:
    operations:    Dict[str, OperationRecord]   = field(default_factory=dict)
    dps_records:   Dict[str, DPSRecord]         = field(default_factory=dict)
    ffli_records:  Dict[str, FFLIRecord]        = field(default_factory=dict)
    nps_records:   Dict[str, NPSRecord]         = field(default_factory=dict)
    mvs_records:   Dict[str, MVSRecord]         = field(default_factory=dict)
    aci_records:   Dict[str, ACIRecord]         = field(default_factory=dict)
    threat_records: Dict[str, ThreatScoreRecord] = field(default_factory=dict)

    def add(
        self,
        op:   OperationRecord,
        dps:  DPSRecord,
        ffli: FFLIRecord,
        nps:  NPSRecord,
        mvs:  MVSRecord,
        aci:  ACIRecord,
    ) -> ThreatScoreRecord:
        oid = op.op_id
        self.operations[oid]   = op
        self.dps_records[oid]  = dps
        self.ffli_records[oid] = ffli
        self.nps_records[oid]  = nps
        self.mvs_records[oid]  = mvs
        self.aci_records[oid]  = aci
        threat = ThreatScoreRecord(
            op_id=oid,
            dps=dps.dps, ffli=ffli.ffli,
            nps=nps.nps, mvs=mvs.mvs, aci=aci.aci,
        )
        self.threat_records[oid] = threat
        return threat

    def __len__(self) -> int:
        return len(self.operations)
