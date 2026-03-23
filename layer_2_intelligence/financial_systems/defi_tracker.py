"""
DeFi Tracking Module v1.0
==========================
Blockchain-based wealth surveillance for on-chain money flows.
Detects obfuscation via mixers, cross-chain bridges, and privacy protocols.

Source: veritlogicaddon1.md — DeFi Tracking Module v1.0
Data sources (production): Etherscan, Solscan, Dune Analytics, Chainalysis, Nansen

DWFI (DeFi Wealth Flow Index) = 0–100 composite risk score

Cross-integration:
  - WealthTrackerAI.crypto_score ← DWFI
  - EpsteinBridge: flag wallet addresses against known Epstein-network wallets
  - GIM FININT: annotate money flows with DeFi obfuscation signals
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from .models import DeFiTransaction, DeFiTxType, ObfuscationTactic, RiskTier


# ── Known high-risk protocols ──────────────────────────────────────────────────

_MIXER_PROTOCOLS = {
    "tornado cash", "tornado.cash", "wasabi wallet", "samourai wallet",
    "joinmarket", "coinjoin", "chipmixer", "blender.io", "sinbad",
}

_PRIVACY_COINS = {"monero", "xmr", "zcash", "zec", "dash", "grin", "beam"}

_BRIDGE_PROTOCOLS = {
    "wormhole", "hop protocol", "stargate", "across", "multichain",
    "renbridge", "cbridge", "portal bridge", "synapse", "layerzero",
}

_HIGH_RISK_DEX = {
    "uniswap", "sushiswap", "curve", "balancer", "pancakeswap",
    "dydx", "gmx", "vertex", "ostium",
}

# 6 DeFi transaction type signals
_TX_TYPE_SIGNALS: Dict[str, DeFiTxType] = {
    "swap":           DeFiTxType.DEX_SWAP,
    "exchange":       DeFiTxType.DEX_SWAP,
    "liquidity":      DeFiTxType.LIQUIDITY,
    "pool":           DeFiTxType.LIQUIDITY,
    "lend":           DeFiTxType.LENDING,
    "borrow":         DeFiTxType.LENDING,
    "aave":           DeFiTxType.LENDING,
    "compound":       DeFiTxType.LENDING,
    "bridge":         DeFiTxType.BRIDGE,
    "cross-chain":    DeFiTxType.BRIDGE,
    "governance":     DeFiTxType.GOVERNANCE,
    "vote":           DeFiTxType.GOVERNANCE,
    "nft":            DeFiTxType.NFT,
    "mint":           DeFiTxType.NFT,
    "mixer":          DeFiTxType.MIXER,
    "tornado":        DeFiTxType.MIXER,
    "tumbler":        DeFiTxType.MIXER,
}

# 5 DeFi obfuscation tactics (from veritlogicaddon1.md)
_DEFI_OBFUSCATION: Dict[str, ObfuscationTactic] = {
    "tornado":        ObfuscationTactic.PRIVACY_PROTOCOL,
    "mixer":          ObfuscationTactic.PRIVACY_PROTOCOL,
    "monero":         ObfuscationTactic.PRIVACY_PROTOCOL,
    "privacy coin":   ObfuscationTactic.PRIVACY_PROTOCOL,
    "bridge":         ObfuscationTactic.LAYERING,
    "cross-chain":    ObfuscationTactic.LAYERING,
    "nft":            ObfuscationTactic.CHARITY_WASHING,   # NFT charity washing
    "pump":           ObfuscationTactic.SHELL_COMPANY,     # pump-and-dump vehicles
    "wash":           ObfuscationTactic.LAYERING,
    "foundation":     ObfuscationTactic.CHARITY_WASHING,
}

_WALLET_RE = re.compile(r'\b0x[0-9a-fA-F]{40}\b|\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b')
_AMOUNT_RE = re.compile(r'[\d,]+(?:\.\d+)?\s*(?:ETH|BTC|SOL|USDT|USDC|DAI|MATIC|BNB)', re.IGNORECASE)


@dataclass
class DeFiProfile:
    """DeFi intelligence profile for a wallet / actor."""
    actor_name:     str
    wallet_address: str = ""
    chain:          str = "multi"

    dwfi:           float = 0.0          # DeFi Wealth Flow Index 0–100
    risk_tier:      RiskTier = RiskTier.LOW

    total_volume_usd:  Optional[float] = None
    tx_count:          int             = 0
    mixer_interactions:int             = 0
    bridge_hops:       int             = 0
    privacy_coin_use:  int             = 0

    transactions:   List[DeFiTransaction] = field(default_factory=list)
    obfuscation:    List[ObfuscationTactic] = field(default_factory=list)
    flagged_protocols: List[str]         = field(default_factory=list)

    # Cross-system
    epstein_linked: bool                  = False
    wfi_contribution: float               = 0.0   # feeds back into WealthProfile

    def to_dict(self) -> dict:
        return {
            "actor_name":     self.actor_name,
            "wallet_address": self.wallet_address,
            "chain":          self.chain,
            "dwfi":           round(self.dwfi, 2),
            "risk_tier":      self.risk_tier.value,
            "tx_count":       self.tx_count,
            "mixer_interactions": self.mixer_interactions,
            "bridge_hops":    self.bridge_hops,
            "privacy_coin_use": self.privacy_coin_use,
            "obfuscation":    [o.value for o in self.obfuscation],
            "flagged_protocols": self.flagged_protocols,
            "epstein_linked": self.epstein_linked,
        }


class DeFiTracker:
    """
    DeFi Tracking Module v1.0.

    Usage::
        tracker = DeFiTracker()
        profile = tracker.analyze_text(text, actor_name="Jeffrey Epstein")
        # In production: profile = tracker.analyze_wallet("0xABC...", chain="ETH")
    """

    def analyze_text(
        self,
        text:       str,
        actor_name: str = "Unknown",
        wallet:     str = "",
    ) -> DeFiProfile:
        """Extract DeFi signals from text (for offline/document analysis)."""
        profile = DeFiProfile(actor_name=actor_name, wallet_address=wallet)
        text_lower = text.lower()

        # Detect protocol mentions
        for proto in _MIXER_PROTOCOLS:
            if proto in text_lower:
                profile.mixer_interactions += 1
                profile.flagged_protocols.append(proto)

        for proto in _BRIDGE_PROTOCOLS:
            if proto in text_lower:
                profile.bridge_hops += 1

        for coin in _PRIVACY_COINS:
            if coin in text_lower:
                profile.privacy_coin_use += 1
                profile.flagged_protocols.append(coin)

        # Extract obfuscation tactics
        for signal, tactic in _DEFI_OBFUSCATION.items():
            if signal in text_lower:
                profile.obfuscation.append(tactic)
        profile.obfuscation = list(set(profile.obfuscation))

        # Extract mock transactions from text
        profile.transactions = self._extract_from_text(text, text_lower)
        profile.tx_count = len(profile.transactions)

        # Score
        profile.dwfi = self._compute_dwfi(profile)
        profile.risk_tier = self._risk_tier(profile.dwfi)
        profile.wfi_contribution = profile.dwfi / 10   # 0–10 for WealthProfile

        return profile

    def _extract_from_text(self, text: str, text_lower: str) -> List[DeFiTransaction]:
        txs = []
        wallets = _WALLET_RE.findall(text)
        amounts = _AMOUNT_RE.findall(text)

        # Build mock transactions from detected signals
        tx_type = self._infer_tx_type(text_lower)
        obf = [t for s, t in _DEFI_OBFUSCATION.items() if s in text_lower]

        if wallets or (any(p in text_lower for p in
                          list(_MIXER_PROTOCOLS) + list(_BRIDGE_PROTOCOLS))):
            txs.append(DeFiTransaction(
                tx_hash=wallets[0] if wallets else "text_extracted",
                tx_type=tx_type,
                from_address=wallets[0] if len(wallets) > 0 else "unknown",
                to_address=wallets[1] if len(wallets) > 1 else "unknown",
                protocol=self._detect_protocol(text_lower),
                chain=self._detect_chain(text_lower),
                amount_usd=None,
                token=amounts[0].split()[-1] if amounts else None,
                obfuscation=list(set(obf)),
                mixer_flag=any(p in text_lower for p in _MIXER_PROTOCOLS),
                bridge_flag=any(p in text_lower for p in _BRIDGE_PROTOCOLS),
                risk_score=min(len(obf) * 25, 100),
            ))
        return txs

    def _compute_dwfi(self, profile: DeFiProfile) -> float:
        """DWFI = DeFi Transaction Score aggregated."""
        base = 0.0
        base += min(profile.mixer_interactions * 30, 40)
        base += min(profile.bridge_hops * 15, 30)
        base += min(profile.privacy_coin_use * 20, 20)
        base += len(profile.obfuscation) * 5
        return min(base, 100.0)

    def _risk_tier(self, dwfi: float) -> RiskTier:
        if dwfi >= 75: return RiskTier.CRITICAL
        if dwfi >= 50: return RiskTier.HIGH
        if dwfi >= 25: return RiskTier.MODERATE
        return RiskTier.LOW

    def _infer_tx_type(self, text: str) -> DeFiTxType:
        for signal, tx_type in _TX_TYPE_SIGNALS.items():
            if signal in text:
                return tx_type
        return DeFiTxType.UNKNOWN

    def _detect_protocol(self, text: str) -> str:
        for proto in list(_MIXER_PROTOCOLS) + list(_BRIDGE_PROTOCOLS) + list(_HIGH_RISK_DEX):
            if proto in text:
                return proto
        return "unknown"

    def _detect_chain(self, text: str) -> str:
        chains = {"ethereum": "ETH", "bitcoin": "BTC", "solana": "SOL",
                  "polygon": "MATIC", "binance": "BNB", "avalanche": "AVAX"}
        for name, sym in chains.items():
            if name in text or sym.lower() in text:
                return sym
        return "unknown"
