"""
CMES — Concurrent Media Event System
Models: enums, dataclasses, registry
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ─── Enums ───────────────────────────────────────────────────────────────────

class NarrativeRole(str, Enum):
    PRIMARY    = "Primary"
    SECONDARY  = "Secondary"
    SUPPRESSED = "Suppressed"
    EMERGENT   = "Emergent"


class ConcurrentArchetype(str, Enum):
    DOMINANT_NARRATIVE_OVERLOAD = "Dominant Narrative Overload"
    DISTRACTION_PAIRING         = "Distraction Pairing"
    NARRATIVE_FLOODING          = "Narrative Flooding"
    STAGGERED_RELEASE           = "Staggered Release"
    ECHO_AMPLIFICATION          = "Echo Amplification"
    SIGNAL_BURIAL               = "Signal Burial"


class AAILevel(str, Enum):
    MINIMAL  = "Minimal"    # 0–5%
    LOW      = "Low"        # 6–15%
    MODERATE = "Moderate"   # 16–30%
    HIGH     = "High"       # 31–50%
    DOMINANT = "Dominant"   # >50%


class NCSLevel(str, Enum):
    INDEPENDENT       = "Independent"       # 0–20
    MODERATE_OVERLAP  = "Moderate Overlap"  # 21–50
    HIGH_COMPETITION  = "High Competition"  # 51–80
    DIRECT_COLLISION  = "Direct Collision"  # 81–100


class DPSLevel(str, Enum):
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    CRITICAL = "Critical" # 76–100


class ASILevel(str, Enum):
    FOCUSED    = "Focused"    # 0–25
    MODERATE   = "Moderate"   # 26–50
    SATURATED  = "Saturated"  # 51–75
    OVERLOADED = "Overloaded" # 76–100


class NPSLevel(str, Enum):
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    CRITICAL = "Critical" # 76–100


class NVGLevel(str, Enum):
    SEVERELY_OVEREXPOSED  = "Severely Overexposed"  # < -50
    OVEREXPOSED           = "Overexposed"           # -50 to -1
    BALANCED              = "Balanced"              # 0
    UNDEREXPOSED          = "Underexposed"          # 1 to 50
    SEVERELY_UNDEREXPOSED = "Severely Underexposed" # > 50


# ─── Level Helpers ────────────────────────────────────────────────────────────

def _aai_level(pct: float) -> AAILevel:
    if pct <= 5:   return AAILevel.MINIMAL
    if pct <= 15:  return AAILevel.LOW
    if pct <= 30:  return AAILevel.MODERATE
    if pct <= 50:  return AAILevel.HIGH
    return AAILevel.DOMINANT


def _ncs_level(score: float) -> NCSLevel:
    if score <= 20: return NCSLevel.INDEPENDENT
    if score <= 50: return NCSLevel.MODERATE_OVERLAP
    if score <= 80: return NCSLevel.HIGH_COMPETITION
    return NCSLevel.DIRECT_COLLISION


def _dps_level(score: float) -> DPSLevel:
    if score <= 25: return DPSLevel.LOW
    if score <= 50: return DPSLevel.MODERATE
    if score <= 75: return DPSLevel.HIGH
    return DPSLevel.CRITICAL


def _asi_level(score: float) -> ASILevel:
    if score <= 25: return ASILevel.FOCUSED
    if score <= 50: return ASILevel.MODERATE
    if score <= 75: return ASILevel.SATURATED
    return ASILevel.OVERLOADED


def _nps_level(score: float) -> NPSLevel:
    if score <= 25: return NPSLevel.LOW
    if score <= 50: return NPSLevel.MODERATE
    if score <= 75: return NPSLevel.HIGH
    return NPSLevel.CRITICAL


def _nvg_level(score: float) -> NVGLevel:
    if score < -50: return NVGLevel.SEVERELY_OVEREXPOSED
    if score < 0:   return NVGLevel.OVEREXPOSED
    if score == 0:  return NVGLevel.BALANCED
    if score <= 50: return NVGLevel.UNDEREXPOSED
    return NVGLevel.SEVERELY_UNDEREXPOSED


# ─── Dataclasses ─────────────────────────────────────────────────────────────

@dataclass
class NarrativeRecord:
    narrative_id: str
    name: str
    role: NarrativeRole
    archetype: ConcurrentArchetype
    description: str
    category: str


@dataclass
class AAIRecord:
    narrative_id: str
    engagement: float
    reach: float
    coverage_weight: float
    aai_raw: float = 0.0
    aai_pct: float = 0.0
    aai_level: AAILevel = AAILevel.MINIMAL

    def derive(self, total_raw: float) -> None:
        self.aai_raw = self.engagement + self.reach + self.coverage_weight
        self.aai_pct = round(self.aai_raw / total_raw * 100, 2) if total_raw > 0 else 0.0
        self.aai_level = _aai_level(self.aai_pct)


@dataclass
class NCSRecord:
    pair_id: str
    narrative_a: str
    narrative_b: str
    topic_overlap: float
    timing_overlap: float
    audience_overlap: float
    ncs: float = 0.0
    ncs_level: NCSLevel = NCSLevel.INDEPENDENT

    def derive(self) -> None:
        self.ncs = round((self.topic_overlap + self.timing_overlap + self.audience_overlap) / 3, 2)
        self.ncs_level = _ncs_level(self.ncs)


@dataclass
class DPSRecord:
    pair_id: str
    distractor_narrative: str
    target_narrative: str
    inverse_correlation: float
    timing_sequence: float
    attention_shift: float
    coverage_drop: float
    dps: float = 0.0
    dps_level: DPSLevel = DPSLevel.LOW

    def derive(self) -> None:
        self.dps = round(
            (self.inverse_correlation + self.timing_sequence +
             self.attention_shift + self.coverage_drop) / 4, 2
        )
        self.dps_level = _dps_level(self.dps)


@dataclass
class ASIRecord:
    window_id: str
    number_of_active_narratives: int
    average_intensity: float
    time_window: float
    asi: float = 0.0
    asi_level: ASILevel = ASILevel.FOCUSED

    def derive(self) -> None:
        raw = (self.number_of_active_narratives * self.average_intensity) / self.time_window
        self.asi = round(min(raw, 100.0), 2)
        self.asi_level = _asi_level(self.asi)


@dataclass
class NPSRecord:
    narrative_id: str
    impact_score: float
    bsl: float
    cross_domain_relevance: float
    persistence: float
    nps: float = 0.0
    nps_level: NPSLevel = NPSLevel.LOW

    def derive(self) -> None:
        self.nps = round(
            (self.impact_score + self.bsl + self.cross_domain_relevance + self.persistence) / 4, 2
        )
        self.nps_level = _nps_level(self.nps)


@dataclass
class NVGRecord:
    narrative_id: str
    nps: float
    aai_pct: float
    nvg: float = 0.0
    nvg_level: NVGLevel = NVGLevel.BALANCED

    def derive(self) -> None:
        self.nvg = round(self.nps - self.aai_pct, 2)
        self.nvg_level = _nvg_level(self.nvg)


# ─── Registry ────────────────────────────────────────────────────────────────

@dataclass
class CMESRegistry:
    narratives:   Dict[str, NarrativeRecord] = field(default_factory=dict)
    aai_records:  Dict[str, AAIRecord]       = field(default_factory=dict)
    ncs_records:  Dict[str, NCSRecord]       = field(default_factory=dict)
    dps_records:  Dict[str, DPSRecord]       = field(default_factory=dict)
    asi_records:  Dict[str, ASIRecord]       = field(default_factory=dict)
    nps_records:  Dict[str, NPSRecord]       = field(default_factory=dict)
    nvg_records:  Dict[str, NVGRecord]       = field(default_factory=dict)

    # ── Classification helpers ──────────────────────────────────────────────

    def get_narratives_by_role(self, role: NarrativeRole) -> List[NarrativeRecord]:
        return [n for n in self.narratives.values() if n.role == role]

    def get_narratives_by_archetype(self, archetype: ConcurrentArchetype) -> List[NarrativeRecord]:
        return [n for n in self.narratives.values() if n.archetype == archetype]

    def get_suppressed_narratives(self) -> List[NarrativeRecord]:
        return self.get_narratives_by_role(NarrativeRole.SUPPRESSED)

    def get_primary_narratives(self) -> List[NarrativeRecord]:
        return self.get_narratives_by_role(NarrativeRole.PRIMARY)

    def get_underexposed_narratives(self) -> List[NVGRecord]:
        return [r for r in self.nvg_records.values() if r.nvg > 0]

    def get_overexposed_narratives(self) -> List[NVGRecord]:
        return [r for r in self.nvg_records.values() if r.nvg < 0]

    def get_critically_prioritized(self) -> List[NPSRecord]:
        return [r for r in self.nps_records.values() if r.nps_level == NPSLevel.CRITICAL]

    def get_direct_collisions(self) -> List[NCSRecord]:
        return [r for r in self.ncs_records.values() if r.ncs_level == NCSLevel.DIRECT_COLLISION]

    def get_high_distraction_pairs(self) -> List[DPSRecord]:
        return [r for r in self.dps_records.values() if r.dps > 50]
