"""InterventionAgent — selects from the Non-Coercive Intervention Library (NCIL).

Hard constraints (GovernanceAgent enforces; this agent respects):
  - Only non-coercive interventions may be surfaced
  - All recommendations require human oversight before implementation
  - Interventions are transparent, evidence-based, and include explicit tradeoffs
  - No targeting of individuals or groups by identity
"""
from __future__ import annotations
from typing import Any, Dict, List


class InterventionAgent:
    """
    Matches highest-priority domains to NCIL interventions and validates NCIL guardrails.

    Output keys
    -----------
    priority_domain      : str   — domain with lowest CHI score (most urgent)
    recommended_count    : int   — number of safe interventions surfaced
    blocked_coercive     : int   — number of coercive entries blocked (should be 0)
    primary_recommendation : dict — highest-relevance intervention for priority domain
    recommendations      : list  — all eligible NCIL interventions (full detail)
    ncil_guardrail       : str   — guardrail declaration
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        chi = self.engine.compute_chi()
        lowest_domain = min(chi.domain_scores, key=chi.domain_scores.get)

        recommendations: List[Dict] = []
        blocked_coercive = 0

        for intv in self.engine.registry.intervention_records.values():
            if intv.coercive:
                blocked_coercive += 1
                continue
            recommendations.append({
                "id":                       intv.intervention_id,
                "label":                    intv.label,
                "type":                     intv.intervention_type.value,
                "target_domain":            intv.target_domain.value,
                "human_oversight_required": intv.requires_human_oversight,
                "description":              intv.description,
                "evidence_base":            intv.evidence_base,
                "tradeoffs":                intv.tradeoffs,
            })

        # Surface the intervention most relevant to the weakest domain
        primary = next(
            (r for r in recommendations if r["target_domain"] == lowest_domain),
            recommendations[0] if recommendations else None,
        )

        return {
            "priority_domain":       lowest_domain,
            "recommended_count":     len(recommendations),
            "blocked_coercive":      blocked_coercive,
            "primary_recommendation": primary,
            "recommendations":       recommendations,
            "ncil_guardrail": (
                "All recommendations are transparent, non-coercive, evidence-based, "
                "and require human authorisation before implementation. "
                "No individual or group targeting. No hidden persuasion."
            ),
        }
