"""MWVPS — Memetic Warfare & Viral Propagation System — Models"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class MemeType(str, Enum):
    POLITICAL  = "Political"
    IDENTITY   = "Identity"
    CULTURAL   = "Cultural"
    CONTEXTUAL = "Contextual"
    HISTORICAL = "Historical"


class VCLevel(str, Enum):
    LOW      = "Low"         # 0–25
    MODERATE = "Moderate"    # 26–50
    HIGH     = "High"        # 51–75
    EXTREME  = "Extreme"     # 76–100


class MRLevel(str, Enum):
    LOW      = "Low"         # 0–25
    MODERATE = "Moderate"    # 26–50
    HIGH     = "High"        # 51–75
    VIRAL    = "Viral"       # 76–100


class CPSLevel(str, Enum):
    CONTAINED      = "Contained"       # 0–25
    SPREADING      = "Spreading"       # 26–50
    CROSS_PLATFORM = "Cross-Platform"  # 51–75
    UBIQUITOUS     = "Ubiquitous"      # 76–100


class CPLevel(str, Enum):
    FRINGE      = "Fringe"       # 0–25
    SUBCULTURAL = "Subcultural"  # 26–50
    MAINSTREAM  = "Mainstream"   # 51–75
    DOMINANT    = "Dominant"     # 76–100


def _vc_level(v: float) -> VCLevel:
    if v <= 25: return VCLevel.LOW
    if v <= 50: return VCLevel.MODERATE
    if v <= 75: return VCLevel.HIGH
    return VCLevel.EXTREME


def _mr_level(v: float) -> MRLevel:
    if v <= 25: return MRLevel.LOW
    if v <= 50: return MRLevel.MODERATE
    if v <= 75: return MRLevel.HIGH
    return MRLevel.VIRAL


def _cps_level(v: float) -> CPSLevel:
    if v <= 25: return CPSLevel.CONTAINED
    if v <= 50: return CPSLevel.SPREADING
    if v <= 75: return CPSLevel.CROSS_PLATFORM
    return CPSLevel.UBIQUITOUS


def _cp_level(v: float) -> CPLevel:
    if v <= 25: return CPLevel.FRINGE
    if v <= 50: return CPLevel.SUBCULTURAL
    if v <= 75: return CPLevel.MAINSTREAM
    return CPLevel.DOMINANT


@dataclass
class MemeRecord:
    meme_id: str
    name: str
    meme_type: MemeType
    description: str
    origin_platform: str
    year_emerged: int


@dataclass
class VCRecord:
    meme_id: str
    share_rate: float
    retweet_rate: float
    crosspost_rate: float
    vc: float = 0.0
    vc_level: VCLevel = VCLevel.LOW

    def derive(self) -> None:
        self.vc = round((self.share_rate + self.retweet_rate + self.crosspost_rate) / 3, 2)
        self.vc_level = _vc_level(self.vc)


@dataclass
class MRRecord:
    meme_id: str
    variant_diversity: float
    adaptation_speed: float
    template_flexibility: float
    mr: float = 0.0
    mr_level: MRLevel = MRLevel.LOW

    def derive(self) -> None:
        self.mr = round((self.variant_diversity + self.adaptation_speed + self.template_flexibility) / 3, 2)
        self.mr_level = _mr_level(self.mr)


@dataclass
class CPSRecord:
    meme_id: str
    platform_reach: float
    cross_community: float
    origin_escape: float
    cps: float = 0.0
    cps_level: CPSLevel = CPSLevel.CONTAINED

    def derive(self) -> None:
        self.cps = round((self.platform_reach + self.cross_community + self.origin_escape) / 3, 2)
        self.cps_level = _cps_level(self.cps)


@dataclass
class CPRecord:
    meme_id: str
    pop_culture_refs: float
    media_coverage: float
    daily_use: float
    cp: float = 0.0
    cp_level: CPLevel = CPLevel.FRINGE

    def derive(self) -> None:
        self.cp = round((self.pop_culture_refs + self.media_coverage + self.daily_use) / 3, 2)
        self.cp_level = _cp_level(self.cp)


@dataclass
class MWVPSRegistry:
    memes:       Dict[str, MemeRecord] = field(default_factory=dict)
    vc_records:  Dict[str, VCRecord]   = field(default_factory=dict)
    mr_records:  Dict[str, MRRecord]   = field(default_factory=dict)
    cps_records: Dict[str, CPSRecord]  = field(default_factory=dict)
    cp_records:  Dict[str, CPRecord]   = field(default_factory=dict)

    def get_extreme_memes(self)    -> List[VCRecord]:  return [r for r in self.vc_records.values()  if r.vc_level  == VCLevel.EXTREME]
    def get_viral_memes(self)      -> List[MRRecord]:  return [r for r in self.mr_records.values()  if r.mr_level  == MRLevel.VIRAL]
    def get_ubiquitous_memes(self) -> List[CPSRecord]: return [r for r in self.cps_records.values() if r.cps_level == CPSLevel.UBIQUITOUS]
    def get_mainstream_memes(self) -> List[CPRecord]:  return [r for r in self.cp_records.values()  if r.cp_level  == CPLevel.MAINSTREAM]
    def get_dominant_memes(self)   -> List[CPRecord]:  return [r for r in self.cp_records.values()  if r.cp_level  == CPLevel.DOMINANT]
    def get_by_type(self, t: MemeType) -> List[MemeRecord]: return [m for m in self.memes.values() if m.meme_type == t]
