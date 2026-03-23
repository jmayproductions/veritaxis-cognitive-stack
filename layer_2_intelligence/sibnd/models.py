"""SIBND — Synthetic Influence & Bot Network Detection — Models"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class NetworkOrigin(str, Enum):
    STATE_SPONSORED = "State-Sponsored"
    DOMESTIC        = "Domestic"
    COMMERCIAL      = "Commercial"
    UNKNOWN         = "Unknown"


class BPSLevel(str, Enum):
    ORGANIC        = "Organic"        # 0–20
    LOW_BOT        = "Low Bot"        # 21–40
    MODERATE_BOT   = "Moderate Bot"   # 41–60
    HIGH_BOT       = "High Bot"       # 61–80
    CONFIRMED_BOT  = "Confirmed Bot"  # 81–100


class CILevel(str, Enum):
    UNCOORDINATED       = "Uncoordinated"        # 0–20
    LOW                 = "Low"                  # 21–40
    MODERATE            = "Moderate"             # 41–60
    HIGH                = "High"                 # 61–80
    HIGHLY_COORDINATED  = "Highly Coordinated"   # 81–100


class NDLevel(str, Enum):
    SPARSE       = "Sparse"       # 0–25
    MODERATE     = "Moderate"     # 26–50
    DENSE        = "Dense"        # 51–75
    HIGHLY_DENSE = "Highly Dense" # 76–100


def _bps_level(v: float) -> BPSLevel:
    if v <= 20: return BPSLevel.ORGANIC
    if v <= 40: return BPSLevel.LOW_BOT
    if v <= 60: return BPSLevel.MODERATE_BOT
    if v <= 80: return BPSLevel.HIGH_BOT
    return BPSLevel.CONFIRMED_BOT


def _ci_level(v: float) -> CILevel:
    if v <= 20: return CILevel.UNCOORDINATED
    if v <= 40: return CILevel.LOW
    if v <= 60: return CILevel.MODERATE
    if v <= 80: return CILevel.HIGH
    return CILevel.HIGHLY_COORDINATED


def _nd_level(v: float) -> NDLevel:
    if v <= 25: return NDLevel.SPARSE
    if v <= 50: return NDLevel.MODERATE
    if v <= 75: return NDLevel.DENSE
    return NDLevel.HIGHLY_DENSE


@dataclass
class NetworkRecord:
    network_id: str
    name: str
    origin: NetworkOrigin
    description: str
    estimated_accounts: int
    primary_platform: str


@dataclass
class BPSRecord:
    network_id: str
    posting_synchronicity: float
    account_similarity: float
    content_duplication: float
    bps: float = 0.0
    bps_level: BPSLevel = BPSLevel.ORGANIC

    def derive(self) -> None:
        self.bps = round((self.posting_synchronicity + self.account_similarity + self.content_duplication) / 3, 2)
        self.bps_level = _bps_level(self.bps)


@dataclass
class CIRecord:
    network_id: str
    network_clustering: float
    timing_correlation: float
    message_uniformity: float
    ci: float = 0.0
    ci_level: CILevel = CILevel.UNCOORDINATED

    def derive(self) -> None:
        self.ci = round((self.network_clustering + self.timing_correlation + self.message_uniformity) / 3, 2)
        self.ci_level = _ci_level(self.ci)


@dataclass
class NDRecord:
    network_id: str
    node_density: float
    link_density: float
    centralization: float
    nd: float = 0.0
    nd_level: NDLevel = NDLevel.SPARSE

    def derive(self) -> None:
        self.nd = round((self.node_density + self.link_density + self.centralization) / 3, 2)
        self.nd_level = _nd_level(self.nd)


@dataclass
class SIBNDRegistry:
    networks:   Dict[str, NetworkRecord] = field(default_factory=dict)
    bps_records: Dict[str, BPSRecord]   = field(default_factory=dict)
    ci_records:  Dict[str, CIRecord]    = field(default_factory=dict)
    nd_records:  Dict[str, NDRecord]    = field(default_factory=dict)

    def get_confirmed_bots(self)         -> List[BPSRecord]: return [r for r in self.bps_records.values() if r.bps_level == BPSLevel.CONFIRMED_BOT]
    def get_highly_coordinated(self)     -> List[CIRecord]:  return [r for r in self.ci_records.values()  if r.ci_level  == CILevel.HIGHLY_COORDINATED]
    def get_highly_dense(self)           -> List[NDRecord]:  return [r for r in self.nd_records.values()  if r.nd_level  == NDLevel.HIGHLY_DENSE]
    def get_state_sponsored(self)        -> List[NetworkRecord]: return [n for n in self.networks.values() if n.origin == NetworkOrigin.STATE_SPONSORED]
    def get_high_bot_or_above(self)      -> List[BPSRecord]:
        return [r for r in self.bps_records.values() if r.bps_level in (BPSLevel.HIGH_BOT, BPSLevel.CONFIRMED_BOT)]
