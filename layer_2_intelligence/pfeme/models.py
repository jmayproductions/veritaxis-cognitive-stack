"""PFEME — Psychological Framing & Emotional Manipulation Engine — Models"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class NarrativeType(str, Enum):
    POLITICAL      = "Political"
    ECONOMIC       = "Economic"
    HEALTH_POLICY  = "Health Policy"
    CULTURAL       = "Cultural"
    ENVIRONMENTAL  = "Environmental"
    SOCIAL         = "Social"


class EILevel(str, Enum):
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    EXTREME  = "Extreme"  # 76–100


class PSLevel(str, Enum):
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    EXTREME  = "Extreme"  # 76–100


class FBLevel(str, Enum):
    LOW      = "Low"      # 0–25
    MODERATE = "Moderate" # 26–50
    HIGH     = "High"     # 51–75
    EXTREME  = "Extreme"  # 76–100


def _ei_level(v: float) -> EILevel:
    if v <= 25: return EILevel.LOW
    if v <= 50: return EILevel.MODERATE
    if v <= 75: return EILevel.HIGH
    return EILevel.EXTREME

def _ps_level(v: float) -> PSLevel:
    if v <= 25: return PSLevel.LOW
    if v <= 50: return PSLevel.MODERATE
    if v <= 75: return PSLevel.HIGH
    return PSLevel.EXTREME

def _fb_level(v: float) -> FBLevel:
    if v <= 25: return FBLevel.LOW
    if v <= 50: return FBLevel.MODERATE
    if v <= 75: return FBLevel.HIGH
    return FBLevel.EXTREME


@dataclass
class NarrativeRecord:
    narrative_id: str
    name: str
    narrative_type: NarrativeType
    description: str
    source_media: str
    year: int


@dataclass
class EIRecord:
    """Emotional Intensity: (emotional_amplitude + activation_strength + cognitive_bypass) / 3"""
    narrative_id: str
    emotional_amplitude: float
    activation_strength: float
    cognitive_bypass: float
    ei: float = 0.0
    ei_level: EILevel = EILevel.LOW

    def derive(self) -> None:
        self.ei = round((self.emotional_amplitude + self.activation_strength + self.cognitive_bypass) / 3, 2)
        self.ei_level = _ei_level(self.ei)


@dataclass
class PSRecord:
    """Polarization Score: (partisan_framing + binary_opposition + us_vs_them) / 3"""
    narrative_id: str
    partisan_framing: float
    binary_opposition: float
    us_vs_them: float
    ps: float = 0.0
    ps_level: PSLevel = PSLevel.LOW

    def derive(self) -> None:
        self.ps = round((self.partisan_framing + self.binary_opposition + self.us_vs_them) / 3, 2)
        self.ps_level = _ps_level(self.ps)


@dataclass
class FBRecord:
    """Framing Bias: (fear_amplification + anger_channeling + narrative_simplification) / 3"""
    narrative_id: str
    fear_amplification: float
    anger_channeling: float
    narrative_simplification: float
    fb: float = 0.0
    fb_level: FBLevel = FBLevel.LOW

    def derive(self) -> None:
        self.fb = round((self.fear_amplification + self.anger_channeling + self.narrative_simplification) / 3, 2)
        self.fb_level = _fb_level(self.fb)


@dataclass
class PFEMERegistry:
    narratives:  Dict[str, NarrativeRecord] = field(default_factory=dict)
    ei_records:  Dict[str, EIRecord]        = field(default_factory=dict)
    ps_records:  Dict[str, PSRecord]        = field(default_factory=dict)
    fb_records:  Dict[str, FBRecord]        = field(default_factory=dict)

    def get_extreme_ei(self) -> List[EIRecord]: return [r for r in self.ei_records.values() if r.ei_level == EILevel.EXTREME]
    def get_extreme_ps(self) -> List[PSRecord]: return [r for r in self.ps_records.values() if r.ps_level == PSLevel.EXTREME]
    def get_extreme_fb(self) -> List[FBRecord]: return [r for r in self.fb_records.values() if r.fb_level == FBLevel.EXTREME]
    def get_by_type(self, t: NarrativeType) -> List[NarrativeRecord]:
        return [n for n in self.narratives.values() if n.narrative_type == t]
