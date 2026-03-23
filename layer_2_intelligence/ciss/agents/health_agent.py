"""HealthAgent — computes Civilizational Health Index (CHI) across all 5 domains."""
from __future__ import annotations
from typing import Any, Dict


class HealthAgent:
    """
    Computes CHI and surfaces the highest-priority domain for intervention focus.

    Output keys
    -----------
    chi_composite   : float   — aggregate 0–100 score
    chi_level       : str     — "Healthy" | "Moderate" | "Stressed" | "Critical"
    domain_scores   : dict    — per-domain scores
    declining_domains : list  — domains currently trending down
    lowest_domain   : str     — worst-performing domain by score
    action          : str     — plain-language priority recommendation
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        chi = self.engine.compute_chi()
        declining = self.engine.declining_domains()

        lowest = min(chi.domain_scores, key=chi.domain_scores.get)
        lowest_score = chi.domain_scores[lowest]

        action = (
            f"Priority domain: {lowest} ({lowest_score:.0f}/100 — declining). "
            "Recommend routing intervention capacity here first."
            if lowest in declining
            else f"Priority domain: {lowest} ({lowest_score:.0f}/100). "
            "Monitor for further decline before committing intervention resources."
        )

        return {
            "chi_composite":    chi.composite,
            "chi_level":        chi.level,
            "domain_scores":    chi.domain_scores,
            "declining_domains": declining,
            "lowest_domain":    lowest,
            "action":           action,
        }
