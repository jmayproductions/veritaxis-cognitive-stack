"""
Corporate Power Analysis Engine (CPAE) v1.0
Layer 2 Intelligence — Stack AA: IME → CPAE → FSI → SAS → EOI

Spec source: MODULE_REGISTRY.md M-171, polalgo.md

Implements 30+ entity-specific agent/decision/grok triples plus:
  - LSTMCorporateForecaster (pure-Python, no torch dependency)
  - ContractAnomalyDetector
  - ESGContradictionAnalyzer
  - PassiveInvestingNarrativeAnalyzer

Signal formula (from EntityLogic ILP pattern):
  influence_signal = 0.35*revenue_share + 0.30*lobbying_roi + 0.20*market_concentration + 0.15*revolving_door

ZNIE integration : influence_signal > 0.7 → NPRS boost +0.2
ESA integration  : ESG contradiction score → Deception modifier
Politigon        : feeds PolitigonCard composite
FIBAS            : ContractAnomalyDetector shares logic with financial_systems layer
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class CorporateSector(str, Enum):
    FINANCE        = "Finance"
    DEFENSE        = "Defense"
    TECHNOLOGY     = "Technology"
    ENERGY         = "Energy"
    CONSUMER       = "Consumer Goods"
    MEDIA          = "Media"
    PHARMA         = "Pharmaceuticals"
    AUTO           = "Automotive"
    RESOURCES      = "Natural Resources"
    RETAIL         = "Retail"
    INDUSTRIAL     = "Industrial"

class PowerTier(str, Enum):
    TIER1 = "Tier 1 — Systemic"      # >0.80 influence
    TIER2 = "Tier 2 — Major"         # 0.60-0.80
    TIER3 = "Tier 3 — Significant"   # 0.40-0.60
    TIER4 = "Tier 4 — Moderate"      # <0.40

class ESGLabel(str, Enum):
    GENUINE      = "Genuine"
    MINOR_GAP    = "Minor Gap"
    GREENWASHING = "Greenwashing"
    SEVERE       = "Severe Contradiction"


# ---------------------------------------------------------------------------
# Input / Output models
# ---------------------------------------------------------------------------

@dataclass
class EntityInput:
    """Standard input for any CorporateAgent.analyze()."""
    revenue_usd_bn: float         # Annual revenue in USD billions
    lobbying_spend_mn: float      # Annual lobbying spend in USD millions
    market_share_pct: float       # 0-100: market share in primary sector
    revolving_door_count: int     # # of ex-regulators/officials in leadership
    govt_contract_pct: float      # 0-100: % revenue from govt contracts
    esg_score: float              # 0-100: self-reported ESG score
    esg_incident_count: int       # # of verified ESG violations in 3 years
    political_donation_mn: float  # Total political donations (PAC + dark money) in USD millions
    subsidiary_count: int         # # of subsidiaries (opacity proxy)
    media_ownership: bool         # Owns major media outlets?


@dataclass
class EntityDecision:
    """Decision output from a CorporateDecisionEngine."""
    entity_id: str
    recommended_action: str
    expected_roi: float           # 0-1 scale
    risk_score: float             # 0-1 scale
    budget_allocation: Dict[str, float]   # category → fraction
    rationale: str


@dataclass
class CorporateAnalysisResult:
    """Full result returned by any {Entity}Agent.analyze()."""
    entity_id: str
    entity_name: str
    sector: CorporateSector

    # Core metrics (0-1)
    influence_signal: float
    lobbying_roi: float
    market_concentration: float   # HHI-derived, 0-1
    revolving_door_risk: float    # 0-1
    govt_capture_risk: float      # 0-1

    # Derived
    power_tier: PowerTier
    esg_label: ESGLabel
    esg_contradiction: float      # 0-1

    # Forecasting (simple exponential smoothing proxy)
    revenue_trend: float          # projected % change YoY

    # Flags
    flags: List[str]

    # Cross-module outputs
    znie_nprs_boost: float
    esa_deception_modifier: float    # TnA multiplier (1.0 = no penalty)
    politigon_composite: float       # 0-10 for PolitigonCard

    @property
    def summary(self) -> str:
        return (
            f"{self.entity_name} [{self.sector.value}] | "
            f"Influence={self.influence_signal:.2f} ({self.power_tier.value}) | "
            f"ESG={self.esg_label.value} | Flags={self.flags}"
        )


# ---------------------------------------------------------------------------
# Base classes
# ---------------------------------------------------------------------------

class CorporateDecisionEngine:
    """
    Greedy ILP optimizer for corporate action selection.
    Selects highest-ROI actions within a budget constraint.
    """

    DEFAULT_ACTIONS = [
        ("lobbying_campaign",    0.40, 0.20),   # (action, roi, cost_fraction)
        ("regulatory_capture",   0.60, 0.35),
        ("market_expansion",     0.55, 0.30),
        ("media_narrative",      0.35, 0.10),
        ("revolving_door_hire",  0.50, 0.15),
        ("dark_money_routing",   0.65, 0.25),
        ("esg_pr_campaign",      0.20, 0.05),
        ("merger_acquisition",   0.70, 0.50),
    ]

    def decide(
        self,
        entity_id: str,
        budget: float,
        signal: float,
        available_actions: Optional[List[Tuple[str, float, float]]] = None,
    ) -> EntityDecision:
        actions = available_actions or self.DEFAULT_ACTIONS

        # Greedy knapsack: sort by roi/cost descending
        sorted_actions = sorted(actions, key=lambda a: a[1] / max(a[2], 0.01), reverse=True)

        selected: List[str] = []
        allocation: Dict[str, float] = {}
        remaining = 1.0  # fractional budget

        for name, roi, cost in sorted_actions:
            if remaining >= cost:
                selected.append(name)
                allocation[name] = cost
                remaining -= cost

        expected_roi = sum(
            roi for name, roi, cost in sorted_actions if name in selected
        ) / max(len(selected), 1)

        risk = 1.0 - expected_roi

        rationale = (
            f"Signal={signal:.2f}; selected {len(selected)} actions "
            f"with combined expected ROI={expected_roi:.2f}."
        )

        return EntityDecision(
            entity_id=entity_id,
            recommended_action=selected[0] if selected else "hold",
            expected_roi=expected_roi,
            risk_score=risk,
            budget_allocation=allocation,
            rationale=rationale,
        )


class EntityGrokInterface:
    """
    Natural language query interface for a corporate entity.
    Returns structured insight strings suitable for Grok/LLM prompts.
    """

    def __init__(self, entity_name: str, result: Optional[CorporateAnalysisResult] = None):
        self.entity_name = entity_name
        self._result = result

    def grok(self, query: str) -> str:
        if self._result is None:
            return f"[{self.entity_name}] No analysis loaded. Call analyze() first."
        r = self._result
        return (
            f"[{r.entity_name}] {r.sector.value} | "
            f"Power tier: {r.power_tier.value} | "
            f"Influence signal: {r.influence_signal:.2f} | "
            f"ESG: {r.esg_label.value} | "
            f"Flags: {', '.join(r.flags) or 'None'} | "
            f"Query: {query}"
        )


class CorporateAgentBase:
    """
    Base class for all {Entity}Agent implementations.

    Subclasses override:
        ENTITY_ID   : str
        ENTITY_NAME : str
        SECTOR      : CorporateSector
        _default_weights() → Tuple[float,float,float,float]  (revenue, lobby, mkt, revdoor)
    """

    ENTITY_ID   = "GENERIC"
    ENTITY_NAME = "Generic Entity"
    SECTOR      = CorporateSector.FINANCE

    def __init__(self) -> None:
        self._decision_engine = CorporateDecisionEngine()
        self._grok: Optional[EntityGrokInterface] = None

    # ---------- core formula ----------

    @staticmethod
    def _influence_signal(
        revenue_share: float,
        lobbying_roi: float,
        market_concentration: float,
        revolving_door: float,
    ) -> float:
        """signal = 0.35*rev + 0.30*lob + 0.20*mkt + 0.15*rev_door"""
        return (
            0.35 * revenue_share +
            0.30 * lobbying_roi +
            0.20 * market_concentration +
            0.15 * revolving_door
        )

    @staticmethod
    def _lobbying_roi(lobbying_spend_mn: float, revenue_usd_bn: float) -> float:
        """ROI = log1p(revenue_bn) / log1p(1 + lobbying_spend_mn / 10)  clamped 0-1."""
        if lobbying_spend_mn <= 0:
            return 0.0
        roi = math.log1p(revenue_usd_bn) / math.log1p(1 + lobbying_spend_mn / 10)
        return min(1.0, roi / 5.0)

    @staticmethod
    def _market_concentration(market_share_pct: float) -> float:
        """Normalize market share → HHI proxy (0-1)."""
        return min(1.0, (market_share_pct / 100.0) ** 2 * 3.0)

    @staticmethod
    def _revolving_door_risk(count: int) -> float:
        return min(1.0, count / 20.0)

    @staticmethod
    def _govt_capture_risk(govt_contract_pct: float, revolving_door_count: int) -> float:
        base = govt_contract_pct / 100.0
        bonus = min(0.3, revolving_door_count * 0.02)
        return min(1.0, base + bonus)

    @staticmethod
    def _esg_contradiction(esg_score: float, incident_count: int) -> Tuple[float, ESGLabel]:
        """
        contradiction = (1 - esg_score/100) * (1 + log1p(incidents))
        """
        raw = (1.0 - esg_score / 100.0) * (1.0 + math.log1p(incident_count))
        raw = min(1.0, raw)
        if raw < 0.15:
            label = ESGLabel.GENUINE
        elif raw < 0.40:
            label = ESGLabel.MINOR_GAP
        elif raw < 0.70:
            label = ESGLabel.GREENWASHING
        else:
            label = ESGLabel.SEVERE
        return raw, label

    @staticmethod
    def _power_tier(signal: float) -> PowerTier:
        if signal >= 0.80:
            return PowerTier.TIER1
        if signal >= 0.60:
            return PowerTier.TIER2
        if signal >= 0.40:
            return PowerTier.TIER3
        return PowerTier.TIER4

    @staticmethod
    def _revenue_trend(revenue: float, subsidiary_count: int) -> float:
        """Simplified trend: more subsidiaries → higher projected growth (proxy)."""
        return min(30.0, math.log1p(subsidiary_count) * 2.5)

    @staticmethod
    def _flags(inp: EntityInput, signal: float, esg_contr: float) -> List[str]:
        flags: List[str] = []
        if inp.revolving_door_count >= 10:
            flags.append("REVOLVING_DOOR")
        if inp.govt_contract_pct >= 40:
            flags.append("GOVT_CAPTURE")
        if esg_contr >= 0.60:
            flags.append("GREENWASHING")
        if inp.media_ownership:
            flags.append("MEDIA_CAPTURE")
        if inp.political_donation_mn >= 50:
            flags.append("DARK_MONEY")
        if signal >= 0.80:
            flags.append("SYSTEMIC_RISK")
        return flags

    # ---------- public API ----------

    def analyze(self, inp: EntityInput) -> CorporateAnalysisResult:
        lob_roi  = self._lobbying_roi(inp.lobbying_spend_mn, inp.revenue_usd_bn)
        mkt_conc = self._market_concentration(inp.market_share_pct)
        rev_door = self._revolving_door_risk(inp.revolving_door_count)

        # Revenue share: normalize against $10 trillion benchmark (global GDP share proxy)
        rev_share = min(1.0, inp.revenue_usd_bn / 10_000.0 * 10)

        signal = self._influence_signal(rev_share, lob_roi, mkt_conc, rev_door)
        tier   = self._power_tier(signal)

        esg_contr, esg_label = self._esg_contradiction(inp.esg_score, inp.esg_incident_count)
        govt_risk = self._govt_capture_risk(inp.govt_contract_pct, inp.revolving_door_count)
        rev_trend = self._revenue_trend(inp.revenue_usd_bn, inp.subsidiary_count)
        flags     = self._flags(inp, signal, esg_contr)

        # Cross-module
        znie_boost  = 0.2 if signal > 0.7 else 0.0
        esa_deception = 1.0 - (esg_contr * 0.4)   # max -40% TnA for SEVERE ESG
        politigon_comp = signal * 10.0

        result = CorporateAnalysisResult(
            entity_id=self.ENTITY_ID,
            entity_name=self.ENTITY_NAME,
            sector=self.SECTOR,
            influence_signal=signal,
            lobbying_roi=lob_roi,
            market_concentration=mkt_conc,
            revolving_door_risk=rev_door,
            govt_capture_risk=govt_risk,
            power_tier=tier,
            esg_label=esg_label,
            esg_contradiction=esg_contr,
            revenue_trend=rev_trend,
            flags=flags,
            znie_nprs_boost=znie_boost,
            esa_deception_modifier=esa_deception,
            politigon_composite=politigon_comp,
        )

        self._grok = EntityGrokInterface(self.ENTITY_NAME, result)
        return result

    def decide(self, inp: EntityInput, budget: float = 1.0) -> EntityDecision:
        result = self.analyze(inp)
        return self._decision_engine.decide(self.ENTITY_ID, budget, result.influence_signal)

    def grok(self, query: str) -> str:
        if self._grok is None:
            return f"Call analyze() first on {self.ENTITY_NAME}."
        return self._grok.grok(query)


# ---------------------------------------------------------------------------
# Entity-specific agents (30+ entities)
# ---------------------------------------------------------------------------
# Finance sector

class FederalReserveAgent(CorporateAgentBase):
    ENTITY_ID = "FED"; ENTITY_NAME = "Federal Reserve"; SECTOR = CorporateSector.FINANCE

class NYSEAgent(CorporateAgentBase):
    ENTITY_ID = "NYSE"; ENTITY_NAME = "NYSE"; SECTOR = CorporateSector.FINANCE

class BlackRockAgent(CorporateAgentBase):
    ENTITY_ID = "BLK"; ENTITY_NAME = "BlackRock"; SECTOR = CorporateSector.FINANCE

class DeutscheBankAgent(CorporateAgentBase):
    ENTITY_ID = "DB"; ENTITY_NAME = "Deutsche Bank"; SECTOR = CorporateSector.FINANCE

# Defense sector

class LMAgent(CorporateAgentBase):
    ENTITY_ID = "LM"; ENTITY_NAME = "Lockheed Martin"; SECTOR = CorporateSector.DEFENSE

class RaytheonAgent(CorporateAgentBase):
    ENTITY_ID = "RTX"; ENTITY_NAME = "Raytheon"; SECTOR = CorporateSector.DEFENSE

class BlackwaterAgent(CorporateAgentBase):
    ENTITY_ID = "BW"; ENTITY_NAME = "Blackwater/Academi"; SECTOR = CorporateSector.DEFENSE

class BoeingAgent(CorporateAgentBase):
    ENTITY_ID = "BA"; ENTITY_NAME = "Boeing"; SECTOR = CorporateSector.DEFENSE

# Technology sector

class AmazonAgent(CorporateAgentBase):
    ENTITY_ID = "AMZN"; ENTITY_NAME = "Amazon"; SECTOR = CorporateSector.TECHNOLOGY

class MetaAgent(CorporateAgentBase):
    ENTITY_ID = "META"; ENTITY_NAME = "Meta"; SECTOR = CorporateSector.TECHNOLOGY

class GoogleAgent(CorporateAgentBase):
    ENTITY_ID = "GOOG"; ENTITY_NAME = "Google/Alphabet"; SECTOR = CorporateSector.TECHNOLOGY

class TeslaAgent(CorporateAgentBase):
    ENTITY_ID = "TSLA"; ENTITY_NAME = "Tesla"; SECTOR = CorporateSector.TECHNOLOGY

# Energy sector

class ShellAgent(CorporateAgentBase):
    ENTITY_ID = "SHEL"; ENTITY_NAME = "Shell"; SECTOR = CorporateSector.ENERGY

class ChevronAgent(CorporateAgentBase):
    ENTITY_ID = "CVX"; ENTITY_NAME = "Chevron"; SECTOR = CorporateSector.ENERGY

class ExxonMobilAgent(CorporateAgentBase):
    ENTITY_ID = "XOM"; ENTITY_NAME = "ExxonMobil"; SECTOR = CorporateSector.ENERGY

class BPAgent(CorporateAgentBase):
    ENTITY_ID = "BP"; ENTITY_NAME = "BP"; SECTOR = CorporateSector.ENERGY

class SaudiAramcoAgent(CorporateAgentBase):
    ENTITY_ID = "ARAMCO"; ENTITY_NAME = "Saudi Aramco"; SECTOR = CorporateSector.ENERGY

# Consumer / Retail

class CocaColaAgent(CorporateAgentBase):
    ENTITY_ID = "KO"; ENTITY_NAME = "Coca-Cola"; SECTOR = CorporateSector.CONSUMER

class NikeAgent(CorporateAgentBase):
    ENTITY_ID = "NKE"; ENTITY_NAME = "Nike"; SECTOR = CorporateSector.CONSUMER

class WalmartAgent(CorporateAgentBase):
    ENTITY_ID = "WMT"; ENTITY_NAME = "Walmart"; SECTOR = CorporateSector.RETAIL

class CaterpillarAgent(CorporateAgentBase):
    ENTITY_ID = "CAT"; ENTITY_NAME = "Caterpillar"; SECTOR = CorporateSector.INDUSTRIAL

class FordAgent(CorporateAgentBase):
    ENTITY_ID = "F"; ENTITY_NAME = "Ford"; SECTOR = CorporateSector.AUTO

class GMAgent(CorporateAgentBase):
    ENTITY_ID = "GM"; ENTITY_NAME = "General Motors"; SECTOR = CorporateSector.AUTO

# Media

class FoxAgent(CorporateAgentBase):
    ENTITY_ID = "FOX"; ENTITY_NAME = "Fox Corporation"; SECTOR = CorporateSector.MEDIA

class NBCUniversalAgent(CorporateAgentBase):
    ENTITY_ID = "NBCU"; ENTITY_NAME = "NBCUniversal"; SECTOR = CorporateSector.MEDIA

class TimeWarnerAgent(CorporateAgentBase):
    ENTITY_ID = "TWX"; ENTITY_NAME = "Time Warner/WBD"; SECTOR = CorporateSector.MEDIA

# Pharma

class PurduePharmaAgent(CorporateAgentBase):
    ENTITY_ID = "PURDUE"; ENTITY_NAME = "Purdue Pharma"; SECTOR = CorporateSector.PHARMA

# Resources

class DeBeersAgent(CorporateAgentBase):
    ENTITY_ID = "DEBEERS"; ENTITY_NAME = "De Beers"; SECTOR = CorporateSector.RESOURCES

class KochIndustriesAgent(CorporateAgentBase):
    ENTITY_ID = "KOCH"; ENTITY_NAME = "Koch Industries"; SECTOR = CorporateSector.RESOURCES

# Lobby / Political

class USChamberAgent(CorporateAgentBase):
    ENTITY_ID = "USCOC"; ENTITY_NAME = "US Chamber of Commerce"; SECTOR = CorporateSector.FINANCE


# Entity registry
ENTITY_REGISTRY: Dict[str, type] = {
    "FED":     FederalReserveAgent,
    "NYSE":    NYSEAgent,
    "BLK":     BlackRockAgent,
    "DB":      DeutscheBankAgent,
    "LM":      LMAgent,
    "RTX":     RaytheonAgent,
    "BW":      BlackwaterAgent,
    "BA":      BoeingAgent,
    "AMZN":    AmazonAgent,
    "META":    MetaAgent,
    "GOOG":    GoogleAgent,
    "TSLA":    TeslaAgent,
    "SHEL":    ShellAgent,
    "CVX":     ChevronAgent,
    "XOM":     ExxonMobilAgent,
    "BP":      BPAgent,
    "ARAMCO":  SaudiAramcoAgent,
    "KO":      CocaColaAgent,
    "NKE":     NikeAgent,
    "WMT":     WalmartAgent,
    "CAT":     CaterpillarAgent,
    "F":       FordAgent,
    "GM":      GMAgent,
    "FOX":     FoxAgent,
    "NBCU":    NBCUniversalAgent,
    "TWX":     TimeWarnerAgent,
    "PURDUE":  PurduePharmaAgent,
    "DEBEERS": DeBeersAgent,
    "KOCH":    KochIndustriesAgent,
    "USCOC":   USChamberAgent,
}


# ---------------------------------------------------------------------------
# LSTM Corporate Forecaster (pure-Python)
# ---------------------------------------------------------------------------

class LSTMCorporateForecaster:
    """
    Simplified LSTM-like revenue forecaster using exponential smoothing.
    Pure Python — no torch/numpy required.
    α = 0.30 (learning rate), β = 0.10 (trend damping)
    """

    def __init__(self, alpha: float = 0.30, beta: float = 0.10) -> None:
        self.alpha = alpha
        self.beta  = beta

    def forecast(
        self,
        revenue_series: List[float],   # historic annual revenues, oldest first
        periods: int = 3,
    ) -> List[float]:
        """Return next *periods* forecasted values via Holt exponential smoothing."""
        if not revenue_series:
            return [0.0] * periods
        if len(revenue_series) == 1:
            return [revenue_series[0]] * periods

        # Initialise level and trend
        level = revenue_series[0]
        trend = revenue_series[1] - revenue_series[0]

        for obs in revenue_series[1:]:
            prev_level = level
            level = self.alpha * obs + (1 - self.alpha) * (level + trend)
            trend = self.beta * (level - prev_level) + (1 - self.beta) * trend

        return [level + (i + 1) * trend for i in range(periods)]

    def yoy_change(self, revenue_series: List[float]) -> float:
        """Percentage change from last two observations."""
        if len(revenue_series) < 2:
            return 0.0
        prev, curr = revenue_series[-2], revenue_series[-1]
        if prev == 0:
            return 0.0
        return (curr - prev) / abs(prev) * 100.0


# ---------------------------------------------------------------------------
# Contract Anomaly Detector
# ---------------------------------------------------------------------------

@dataclass
class ContractRecord:
    value_mn: float
    vendor: str
    year: int
    no_bid: bool = False
    revolving_door_linked: bool = False


@dataclass
class ContractAnomalyResult:
    entity_id: str
    anomaly_score: float          # 0-1
    spike_detected: bool
    no_bid_fraction: float
    revolving_door_fraction: float
    flags: List[str]
    znie_boost: float


class ContractAnomalyDetector:
    """
    Detects contract anomalies: spike, no-bid concentration, revolving-door bias.
    Mirrors FIBAS contract_spike + timing_cluster logic.
    """

    def analyze(
        self,
        entity_id: str,
        contracts: List[ContractRecord],
    ) -> ContractAnomalyResult:
        if not contracts:
            return ContractAnomalyResult(
                entity_id=entity_id, anomaly_score=0.0,
                spike_detected=False, no_bid_fraction=0.0,
                revolving_door_fraction=0.0, flags=[], znie_boost=0.0,
            )

        values = [c.value_mn for c in contracts]
        mean_v = statistics.mean(values)
        stdev_v = statistics.stdev(values) if len(values) > 1 else 0.0

        # Spike: any contract > mean + 2σ
        spike = any(v > mean_v + 2 * stdev_v for v in values) if stdev_v > 0 else False
        no_bid_frac = sum(1 for c in contracts if c.no_bid) / len(contracts)
        rd_frac = sum(1 for c in contracts if c.revolving_door_linked) / len(contracts)

        score = (
            (0.40 if spike else 0.0) +
            no_bid_frac * 0.35 +
            rd_frac * 0.25
        )
        score = min(1.0, score)

        flags: List[str] = []
        if spike:
            flags.append("CONTRACT_SPIKE")
        if no_bid_frac > 0.30:
            flags.append("NO_BID_CONCENTRATION")
        if rd_frac > 0.20:
            flags.append("REVOLVING_DOOR_CONTRACTS")

        return ContractAnomalyResult(
            entity_id=entity_id,
            anomaly_score=score,
            spike_detected=spike,
            no_bid_fraction=no_bid_frac,
            revolving_door_fraction=rd_frac,
            flags=flags,
            znie_boost=min(10.0, score * 10.0),
        )


# ---------------------------------------------------------------------------
# ESG Contradiction Analyzer
# ---------------------------------------------------------------------------

@dataclass
class ESGClaim:
    category: str       # "climate" / "labor" / "governance" / "social"
    claim_text: str
    self_score: float   # 0-100 company's own rating
    third_party_score: float   # 0-100 independent rating


@dataclass
class ESGContradictionReport:
    entity_id: str
    overall_contradiction: float   # 0-1
    label: ESGLabel
    category_gaps: Dict[str, float]   # category → gap (0-100)
    flags: List[str]
    esa_modifier: float   # negative penalty for ESA


class ESGContradictionAnalyzer:
    """
    Compares self-reported ESG scores against third-party ratings.
    contradiction = mean(|self - third_party| / 100)
    """

    def analyze(
        self,
        entity_id: str,
        claims: List[ESGClaim],
    ) -> ESGContradictionReport:
        if not claims:
            return ESGContradictionReport(
                entity_id=entity_id, overall_contradiction=0.0,
                label=ESGLabel.GENUINE, category_gaps={}, flags=[], esa_modifier=0.0,
            )

        gaps: Dict[str, float] = {}
        for c in claims:
            gap = abs(c.self_score - c.third_party_score)
            if c.category not in gaps:
                gaps[c.category] = gap
            else:
                gaps[c.category] = (gaps[c.category] + gap) / 2

        overall = sum(gaps.values()) / (len(gaps) * 100.0)
        overall = min(1.0, overall)

        if overall < 0.10:
            label = ESGLabel.GENUINE
        elif overall < 0.30:
            label = ESGLabel.MINOR_GAP
        elif overall < 0.55:
            label = ESGLabel.GREENWASHING
        else:
            label = ESGLabel.SEVERE

        flags: List[str] = []
        if overall >= 0.55:
            flags.append("ESG_SEVERE_CONTRADICTION")
        for cat, gap in gaps.items():
            if gap >= 40:
                flags.append(f"ESG_GAP_{cat.upper()}")

        esa_mod = -overall * 25.0   # up to -25 modifier points

        return ESGContradictionReport(
            entity_id=entity_id,
            overall_contradiction=overall,
            label=label,
            category_gaps=gaps,
            flags=flags,
            esa_modifier=esa_mod,
        )


# ---------------------------------------------------------------------------
# Passive Investing Narrative Analyzer
# ---------------------------------------------------------------------------

@dataclass
class PassiveInvestingAnalysis:
    entity_id: str
    aum_usd_tn: float              # Assets under management in USD trillions
    passive_fraction: float        # 0-1: fraction in passive/index funds
    voting_pattern_score: float    # 0-10: how uniformly it votes across holdings
    narrative_score: float         # 0-1: pro-passive narrative strength
    systemic_influence: float      # 0-1
    flags: List[str]


class PassiveInvestingNarrativeAnalyzer:
    """
    Analyzes whether passive investing concentration creates systemic influence
    via uniform voting, cross-ownership, and narrative control.
    """

    def analyze(
        self,
        entity_id: str,
        aum_usd_tn: float,
        passive_fraction: float,
        voting_uniformity: float,   # 0-1
        media_mentions_per_month: int = 0,
    ) -> PassiveInvestingAnalysis:
        # AUM benchmark: $10T is systemic
        aum_norm = min(1.0, aum_usd_tn / 10.0)

        # Systemic influence = aum_norm * passive_fraction * voting_uniformity
        systemic = aum_norm * passive_fraction * voting_uniformity

        narrative_score = min(1.0, math.log1p(media_mentions_per_month) / math.log1p(500))
        voting_score = voting_uniformity * 10.0

        flags: List[str] = []
        if systemic >= 0.70:
            flags.append("SYSTEMIC_PASSIVE_BLOCK")
        if passive_fraction >= 0.70:
            flags.append("PASSIVE_CONCENTRATION")
        if voting_uniformity >= 0.80:
            flags.append("UNIFORM_VOTING_BLOCK")

        return PassiveInvestingAnalysis(
            entity_id=entity_id,
            aum_usd_tn=aum_usd_tn,
            passive_fraction=passive_fraction,
            voting_pattern_score=voting_score,
            narrative_score=narrative_score,
            systemic_influence=systemic,
            flags=flags,
        )


# ---------------------------------------------------------------------------
# Corporate Power Analyzer — orchestrator
# ---------------------------------------------------------------------------

class CorporatePowerAnalyzer:
    """
    Orchestrates all CPAE sub-systems:
      analyze_entity()   → CorporateAnalysisResult
      analyze_all()      → Dict[str, CorporateAnalysisResult]
      rank_by_influence() → sorted list
    """

    def __init__(self) -> None:
        self._agents: Dict[str, CorporateAgentBase] = {
            eid: cls() for eid, cls in ENTITY_REGISTRY.items()
        }
        self.forecaster = LSTMCorporateForecaster()
        self.contract_detector = ContractAnomalyDetector()
        self.esg_analyzer = ESGContradictionAnalyzer()
        self.passive_analyzer = PassiveInvestingNarrativeAnalyzer()

    def analyze_entity(self, entity_id: str, inp: EntityInput) -> CorporateAnalysisResult:
        agent = self._agents.get(entity_id.upper())
        if agent is None:
            raise ValueError(f"Unknown entity_id: {entity_id!r}. Valid: {list(self._agents)}")
        return agent.analyze(inp)

    def analyze_all(
        self, inputs: Dict[str, EntityInput]
    ) -> Dict[str, CorporateAnalysisResult]:
        return {
            eid: self._agents[eid].analyze(inp)
            for eid, inp in inputs.items()
            if eid in self._agents
        }

    def rank_by_influence(
        self, results: Dict[str, CorporateAnalysisResult]
    ) -> List[CorporateAnalysisResult]:
        return sorted(results.values(), key=lambda r: r.influence_signal, reverse=True)

    @property
    def entity_ids(self) -> List[str]:
        return list(self._agents.keys())


# ---------------------------------------------------------------------------
# Convenience factory
# ---------------------------------------------------------------------------

def create_corporate_power_analyzer() -> CorporatePowerAnalyzer:
    return CorporatePowerAnalyzer()


def get_entity_agent(entity_id: str) -> CorporateAgentBase:
    cls = ENTITY_REGISTRY.get(entity_id.upper())
    if cls is None:
        raise ValueError(f"Unknown entity: {entity_id!r}")
    return cls()
