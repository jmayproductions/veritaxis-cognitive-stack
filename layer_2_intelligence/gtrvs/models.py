"""GTRVS models — enums, dataclasses, and registry for the Ground Truth & Reality Verification System.

Stack Position 22 — Final arbitration layer above CNDFIS.
Final output: Total Reality Intelligence Engine (TRIE).
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional


# ── Enumerations ──────────────────────────────────────────────────────────────

class GTCSLevel(Enum):
    """Ground Truth Confidence Score tier."""
    UNVERIFIED          = "unverified"           # 0–25
    LOW_CONFIDENCE      = "low_confidence"        # 26–50
    MODERATE_CONFIDENCE = "moderate_confidence"   # 51–74
    HIGH_CONFIDENCE     = "high_confidence"       # 75–89
    VERIFIED            = "verified"              # 90–100


class HSILevel(Enum):
    """Hypothesis Stability Index tier."""
    FRAGILE  = "fragile"   # 0–25
    UNSTABLE = "unstable"  # 26–50
    STABLE   = "stable"    # 51–74
    ROBUST   = "robust"    # 75–89
    ANCHORED = "anchored"  # 90–100


class CDSLevel(Enum):
    """Contradiction Density Score tier (0–1 scale)."""
    LOW_DENSITY      = "low_density"       # 0.00–0.25
    MODERATE_DENSITY = "moderate_density"  # 0.26–0.50
    HIGH_DENSITY     = "high_density"      # 0.51–0.75
    CRITICAL_DENSITY = "critical_density"  # 0.76–1.00


class EISLevel(Enum):
    """Evidence Integrity Score tier."""
    COMPROMISED = "compromised"  # 0–25
    WEAK        = "weak"         # 26–50
    MODERATE    = "moderate"     # 51–74
    STRONG      = "strong"       # 75–89
    PRISTINE    = "pristine"     # 90–100


class CCTLevel(Enum):
    """Coincidence vs Coordination Test tier."""
    COINCIDENTAL = "coincidental"  # 0–24
    AMBIGUOUS    = "ambiguous"     # 25–49
    SUGGESTIVE   = "suggestive"    # 50–74
    COORDINATED  = "coordinated"   # 75–100


class IntegrityLevel(Enum):
    """Reality Integrity Firewall score tier."""
    COMPROMISED = "compromised"  # 0–25
    LOW         = "low"          # 26–50
    MODERATE    = "moderate"     # 51–74
    HIGH        = "high"         # 75–89
    PRISTINE    = "pristine"     # 90–100


class TruthArchetype(Enum):
    """Final truth resolution outcome — six possible verdicts."""
    VERIFIED_TRUE    = "verified_true"
    LIKELY_TRUE      = "likely_true"
    UNCERTAIN        = "uncertain"
    LIKELY_FALSE     = "likely_false"
    DISPROVEN        = "disproven"
    INSUFFICIENT_DATA = "insufficient_data"


# ── Level helper functions ────────────────────────────────────────────────────

def _gtcs_level(v: float) -> GTCSLevel:
    if v >= 90: return GTCSLevel.VERIFIED
    if v >= 75: return GTCSLevel.HIGH_CONFIDENCE
    if v >= 51: return GTCSLevel.MODERATE_CONFIDENCE
    if v >= 26: return GTCSLevel.LOW_CONFIDENCE
    return GTCSLevel.UNVERIFIED


def _hsi_level(v: float) -> HSILevel:
    if v >= 90: return HSILevel.ANCHORED
    if v >= 75: return HSILevel.ROBUST
    if v >= 51: return HSILevel.STABLE
    if v >= 26: return HSILevel.UNSTABLE
    return HSILevel.FRAGILE


def _cds_level(v: float) -> CDSLevel:
    if v >= 0.76: return CDSLevel.CRITICAL_DENSITY
    if v >= 0.51: return CDSLevel.HIGH_DENSITY
    if v >= 0.26: return CDSLevel.MODERATE_DENSITY
    return CDSLevel.LOW_DENSITY


def _eis_level(v: float) -> EISLevel:
    if v >= 90: return EISLevel.PRISTINE
    if v >= 75: return EISLevel.STRONG
    if v >= 51: return EISLevel.MODERATE
    if v >= 26: return EISLevel.WEAK
    return EISLevel.COMPROMISED


def _cct_level(v: float) -> CCTLevel:
    if v >= 75: return CCTLevel.COORDINATED
    if v >= 50: return CCTLevel.SUGGESTIVE
    if v >= 25: return CCTLevel.AMBIGUOUS
    return CCTLevel.COINCIDENTAL


def _integrity_level(v: float) -> IntegrityLevel:
    if v >= 90: return IntegrityLevel.PRISTINE
    if v >= 75: return IntegrityLevel.HIGH
    if v >= 51: return IntegrityLevel.MODERATE
    if v >= 26: return IntegrityLevel.LOW
    return IntegrityLevel.COMPROMISED


def _truth_archetype(gtcs: float, cds: float) -> TruthArchetype:
    """Derive final truth verdict from GTCS confidence score and CDS density."""
    if gtcs >= 80.0:
        return TruthArchetype.VERIFIED_TRUE
    if gtcs >= 55.0:
        return TruthArchetype.LIKELY_TRUE
    if gtcs >= 35.0:
        return TruthArchetype.UNCERTAIN
    if gtcs >= 15.0:
        return TruthArchetype.LIKELY_FALSE
    if cds >= 0.5:
        return TruthArchetype.DISPROVEN
    return TruthArchetype.INSUFFICIENT_DATA


# ── Dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class ClaimRecord:
    """Metadata for a testable truth claim."""
    claim_id:    str
    name:        str
    description: str
    domain:      str           # e.g. scientific, intelligence, geopolitical
    source_count: int


@dataclass
class GTCSRecord:
    """Ground Truth Confidence Score.

    GTCS = max(0, min(100,
        (WeightedEvidence + SignalConvergence + CrossDomainConsistency
         − Contradictions − UncertaintyPenalty) / 3))
    """
    weighted_evidence:       float
    signal_convergence:      float
    cross_domain_consistency: float
    contradictions:          float
    uncertainty_penalty:     float
    gtcs:       float    = field(init=False)
    gtcs_level: GTCSLevel = field(init=False)

    def __post_init__(self):
        self.gtcs = max(0.0, min(100.0, (
            self.weighted_evidence
            + self.signal_convergence
            + self.cross_domain_consistency
            - self.contradictions
            - self.uncertainty_penalty
        ) / 3.0))
        self.gtcs_level = _gtcs_level(self.gtcs)


@dataclass
class HSIRecord:
    """Hypothesis Stability Index.

    HSI = (ConsistencyOverTime + ResistanceToNewData + LowVolatility) / 3
    """
    consistency_over_time:   float
    resistance_to_new_data:  float
    low_volatility:          float
    hsi:       float    = field(init=False)
    hsi_level: HSILevel  = field(init=False)

    def __post_init__(self):
        self.hsi = (self.consistency_over_time + self.resistance_to_new_data + self.low_volatility) / 3.0
        self.hsi_level = _hsi_level(self.hsi)


@dataclass
class CDSRecord:
    """Contradiction Density Score.

    CDS = contradiction_count / total_signals  (range 0–1)
    """
    contradiction_count: int
    total_signals:       int
    cds:       float    = field(init=False)
    cds_level: CDSLevel  = field(init=False)

    def __post_init__(self):
        self.cds = self.contradiction_count / max(self.total_signals, 1)
        self.cds_level = _cds_level(self.cds)


@dataclass
class EISRecord:
    """Evidence Integrity Score.

    EIS = mean(source_credibility, verification_level, independence, chain_of_custody)
    """
    source_credibility: float
    verification_level: float
    independence:       float
    chain_of_custody:   float
    eis:       float    = field(init=False)
    eis_level: EISLevel  = field(init=False)

    def __post_init__(self):
        self.eis = (self.source_credibility + self.verification_level
                    + self.independence + self.chain_of_custody) / 4.0
        self.eis_level = _eis_level(self.eis)


@dataclass
class CCTRecord:
    """Coincidence vs Coordination Test.

    CCT = (StatisticalProbability + ActorLinkage + TimingCorrelation) / 3
    """
    statistical_probability: float
    actor_linkage:           float
    timing_correlation:      float
    cct:       float    = field(init=False)
    cct_level: CCTLevel  = field(init=False)

    def __post_init__(self):
        self.cct = (self.statistical_probability + self.actor_linkage + self.timing_correlation) / 3.0
        self.cct_level = _cct_level(self.cct)


@dataclass
class IntegrityRecord:
    """Reality Integrity Firewall score.

    IntegrityScore = sum of 5 rule components (each 0–20) → 0–100.
    """
    narrative_rejection:      float   # 0–20
    cross_domain_validation:  float   # 0–20
    source_quality:           float   # 0–20
    uncertainty_flagging:     float   # 0–20
    binary_avoidance:         float   # 0–20
    integrity_score:  float         = field(init=False)
    integrity_level:  IntegrityLevel = field(init=False)

    def __post_init__(self):
        self.integrity_score = (
            self.narrative_rejection
            + self.cross_domain_validation
            + self.source_quality
            + self.uncertainty_flagging
            + self.binary_avoidance
        )
        self.integrity_level = _integrity_level(self.integrity_score)


@dataclass
class GTIRRecord:
    """Ground Truth Intelligence Report — composite final record.

    Computed automatically by GTRVSRegistry.add(); not constructed directly in production code.
    """
    gtcs:             float
    hsi:              float
    cds:              float
    eis:              float
    cct:              float
    integrity_score:  float
    archetype:        TruthArchetype = field(init=False)
    gtcs_level:       GTCSLevel      = field(init=False)
    hsi_level:        HSILevel       = field(init=False)
    cds_level:        CDSLevel       = field(init=False)
    eis_level:        EISLevel       = field(init=False)
    cct_level:        CCTLevel       = field(init=False)
    integrity_level:  IntegrityLevel = field(init=False)

    def __post_init__(self):
        self.gtcs_level      = _gtcs_level(self.gtcs)
        self.hsi_level       = _hsi_level(self.hsi)
        self.cds_level       = _cds_level(self.cds)
        self.eis_level       = _eis_level(self.eis)
        self.cct_level       = _cct_level(self.cct)
        self.integrity_level = _integrity_level(self.integrity_score)
        self.archetype       = _truth_archetype(self.gtcs, self.cds)


# ── Registry ──────────────────────────────────────────────────────────────────

class GTRVSRegistry:
    """Central store for all GTRVS claim records and computed GTIR composites."""

    def __init__(self):
        self.claims:            Dict[str, ClaimRecord]     = {}
        self.gtcs_records:      Dict[str, GTCSRecord]      = {}
        self.hsi_records:       Dict[str, HSIRecord]       = {}
        self.cds_records:       Dict[str, CDSRecord]       = {}
        self.eis_records:       Dict[str, EISRecord]       = {}
        self.cct_records:       Dict[str, CCTRecord]       = {}
        self.integrity_records: Dict[str, IntegrityRecord] = {}
        self.gtir_records:      Dict[str, GTIRRecord]      = {}

    def add(
        self,
        claim:       ClaimRecord,
        gtcs_r:      GTCSRecord,
        hsi_r:       HSIRecord,
        cds_r:       CDSRecord,
        eis_r:       EISRecord,
        cct_r:       CCTRecord,
        integrity_r: IntegrityRecord,
    ) -> None:
        """Register a claim and auto-compute its GTIR composite record."""
        cid = claim.claim_id
        self.claims[cid]            = claim
        self.gtcs_records[cid]      = gtcs_r
        self.hsi_records[cid]       = hsi_r
        self.cds_records[cid]       = cds_r
        self.eis_records[cid]       = eis_r
        self.cct_records[cid]       = cct_r
        self.integrity_records[cid] = integrity_r
        self.gtir_records[cid]      = GTIRRecord(
            gtcs            = gtcs_r.gtcs,
            hsi             = hsi_r.hsi,
            cds             = cds_r.cds,
            eis             = eis_r.eis,
            cct             = cct_r.cct,
            integrity_score = integrity_r.integrity_score,
        )


__all__ = [
    "GTCSLevel", "HSILevel", "CDSLevel", "EISLevel", "CCTLevel",
    "IntegrityLevel", "TruthArchetype",
    "_gtcs_level", "_hsi_level", "_cds_level", "_eis_level", "_cct_level",
    "_integrity_level", "_truth_archetype",
    "ClaimRecord", "GTCSRecord", "HSIRecord", "CDSRecord", "EISRecord",
    "CCTRecord", "IntegrityRecord", "GTIRRecord",
    "GTRVSRegistry",
]
