"""NarrativeEvolutionAgent — tracks long-term belief shifts via Narrative Evolution Engine (NEE)."""
from __future__ import annotations
from typing import Any, Dict, List


class NarrativeEvolutionAgent:
    """
    Monitors how dominant narratives rise, peak, mutate, and decline over time.

    Output keys
    -----------
    narrative_count    : int   — number of tracked narratives
    rising_narratives  : list  — narratives gaining influence
    declining_narratives : list — narratives losing influence
    stable_narratives  : list  — narratives holding steady
    peak_narrative     : str   — narrative with highest current influence
    most_mutated       : str   — narrative with most key mutations
    narrative_churn    : float — rate of narrative landscape change (0–1)
    dominant_shift     : str   — interpretation of narrative landscape evolution
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        narratives = list(self.engine.registry.narrative_records.values())

        rising = [n.label for n in narratives if n.trajectory == "rising"]
        declining = [n.label for n in narratives if n.trajectory == "declining"]
        stable = [n.label for n in narratives if n.trajectory == "stable"]

        if narratives:
            peak_narrative = max(narratives, key=lambda n: n.current_influence).label
            most_mutated = max(narratives, key=lambda n: len(n.key_mutations)).label

            # Narrative churn: ratio of rising+declining to total
            churn = (len(rising) + len(declining)) / len(narratives) if narratives else 0.0
        else:
            peak_narrative = "None"
            most_mutated = "None"
            churn = 0.0

        # Dominant shift interpretation
        if len(rising) > len(declining):
            shift = "New narratives ascending — paradigm shift in progress"
        elif len(declining) > len(rising):
            shift = "Old narratives collapsing — belief vacuum emerging"
        else:
            shift = "Narrative equilibrium — balanced landscape"

        return {
            "narrative_count":      len(narratives),
            "rising_narratives":    rising,
            "declining_narratives": declining,
            "stable_narratives":    stable,
            "peak_narrative":       peak_narrative,
            "most_mutated":         most_mutated,
            "narrative_churn":      round(churn, 2),
            "dominant_shift":       shift,
        }
