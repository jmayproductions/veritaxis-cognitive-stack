"""
TransitionAgent — Computes Belief Transition Probability (BTP) per group.
Predicts whether a group will shift toward a target belief given an intervention.
Built from CIBFS (belief models) + CIVWS (validated signals) + RFPWS (fracture data).
"""

from typing import List, Dict
from ..schemas import (
    BeliefTransitionProbability,
    TransitionAnalysis,
)


class TransitionAgent:
    """
    Computes BTP (Belief Transition Probability) for each group.

    Formula: BTP = base_receptivity * (1 - resistance)
    Where:
        base_receptivity = (receptivity + openness) / 2
        resistance       = (social_pressure + counter_narrative_strength) / 2

    Transition windows:
    - immediate  (BTP ≥ 0.70): shift likely in days/weeks with right messaging
    - short_term (BTP ≥ 0.50): shift achievable in weeks/months
    - long_term  (BTP ≥ 0.30): shift possible over months/years
    - unlikely   (BTP < 0.30): group locked in, requires structural change
    """

    def compute_btp(
        self,
        group_id: str,
        target_belief: str,
        receptivity: float,
        openness: float,
        social_pressure: float,
        counter_narrative_strength: float
    ) -> BeliefTransitionProbability:
        """
        Compute Belief Transition Probability for a single group.

        Args:
            group_id: Group being evaluated
            target_belief: The belief or position we want this group to shift toward
            receptivity: How receptive this group is to new information (0.0–1.0)
            openness: How open to changing their worldview (0.0–1.0)
            social_pressure: Internal group pressure to maintain current beliefs (0.0–1.0)
            counter_narrative_strength: Strength of opposing information environment (0.0–1.0)

        Returns:
            BeliefTransitionProbability with btp score, resistance factors, and window.
        """
        base = (receptivity + openness) / 2.0
        resistance = (social_pressure + counter_narrative_strength) / 2.0
        transition_probability = max(0.0, min(1.0, base * (1.0 - resistance)))

        resistance_factors: List[str] = []
        if social_pressure > 0.6:
            resistance_factors.append("in_group_social_pressure")
        if counter_narrative_strength > 0.6:
            resistance_factors.append("counter_narrative_exposure")
        if receptivity < 0.3:
            resistance_factors.append("low_receptivity")

        if transition_probability >= 0.70:
            window = "immediate"
        elif transition_probability >= 0.50:
            window = "short_term"
        elif transition_probability >= 0.30:
            window = "long_term"
        else:
            window = "unlikely"

        return BeliefTransitionProbability(
            group_id=group_id,
            target_belief=target_belief,
            transition_probability=transition_probability,
            receptivity_score=receptivity,
            resistance_factors=resistance_factors,
            transition_window=window
        )

    def analyze(self, groups: List[Dict], target_belief: str = "convergence") -> TransitionAnalysis:
        """
        Compute BTP for all groups toward a target belief.

        Args:
            groups: List of group dicts with keys:
                - id (str): group identifier
                - receptivity (float): openness to new information (default 0.5)
                - openness (float): openness to worldview change (default 0.5)
                - social_pressure (float): in-group conformity pressure (default 0.5)
            target_belief: The belief/position we're modeling transition toward

        Returns:
            TransitionAnalysis with per-group BTPs and most/least receptive groups.
        """
        per_group: Dict[str, BeliefTransitionProbability] = {}

        for g in groups:
            group_id = g["id"]
            receptivity = g.get("receptivity", 0.5)
            openness = g.get("openness", 0.5)
            social_pressure = g.get("social_pressure", 0.5)
            # Counter-narrative strength proxied from social pressure
            counter = social_pressure * 0.8

            btp = self.compute_btp(
                group_id=group_id,
                target_belief=target_belief,
                receptivity=receptivity,
                openness=openness,
                social_pressure=social_pressure,
                counter_narrative_strength=counter
            )
            per_group[group_id] = btp

        if not per_group:
            return TransitionAnalysis(
                per_group_btp={},
                most_receptive_group="",
                least_receptive_group=""
            )

        most_receptive = max(per_group, key=lambda k: per_group[k].transition_probability)
        least_receptive = min(per_group, key=lambda k: per_group[k].transition_probability)

        return TransitionAnalysis(
            per_group_btp=per_group,
            most_receptive_group=most_receptive,
            least_receptive_group=least_receptive
        )
