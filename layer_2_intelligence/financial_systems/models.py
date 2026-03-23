"""
Financial Systems Models
========================
Shared data structures for Wealth Tracker AI and DeFi Tracking Module.
Source: veritlogicaddon1.md — Wealth Tracker AI v1.0, DeFi Tracking Module v1.0
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class WealthFlowType(Enum):
    PHILANTHROPIC = "philanthropic"      # Foundation grants, donations
    INVESTMENT    = "investment"          # Equity, bonds, PE
    OFFSHORE      = "offshore"            # Shell/offshore routing
    POLITICAL     = "political"           # Campaign, PAC, lobbying
    PERSONAL      = "personal"            # Lifestyle, real estate, personal
    DEFI          = "defi"                # On-chain DeFi activity
    UNKNOWN       = "unknown"


class ObfuscationTactic(Enum):
    SHELL_COMPANY       = "shell_company"
    NOMINEE_STRUCTURE   = "nominee_structure"
    LAYERING            = "layering"              # Multiple entity hops
    CHARITY_WASHING     = "charity_washing"       # Foundation as cover
    PRIVACY_PROTOCOL    = "privacy_protocol"      # Crypto mixers, Monero
    CONSULTING_FEE      = "consulting_fee"        # Payment obscuration
    REAL_ESTATE_FLIP    = "real_estate_flip"      # Property money laundering
    DARK_MONEY_PAC      = "dark_money_pac"        # 501(c)(4) dark money
    REVOLVING_DOOR      = "revolving_door"        # Regulatory capture


class DeFiTxType(Enum):
    DEX_SWAP         = "dex_swap"
    LIQUIDITY        = "liquidity_provision"
    LENDING          = "lending_borrowing"
    BRIDGE           = "bridge_transfer"
    GOVERNANCE       = "governance_vote"
    NFT              = "nft_mint_transfer"
    MIXER            = "mixer_tumbler"
    UNKNOWN          = "unknown"


class RiskTier(Enum):
    LOW      = "low"         # 0–25
    MODERATE = "moderate"    # 25–50
    HIGH     = "high"        # 50–75
    CRITICAL = "critical"    # 75–100


@dataclass
class WealthFlow:
    """A single detected wealth flow event."""
    from_entity:       str
    to_entity:         str
    flow_type:         WealthFlowType
    amount_usd:        Optional[float]  = None
    date:              Optional[str]    = None
    jurisdiction:      Optional[str]    = None
    purpose:           Optional[str]    = None
    obfuscation:       List[ObfuscationTactic] = field(default_factory=list)
    source:            str              = ""          # data source (FEC, SEC, ICIJ...)
    confidence:        float            = 0.7
    impact_score:      float            = 0.0         # 0–10
    transparency_score:float            = 5.0         # 0–10
    notes:             str              = ""
    epstein_linked:    bool             = False

    def wfs(self) -> float:
        """Wealth Flow Score: weighted composite."""
        origin_adj = -2.0 if self.obfuscation else 0.0
        manip_pen  = len(self.obfuscation) * 0.5
        return (
            self.impact_score      * 0.5
            + self.transparency_score * 0.3
            + origin_adj           * 0.1
            - manip_pen            * 0.1
        )

    def to_dict(self) -> dict:
        return {
            "from_entity":        self.from_entity,
            "to_entity":          self.to_entity,
            "flow_type":          self.flow_type.value,
            "amount_usd":         self.amount_usd,
            "date":               self.date,
            "jurisdiction":       self.jurisdiction,
            "purpose":            self.purpose,
            "obfuscation":        [o.value for o in self.obfuscation],
            "source":             self.source,
            "confidence":         self.confidence,
            "impact_score":       self.impact_score,
            "transparency_score": self.transparency_score,
            "wfs":                round(self.wfs(), 3),
            "epstein_linked":     self.epstein_linked,
        }


@dataclass
class DeFiTransaction:
    """A single on-chain DeFi transaction."""
    tx_hash:      str
    tx_type:      DeFiTxType
    from_address: str
    to_address:   str
    protocol:     str                    # Uniswap, Aave, Tornado, etc.
    chain:        str                    # ETH, SOL, BTC, etc.
    amount_usd:   Optional[float]        = None
    token:        Optional[str]          = None
    timestamp:    Optional[str]          = None
    obfuscation:  List[ObfuscationTactic] = field(default_factory=list)
    risk_score:   float                  = 0.0        # 0–100
    mixer_flag:   bool                   = False
    bridge_flag:  bool                   = False

    def to_dict(self) -> dict:
        return {
            "tx_hash":      self.tx_hash,
            "tx_type":      self.tx_type.value,
            "from_address": self.from_address,
            "to_address":   self.to_address,
            "protocol":     self.protocol,
            "chain":        self.chain,
            "amount_usd":   self.amount_usd,
            "token":        self.token,
            "timestamp":    self.timestamp,
            "obfuscation":  [o.value for o in self.obfuscation],
            "risk_score":   self.risk_score,
            "mixer_flag":   self.mixer_flag,
            "bridge_flag":  self.bridge_flag,
        }


@dataclass
class WealthProfile:
    """Full wealth intelligence profile for an actor."""
    actor_name:     str
    actor_type:     str                  # politician, lobbyist, corporation, etc.

    # WFI = Wealth Flow Index (0–100)
    wfi:            float                = 0.0
    risk_tier:      RiskTier             = RiskTier.LOW

    # Component scores (0–10 each)
    public_records_score:   float        = 0.0
    campaign_finance_score: float        = 0.0
    nonprofit_score:        float        = 0.0
    offshore_score:         float        = 0.0
    real_estate_score:      float        = 0.0
    securities_score:       float        = 0.0
    network_score:          float        = 0.0
    crypto_score:           float        = 0.0

    flows:          List[WealthFlow]     = field(default_factory=list)
    defi_txs:       List[DeFiTransaction]= field(default_factory=list)
    obfuscation_tactics: List[ObfuscationTactic] = field(default_factory=list)

    # Cross-system hooks
    cchi_score:     Optional[float]      = None   # Politigon CCHI
    epstein_weight: Optional[int]        = None   # Epstein KG weight
    politigon_id:   Optional[str]        = None

    def risk_tier_label(self) -> str:
        if self.wfi >= 75: return "CRITICAL"
        if self.wfi >= 50: return "HIGH"
        if self.wfi >= 25: return "MODERATE"
        return "LOW"

    def to_dict(self) -> dict:
        return {
            "actor_name":  self.actor_name,
            "actor_type":  self.actor_type,
            "wfi":         round(self.wfi, 2),
            "risk_tier":   self.risk_tier_label(),
            "component_scores": {
                "public_records":   self.public_records_score,
                "campaign_finance": self.campaign_finance_score,
                "nonprofit":        self.nonprofit_score,
                "offshore":         self.offshore_score,
                "real_estate":      self.real_estate_score,
                "securities":       self.securities_score,
                "network":          self.network_score,
                "crypto":           self.crypto_score,
            },
            "flow_count":   len(self.flows),
            "defi_tx_count":len(self.defi_txs),
            "obfuscation":  [o.value for o in self.obfuscation_tactics],
            "cchi_score":   self.cchi_score,
            "epstein_weight":self.epstein_weight,
        }
