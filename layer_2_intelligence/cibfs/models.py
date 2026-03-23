"""CIBFS models — 6 algorithm enums, dataclasses, and registry."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Cognition type ────────────────────────────────────────────────────────────

class CognitionType(Enum):
    TRIBAL      = "Tribal Identity"
    FEAR_BASED  = "Fear-Based"
    AUTHORITY   = "Authority Trust"
    REBELLION   = "Rebellion/Anti-Authority"
    IMMERSION   = "Narrative Immersion"
    MOBILIZATION = "Hope Mobilization"
    OUTRAGE     = "Outrage Cycle"


# ── Level enums (0-25 / 26-50 / 51-75 / 76-100) ──────────────────────────────

class CPSLevel(Enum):
    """Cognitive Penetration Score"""
    WEAK             = "Weak Influence"
    MODERATE         = "Moderate Influence"
    STRONG           = "Strong Influence"
    DEEP_INTEGRATION = "Deep Belief Integration"


class IASLevel(Enum):
    """Identity Alignment Score"""
    LOW_ALIGNMENT      = "Low Alignment"
    MODERATE_ALIGNMENT = "Moderate Alignment"
    HIGH_ALIGNMENT     = "High Alignment"
    TOTAL_ALIGNMENT    = "Total Alignment"


class EAILevel(Enum):
    """Emotional Activation Index"""
    LOW_ACTIVATION      = "Low Activation"
    MODERATE_ACTIVATION = "Moderate Activation"
    HIGH_ACTIVATION     = "High Activation"
    EXTREME_ACTIVATION  = "Extreme Activation"


class BRLSLevel(Enum):
    """Belief Reinforcement Loop Score"""
    WEAK_LOOP     = "Weak Loop"
    MODERATE_LOOP = "Moderate Loop"
    STRONG_LOOP   = "Strong Loop"
    CLOSED_LOOP   = "Closed Loop"


class CDRLevel(Enum):
    """Cognitive Dissonance Resistance"""
    LOW_RESISTANCE      = "Low Resistance"
    MODERATE_RESISTANCE = "Moderate Resistance"
    HIGH_RESISTANCE     = "High Resistance"
    TOTAL_RESISTANCE    = "Total Resistance"


class BISLevel(Enum):
    """Behavioral Influence Score"""
    WEAK_INFLUENCE     = "Weak Influence"
    MODERATE_INFLUENCE = "Moderate Influence"
    STRONG_INFLUENCE   = "Strong Influence"
    BEHAVIORAL_LOCK    = "Behavioral Lock"


# ── Level helpers ─────────────────────────────────────────────────────────────

def _cps_level(v: float) -> CPSLevel:
    if v <= 25: return CPSLevel.WEAK
    if v < 75: return CPSLevel.MODERATE
    if v < 82: return CPSLevel.STRONG
    return CPSLevel.DEEP_INTEGRATION


def _ias_level(v: float) -> IASLevel:
    if v <= 25: return IASLevel.LOW_ALIGNMENT
    if v < 75: return IASLevel.MODERATE_ALIGNMENT
    if v < 82: return IASLevel.HIGH_ALIGNMENT
    return IASLevel.TOTAL_ALIGNMENT


def _eai_level(v: float) -> EAILevel:
    if v <= 25: return EAILevel.LOW_ACTIVATION
    if v < 75: return EAILevel.MODERATE_ACTIVATION
    if v < 82: return EAILevel.HIGH_ACTIVATION
    return EAILevel.EXTREME_ACTIVATION


def _brls_level(v: float) -> BRLSLevel:
    if v <= 25: return BRLSLevel.WEAK_LOOP
    if v < 75: return BRLSLevel.MODERATE_LOOP
    if v < 82: return BRLSLevel.STRONG_LOOP
    return BRLSLevel.CLOSED_LOOP


def _cdr_level(v: float) -> CDRLevel:
    if v <= 25: return CDRLevel.LOW_RESISTANCE
    if v < 75: return CDRLevel.MODERATE_RESISTANCE
    if v < 82: return CDRLevel.HIGH_RESISTANCE
    return CDRLevel.TOTAL_RESISTANCE


def _bis_level(v: float) -> BISLevel:
    if v <= 25: return BISLevel.WEAK_INFLUENCE
    if v <= 75: return BISLevel.MODERATE_INFLUENCE
    if v < 85: return BISLevel.STRONG_INFLUENCE
    return BISLevel.BEHAVIORAL_LOCK


# ── Subject record ────────────────────────────────────────────────────────────

@dataclass
class SubjectRecord:
    subject_id:     str
    name:           str
    cognition_type: CognitionType
    archetype:      str
    description:    str


# ── Algorithm records ─────────────────────────────────────────────────────────

@dataclass
class CPSRecord:
    """CPS = (ExposureFrequency + EmotionalIntensity + IdentityAlignment + Repetition) / 4"""
    exposure_frequency:  float
    emotional_intensity: float
    identity_alignment:  float
    repetition:          float
    cps:       float = field(init=False)
    cps_level: CPSLevel = field(init=False)

    def __post_init__(self):
        self.cps = round((self.exposure_frequency + self.emotional_intensity +
                          self.identity_alignment + self.repetition) / 4, 2)
        self.cps_level = _cps_level(self.cps)


@dataclass
class IASRecord:
    """IAS = (political + cultural + economic + moral) / 4"""
    political_identity: float
    cultural_identity:  float
    economic_identity:  float
    moral_identity:     float
    ias:       float = field(init=False)
    ias_level: IASLevel = field(init=False)

    def __post_init__(self):
        self.ias = round((self.political_identity + self.cultural_identity +
                          self.economic_identity + self.moral_identity) / 4, 2)
        self.ias_level = _ias_level(self.ias)


@dataclass
class EAIRecord:
    """EAI = (fear + anger + hope + outrage + tribal_belonging) / 5"""
    fear:            float
    anger:           float
    hope:            float
    outrage:         float
    tribal_belonging: float
    eai:       float = field(init=False)
    eai_level: EAILevel = field(init=False)

    def __post_init__(self):
        self.eai = round((self.fear + self.anger + self.hope +
                          self.outrage + self.tribal_belonging) / 5, 2)
        self.eai_level = _eai_level(self.eai)


@dataclass
class BRLSRecord:
    """BRLS = (AlgorithmicExposure + SocialValidation + EchoChamberDensity + Repetition) / 4"""
    algorithmic_exposure:  float
    social_validation:     float
    echo_chamber_density:  float
    repetition:            float
    brls:       float = field(init=False)
    brls_level: BRLSLevel = field(init=False)

    def __post_init__(self):
        self.brls = round((self.algorithmic_exposure + self.social_validation +
                           self.echo_chamber_density + self.repetition) / 4, 2)
        self.brls_level = _brls_level(self.brls)


@dataclass
class CDRRecord:
    """CDR = (IdentityStrength + EmotionalCommitment + CommunityReinforcement) / 3"""
    identity_strength:         float
    emotional_commitment:      float
    community_reinforcement:   float
    cdr:       float = field(init=False)
    cdr_level: CDRLevel = field(init=False)

    def __post_init__(self):
        self.cdr = round((self.identity_strength + self.emotional_commitment +
                          self.community_reinforcement) / 3, 2)
        self.cdr_level = _cdr_level(self.cdr)


@dataclass
class BISRecord:
    """BIS = (BeliefStrength + SocialReinforcement + CallToAction + RealWorldImpact) / 4"""
    belief_strength:      float
    social_reinforcement: float
    call_to_action:       float
    real_world_impact:    float
    bis:       float = field(init=False)
    bis_level: BISLevel = field(init=False)

    def __post_init__(self):
        self.bis = round((self.belief_strength + self.social_reinforcement +
                          self.call_to_action + self.real_world_impact) / 4, 2)
        self.bis_level = _bis_level(self.bis)


# ── Registry ──────────────────────────────────────────────────────────────────

class CIBFSRegistry:
    def __init__(self):
        self.subjects:     Dict[str, SubjectRecord] = {}
        self.cps_records:  Dict[str, CPSRecord]  = {}
        self.ias_records:  Dict[str, IASRecord]  = {}
        self.eai_records:  Dict[str, EAIRecord]  = {}
        self.brls_records: Dict[str, BRLSRecord] = {}
        self.cdr_records:  Dict[str, CDRRecord]  = {}
        self.bis_records:  Dict[str, BISRecord]  = {}

    def add(self, subj: SubjectRecord, cps: CPSRecord, ias: IASRecord,
            eai: EAIRecord, brls: BRLSRecord, cdr: CDRRecord, bis: BISRecord):
        sid = subj.subject_id
        self.subjects[sid]     = subj
        self.cps_records[sid]  = cps
        self.ias_records[sid]  = ias
        self.eai_records[sid]  = eai
        self.brls_records[sid] = brls
        self.cdr_records[sid]  = cdr
        self.bis_records[sid]  = bis

    # ── Filters ───────────────────────────────────────────────────────────────

    def get_deep_penetration(self) -> List[str]:
        return [k for k, v in self.cps_records.items() if v.cps_level == CPSLevel.DEEP_INTEGRATION]

    def get_total_alignment(self) -> List[str]:
        return [k for k, v in self.ias_records.items() if v.ias_level == IASLevel.TOTAL_ALIGNMENT]

    def get_extreme_activation(self) -> List[str]:
        return [k for k, v in self.eai_records.items() if v.eai_level == EAILevel.EXTREME_ACTIVATION]

    def get_closed_loop(self) -> List[str]:
        return [k for k, v in self.brls_records.items() if v.brls_level == BRLSLevel.CLOSED_LOOP]

    def get_total_resistance(self) -> List[str]:
        return [k for k, v in self.cdr_records.items() if v.cdr_level == CDRLevel.TOTAL_RESISTANCE]

    def get_behavioral_lock(self) -> List[str]:
        return [k for k, v in self.bis_records.items() if v.bis_level == BISLevel.BEHAVIORAL_LOCK]

    def get_by_type(self, ct: CognitionType) -> List[str]:
        return [k for k, v in self.subjects.items() if v.cognition_type == ct]
