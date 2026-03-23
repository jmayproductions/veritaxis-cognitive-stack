"""SMCMS models — 6 algorithm enums, dataclasses, and registry."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Platform type ─────────────────────────────────────────────────────────────

class PlatformType(Enum):
    SOCIAL      = "Social"
    VIDEO       = "Video"
    DISCUSSION  = "Discussion"
    NEWSLETTER  = "Newsletter"


# ── Level enums (0-25 / 26-50 / 51-75 / 76-100) ──────────────────────────────

class PCILevel(Enum):
    """Platform Concentration Index"""
    FRAGMENTED             = "Fragmented"
    MODERATE_CONCENTRATION = "Moderate Concentration"
    HIGH_CONCENTRATION     = "High Concentration"
    MONOPOLY               = "Monopoly"


class CCILevel(Enum):
    """Creator Concentration Index"""
    DISTRIBUTED            = "Distributed"
    MODERATE_CONCENTRATION = "Moderate Concentration"
    HIGH_CONCENTRATION     = "High Concentration"
    ELITE_CAPTURE          = "Elite Capture"


class ACSLevel(Enum):
    """Algorithmic Control Score"""
    LOW_CONTROL      = "Low Control"
    MODERATE_CONTROL = "Moderate Control"
    HIGH_CONTROL     = "High Control"
    TOTAL_CONTROL    = "Total Control"


class DISLevel(Enum):
    """Deplatforming Impact Score"""
    LOW_RISK      = "Low Risk"
    MODERATE_RISK = "Moderate Risk"
    HIGH_RISK     = "High Risk"
    CRITICAL_RISK = "Critical Risk"


class DOLSLevel(Enum):
    """Data Ownership & Lock-In Score"""
    OPEN             = "Open"
    MODERATE_LOCKIN  = "Moderate Lock-In"
    HIGH_LOCKIN      = "High Lock-In"
    TOTAL_LOCKIN     = "Total Lock-In"


class CPDSLevel(Enum):
    """Cross-Platform Dependency Score"""
    DIVERSIFIED          = "Diversified"
    MODERATE_DEPENDENCY  = "Moderate Dependency"
    HIGH_DEPENDENCY      = "High Dependency"
    CRITICAL_DEPENDENCY  = "Critical Dependency"


# ── Level helpers ─────────────────────────────────────────────────────────────

def _pci_level(v: float) -> PCILevel:
    if v <= 25: return PCILevel.FRAGMENTED
    if v <= 50: return PCILevel.MODERATE_CONCENTRATION
    if v <= 75: return PCILevel.HIGH_CONCENTRATION
    return PCILevel.MONOPOLY


def _cci_level(v: float) -> CCILevel:
    if v <= 25: return CCILevel.DISTRIBUTED
    if v <= 50: return CCILevel.MODERATE_CONCENTRATION
    if v <= 75: return CCILevel.HIGH_CONCENTRATION
    return CCILevel.ELITE_CAPTURE


def _acs_level(v: float) -> ACSLevel:
    if v <= 25: return ACSLevel.LOW_CONTROL
    if v <= 50: return ACSLevel.MODERATE_CONTROL
    if v <= 75: return ACSLevel.HIGH_CONTROL
    return ACSLevel.TOTAL_CONTROL


def _dis_level(v: float) -> DISLevel:
    if v <= 25: return DISLevel.LOW_RISK
    if v <= 50: return DISLevel.MODERATE_RISK
    if v <= 75: return DISLevel.HIGH_RISK
    return DISLevel.CRITICAL_RISK


def _dols_level(v: float) -> DOLSLevel:
    if v <= 25: return DOLSLevel.OPEN
    if v <= 50: return DOLSLevel.MODERATE_LOCKIN
    if v <= 75: return DOLSLevel.HIGH_LOCKIN
    return DOLSLevel.TOTAL_LOCKIN


def _cpds_level(v: float) -> CPDSLevel:
    if v <= 25: return CPDSLevel.DIVERSIFIED
    if v <= 50: return CPDSLevel.MODERATE_DEPENDENCY
    if v <= 75: return CPDSLevel.HIGH_DEPENDENCY
    return CPDSLevel.CRITICAL_DEPENDENCY


# ── Platform record ───────────────────────────────────────────────────────────

@dataclass
class PlatformRecord:
    platform_id:   str
    name:          str
    platform_type: PlatformType
    founded:       int
    description:   str


# ── Algorithm records ─────────────────────────────────────────────────────────

@dataclass
class PCIRecord:
    """Platform Concentration Index — HHI-adapted attention market share."""
    attention_share:      float
    revenue_share:        float
    content_volume_share: float
    pci:       float = field(init=False)
    pci_level: PCILevel = field(init=False)

    def __post_init__(self):
        self.pci = round((self.attention_share + self.revenue_share + self.content_volume_share) / 3, 2)
        self.pci_level = _pci_level(self.pci)


@dataclass
class CCIRecord:
    """Creator Concentration Index — top creator reach dominance."""
    top_creator_reach:     float
    influencer_concentration: float
    elite_dominance:       float
    cci:       float = field(init=False)
    cci_level: CCILevel = field(init=False)

    def __post_init__(self):
        self.cci = round((self.top_creator_reach + self.influencer_concentration + self.elite_dominance) / 3, 2)
        self.cci_level = _cci_level(self.cci)


@dataclass
class ACSRecord:
    """Algorithmic Control Score — algorithmic vs direct reach."""
    discovery_rate:       float
    algo_amplification:   float
    feed_algorithm_weight: float
    acs:       float = field(init=False)
    acs_level: ACSLevel = field(init=False)

    def __post_init__(self):
        self.acs = round((self.discovery_rate + self.algo_amplification + self.feed_algorithm_weight) / 3, 2)
        self.acs_level = _acs_level(self.acs)


@dataclass
class DISRecord:
    """Deplatforming Impact Score — fragility of creators/narratives."""
    platform_dependency:    float
    audience_concentration: float
    revenue_dependency:     float
    dis:       float = field(init=False)
    dis_level: DISLevel = field(init=False)

    def __post_init__(self):
        self.dis = round((self.platform_dependency + self.audience_concentration + self.revenue_dependency) / 3, 2)
        self.dis_level = _dis_level(self.dis)


@dataclass
class DOLSRecord:
    """Data Ownership & Lock-In Score — platform data control strength."""
    data_portability_score: float   # higher = more locked in (inverse of portability)
    api_restriction:        float
    audience_lock:          float
    dols:       float = field(init=False)
    dols_level: DOLSLevel = field(init=False)

    def __post_init__(self):
        self.dols = round((self.data_portability_score + self.api_restriction + self.audience_lock) / 3, 2)
        self.dols_level = _dols_level(self.dols)


@dataclass
class CPDSRecord:
    """Cross-Platform Dependency Score — platform diversification vs lock-in."""
    traffic_concentration:  float
    revenue_concentration:  float
    substitute_difficulty:  float
    cpds:       float = field(init=False)
    cpds_level: CPDSLevel = field(init=False)

    def __post_init__(self):
        self.cpds = round((self.traffic_concentration + self.revenue_concentration + self.substitute_difficulty) / 3, 2)
        self.cpds_level = _cpds_level(self.cpds)


# ── Registry ──────────────────────────────────────────────────────────────────

class SMCMSRegistry:
    def __init__(self):
        self.platforms:    Dict[str, PlatformRecord] = {}
        self.pci_records:  Dict[str, PCIRecord]  = {}
        self.cci_records:  Dict[str, CCIRecord]  = {}
        self.acs_records:  Dict[str, ACSRecord]  = {}
        self.dis_records:  Dict[str, DISRecord]  = {}
        self.dols_records: Dict[str, DOLSRecord] = {}
        self.cpds_records: Dict[str, CPDSRecord] = {}

    def add(self, plat: PlatformRecord, pci: PCIRecord, cci: CCIRecord,
            acs: ACSRecord, dis: DISRecord, dols: DOLSRecord, cpds: CPDSRecord):
        pid = plat.platform_id
        self.platforms[pid]    = plat
        self.pci_records[pid]  = pci
        self.cci_records[pid]  = cci
        self.acs_records[pid]  = acs
        self.dis_records[pid]  = dis
        self.dols_records[pid] = dols
        self.cpds_records[pid] = cpds

    # ── Filters ───────────────────────────────────────────────────────────────

    def get_monopoly(self) -> List[str]:
        return [k for k, v in self.pci_records.items() if v.pci_level == PCILevel.MONOPOLY]

    def get_elite_capture(self) -> List[str]:
        return [k for k, v in self.cci_records.items() if v.cci_level == CCILevel.ELITE_CAPTURE]

    def get_total_control(self) -> List[str]:
        return [k for k, v in self.acs_records.items() if v.acs_level == ACSLevel.TOTAL_CONTROL]

    def get_critical_risk(self) -> List[str]:
        return [k for k, v in self.dis_records.items() if v.dis_level == DISLevel.CRITICAL_RISK]

    def get_total_lockin(self) -> List[str]:
        return [k for k, v in self.dols_records.items() if v.dols_level == DOLSLevel.TOTAL_LOCKIN]

    def get_critical_dependency(self) -> List[str]:
        return [k for k, v in self.cpds_records.items() if v.cpds_level == CPDSLevel.CRITICAL_DEPENDENCY]

    def get_by_type(self, pt: PlatformType) -> List[str]:
        return [k for k, v in self.platforms.items() if v.platform_type == pt]
