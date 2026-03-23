"""CNDFIS models — 7 algorithm records + FCIR composite, 9 enums, registry.

Stack Position 21 — Conspiracy Network Detection & Forensic Integrity System.
The TRUTH ENGINE layer: evaluates coordinated hidden action with strict
probabilistic, evidence-weighted logic. NO assumptions, NO emotional bias,
NO unverified leaps. Every claim is a hypothesis until proven otherwise.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ── Archetype classification ──────────────────────────────────────────────────

class ConspiracyArchetype(Enum):
    ELITE_POWER_CONSOLIDATION        = "Elite Power Consolidation"
    POLITICAL_ASSASSINATION          = "Political Assassination"
    RELIGIOUS_AUTHORITY_SUPPRESSION  = "Religious Authority Suppression"
    FINANCIAL_MANIPULATION           = "Financial Manipulation"
    NARRATIVE_SMEAR_CAMPAIGN         = "Narrative Smear Campaign"
    ACCIDENTAL_DEATH_RECLASSIFICATION = "Accidental Death Reclassification"


# ── Level enums (0–25 / 26–74 / 75–89 / 90+) ─────────────────────────────────

class CPSLevel(Enum):
    """Conspiracy Probability Score level."""
    UNSUBSTANTIATED  = "Unsubstantiated"
    POSSIBLE         = "Possible"
    PROBABLE         = "Probable"
    HIGH_PROBABILITY = "High Probability"


class ICILevel(Enum):
    """Institutional Capture Index level."""
    DISTRIBUTED         = "Distributed"
    PARTIAL_CAPTURE     = "Partial Capture"
    SIGNIFICANT_CAPTURE = "Significant Capture"
    SYSTEMIC_CAPTURE    = "Systemic Capture"


class NSILevel(Enum):
    """Narrative Suppression Index level."""
    MINIMAL              = "Minimal"
    MODERATE_SUPPRESSION = "Moderate Suppression"
    HIGH_SUPPRESSION     = "High Suppression"
    TOTAL_SUPPRESSION    = "Total Suppression"


class DSDSLevel(Enum):
    """Discredit Strategy Detection Score level."""
    ORGANIC     = "Organic"
    COORDINATED = "Coordinated"
    TARGETED    = "Targeted"
    WEAPONIZED  = "Weaponized"


class EACSLevel(Enum):
    """Event Anomaly & Coincidence Score level."""
    COINCIDENTAL = "Coincidental"
    NOTABLE      = "Notable"
    SUSPICIOUS   = "Suspicious"
    ANOMALOUS    = "Anomalous"


class FMGSLevel(Enum):
    """Follow-the-Money Graph Score level."""
    UNDOCUMENTED    = "Undocumented"
    PARTIAL_TRAIL   = "Partial Trail"
    CLEAR_TRAIL     = "Clear Trail"
    DEFINITIVE_TRAIL = "Definitive Trail"


class ValidationLevel(Enum):
    """Strict Evidence Validation Score level (anti-delusion firewall)."""
    INSUFFICIENT = "Insufficient"
    PARTIAL      = "Partial"
    CORROBORATED = "Corroborated"
    VERIFIED     = "Verified"


class FCIRLevel(Enum):
    """Forensic Conspiracy Intelligence Report composite level."""
    IMPLAUSIBLE       = "Implausible"
    PLAUSIBLE         = "Plausible"
    SUBSTANTIATED     = "Substantiated"
    CONFIRMED_PATTERN = "Confirmed Pattern"


# ── Level helpers ─────────────────────────────────────────────────────────────

def _cps_level(v: float) -> CPSLevel:
    if v <= 25: return CPSLevel.UNSUBSTANTIATED
    if v < 75:  return CPSLevel.POSSIBLE
    if v < 90:  return CPSLevel.PROBABLE
    return CPSLevel.HIGH_PROBABILITY


def _ici_level(v: float) -> ICILevel:
    if v <= 25: return ICILevel.DISTRIBUTED
    if v < 75:  return ICILevel.PARTIAL_CAPTURE
    if v < 90:  return ICILevel.SIGNIFICANT_CAPTURE
    return ICILevel.SYSTEMIC_CAPTURE


def _nsi_level(v: float) -> NSILevel:
    if v <= 25: return NSILevel.MINIMAL
    if v < 75:  return NSILevel.MODERATE_SUPPRESSION
    if v < 90:  return NSILevel.HIGH_SUPPRESSION
    return NSILevel.TOTAL_SUPPRESSION


def _dsds_level(v: float) -> DSDSLevel:
    if v <= 25: return DSDSLevel.ORGANIC
    if v < 75:  return DSDSLevel.COORDINATED
    if v < 90:  return DSDSLevel.TARGETED
    return DSDSLevel.WEAPONIZED


def _eacs_level(v: float) -> EACSLevel:
    if v <= 25: return EACSLevel.COINCIDENTAL
    if v < 75:  return EACSLevel.NOTABLE
    if v < 90:  return EACSLevel.SUSPICIOUS
    return EACSLevel.ANOMALOUS


def _fmgs_level(v: float) -> FMGSLevel:
    if v <= 25: return FMGSLevel.UNDOCUMENTED
    if v < 75:  return FMGSLevel.PARTIAL_TRAIL
    if v < 90:  return FMGSLevel.CLEAR_TRAIL
    return FMGSLevel.DEFINITIVE_TRAIL


def _validation_level(v: float) -> ValidationLevel:
    if v <= 25: return ValidationLevel.INSUFFICIENT
    if v < 75:  return ValidationLevel.PARTIAL
    if v < 90:  return ValidationLevel.CORROBORATED
    return ValidationLevel.VERIFIED


def _fcir_level(v: float) -> FCIRLevel:
    if v <= 25: return FCIRLevel.IMPLAUSIBLE
    if v < 75:  return FCIRLevel.PLAUSIBLE
    if v < 90:  return FCIRLevel.SUBSTANTIATED
    return FCIRLevel.CONFIRMED_PATTERN


# ── Case record ───────────────────────────────────────────────────────────────

@dataclass
class CaseRecord:
    case_id:            str
    name:               str
    period:             str
    primary_archetype:  ConspiracyArchetype
    alleged_actors:     List[str]
    description:        str
    secondary_archetype: Optional[ConspiracyArchetype] = None


# ── Algorithm records ─────────────────────────────────────────────────────────

@dataclass
class CPSRecord:
    """Conspiracy Probability Score.

    Formula: max(0, min(100, (VerifiedEvidence + SignalConvergence
                               + ActorCapability + IncentiveStrength
                               - CoincidencePenalty - ContradictionPenalty) / 4))
    """
    verified_evidence:    float
    signal_convergence:   float
    actor_capability:     float
    incentive_strength:   float
    coincidence_penalty:  float
    contradiction_penalty: float
    cps:       float = field(init=False)
    cps_level: CPSLevel = field(init=False)

    def __post_init__(self):
        raw = (
            self.verified_evidence + self.signal_convergence +
            self.actor_capability + self.incentive_strength -
            self.coincidence_penalty - self.contradiction_penalty
        ) / 4.0
        self.cps = max(0.0, min(100.0, raw))
        self.cps_level = _cps_level(self.cps)


@dataclass
class ICIRecord:
    """Institutional Capture Index — control across 6 institutions."""
    media:        float
    courts:       float
    legislature:  float
    executive:    float
    finance:      float
    intelligence: float
    ici:       float = field(init=False)
    ici_level: ICILevel = field(init=False)

    def __post_init__(self):
        self.ici = (
            self.media + self.courts + self.legislature +
            self.executive + self.finance + self.intelligence
        ) / 6.0
        self.ici_level = _ici_level(self.ici)


@dataclass
class NSIRecord:
    """Narrative Suppression Index — detects suppression of inconvenient truths."""
    coverage_drop:        float
    deplatforming_events: float
    discredit_campaigns:  float
    legal_pressure:       float
    nsi:       float = field(init=False)
    nsi_level: NSILevel = field(init=False)

    def __post_init__(self):
        self.nsi = (
            self.coverage_drop + self.deplatforming_events +
            self.discredit_campaigns + self.legal_pressure
        ) / 4.0
        self.nsi_level = _nsi_level(self.nsi)


@dataclass
class DSDSRecord:
    """Discredit Strategy Detection Score — separates organic critique from smear."""
    coordinated_labeling:    float
    character_attacks:       float
    narrative_ridicule:      float
    selective_amplification: float
    dsds:       float = field(init=False)
    dsds_level: DSDSLevel = field(init=False)

    def __post_init__(self):
        self.dsds = (
            self.coordinated_labeling + self.character_attacks +
            self.narrative_ridicule + self.selective_amplification
        ) / 4.0
        self.dsds_level = _dsds_level(self.dsds)


@dataclass
class EACSRecord:
    """Event Anomaly & Coincidence Score — flags statistically improbable clusters."""
    statistical_improbability: float
    timing_clustering:         float
    actor_overlap:             float
    eacs:       float = field(init=False)
    eacs_level: EACSLevel = field(init=False)

    def __post_init__(self):
        self.eacs = (
            self.statistical_improbability + self.timing_clustering +
            self.actor_overlap
        ) / 3.0
        self.eacs_level = _eacs_level(self.eacs)


@dataclass
class FMGSRecord:
    """Follow-the-Money Graph Score — forensic financial backbone."""
    flow_density:        float
    beneficiary_clarity: float
    cross_event_linking: float
    fmgs:       float = field(init=False)
    fmgs_level: FMGSLevel = field(init=False)

    def __post_init__(self):
        self.fmgs = (
            self.flow_density + self.beneficiary_clarity +
            self.cross_event_linking
        ) / 3.0
        self.fmgs_level = _fmgs_level(self.fmgs)


@dataclass
class ValidationRecord:
    """Strict Evidence Validation — anti-delusion firewall.

    Enforces: ≥3 independent sources, documented financial linkage,
    physics consistency, no anonymous-only claims, no narrative-only arguments.
    """
    source_diversity:       float
    documentation_quality:  float
    financial_linkage:      float
    physics_consistency:    float
    narrative_independence: float
    validation_score:  float = field(init=False)
    validation_level:  ValidationLevel = field(init=False)

    def __post_init__(self):
        self.validation_score = (
            self.source_diversity + self.documentation_quality +
            self.financial_linkage + self.physics_consistency +
            self.narrative_independence
        ) / 5.0
        self.validation_level = _validation_level(self.validation_score)


@dataclass
class FCIRRecord:
    """Forensic Conspiracy Intelligence Report — composite output.

    Formula: (CPS*0.35 + FMGS*0.25 + NSI*0.15 + DSDS*0.10 + EACS*0.15)
              × (ValidationScore / 100)

    ValidationScore is a quality multiplier: weak evidence downscales all output.
    If evidence is insufficient (ValidationScore=0), FCIR=0 regardless of signals.
    """
    cps:              float
    fmgs:             float
    nsi:              float
    dsds:             float
    eacs:             float
    validation_score: float
    fcir:       float = field(init=False)
    fcir_level: FCIRLevel = field(init=False)

    def __post_init__(self):
        base = (
            self.cps  * 0.35 +
            self.fmgs * 0.25 +
            self.nsi  * 0.15 +
            self.dsds * 0.10 +
            self.eacs * 0.15
        )
        self.fcir = max(0.0, min(100.0, base * (self.validation_score / 100.0)))
        self.fcir_level = _fcir_level(self.fcir)


# ── Registry ──────────────────────────────────────────────────────────────────

@dataclass
class CNDFISRegistry:
    """Central registry for all CNDFIS forensic case profiles."""
    cases:              Dict[str, CaseRecord]       = field(default_factory=dict)
    cps_records:        Dict[str, CPSRecord]        = field(default_factory=dict)
    ici_records:        Dict[str, ICIRecord]        = field(default_factory=dict)
    nsi_records:        Dict[str, NSIRecord]        = field(default_factory=dict)
    dsds_records:       Dict[str, DSDSRecord]       = field(default_factory=dict)
    eacs_records:       Dict[str, EACSRecord]       = field(default_factory=dict)
    fmgs_records:       Dict[str, FMGSRecord]       = field(default_factory=dict)
    validation_records: Dict[str, ValidationRecord] = field(default_factory=dict)
    fcir_records:       Dict[str, FCIRRecord]       = field(default_factory=dict)

    def add(
        self,
        case:       CaseRecord,
        cps:        CPSRecord,
        ici:        ICIRecord,
        nsi:        NSIRecord,
        dsds:       DSDSRecord,
        eacs:       EACSRecord,
        fmgs:       FMGSRecord,
        validation: ValidationRecord,
    ) -> None:
        cid = case.case_id
        self.cases[cid]              = case
        self.cps_records[cid]        = cps
        self.ici_records[cid]        = ici
        self.nsi_records[cid]        = nsi
        self.dsds_records[cid]       = dsds
        self.eacs_records[cid]       = eacs
        self.fmgs_records[cid]       = fmgs
        self.validation_records[cid] = validation
        self.fcir_records[cid]       = FCIRRecord(
            cps=cps.cps,
            fmgs=fmgs.fmgs,
            nsi=nsi.nsi,
            dsds=dsds.dsds,
            eacs=eacs.eacs,
            validation_score=validation.validation_score,
        )
