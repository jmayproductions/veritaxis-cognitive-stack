"""IOCSS models — enums, dataclasses, registry."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Enums ────────────────────────────────────────────────────────────────────

class InfoContextType(Enum):
    HEALTH_CRISIS   = "Health Crisis"
    CONFLICT        = "Conflict"
    ELECTORAL       = "Electoral"
    TECH_HYPE       = "Tech Hype"
    FINANCIAL       = "Financial"
    SOCIAL_MEDIA    = "Social Media"


class IDLevel(Enum):
    """Information Density — 0-25 LOW / 26-50 MODERATE / 51-75 HIGH / 76-100 CRITICAL"""
    LOW      = "Low"
    MODERATE = "Moderate"
    HIGH     = "High"
    CRITICAL = "Critical"


class CLLevel(Enum):
    """Cognitive Load — 0-25 LOW / 26-50 MODERATE / 51-75 HIGH / 76-100 OVERWHELMING"""
    LOW          = "Low"
    MODERATE     = "Moderate"
    HIGH         = "High"
    OVERWHELMING = "Overwhelming"


class SNRLevel(Enum):
    """Signal-to-Noise Ratio — 0-25 LOW / 26-50 MODERATE / 51-75 HIGH / 76-100 CLEAR"""
    LOW      = "Low"
    MODERATE = "Moderate"
    HIGH     = "High"
    CLEAR    = "Clear"


# ── Level helpers ─────────────────────────────────────────────────────────────

def _id_level(v: float) -> IDLevel:
    if v <= 25: return IDLevel.LOW
    if v <= 50: return IDLevel.MODERATE
    if v <= 75: return IDLevel.HIGH
    return IDLevel.CRITICAL


def _cl_level(v: float) -> CLLevel:
    if v <= 25: return CLLevel.LOW
    if v <= 50: return CLLevel.MODERATE
    if v <= 75: return CLLevel.HIGH
    return CLLevel.OVERWHELMING


def _snr_level(v: float) -> SNRLevel:
    if v <= 25: return SNRLevel.LOW
    if v <= 50: return SNRLevel.MODERATE
    if v <= 75: return SNRLevel.HIGH
    return SNRLevel.CLEAR


# ── Dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class InfoEnvironmentRecord:
    env_id:       str
    name:         str
    context_type: InfoContextType
    peak_year:    int
    description:  str


@dataclass
class IDRecord:
    volume_score:      float
    source_diversity:  float
    update_frequency:  float
    id_score:  float = field(init=False)
    id_level:  IDLevel = field(init=False)

    def __post_init__(self):
        self.id_score = round((self.volume_score + self.source_diversity + self.update_frequency) / 3, 2)
        self.id_level = _id_level(self.id_score)


@dataclass
class CLRecord:
    complexity:          float
    contradiction_level: float
    processing_demand:   float
    cl_score:  float = field(init=False)
    cl_level:  CLLevel = field(init=False)

    def __post_init__(self):
        self.cl_score = round((self.complexity + self.contradiction_level + self.processing_demand) / 3, 2)
        self.cl_level = _cl_level(self.cl_score)


@dataclass
class SNRRecord:
    meaningful_content_pct: float
    accuracy_rate:          float
    signal_clarity:         float
    snr_score: float = field(init=False)
    snr_level: SNRLevel = field(init=False)

    def __post_init__(self):
        self.snr_score = round((self.meaningful_content_pct + self.accuracy_rate + self.signal_clarity) / 3, 2)
        self.snr_level = _snr_level(self.snr_score)


# ── Registry ──────────────────────────────────────────────────────────────────

class IOCSSRegistry:
    def __init__(self):
        self.environments: Dict[str, InfoEnvironmentRecord] = {}
        self.id_records:   Dict[str, IDRecord]  = {}
        self.cl_records:   Dict[str, CLRecord]  = {}
        self.snr_records:  Dict[str, SNRRecord] = {}

    def add(self, env: InfoEnvironmentRecord, id_r: IDRecord, cl: CLRecord, snr: SNRRecord):
        self.environments[env.env_id] = env
        self.id_records[env.env_id]   = id_r
        self.cl_records[env.env_id]   = cl
        self.snr_records[env.env_id]  = snr

    def get_critical_density(self) -> List[str]:
        return [k for k, v in self.id_records.items() if v.id_level == IDLevel.CRITICAL]

    def get_overwhelming_cl(self) -> List[str]:
        return [k for k, v in self.cl_records.items() if v.cl_level == CLLevel.OVERWHELMING]

    def get_low_snr(self) -> List[str]:
        return [k for k, v in self.snr_records.items() if v.snr_level == SNRLevel.LOW]

    def get_by_context(self, ct: InfoContextType) -> List[str]:
        return [k for k, v in self.environments.items() if v.context_type == ct]
