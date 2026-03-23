"""ESLINS models — enums, dataclasses, registry."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Enums ────────────────────────────────────────────────────────────────────

class SignalCategory(Enum):
    FINANCIAL   = "Financial"
    GEOPOLITICAL = "Geopolitical"
    HEALTH      = "Health"
    TECH        = "Tech"
    POLICY      = "Policy"


class LSSLevel(Enum):
    """Leak Signal Strength — 0-25 LOW / 26-50 MODERATE / 51-75 HIGH / 76-100 CRITICAL"""
    LOW      = "Low"
    MODERATE = "Moderate"
    HIGH     = "High"
    CRITICAL = "Critical"


class ECSLevel(Enum):
    """Elite Consensus Score — 0-25 LOW / 26-50 MODERATE / 51-75 HIGH / 76-100 CRITICAL"""
    LOW      = "Low"
    MODERATE = "Moderate"
    HIGH     = "High"
    CRITICAL = "Critical"


class PNILevel(Enum):
    """Pre-Narrative Indicator — 0-25 LOW / 26-50 MODERATE / 51-75 HIGH / 76-100 CRITICAL"""
    LOW      = "Low"
    MODERATE = "Moderate"
    HIGH     = "High"
    CRITICAL = "Critical"


# ── Level helpers ─────────────────────────────────────────────────────────────

def _lss_level(v: float) -> LSSLevel:
    if v <= 25: return LSSLevel.LOW
    if v <= 50: return LSSLevel.MODERATE
    if v <= 75: return LSSLevel.HIGH
    return LSSLevel.CRITICAL


def _ecs_level(v: float) -> ECSLevel:
    if v <= 25: return ECSLevel.LOW
    if v <= 50: return ECSLevel.MODERATE
    if v <= 75: return ECSLevel.HIGH
    return ECSLevel.CRITICAL


def _pni_level(v: float) -> PNILevel:
    if v <= 25: return PNILevel.LOW
    if v <= 50: return PNILevel.MODERATE
    if v <= 75: return PNILevel.HIGH
    return PNILevel.CRITICAL


# ── Dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class EliteSignalRecord:
    event_id:     str
    name:         str
    category:     SignalCategory
    year:         int
    description:  str
    source_type:  str


@dataclass
class LSSRecord:
    credibility:      float
    volume:           float
    timing_advantage: float
    lss:              float = field(init=False)
    lss_level:        LSSLevel = field(init=False)

    def __post_init__(self):
        self.lss = round((self.credibility + self.volume + self.timing_advantage) / 3, 2)
        self.lss_level = _lss_level(self.lss)


@dataclass
class ECSRecord:
    signatory_influence:  float
    consensus_breadth:    float
    institutional_backing: float
    ecs:       float = field(init=False)
    ecs_level: ECSLevel = field(init=False)

    def __post_init__(self):
        self.ecs = round((self.signatory_influence + self.consensus_breadth + self.institutional_backing) / 3, 2)
        self.ecs_level = _ecs_level(self.ecs)


@dataclass
class PNIRecord:
    narrative_lead_time: float
    adoption_speed:      float
    public_lag:          float
    pni:       float = field(init=False)
    pni_level: PNILevel = field(init=False)

    def __post_init__(self):
        self.pni = round((self.narrative_lead_time + self.adoption_speed + self.public_lag) / 3, 2)
        self.pni_level = _pni_level(self.pni)


# ── Registry ──────────────────────────────────────────────────────────────────

class ESLINSRegistry:
    def __init__(self):
        self.events:    Dict[str, EliteSignalRecord] = {}
        self.lss_records: Dict[str, LSSRecord] = {}
        self.ecs_records: Dict[str, ECSRecord] = {}
        self.pni_records: Dict[str, PNIRecord] = {}

    def add(self, ev: EliteSignalRecord, lss: LSSRecord, ecs: ECSRecord, pni: PNIRecord):
        self.events[ev.event_id] = ev
        self.lss_records[ev.event_id] = lss
        self.ecs_records[ev.event_id] = ecs
        self.pni_records[ev.event_id] = pni

    def get_critical_lss(self) -> List[str]:
        return [k for k, v in self.lss_records.items() if v.lss_level == LSSLevel.CRITICAL]

    def get_critical_ecs(self) -> List[str]:
        return [k for k, v in self.ecs_records.items() if v.ecs_level == ECSLevel.CRITICAL]

    def get_critical_pni(self) -> List[str]:
        return [k for k, v in self.pni_records.items() if v.pni_level == PNILevel.CRITICAL]

    def get_by_category(self, cat: SignalCategory) -> List[str]:
        return [k for k, v in self.events.items() if v.category == cat]
