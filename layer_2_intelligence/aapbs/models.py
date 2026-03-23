"""AAPBS — Algorithmic Amplification & Platform Bias System — Models"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class PlatformType(str, Enum):
    SOCIAL_MEDIA = "Social Media"
    VIDEO        = "Video"
    NEWS_AGG     = "News Aggregator"
    FORUM        = "Forum"


class ABSLevel(str, Enum):
    NEUTRAL      = "Neutral"       # 0–20
    MINOR_BIAS   = "Minor Bias"    # 21–40
    MODERATE_BIAS = "Moderate Bias" # 41–60
    HIGH_BIAS    = "High Bias"     # 61–80
    EXTREME_BIAS = "Extreme Bias"  # 81–100


class RDILevel(str, Enum):
    MINIMAL  = "Minimal"   # 0–20
    LOW      = "Low"       # 21–40
    MODERATE = "Moderate"  # 41–60
    HIGH     = "High"      # 61–80
    SEVERE   = "Severe"    # 81–100


class PDSLevel(str, Enum):
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    CRITICAL = "Critical" # 76–100


def _abs_level(v: float) -> ABSLevel:
    if v <= 20: return ABSLevel.NEUTRAL
    if v <= 40: return ABSLevel.MINOR_BIAS
    if v <= 60: return ABSLevel.MODERATE_BIAS
    if v <= 80: return ABSLevel.HIGH_BIAS
    return ABSLevel.EXTREME_BIAS


def _rdi_level(v: float) -> RDILevel:
    if v <= 20: return RDILevel.MINIMAL
    if v <= 40: return RDILevel.LOW
    if v <= 60: return RDILevel.MODERATE
    if v <= 80: return RDILevel.HIGH
    return RDILevel.SEVERE


def _pds_level(v: float) -> PDSLevel:
    if v <= 25: return PDSLevel.LOW
    if v <= 50: return PDSLevel.MODERATE
    if v <= 75: return PDSLevel.HIGH
    return PDSLevel.CRITICAL


@dataclass
class PlatformRecord:
    platform_id: str
    name: str
    platform_type: PlatformType
    description: str
    monthly_active_users_m: int  # millions


@dataclass
class ABSRecord:
    platform_id: str
    favored_content_boost: float
    suppressed_content_penalty: float
    engagement_weighting: float
    abs_score: float = 0.0
    abs_level: ABSLevel = ABSLevel.NEUTRAL

    def derive(self) -> None:
        self.abs_score = round((self.favored_content_boost + self.suppressed_content_penalty + self.engagement_weighting) / 3, 2)
        self.abs_level = _abs_level(self.abs_score)


@dataclass
class RDIRecord:
    platform_id: str
    organic_vs_algo_gap: float
    trending_manipulation: float
    shadow_ban_severity: float
    rdi: float = 0.0
    rdi_level: RDILevel = RDILevel.MINIMAL

    def derive(self) -> None:
        self.rdi = round((self.organic_vs_algo_gap + self.trending_manipulation + self.shadow_ban_severity) / 3, 2)
        self.rdi_level = _rdi_level(self.rdi)


@dataclass
class PDSRecord:
    platform_id: str
    content_hosted_pct: float
    audience_contact_pct: float
    monetization_pct: float
    pds: float = 0.0
    pds_level: PDSLevel = PDSLevel.LOW

    def derive(self) -> None:
        self.pds = round((self.content_hosted_pct + self.audience_contact_pct + self.monetization_pct) / 3, 2)
        self.pds_level = _pds_level(self.pds)


@dataclass
class AAPBSRegistry:
    platforms:   Dict[str, PlatformRecord] = field(default_factory=dict)
    abs_records: Dict[str, ABSRecord]      = field(default_factory=dict)
    rdi_records: Dict[str, RDIRecord]      = field(default_factory=dict)
    pds_records: Dict[str, PDSRecord]      = field(default_factory=dict)

    def get_extreme_bias(self)   -> List[ABSRecord]: return [r for r in self.abs_records.values() if r.abs_level == ABSLevel.EXTREME_BIAS]
    def get_severe_distortion(self) -> List[RDIRecord]: return [r for r in self.rdi_records.values() if r.rdi_level == RDILevel.SEVERE]
    def get_critical_dependency(self) -> List[PDSRecord]: return [r for r in self.pds_records.values() if r.pds_level == PDSLevel.CRITICAL]
    def get_by_type(self, t: PlatformType) -> List[PlatformRecord]: return [p for p in self.platforms.values() if p.platform_type == t]
