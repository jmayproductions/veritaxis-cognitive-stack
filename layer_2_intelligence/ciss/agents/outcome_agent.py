"""OutcomeAgent — measures Intervention Result Index (IRI) and prepares ANOCS feedback."""
from __future__ import annotations
from typing import Any, Dict, List


class OutcomeAgent:
    """
    Tracks historical intervention outcomes and outputs IRI for the learning loop.

    The ANOCS (Adaptive Network Outcome Calibration System) feedback is flagged
    as requiring governance review before it is used to update any model —
    preventing ungoverned self-modification.

    Output keys
    -----------
    iri_score             : float  — 0–100 composite effectiveness index
    tracked_interventions : int    — count of outcome records in registry
    avg_chi_delta         : float  — average CHI change per intervention
    avg_rsi_delta         : float  — average RSI change per intervention
    outcome_summaries     : list   — human-readable line per outcome record
    trend                 : str    — "improving" | "stable" | "insufficient_data"
    anocs_feedback        : str    — governance-gated ANOCS note
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        iri = self.engine.compute_iri()
        outcomes = self.engine.registry.outcome_records

        summaries: List[str] = []
        for o in outcomes:
            chi_arrow = "↑" if o.chi_delta > 0 else ("↓" if o.chi_delta < 0 else "→")
            rsi_arrow = "↓" if o.rsi_delta < 0 else ("↑" if o.rsi_delta > 0 else "→")
            summaries.append(
                f"{o.intervention_id} [{o.period}]: "
                f"CHI {chi_arrow}{abs(o.chi_delta):.1f} pts | "
                f"RSI {rsi_arrow}{abs(o.rsi_delta):.1f} pts. "
                f"{o.notes}"
            )

        # Simple trend assessment
        if len(outcomes) < 2:
            trend = "insufficient_data"
        elif iri.avg_chi_delta > 0 and iri.avg_rsi_delta < 0:
            trend = "improving"
        else:
            trend = "stable"

        return {
            "iri_score":             iri.score,
            "tracked_interventions": iri.tracked_interventions,
            "avg_chi_delta":         iri.avg_chi_delta,
            "avg_rsi_delta":         iri.avg_rsi_delta,
            "outcome_summaries":     summaries,
            "trend":                 trend,
            "anocs_feedback": (
                f"{iri.tracked_interventions} outcome records available for adaptive calibration. "
                "ANOCS update is governance-gated — requires human review and sign-off before "
                "any model parameters are adjusted. No autonomous self-modification."
            ),
        }
