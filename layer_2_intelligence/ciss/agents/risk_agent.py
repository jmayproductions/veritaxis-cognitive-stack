"""RiskAgent — runs the Risk Early Warning Engine (REWE) and computes RSI."""
from __future__ import annotations
from typing import Any, Dict, List

from ..models import RiskTier


class RiskAgent:
    """
    Evaluates all registered risk records, tiers them, and flags active elevated/critical risks.

    Output keys
    -----------
    rsi_composite   : float  — aggregate 0–100 severity
    rsi_tier        : str    — "Stable" | "Watch" | "Elevated" | "Critical"
    top_risks       : list   — labels of top-3 highest-severity risks
    confidence_band : float  — uncertainty spread (1 − avg_confidence)
    active_flags    : list   — detailed dict per elevated/critical risk
    horizon_summary : str    — shortest forecast horizon among active flags
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        rsi = self.engine.compute_rsi()
        active_flags: List[Dict] = []

        for risk in self.engine.registry.risk_records.values():
            if risk.tier in (RiskTier.ELEVATED, RiskTier.CRITICAL):
                active_flags.append({
                    "id":         risk.risk_id,
                    "label":      risk.label,
                    "tier":       risk.tier.value,
                    "severity":   risk.severity,
                    "source":     risk.source_system,
                    "confidence": f"{risk.confidence:.0%}",
                    "horizon":    risk.forecast_horizon,
                    "evidence":   risk.evidence,
                })

        # surface shortest horizon (most urgent)
        horizons = [f["horizon"] for f in active_flags]
        horizon_summary = min(horizons) if horizons else "No active flags"

        return {
            "rsi_composite":   rsi.composite,
            "rsi_tier":        rsi.tier.value,
            "top_risks":       rsi.top_risks,
            "confidence_band": rsi.confidence_band,
            "active_flags":    active_flags,
            "horizon_summary": horizon_summary,
        }
