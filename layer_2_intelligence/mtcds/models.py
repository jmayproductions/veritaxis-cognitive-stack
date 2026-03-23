"""MTCDS models — enums, dataclasses, registry."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Enums ────────────────────────────────────────────────────────────────────

class MediaType(Enum):
    BROADCAST   = "Broadcast"
    PRINT       = "Print"
    DIGITAL     = "Digital"
    PODCAST     = "Podcast"
    SOCIAL      = "Social"
    WIRE        = "Wire"


class TSLevel(Enum):
    """Trust Score — 0-25 UNTRUSTED / 26-50 LOW_TRUST / 51-75 MODERATE_TRUST / 76-100 HIGH_TRUST"""
    UNTRUSTED      = "Untrusted"
    LOW_TRUST      = "Low Trust"
    MODERATE_TRUST = "Moderate Trust"
    HIGH_TRUST     = "High Trust"


class CDLevel(Enum):
    """Credibility Drift — 0-25 STABLE / 26-50 DRIFTING / 51-75 SIGNIFICANT_DRIFT / 76-100 COLLAPSED"""
    STABLE           = "Stable"
    DRIFTING         = "Drifting"
    SIGNIFICANT_DRIFT = "Significant Drift"
    COLLAPSED        = "Collapsed"


class AMRLevel(Enum):
    """Audience Migration Rate — 0-25 LOW / 26-50 MODERATE / 51-75 HIGH / 76-100 CRITICAL"""
    LOW      = "Low"
    MODERATE = "Moderate"
    HIGH     = "High"
    CRITICAL = "Critical"


# ── Level helpers ─────────────────────────────────────────────────────────────

def _ts_level(v: float) -> TSLevel:
    if v <= 25: return TSLevel.UNTRUSTED
    if v <= 50: return TSLevel.LOW_TRUST
    if v <= 75: return TSLevel.MODERATE_TRUST
    return TSLevel.HIGH_TRUST


def _cd_level(v: float) -> CDLevel:
    if v <= 25: return CDLevel.STABLE
    if v <= 50: return CDLevel.DRIFTING
    if v <= 75: return CDLevel.SIGNIFICANT_DRIFT
    return CDLevel.COLLAPSED


def _amr_level(v: float) -> AMRLevel:
    if v <= 25: return AMRLevel.LOW
    if v <= 50: return AMRLevel.MODERATE
    if v <= 75: return AMRLevel.HIGH
    return AMRLevel.CRITICAL


# ── Dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class MediaEntityRecord:
    entity_id:   str
    name:        str
    media_type:  MediaType
    founded:     int
    description: str


@dataclass
class TSRecord:
    perceived_accuracy: float
    reliability:        float
    independence:       float
    ts:       float = field(init=False)
    ts_level: TSLevel = field(init=False)

    def __post_init__(self):
        self.ts = round((self.perceived_accuracy + self.reliability + self.independence) / 3, 2)
        self.ts_level = _ts_level(self.ts)


@dataclass
class CDRecord:
    drift_magnitude:           float
    direction_consistency:     float
    audience_perception_shift: float
    cd:       float = field(init=False)
    cd_level: CDLevel = field(init=False)

    def __post_init__(self):
        self.cd = round((self.drift_magnitude + self.direction_consistency + self.audience_perception_shift) / 3, 2)
        self.cd_level = _cd_level(self.cd)


@dataclass
class AMRRecord:
    outflow_rate:     float
    competitive_gain: float
    platform_shift:   float
    amr:       float = field(init=False)
    amr_level: AMRLevel = field(init=False)

    def __post_init__(self):
        self.amr = round((self.outflow_rate + self.competitive_gain + self.platform_shift) / 3, 2)
        self.amr_level = _amr_level(self.amr)


# ── Registry ──────────────────────────────────────────────────────────────────

class MTCDSRegistry:
    def __init__(self):
        self.entities:   Dict[str, MediaEntityRecord] = {}
        self.ts_records:  Dict[str, TSRecord]  = {}
        self.cd_records:  Dict[str, CDRecord]  = {}
        self.amr_records: Dict[str, AMRRecord] = {}

    def add(self, ent: MediaEntityRecord, ts: TSRecord, cd: CDRecord, amr: AMRRecord):
        self.entities[ent.entity_id]    = ent
        self.ts_records[ent.entity_id]  = ts
        self.cd_records[ent.entity_id]  = cd
        self.amr_records[ent.entity_id] = amr

    def get_high_trust(self) -> List[str]:
        return [k for k, v in self.ts_records.items() if v.ts_level == TSLevel.HIGH_TRUST]

    def get_low_or_untrusted(self) -> List[str]:
        return [k for k, v in self.ts_records.items()
                if v.ts_level in {TSLevel.LOW_TRUST, TSLevel.UNTRUSTED}]

    def get_collapsed(self) -> List[str]:
        return [k for k, v in self.cd_records.items() if v.cd_level == CDLevel.COLLAPSED]

    def get_stable(self) -> List[str]:
        return [k for k, v in self.cd_records.items() if v.cd_level == CDLevel.STABLE]

    def get_critical_amr(self) -> List[str]:
        return [k for k, v in self.amr_records.items() if v.amr_level == AMRLevel.CRITICAL]

    def get_by_media_type(self, mt: MediaType) -> List[str]:
        return [k for k, v in self.entities.items() if v.media_type == mt]
