"""InsightAgent — generates Evidence-Backed Insight Generator (EBIG) briefs."""
from __future__ import annotations
from typing import Any, Dict, List


class InsightAgent:
    """
    Turns raw CHI and RSI data into plain-language, auditable public-interest briefs.

    Each brief contains:
      - what is happening (observable fact)
      - what is verified (named sources)
      - what is uncertain (confidence / uncertainty band)
      - what to watch next (leading indicators)
      - provenance (CISS / GTRVS)

    Output keys
    -----------
    brief_count       : int  — total briefs generated
    domain_briefs     : int  — number of domain-level briefs
    risk_briefs       : int  — number of risk-level briefs
    executive_summary : str  — one-paragraph situation overview
    briefs            : list — full brief objects
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        chi = self.engine.compute_chi()
        rsi = self.engine.compute_rsi()
        briefs: List[Dict] = self.engine.generate_ebig_briefs(chi, rsi)

        domain_briefs = [b for b in briefs if b.get("brief_type") == "domain"]
        risk_briefs   = [b for b in briefs if b.get("brief_type") == "risk"]

        executive_summary = (
            f"Civilizational Health Index: {chi.composite:.1f}/100 ({chi.level}). "
            f"Risk Severity Index: {rsi.composite:.1f}/100 ({rsi.tier.value}). "
            f"{len(domain_briefs)} domain briefs and {len(risk_briefs)} risk briefs generated. "
            "All claims sourced to named intelligence systems. "
            "Uncertainty explicitly tagged. No advocacy or manipulation — informational only."
        )

        return {
            "brief_count":       len(briefs),
            "domain_briefs":     len(domain_briefs),
            "risk_briefs":       len(risk_briefs),
            "executive_summary": executive_summary,
            "briefs":            briefs,
        }
