"""
BridgeAgent — Generates cross-reality bridge narratives.
Builds messages that both sides of a reality fracture can accept without triggering rejection.
Computes Bridge Narrative Viability (BNV) for each proposed bridge.
"""

from typing import List, Optional
from ..schemas import (
    BridgeNarrativeViability,
    BridgeNarrative,
    BridgeAnalysis,
    ConsensusSurface,
)


class BridgeAgent:
    """
    Generates bridge narratives that connect fractured reality clusters.

    BNV Formula: (SharedValues + EmotionalNeutrality + TrustOverlap) / 3
    viable = True when BNV ≥ 0.5

    Key principle: Bridge narratives use SHARED ANCHOR POINTS — facts, concerns,
    or incentives both groups already accept — to create common ground.
    """

    def compute_bnv(
        self,
        shared_values: float,
        emotional_neutrality: float,
        trust_overlap: float
    ) -> BridgeNarrativeViability:
        """
        Compute Bridge Narrative Viability.

        Args:
            shared_values: Degree of overlapping foundational values (0.0–1.0)
            emotional_neutrality: How emotionally neutral the framing is (0.0–1.0)
            trust_overlap: Existing baseline trust between groups (0.0–1.0)

        Returns:
            BridgeNarrativeViability with bnv_score and viability flag.
        """
        bnv_score = (shared_values + emotional_neutrality + trust_overlap) / 3.0
        bnv_score = max(0.0, min(1.0, bnv_score))

        return BridgeNarrativeViability(
            bnv_score=bnv_score,
            shared_values=shared_values,
            emotional_neutrality=emotional_neutrality,
            trust_overlap=trust_overlap,
            viable=bnv_score >= 0.5
        )

    def build_narrative(
        self,
        group_a_id: str,
        group_b_id: str,
        shared_facts: List[str],
        shared_concerns: List[str],
        shared_incentives: Optional[List[str]] = None,
        shared_values: float = 0.5,
        emotional_neutrality: float = 0.6
    ) -> BridgeNarrative:
        """
        Build a bridge narrative anchored in shared reality elements.

        Trust is computed dynamically from the count of shared anchor points.
        More shared facts/concerns/incentives → higher trust overlap → higher BNV.

        Args:
            group_a_id: First group ID
            group_b_id: Second group ID
            shared_facts: Beliefs both groups hold
            shared_concerns: Concerns both groups care about
            shared_incentives: Material interests both groups share
            shared_values: Pre-computed shared values score (0.0–1.0)
            emotional_neutrality: How neutral the planned framing is (0.0–1.0)

        Returns:
            BridgeNarrative with generated text, BNV score, and anchor points.
        """
        all_shared = shared_facts + shared_concerns + (shared_incentives or [])
        trust_overlap = min(1.0, len(all_shared) / 5.0)
        bnv = self.compute_bnv(shared_values, emotional_neutrality, trust_overlap)

        # Deduplicate anchor points preserving order
        seen: set = set()
        anchor_points = []
        for item in all_shared:
            if item not in seen:
                seen.add(item)
                anchor_points.append(item)

        if anchor_points:
            topics = ", ".join(anchor_points[:2])
            narrative_text = f"Both groups agree that {topics} matters."
        else:
            narrative_text = "Despite different views, both groups seek stability and progress."

        return BridgeNarrative(
            group_a_id=group_a_id,
            group_b_id=group_b_id,
            narrative_text=narrative_text,
            bnv=bnv,
            anchor_points=anchor_points
        )

    def analyze(self, consensus_surfaces: List[ConsensusSurface]) -> BridgeAnalysis:
        """
        Generate bridge narratives for all group pair consensus surfaces.

        Args:
            consensus_surfaces: List of ConsensusSurface from ConsensusAgent

        Returns:
            BridgeAnalysis with all narratives, viable count, and best narrative text.
        """
        narratives: List[BridgeNarrative] = []

        for surface in consensus_surfaces:
            # Scale shared_values from consensus_score (consensus → more shared values)
            shared_values = min(1.0, surface.consensus_score * 2.0)
            narrative = self.build_narrative(
                group_a_id=surface.group_a_id,
                group_b_id=surface.group_b_id,
                shared_facts=surface.shared_facts,
                shared_concerns=surface.shared_concerns,
                shared_incentives=surface.shared_incentives,
                shared_values=shared_values
            )
            narratives.append(narrative)

        viable = [n for n in narratives if n.bnv.viable]
        best: Optional[str] = (
            max(narratives, key=lambda n: n.bnv.bnv_score).narrative_text
            if narratives else None
        )

        return BridgeAnalysis(
            narratives=narratives,
            viable_narratives=len(viable),
            best_narrative=best
        )
