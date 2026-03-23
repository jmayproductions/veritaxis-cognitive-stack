"""InstabilityAgent — tracks Instability Accumulation Index (IAI) and pressure signals."""
from __future__ import annotations
from typing import Any, Dict, List


class InstabilityAgent:
    """
    Monitors accumulated pressure across all instability signals, flags critical thresholds.

    Output keys
    -----------
    iai_composite       : float — 0–100 aggregate instability
    iai_level           : str   — "Low" | "Moderate" | "High" | "Critical"
    signal_count        : int   — number of tracked pressure signals
    top_pressures       : list  — top-3 highest-severity signals
    increasing_signals  : int   — count of signals trending up
    dissipation_rate    : float — natural decay rate (per month)
    time_to_crisis      : str   — estimated threshold crossing if trends continue
    recommendations     : str   — plain-language action guidance
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        iai = self.engine.compute_iai()
        signals = list(self.engine.registry.instability_signals.values())

        increasing_count = sum(1 for sig in signals if sig.trend == "increasing")

        # Estimate time to crisis (IAI >= 75) if composite rises at current rate
        if iai.composite < 75 and increasing_count > 0:
            # Simple linear projection
            months_to_crisis = max(1, int((75 - iai.composite) / (increasing_count * 2)))
            time_to_crisis = f"~{months_to_crisis} months (if current trends continue)"
        elif iai.composite >= 75:
            time_to_crisis = "Already critical"
        else:
            time_to_crisis = "No immediate crisis trajectory"

        # Recommendations
        if iai.level.value == "Critical":
            recommendations = "Immediate intervention required. Prioritize addressing top pressures."
        elif iai.level.value == "High":
            recommendations = "Proactive stabilization recommended. Monitor closely."
        elif iai.level.value == "Moderate":
            recommendations = "Continue monitoring. Consider preventive measures."
        else:
            recommendations = "System stable. Maintain surveillance."

        return {
            "iai_composite":      iai.composite,
            "iai_level":          iai.level.value,
            "signal_count":       iai.signal_count,
            "top_pressures":      iai.top_pressures,
            "increasing_signals": increasing_count,
            "dissipation_rate":   iai.dissipation_rate,
            "time_to_crisis":     time_to_crisis,
            "recommendations":    recommendations,
        }
