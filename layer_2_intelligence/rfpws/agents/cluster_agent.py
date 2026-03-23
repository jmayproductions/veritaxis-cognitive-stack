"""
ClusterAgent — Identifies distinct belief groups operating under shared realities.
Maps population into discrete clusters based on belief systems, platforms, and emotions.
"""

from typing import List, Dict, Optional
from ..schemas import BeliefCluster, ClusterAnalysis


class ClusterAgent:
    """
    Identifies belief groups (reality clusters) from population data.

    Input: raw group descriptors with beliefs, platform usage, emotions, ideology.
    Output: ClusterAnalysis with discrete BeliefCluster objects.
    """

    def identify_clusters(self, group_data: List[Dict]) -> ClusterAnalysis:
        """
        Parse group data into BeliefCluster objects.

        Args:
            group_data: List of dicts with keys:
                - id (str): group identifier
                - beliefs (List[str]): core belief statements
                - platforms (Dict[str, float]): platform → usage weight
                - emotions (List[str]): dominant emotional states
                - size (int): approximate group population
                - ideology_tags (List[str]): ideological labels
                - label (str, optional): human-readable name

        Returns:
            ClusterAnalysis with all detected clusters.
        """
        clusters = []
        for g in group_data:
            cluster = BeliefCluster(
                cluster_id=g["id"],
                label=g.get("label", g["id"]),
                size=g.get("size", 100),
                core_beliefs=g.get("beliefs", []),
                platform_distribution=g.get("platforms", {}),
                dominant_emotions=g.get("emotions", []),
                ideology_tags=g.get("ideology_tags", [])
            )
            clusters.append(cluster)

        if not clusters:
            return ClusterAnalysis(
                clusters=[],
                total_groups_detected=0,
                largest_cluster_id="",
                fragmentation_score=0.0
            )

        largest = max(clusters, key=lambda c: c.size).cluster_id

        # Fragmentation: more distinct clusters = more fractured landscape
        # 1 cluster = 0.0 (unified), 10+ clusters = 1.0 (fully fragmented)
        fragmentation = min(1.0, (len(clusters) - 1) / 9.0) if len(clusters) > 1 else 0.0

        return ClusterAnalysis(
            clusters=clusters,
            total_groups_detected=len(clusters),
            largest_cluster_id=largest,
            fragmentation_score=fragmentation
        )

    def get_cluster_by_id(self, analysis: ClusterAnalysis, cluster_id: str) -> Optional[BeliefCluster]:
        """Retrieve a specific cluster by ID."""
        for c in analysis.clusters:
            if c.cluster_id == cluster_id:
                return c
        return None

    def get_belief_overlap(self, cluster_a: BeliefCluster, cluster_b: BeliefCluster) -> float:
        """
        Compute Jaccard similarity between two clusters' core beliefs.

        Returns:
            0.0 = no overlap (total divergence), 1.0 = identical beliefs
        """
        set_a = set(cluster_a.core_beliefs)
        set_b = set(cluster_b.core_beliefs)
        if not set_a and not set_b:
            return 1.0
        union = set_a | set_b
        if not union:
            return 1.0
        return len(set_a & set_b) / len(union)
