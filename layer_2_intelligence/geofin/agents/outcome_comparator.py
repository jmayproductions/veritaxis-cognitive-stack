"""
GEOFIN Agent 5: Outcome Divergence Comparator (GEOFIN-007 / GEOFIN-008).

Compares how nations subjected to similar Western financial pressure
diverged in long-run outcomes based on their post-colonial response strategies.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..models import GEOFINRegistry, OutcomeDivergence, TargetNation


@dataclass
class ComparisonResult:
    """Result of comparative outcome analysis between two nations."""
    comparison_id:   str
    nation_a_id:     str
    nation_b_id:     str
    nation_a_name:   str
    nation_b_name:   str
    divergence:      OutcomeDivergence
    key_factors:     List[str]
    recovery_index_a: float   # 0–100: how much has nation A recovered?
    recovery_index_b: float
    outcome_verdict:  str     # Which nation recovered better and why


class OutcomeComparator:
    """
    GEOFIN-008 Agent 5: Outcome Divergence Analysis.

    Recovery Index formula:
    - GDP rank → score:  rank 1 = 100, degrades -1.5 per rank
    - Response model bonus: state-controlled capitalism +10, export-led +8, etc.
    """

    MODEL_BONUSES: Dict[str, float] = {
        "state_controlled_capitalism": 10.0,
        "export_led_growth":           8.0,
        "import_substitution":         5.0,
        "integrated_liberalization":   3.0,
    }

    def __init__(self, registry: GEOFINRegistry) -> None:
        self.registry = registry

    def compare(self, comparison_id: str) -> ComparisonResult:
        """Run comparison for a stored OutcomeDivergence."""
        divergence = self.registry.outcome_divergences.get(comparison_id)
        if not divergence:
            raise KeyError(f"Comparison '{comparison_id}' not found in registry.")

        nation_a = self.registry.target_nations.get(divergence.nation_a_id)
        nation_b = self.registry.target_nations.get(divergence.nation_b_id)
        name_a = nation_a.name if nation_a else divergence.nation_a_id
        name_b = nation_b.name if nation_b else divergence.nation_b_id

        ri_a = self._recovery_index(divergence.response_model_a, divergence.current_gdp_rank_a)
        ri_b = self._recovery_index(divergence.response_model_b, divergence.current_gdp_rank_b)

        return ComparisonResult(
            comparison_id=comparison_id,
            nation_a_id=divergence.nation_a_id,
            nation_b_id=divergence.nation_b_id,
            nation_a_name=name_a,
            nation_b_name=name_b,
            divergence=divergence,
            key_factors=self._extract_factors(divergence),
            recovery_index_a=ri_a,
            recovery_index_b=ri_b,
            outcome_verdict=self._verdict(name_a, name_b, ri_a, ri_b, divergence),
        )

    def compare_all(self) -> List[ComparisonResult]:
        """Run all stored comparisons."""
        return [self.compare(cid) for cid in self.registry.outcome_divergences]

    def response_model_effectiveness(self) -> Dict[str, float]:
        """
        Map each response model to mean recovery index across all comparisons.
        """
        model_scores: Dict[str, List[float]] = {}
        for cid in self.registry.outcome_divergences:
            result = self.compare(cid)
            div = result.divergence
            for model, score in [
                (div.response_model_a, result.recovery_index_a),
                (div.response_model_b, result.recovery_index_b),
            ]:
                model_scores.setdefault(model, []).append(score)
        return {
            model: round(sum(scores) / len(scores), 2)
            for model, scores in model_scores.items()
        }

    def _recovery_index(self, response_model: str, gdp_rank: int) -> float:
        rank_score = max(0.0, 100.0 - (gdp_rank - 1) * 1.5)
        bonus = self.MODEL_BONUSES.get(response_model, 0.0)
        return min(100.0, round(rank_score + bonus, 2))

    def _extract_factors(self, div: OutcomeDivergence) -> List[str]:
        factors = [div.key_differentiator]
        dur_diff = abs(div.colonial_duration_a - div.colonial_duration_b)
        if dur_diff > 0:
            shorter = "A" if div.colonial_duration_a < div.colonial_duration_b else "B"
            factors.append(
                f"Colonial duration gap: {dur_diff} years (Nation {shorter} had shorter subjugation)."
            )
        if div.current_gdp_rank_a != div.current_gdp_rank_b:
            better = "A" if div.current_gdp_rank_a < div.current_gdp_rank_b else "B"
            factors.append(
                f"GDP rank divergence: Nation {better} achieved higher recovery "
                f"(rank {min(div.current_gdp_rank_a, div.current_gdp_rank_b)})."
            )
        return factors

    def _verdict(
        self,
        name_a: str, name_b: str,
        ri_a: float, ri_b: float,
        div: OutcomeDivergence,
    ) -> str:
        better_name = name_a if ri_a >= ri_b else name_b
        better_model = div.response_model_a if ri_a >= ri_b else div.response_model_b
        return (
            f"{better_name} achieved superior recovery (model: {better_model}). "
            + div.key_differentiator
        )

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "geofin_outcome_comparator",
            "name": "Historical Outcome Comparator",
            "layer": "layer_2_intelligence",
            "module": "geofin",
            "primary_method": "compare",
            "output_type": "ComparisonResult",
        }
