"""
ManipulationAgent — Computes Perception Manipulation Score (PMS) and detects
Perception Warfare Archetypes for each belief cluster.
Built from AAPBS + CIBFS patterns.
"""

from typing import Dict, List
from ..schemas import (
    ClusterAnalysis,
    InformationIsolationScore,
    IsolationAnalysis,
    PerceptionManipulationScore,
    ManipulationAnalysis,
    PerceptionWarfareArchetype,
)


class ManipulationAgent:
    """
    Detects targeted shaping of group perception.

    Formula: PMS = (NarrativeAlignment + EmotionalTargeting + AlgorithmicBias + RepetitionIntensity) / 4
    Range: 0.0 (no manipulation) to 1.0 (extreme manipulation)
    """

    def compute_pms(
        self,
        group_id: str,
        narrative_alignment: float,
        emotional_targeting: float,
        algorithmic_bias: float,
        repetition_intensity: float
    ) -> PerceptionManipulationScore:
        """
        Compute Perception Manipulation Score for a single group.

        Args:
            group_id: Identifier for the target group
            narrative_alignment: How coordinated the narrative push is (0.0–1.0)
            emotional_targeting: Precision of emotional manipulation (0.0–1.0)
            algorithmic_bias: Platform algorithm skew toward this group (0.0–1.0)
            repetition_intensity: How many times key messages are repeated (0.0–1.0)

        Returns:
            PerceptionManipulationScore with pms_score and active manipulation vectors.
        """
        pms_score = (narrative_alignment + emotional_targeting + algorithmic_bias + repetition_intensity) / 4.0
        pms_score = max(0.0, min(1.0, pms_score))

        vectors = []
        if narrative_alignment > 0.6:
            vectors.append("coordinated_narrative_push")
        if emotional_targeting > 0.6:
            vectors.append("emotional_manipulation")
        if algorithmic_bias > 0.6:
            vectors.append("algorithmic_amplification")
        if repetition_intensity > 0.6:
            vectors.append("repetition_bombardment")

        return PerceptionManipulationScore(
            pms_score=pms_score,
            group_id=group_id,
            narrative_alignment=narrative_alignment,
            emotional_targeting=emotional_targeting,
            algorithmic_bias=algorithmic_bias,
            repetition_intensity=repetition_intensity,
            manipulation_vectors=vectors
        )

    def detect_archetype(
        self,
        pms: PerceptionManipulationScore,
        iis: InformationIsolationScore
    ) -> List[PerceptionWarfareArchetype]:
        """
        Detect which Perception Warfare Archetypes are active for a group.

        Args:
            pms: PerceptionManipulationScore for the group
            iis: InformationIsolationScore for the same group

        Returns:
            List of detected PerceptionWarfareArchetype enums (deduplicated, ordered).
        """
        archetypes = []

        if iis.echo_chamber_density > 0.7:
            archetypes.append(PerceptionWarfareArchetype.ECHO_CHAMBER_LOCK)

        if pms.narrative_alignment > 0.8 and iis.iis_score > 0.7:
            archetypes.append(PerceptionWarfareArchetype.PARALLEL_NARRATIVE_UNIVERSES)

        if pms.emotional_targeting > 0.7:
            archetypes.append(PerceptionWarfareArchetype.POLARIZATION_AMPLIFICATION)

        if pms.algorithmic_bias > 0.7:
            archetypes.append(PerceptionWarfareArchetype.ALGORITHMIC_SEGMENTATION)

        if pms.pms_score > 0.8 and iis.platform_separation > 0.6:
            archetypes.append(PerceptionWarfareArchetype.IDENTITY_REALITY_SPLIT)

        # Truth Fragmentation: when multiple heavy archetypes co-occur
        if len(archetypes) >= 3:
            archetypes.append(PerceptionWarfareArchetype.TRUTH_FRAGMENTATION)

        # Deduplicate preserving order
        seen = set()
        deduped = []
        for a in archetypes:
            if a not in seen:
                seen.add(a)
                deduped.append(a)

        return deduped

    def analyze(
        self,
        clusters: ClusterAnalysis,
        isolation: IsolationAnalysis
    ) -> ManipulationAnalysis:
        """
        Compute PMS and detect archetypes for all clusters.

        Args:
            clusters: ClusterAnalysis from ClusterAgent
            isolation: IsolationAnalysis from IsolationAgent

        Returns:
            ManipulationAnalysis with per-cluster PMS and all active archetypes.
        """
        per_cluster: Dict[str, PerceptionManipulationScore] = {}
        all_archetypes = []

        for cluster in clusters.clusters:
            iis = isolation.per_cluster_iis.get(cluster.cluster_id)
            if iis is None:
                continue

            # Emotional targeting: proxy from dominant emotion count
            emo_targeting = min(1.0, len(cluster.dominant_emotions) / 5.0)

            # Algorithmic bias: groups concentrated on fewer platforms = more algo exposure
            num_platforms = len(cluster.platform_distribution)
            algo_bias = 1.0 - (1.0 / max(1, num_platforms)) if num_platforms > 0 else 0.5

            pms = self.compute_pms(
                group_id=cluster.cluster_id,
                narrative_alignment=0.5,       # baseline; overridden by integration layers
                emotional_targeting=emo_targeting,
                algorithmic_bias=algo_bias,
                repetition_intensity=0.5        # baseline
            )
            per_cluster[cluster.cluster_id] = pms
            all_archetypes.extend(self.detect_archetype(pms, iis))

        if not per_cluster:
            return ManipulationAnalysis(
                per_cluster_pms={},
                active_archetypes=[],
                highest_manipulation_cluster="",
                total_manipulation_intensity=0.0
            )

        # Deduplicate archetypes across all clusters
        seen: set = set()
        unique_archetypes = []
        for a in all_archetypes:
            if a not in seen:
                seen.add(a)
                unique_archetypes.append(a)

        highest = max(per_cluster, key=lambda k: per_cluster[k].pms_score)
        total_intensity = sum(v.pms_score for v in per_cluster.values()) / len(per_cluster)

        return ManipulationAnalysis(
            per_cluster_pms=per_cluster,
            active_archetypes=unique_archetypes,
            highest_manipulation_cluster=highest,
            total_manipulation_intensity=total_intensity
        )
