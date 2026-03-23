"""CultureAgent — detects cultural phase via Cultural Phase Detection (CPD)."""
from __future__ import annotations
from typing import Any, Dict, Optional


class CultureAgent:
    """
    Identifies current cultural phase, estimates stability, and forecasts phase transitions.

    Output keys
    -----------
    current_phase       : str   — Expansion | Stability | Fragmentation | Crisis | Transformation
    phase_duration_days : int   — days in current phase
    phase_stability     : float — 0.0–1.0 (likelihood of staying in phase)
    transition_risk     : float — 0–100 (risk of phase shift)
    likely_next_phase   : str   — predicted next phase (or None)
    phase_interpretation : str  — plain-language phase assessment
    historical_parallel : str   — closest analog phase (if available)
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        analysis = self.engine.compute_phase_analysis()
        historical = self.engine.find_historical_match()

        # Interpretation
        phase_name = analysis.current_phase.value
        if analysis.transition_risk > 70:
            interpretation = f"{phase_name} — high instability, phase shift likely imminent"
        elif analysis.transition_risk > 40:
            interpretation = f"{phase_name} — moderate volatility, watch for shift"
        else:
            interpretation = f"{phase_name} — stable, no immediate transition expected"

        # Historical parallel
        if historical and historical.phase == analysis.current_phase:
            parallel = f"{historical.label} ({historical.civilization})"
        else:
            parallel = "No strong historical analog"

        return {
            "current_phase":       phase_name,
            "phase_duration_days": analysis.phase_duration_days,
            "phase_stability":     analysis.phase_stability,
            "transition_risk":     analysis.transition_risk,
            "likely_next_phase":   analysis.likely_next_phase.value if analysis.likely_next_phase else None,
            "phase_interpretation": interpretation,
            "historical_parallel": parallel,
        }
