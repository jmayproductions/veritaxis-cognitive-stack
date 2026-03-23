"""NLDS — Narrative Lifecycle & Decay System — Models"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class LifecycleStage(str, Enum):
    EMERGENCE = "Emergence"
    GROWTH    = "Growth"
    PEAK      = "Peak"
    DECLINE   = "Decline"
    RESIDUAL  = "Residual"


class HLLevel(str, Enum):
    EPHEMERAL  = "Ephemeral"  # 0–25: < 1 week effective half-life
    TRANSIENT  = "Transient"  # 26–50: days–weeks
    SUSTAINED  = "Sustained"  # 51–75: months
    PERSISTENT = "Persistent" # 76–100: 6+ months


class DRLevel(str, Enum):
    SLOW        = "Slow"         # 0–25: minimal daily decay
    MODERATE    = "Moderate"     # 26–50
    FAST        = "Fast"         # 51–75
    RAPID_DECAY = "Rapid Decay"  # 76–100


class RPLevel(str, Enum):
    LOW       = "Low"       # 0–25
    MODERATE  = "Moderate"  # 26–50
    HIGH      = "High"      # 51–75
    VERY_HIGH = "Very High" # 76–100


def _hl_level(v: float) -> HLLevel:
    if v <= 25: return HLLevel.EPHEMERAL
    if v <= 50: return HLLevel.TRANSIENT
    if v <= 75: return HLLevel.SUSTAINED
    return HLLevel.PERSISTENT

def _dr_level(v: float) -> DRLevel:
    if v <= 25: return DRLevel.SLOW
    if v <= 50: return DRLevel.MODERATE
    if v <= 75: return DRLevel.FAST
    return DRLevel.RAPID_DECAY

def _rp_level(v: float) -> RPLevel:
    if v <= 25: return RPLevel.LOW
    if v <= 50: return RPLevel.MODERATE
    if v <= 75: return RPLevel.HIGH
    return RPLevel.VERY_HIGH


@dataclass
class NarrativeRecord:
    narrative_id: str
    name: str
    stage: LifecycleStage
    description: str
    origin_year: int
    primary_medium: str


@dataclass
class HLRecord:
    """HalfLife: (media_persistence + audience_recall + search_volume_stability) / 3"""
    narrative_id: str
    media_persistence: float
    audience_recall: float
    search_volume_stability: float
    hl: float = 0.0
    hl_level: HLLevel = HLLevel.EPHEMERAL

    def derive(self) -> None:
        self.hl = round((self.media_persistence + self.audience_recall + self.search_volume_stability) / 3, 2)
        self.hl_level = _hl_level(self.hl)


@dataclass
class DRRecord:
    """Decay Rate: (daily_intensity_loss + share_rate_decline + engagement_drop) / 3"""
    narrative_id: str
    daily_intensity_loss: float
    share_rate_decline: float
    engagement_drop: float
    dr: float = 0.0
    dr_level: DRLevel = DRLevel.SLOW

    def derive(self) -> None:
        self.dr = round((self.daily_intensity_loss + self.share_rate_decline + self.engagement_drop) / 3, 2)
        self.dr_level = _dr_level(self.dr)


@dataclass
class RPRecord:
    """Reactivation Probability: (trigger_availability + dormant_audience_size + emotional_resonance) / 3"""
    narrative_id: str
    trigger_availability: float
    dormant_audience_size: float
    emotional_resonance: float
    rp: float = 0.0
    rp_level: RPLevel = RPLevel.LOW

    def derive(self) -> None:
        self.rp = round((self.trigger_availability + self.dormant_audience_size + self.emotional_resonance) / 3, 2)
        self.rp_level = _rp_level(self.rp)


@dataclass
class NLDSRegistry:
    narratives:  Dict[str, NarrativeRecord] = field(default_factory=dict)
    hl_records:  Dict[str, HLRecord]        = field(default_factory=dict)
    dr_records:  Dict[str, DRRecord]        = field(default_factory=dict)
    rp_records:  Dict[str, RPRecord]        = field(default_factory=dict)

    def get_persistent(self)     -> List[HLRecord]: return [r for r in self.hl_records.values() if r.hl_level == HLLevel.PERSISTENT]
    def get_rapid_decay(self)    -> List[DRRecord]: return [r for r in self.dr_records.values() if r.dr_level == DRLevel.RAPID_DECAY]
    def get_very_high_rp(self)   -> List[RPRecord]: return [r for r in self.rp_records.values() if r.rp_level == RPLevel.VERY_HIGH]
    def get_by_stage(self, stage: LifecycleStage) -> List[NarrativeRecord]:
        return [n for n in self.narratives.values() if n.stage == stage]
