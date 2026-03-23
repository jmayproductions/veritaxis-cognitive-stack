"""
Financial Systems Intelligence — Layer 2
=========================================
Wealth Tracker AI v1.0 + DeFi Tracking Module v1.0
+ FIBAS/VIAS/SSIAS Financial Coup Detector v1.0

Cross-integrates with:
  - geo_pol/intel_miner   : FININT extension (money flows, offshore routing)
  - politigon             : CCHI donor analysis feed
  - znie                  : financial narrative scoring (NPRS boost)
  - epstein_bridge        : network entity annotation
  - ethical_scoring/esa   : wealth ethics axis (WEA)
  - smim                  : socioeconomic impact layer
"""
__version__ = "2.0.0"

from .models import (
    WealthFlow, WealthFlowType, WealthProfile,
    DeFiTransaction, DeFiTxType,
    ObfuscationTactic, RiskTier,
)
from .wealth_tracker import WealthTrackerAI
from .defi_tracker import DeFiTracker
from .financial_coup_detector import (
    FinancialCoupDetector,
    FIBASAnalyzer,
    VIASAnalyzer,
    SSIASAnalyzer,
    FIBASResult,
    AnomalyFlag,
    AnomalyType,
    AnomalyRisk,
    ContractRecord,
    PositionRecord,
    Institution,
)


class FinancialIntelligenceSystem:
    """
    Unified FININT system: Wealth Tracker + DeFi Tracker + Epstein bridge.

    Usage::
        fis = FinancialIntelligenceSystem()
        report = fis.analyze(text, actor_name="Leon Black")
        print(report["wfi"], report["dwfi"], report["obfuscation"])
    """

    def __init__(self, epstein_data_root: str = None) -> None:
        self.wealth = WealthTrackerAI()
        self.defi   = DeFiTracker()
        self._epstein = None

        if epstein_data_root:
            try:
                from layer_2_intelligence.geo_pol.intel_miner.epstein_bridge import EpsteinBridge
                self._epstein = EpsteinBridge(data_root=epstein_data_root)
            except ImportError:
                pass

    def analyze(
        self,
        text:       str,
        actor_name: str = "Unknown",
        actor_type: str = "unknown",
    ) -> dict:
        """Full FININT pass: wealth + DeFi + Epstein annotation."""
        wealth_profile = self.wealth.analyze_text(text, actor_name, actor_type)
        defi_profile   = self.defi.analyze_text(text, actor_name)

        # Cross-annotate crypto score
        wealth_profile.crypto_score = max(
            wealth_profile.crypto_score, defi_profile.wfi_contribution
        )

        # Epstein cross-reference
        if self._epstein:
            hits, _ = self._epstein.scan(text)
            meta = self._epstein.get_entity_meta(actor_name.lower())
            weight = meta.get("weight") if meta else None
            self.wealth.merge_epstein(wealth_profile, hits, weight)
            defi_profile.epstein_linked = bool(hits)

        return {
            "actor_name":     actor_name,
            "wfi":            round(wealth_profile.wfi, 2),
            "dwfi":           round(defi_profile.dwfi, 2),
            "risk_tier":      wealth_profile.risk_tier_label(),
            "obfuscation":    [o.value for o in wealth_profile.obfuscation_tactics],
            "flow_count":     len(wealth_profile.flows),
            "epstein_weight": wealth_profile.epstein_weight,
            "wealth_profile": wealth_profile.to_dict(),
            "defi_profile":   defi_profile.to_dict(),
        }


__all__ = [
    # Core FININT
    "FinancialIntelligenceSystem",
    "WealthTrackerAI",
    "DeFiTracker",
    "WealthProfile",

    "WealthFlow",
    "ObfuscationTactic",
    "RiskTier",
    # FIBAS / VIAS / SSIAS
    "FinancialCoupDetector",
    "FIBASAnalyzer",
    "VIASAnalyzer",
    "SSIASAnalyzer",
    "FIBASResult",
    "AnomalyFlag",
    "AnomalyType",
    "AnomalyRisk",
    "ContractRecord",
    "PositionRecord",
    "Institution",
]
