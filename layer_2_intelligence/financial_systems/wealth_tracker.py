"""
Wealth Tracker AI v1.0
======================
8-component real-time financial intelligence system for tracking elite wealth flows,
offshore structures, and political finance networks.

Source: veritlogicaddon1.md — Wealth Tracker AI v1.0
Data sources: IRS, SEC, Charity Navigator, ICIJ, OpenSecrets, FEC, Blockchain

Components:
  1. Public Financial Records     — IRS filings, FEC disclosures, court records
  2. Campaign Finance             — OpenSecrets, FEC direct contribution data
  3. Nonprofit / Foundation       — Charity Navigator, IRS 990 forms
  4. Offshore / Shell             — ICIJ Offshore Leaks, Panama Papers, FinCEN files
  5. Real Estate                  — Property records, title companies, LLCs
  6. Securities / SEC             — SEC EDGAR, 13F filings, insider trading
  7. Business Network             — Corporate graph, board memberships, shell chains
  8. Blockchain / Crypto          — On-chain wallet analysis (see defi_tracker.py)

WFI (Wealth Flow Index) = 0–100 composite risk score
"""
from __future__ import annotations

import math
import re
from typing import Dict, List, Optional, Tuple

from .models import (
    ObfuscationTactic, RiskTier, WealthFlow, WealthFlowType, WealthProfile,
)

# ── Shell jurisdiction signals ─────────────────────────────────────────────────

_OFFSHORE_JURISDICTIONS = {
    "british virgin islands", "bvi", "cayman islands", "cayman", "panama",
    "bermuda", "jersey", "guernsey", "liechtenstein", "luxembourg",
    "delaware llc", "nevada llc", "wyoming llc", "isle of man",
    "seychelles", "switzerland", "swiss account", "offshore account",
    "nominee director", "beneficial owner", "shell company", "holding company",
}

_OBFUSCATION_SIGNALS = {
    "consulting fee":      ObfuscationTactic.CONSULTING_FEE,
    "advisory fee":        ObfuscationTactic.CONSULTING_FEE,
    "management fee":      ObfuscationTactic.CONSULTING_FEE,
    "speaking fee":        ObfuscationTactic.CONSULTING_FEE,
    "shell company":       ObfuscationTactic.SHELL_COMPANY,
    "holding company":     ObfuscationTactic.SHELL_COMPANY,
    "nominee":             ObfuscationTactic.NOMINEE_STRUCTURE,
    "beneficial owner":    ObfuscationTactic.NOMINEE_STRUCTURE,
    "foundation":          ObfuscationTactic.CHARITY_WASHING,
    "non-profit":          ObfuscationTactic.CHARITY_WASHING,
    "501(c)":              ObfuscationTactic.CHARITY_WASHING,
    "dark money":          ObfuscationTactic.DARK_MONEY_PAC,
    "slush fund":          ObfuscationTactic.DARK_MONEY_PAC,
    "layering":            ObfuscationTactic.LAYERING,
}

_HIGH_RISK_BANKS = {
    "deutsche bank", "jpmorgan", "bear stearns", "citigroup",
    "credit suisse", "ubs", "hsbc", "wachovia",
}

_AMOUNT_RE = re.compile(
    r'\$\s*[\d,]+(?:\.\d+)?\s*(?:million|billion|trillion|M|B|T|bn|mn)?\b'
    r'|[\d,]+(?:\.\d+)?\s*(?:million|billion|trillion)\s*dollars?'
    r'|£\s*[\d,]+(?:\.\d+)?\s*(?:million|billion)?',
    re.IGNORECASE,
)


class WealthTrackerAI:
    """
    8-component Wealth Flow Intelligence system.

    Usage::
        tracker = WealthTrackerAI()
        profile = tracker.analyze_text(text, actor_name="Leon Black", actor_type="financier")
        print(tracker.format_report(profile))

    Cross-integration::
        # Wire in Epstein KG weight
        from layer_2_intelligence.geo_pol.intel_miner.epstein_bridge import EpsteinBridge
        bridge = EpsteinBridge(epstein_data_root="...")
        names, risk = bridge.scan(text)
        profile.epstein_weight = bridge.get_entity_meta("leon black").get("weight")

        # Wire in Politigon CCHI
        from layer_2_intelligence.politigon import CorruptionEngine
        cchi = CorruptionEngine().calculate_cchi(dsm, dlc, fgl, ea)
        profile.cchi_score = cchi["score"]
    """

    def __init__(self, confidence_threshold: float = 0.60) -> None:
        self._threshold = confidence_threshold

    # ── Public API ────────────────────────────────────────────────────────────

    def analyze_text(
        self,
        text:       str,
        actor_name: str      = "Unknown",
        actor_type: str      = "unknown",
    ) -> WealthProfile:
        """Run full 8-component analysis on free text."""
        profile = WealthProfile(actor_name=actor_name, actor_type=actor_type)
        text_lower = text.lower()

        # Component 1: Public financial records signals
        profile.public_records_score = self._score_public_records(text_lower)

        # Component 2: Campaign finance
        profile.campaign_finance_score = self._score_campaign_finance(text_lower)

        # Component 3: Nonprofit / Foundation
        profile.nonprofit_score = self._score_nonprofit(text_lower)

        # Component 4: Offshore / shell
        profile.offshore_score = self._score_offshore(text_lower)
        if profile.offshore_score > 5:
            profile.obfuscation_tactics.append(ObfuscationTactic.SHELL_COMPANY)

        # Component 5: Real estate
        profile.real_estate_score = self._score_real_estate(text_lower)

        # Component 6: Securities / SEC
        profile.securities_score = self._score_securities(text_lower)

        # Component 7: Business network
        profile.network_score = self._score_network(text_lower)

        # Component 8: Crypto (text signal only — full on-chain via DeFiTracker)
        profile.crypto_score = self._score_crypto_signals(text_lower)

        # Detect obfuscation tactics
        profile.obfuscation_tactics.extend(self._detect_obfuscation(text_lower))
        # Deduplicate
        profile.obfuscation_tactics = list(set(profile.obfuscation_tactics))

        # Extract flows
        profile.flows = self._extract_flows(text, text_lower)

        # Compute WFI
        profile.wfi = self._compute_wfi(profile)
        profile.risk_tier = self._risk_tier(profile.wfi)

        return profile

    def merge_epstein(
        self,
        profile: WealthProfile,
        epstein_hits: List[str],
        epstein_weight: Optional[int],
    ) -> None:
        """Annotate profile with Epstein network data."""
        profile.epstein_weight = epstein_weight
        if epstein_weight and epstein_weight > 100:
            profile.wfi = min(profile.wfi + 20, 100)
        for flow in profile.flows:
            if any(h in flow.from_entity.lower() or h in flow.to_entity.lower()
                   for h in epstein_hits):
                flow.epstein_linked = True

    def format_report(self, profile: WealthProfile) -> str:
        tier_color = {"LOW": "GREEN", "MODERATE": "YELLOW",
                      "HIGH": "RED", "CRITICAL": "CRITICAL"}
        tier = profile.risk_tier_label()
        lines = [
            "╔══ WEALTH FLOW INTELLIGENCE REPORT ═══════════════════════════",
            f"║  Actor    : {profile.actor_name} ({profile.actor_type})",
            f"║  WFI      : {profile.wfi:.1f}/100  [{tier_color.get(tier, tier)}]",
            f"║  Risk     : {tier}",
            "╚═══════════════════════════════════════════════════════════════",
            "",
            "COMPONENT SCORES (0-10)",
            "-----------------------",
            f"  Public Records   : {profile.public_records_score:.1f}",
            f"  Campaign Finance : {profile.campaign_finance_score:.1f}",
            f"  Nonprofit/Found. : {profile.nonprofit_score:.1f}",
            f"  Offshore/Shell   : {profile.offshore_score:.1f}",
            f"  Real Estate      : {profile.real_estate_score:.1f}",
            f"  Securities/SEC   : {profile.securities_score:.1f}",
            f"  Business Network : {profile.network_score:.1f}",
            f"  Crypto/DeFi      : {profile.crypto_score:.1f}",
        ]
        if profile.obfuscation_tactics:
            lines += ["", "OBFUSCATION TACTICS DETECTED"]
            for o in profile.obfuscation_tactics:
                lines.append(f"  - {o.value}")
        if profile.epstein_weight:
            lines += [f"", f"EPSTEIN KG WEIGHT: {profile.epstein_weight}"]
        if profile.flows:
            lines += ["", f"MONEY FLOWS ({len(profile.flows)})"]
            for f in profile.flows[:5]:
                ep = " [EPSTEIN]" if f.epstein_linked else ""
                lines.append(
                    f"  {f.from_entity} -> {f.to_entity}"
                    f"  [{f.flow_type.value}]"
                    f"  {f.amount_usd or 'undisclosed'}"
                    f"  {ep}"
                )
        return "\n".join(lines)

    # ── Component scorers ─────────────────────────────────────────────────────

    def _score_public_records(self, text: str) -> float:
        signals = ["irs", "tax return", "filing", "disclosure", "audit",
                   "court record", "judgment", "bankruptcy", "forfeiture"]
        return self._signal_score(text, signals)

    def _score_campaign_finance(self, text: str) -> float:
        signals = ["pac", "super pac", "campaign contribution", "political donation",
                   "fec", "opensecrets", "dark money", "bundler", "fundraiser",
                   "501(c)(4)", "501(c)(6)", "joint fundraising"]
        return self._signal_score(text, signals)

    def _score_nonprofit(self, text: str) -> float:
        signals = ["foundation", "non-profit", "nonprofit", "charity", "501(c)(3)",
                   "990 form", "charity navigator", "grant", "endowment",
                   "philanthropist", "tax-exempt"]
        return self._signal_score(text, signals)

    def _score_offshore(self, text: str) -> float:
        hits = sum(1 for j in _OFFSHORE_JURISDICTIONS if j in text)
        return min(hits * 1.5, 10.0)

    def _score_real_estate(self, text: str) -> float:
        signals = ["real estate", "property", "mortgage", "title company", "llc",
                   "limited liability", "deed", "mansion", "estate", "penthouse",
                   "investment property", "luxury"]
        return self._signal_score(text, signals)

    def _score_securities(self, text: str) -> float:
        signals = ["sec filing", "13f", "edgar", "insider trading", "stock option",
                   "short position", "hedge fund", "private equity", "ipo",
                   "securities fraud", "sec investigation"]
        return self._signal_score(text, signals)

    def _score_network(self, text: str) -> float:
        signals = ["board member", "director", "subsidiary", "affiliate", "parent company",
                   "joint venture", "cross-ownership", "revolving door", "lobbying",
                   "connected to", "linked to", "associated with"]
        return self._signal_score(text, signals)

    def _score_crypto_signals(self, text: str) -> float:
        signals = ["bitcoin", "ethereum", "crypto", "blockchain", "wallet",
                   "defi", "nft", "monero", "privacy coin", "mixer", "tumbler",
                   "cold wallet", "exchange", "binance", "coinbase"]
        return self._signal_score(text, signals)

    def _signal_score(self, text: str, signals: List[str]) -> float:
        hits = sum(1 for s in signals if s in text)
        return min(hits * 1.2, 10.0)

    def _detect_obfuscation(self, text: str) -> List[ObfuscationTactic]:
        found = []
        for signal, tactic in _OBFUSCATION_SIGNALS.items():
            if signal in text:
                found.append(tactic)
        if any(b in text for b in _HIGH_RISK_BANKS):
            found.append(ObfuscationTactic.LAYERING)
        return found

    def _extract_flows(self, text: str, text_lower: str) -> List[WealthFlow]:
        flows = []
        chunks = self._sliding_chunks(text, 600, overlap=150)
        for chunk in chunks:
            cl = chunk.lower()
            amounts = _AMOUNT_RE.findall(chunk)
            has_flow = any(t in cl for t in [
                "paid", "transferred", "donated", "funded", "invested",
                "consulting fee", "advisory fee", "wire transfer", "loan",
                "kickback", "bribe", "slush", "dark money"
            ])
            if not (has_flow and amounts):
                continue
            obs = [t for s, t in _OBFUSCATION_SIGNALS.items() if s in cl]
            jur = next((j for j in _OFFSHORE_JURISDICTIONS if j in cl), None)
            flow_type = self._infer_flow_type(cl)
            from_e, to_e = self._extract_from_to(chunk)
            flows.append(WealthFlow(
                from_entity=from_e,
                to_entity=to_e,
                flow_type=flow_type,
                amount_usd=None,  # parsed as string; parse to float in production
                purpose=next((t for t in ["consulting fee", "bribe", "donation",
                              "investment", "loan"] if t in cl), None),
                jurisdiction=jur,
                obfuscation=list(set(obs)),
                source="text_extraction",
                confidence=0.7 + (0.1 if amounts else 0) + (0.1 if jur else 0),
                impact_score=min(len(obs) * 2.5, 10.0),
                transparency_score=max(10.0 - len(obs) * 2.0, 0.0),
            ))
        return flows[:20]

    def _compute_wfi(self, profile: WealthProfile) -> float:
        """WFI = weighted mean of component scores × 10 + obfuscation penalty."""
        components = [
            profile.public_records_score   * 1.0,
            profile.campaign_finance_score * 1.5,
            profile.nonprofit_score        * 1.2,
            profile.offshore_score         * 2.0,   # highest weight
            profile.real_estate_score      * 0.8,
            profile.securities_score       * 1.0,
            profile.network_score          * 1.2,
            profile.crypto_score           * 1.3,
        ]
        total_weight = 1.0+1.5+1.2+2.0+0.8+1.0+1.2+1.3
        base = sum(components) / total_weight   # 0–10
        obfuscation_bonus = len(profile.obfuscation_tactics) * 5
        flow_bonus = min(len(profile.flows) * 3, 15)
        return min((base * 5) + obfuscation_bonus + flow_bonus, 100.0)

    def _risk_tier(self, wfi: float) -> RiskTier:
        if wfi >= 75: return RiskTier.CRITICAL
        if wfi >= 50: return RiskTier.HIGH
        if wfi >= 25: return RiskTier.MODERATE
        return RiskTier.LOW

    def _infer_flow_type(self, text: str) -> WealthFlowType:
        if any(w in text for w in ("bribe", "kickback", "corrupt")): return WealthFlowType.POLITICAL
        if any(w in text for w in ("offshore", "shell", "cayman", "bvi")): return WealthFlowType.OFFSHORE
        if any(w in text for w in ("foundation", "grant", "donation", "philanthrop")): return WealthFlowType.PHILANTHROPIC
        if any(w in text for w in ("investment", "equity", "fund", "private equity")): return WealthFlowType.INVESTMENT
        if any(w in text for w in ("pac", "campaign", "political", "fec")): return WealthFlowType.POLITICAL
        return WealthFlowType.UNKNOWN

    def _extract_from_to(self, chunk: str) -> Tuple[str, str]:
        m = re.search(r'from\s+([A-Z][A-Za-z\s&.]+?)\s+to\s+([A-Z][A-Za-z\s&.]+)',chunk)
        if m:
            return m.group(1).strip()[:60], m.group(2).strip()[:60]
        return "unknown", "unknown"

    def _sliding_chunks(self, text: str, size: int, overlap: int) -> List[str]:
        chunks, step = [], size - overlap
        for i in range(0, len(text), step):
            chunks.append(text[i:i + size])
            if i + size >= len(text): break
        return chunks
