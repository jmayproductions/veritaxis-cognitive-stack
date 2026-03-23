"""CDNAS — Cultural Diffusion & Narrative Adoption System — Models"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class CultureRegion(str, Enum):
    WESTERN      = "Western"
    GLOBAL_SOUTH = "Global South"
    LATAM        = "Latin America"
    EUROPE       = "Europe"
    AFRICA       = "Africa"
    ASIA_PACIFIC = "Asia-Pacific"


class ARLevel(str, Enum):
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    RAPID    = "Rapid"    # 76–100


class CCTSLevel(str, Enum):
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    SEAMLESS = "Seamless" # 76–100


class LILevel(str, Enum):
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    DEEP     = "Deep"     # 76–100


def _ar_level(v: float) -> ARLevel:
    if v <= 25: return ARLevel.LOW
    if v <= 50: return ARLevel.MODERATE
    if v <= 75: return ARLevel.HIGH
    return ARLevel.RAPID

def _ccts_level(v: float) -> CCTSLevel:
    if v <= 25: return CCTSLevel.LOW
    if v <= 50: return CCTSLevel.MODERATE
    if v <= 75: return CCTSLevel.HIGH
    return CCTSLevel.SEAMLESS

def _li_level(v: float) -> LILevel:
    if v <= 25: return LILevel.LOW
    if v <= 50: return LILevel.MODERATE
    if v <= 75: return LILevel.HIGH
    return LILevel.DEEP


@dataclass
class NarrativeCultureRecord:
    pair_id: str
    name: str
    target_region: CultureRegion
    narrative_focus: str
    origin_region: str
    year: int


@dataclass
class ARRecord:
    """Adoption Rate: (new_adopter_rate + spread_velocity + retention_rate) / 3"""
    pair_id: str
    new_adopter_rate: float
    spread_velocity: float
    retention_rate: float
    ar: float = 0.0
    ar_level: ARLevel = ARLevel.LOW

    def derive(self) -> None:
        self.ar = round((self.new_adopter_rate + self.spread_velocity + self.retention_rate) / 3, 2)
        self.ar_level = _ar_level(self.ar)


@dataclass
class CCTSRecord:
    """Cross-Cultural Transfer Score: (language_adaptation + framing_adaptation + symbol_adaptation) / 3"""
    pair_id: str
    language_adaptation: float
    framing_adaptation: float
    symbol_adaptation: float
    ccts: float = 0.0
    ccts_level: CCTSLevel = CCTSLevel.LOW

    def derive(self) -> None:
        self.ccts = round((self.language_adaptation + self.framing_adaptation + self.symbol_adaptation) / 3, 2)
        self.ccts_level = _ccts_level(self.ccts)


@dataclass
class LIRecord:
    """Localization Index: (local_references + local_influencers + local_media_coverage) / 3"""
    pair_id: str
    local_references: float
    local_influencers: float
    local_media_coverage: float
    li: float = 0.0
    li_level: LILevel = LILevel.LOW

    def derive(self) -> None:
        self.li = round((self.local_references + self.local_influencers + self.local_media_coverage) / 3, 2)
        self.li_level = _li_level(self.li)


@dataclass
class CDNASRegistry:
    pairs:       Dict[str, NarrativeCultureRecord] = field(default_factory=dict)
    ar_records:  Dict[str, ARRecord]               = field(default_factory=dict)
    ccts_records: Dict[str, CCTSRecord]            = field(default_factory=dict)
    li_records:  Dict[str, LIRecord]               = field(default_factory=dict)

    def get_rapid_adoption(self)    -> List[ARRecord]:   return [r for r in self.ar_records.values()   if r.ar_level   == ARLevel.RAPID]
    def get_seamless_transfer(self) -> List[CCTSRecord]: return [r for r in self.ccts_records.values() if r.ccts_level == CCTSLevel.SEAMLESS]
    def get_deep_localization(self) -> List[LIRecord]:   return [r for r in self.li_records.values()   if r.li_level   == LILevel.DEEP]
    def get_by_region(self, region: CultureRegion) -> List[NarrativeCultureRecord]:
        return [p for p in self.pairs.values() if p.target_region == region]
