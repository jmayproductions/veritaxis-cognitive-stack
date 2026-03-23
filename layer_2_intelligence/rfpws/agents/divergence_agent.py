"""
DivergenceAgent — Computes Belief Divergence Score (BDS) and Reality Fracture Index (RFI).
Core metric engine for measuring how far apart groups' realities have drifted.
"""

from typing import List, Optional, Tuple
from ..schemas import (
    BeliefCluster,
    ClusterAnalysis,
    BeliefDivergenceScore,
    RealityFractureIndex,
    RealityFractureLevel,
    DivergenceAnalysis,
)


class DivergenceAgent:
    """
    Computes two core RFPWS metrics:
    - BDS (Belief Divergence Score): distance between two group realities
    - RFI (Reality Fracture Index): total population-level reality fracture
    """

    def compute_rfi(
        self,
        belief_divergence: float,
        narrative_distance: float,
        emotional_polarization: float,
        information_isolation: float
    ) -> RealityFractureIndex:
        """
        Compute Reality Fracture Index from four components.

        Formula: RFI = (BeliefDivergence + NarrativeDistance + EmotionalPolarization + InformationIsolation) / 4

        Args:
            belief_divergence: Average BDS across all group pairs (0.0–1.0)
            narrative_distance: How differently groups frame events (0.0–1.0)
            emotional_polarization: Emotional charge separating groups (0.0–1.0)
            information_isolation: Information flow blockage between groups (0.0–1.0)

        Returns:
            RealityFractureIndex with score, level, and interpretation.
        """
        rfi_score = (belief_divergence + narrative_distance + emotional_polarization + information_isolation) / 4.0
        rfi_score = max(0.0, min(1.0, rfi_score))

        if rfi_score <= 0.20:
            level = RealityFractureLevel.UNIFIED
            interp = "Unified reality — population shares a common understanding of events"
        elif rfi_score <= 0.50:
            level = RealityFractureLevel.MODERATE_DIVERGENCE
            interp = "Moderate divergence — noticeable but potentially bridgeable differences between groups"
        elif rfi_score <= 0.80:
            level = RealityFractureLevel.HIGH_FRACTURE
            interp = "High fracture — significant parallel belief systems, dialogue is strained"
        else:
            level = RealityFractureLevel.PARALLEL_REALITIES
            interp = "Parallel realities — groups operate in mutually incompatible versions of reality"

        return RealityFractureIndex(
            rfi_score=rfi_score,
            belief_divergence=belief_divergence,
            narrative_distance=narrative_distance,
            emotional_polarization=emotional_polarization,
            information_isolation=information_isolation,
            fracture_level=level,
            interpretation=interp
        )

    def compute_bds(self, group_a: BeliefCluster, group_b: BeliefCluster) -> BeliefDivergenceScore:
        """
        Compute Belief Divergence Score between two clusters using Jaccard distance.

        Args:
            group_a: First BeliefCluster
            group_b: Second BeliefCluster

        Returns:
            BeliefDivergenceScore with bds_score 0.0 (identical) to 1.0 (total divergence).
        """
        set_a = set(group_a.core_beliefs)
        set_b = set(group_b.core_beliefs)

        if not set_a and not set_b:
            bds_score = 0.0
        else:
            union = set_a | set_b
            shared = set_a & set_b
            similarity = len(shared) / len(union) if union else 1.0
            bds_score = 1.0 - similarity

        divergent = list((set_a | set_b) - (set_a & set_b))
        shared_list = list(set_a & set_b)

        return BeliefDivergenceScore(
            bds_score=bds_score,
            group_a_id=group_a.cluster_id,
            group_b_id=group_b.cluster_id,
            divergent_topics=divergent,
            shared_beliefs=shared_list
        )

    def analyze(
        self,
        clusters: ClusterAnalysis,
        narrative_distance: float = 0.5,
        emotional_polarization: float = 0.5
    ) -> DivergenceAnalysis:
        """
        Run full divergence analysis across all cluster pairs.

        Args:
            clusters: ClusterAnalysis from ClusterAgent
            narrative_distance: External narrative frame distance (0.0–1.0)
            emotional_polarization: External emotional polarization metric (0.0–1.0)

        Returns:
            DivergenceAnalysis with RFI, all pairwise BDS scores, and divergence topics.
        """
        cluster_list = clusters.clusters

        # Compute pairwise BDS for all combinations
        pairwise: List[BeliefDivergenceScore] = []
        for i in range(len(cluster_list)):
            for j in range(i + 1, len(cluster_list)):
                bds = self.compute_bds(cluster_list[i], cluster_list[j])
                pairwise.append(bds)

        # Average belief divergence from pairwise scores
        avg_bd = sum(b.bds_score for b in pairwise) / len(pairwise) if pairwise else 0.0

        # Use fragmentation score as proxy for information isolation
        info_isolation = clusters.fragmentation_score

        rfi = self.compute_rfi(avg_bd, narrative_distance, emotional_polarization, info_isolation)

        # Find most divergent pair
        most_divergent: Optional[Tuple[str, str]] = None
        if pairwise:
            worst = max(pairwise, key=lambda b: b.bds_score)
            most_divergent = (worst.group_a_id, worst.group_b_id)

        # Collect unique divergence topics across all pairs
        seen = set()
        unique_topics = []
        for b in pairwise:
            for t in b.divergent_topics:
                if t not in seen:
                    seen.add(t)
                    unique_topics.append(t)
                if len(unique_topics) >= 10:
                    break
            if len(unique_topics) >= 10:
                break

        return DivergenceAnalysis(
            rfi=rfi,
            pairwise_bds=pairwise,
            most_divergent_pair=most_divergent,
            divergence_topics=unique_topics
        )
