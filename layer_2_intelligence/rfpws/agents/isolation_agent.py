"""
IsolationAgent — Computes Information Isolation Score (IIS) per belief cluster.
Measures how siloed each group is from the broader information ecosystem.
"""

from typing import Dict, List
from ..schemas import (
    BeliefCluster,
    ClusterAnalysis,
    InformationIsolationScore,
    IsolationAnalysis,
)


class IsolationAgent:
    """
    Computes IIS (Information Isolation Score) for each belief cluster.
    Higher IIS = stronger bubble = more isolated from outside perspectives.

    Formula: IIS = (PlatformSeparation + SourceHomogeneity + EchoChamberDensity) / 3
    """

    def compute_iis(
        self,
        group_id: str,
        platform_separation: float,
        source_homogeneity: float,
        echo_chamber_density: float
    ) -> InformationIsolationScore:
        """
        Compute Information Isolation Score for a single group.

        Args:
            group_id: Identifier for the group being measured
            platform_separation: How distinct group's platforms are from others (0.0–1.0)
            source_homogeneity: How uniform their information sources are (0.0–1.0)
            echo_chamber_density: How strongly views reinforce each other (0.0–1.0)

        Returns:
            InformationIsolationScore with iis_score and contributing factors.
        """
        iis_score = (platform_separation + source_homogeneity + echo_chamber_density) / 3.0
        iis_score = max(0.0, min(1.0, iis_score))

        factors = []
        if platform_separation > 0.7:
            factors.append("extreme platform segregation")
        if source_homogeneity > 0.7:
            factors.append("single-source information diet")
        if echo_chamber_density > 0.7:
            factors.append("high echo chamber density")
        if iis_score > 0.85:
            factors.append("near-complete reality bubble")

        return InformationIsolationScore(
            iis_score=iis_score,
            group_id=group_id,
            platform_separation=platform_separation,
            source_homogeneity=source_homogeneity,
            echo_chamber_density=echo_chamber_density,
            isolation_factors=factors
        )

    def analyze(self, clusters: ClusterAnalysis) -> IsolationAnalysis:
        """
        Compute IIS for all clusters in the analysis.

        Infers platform_separation, source_homogeneity, and echo_chamber_density
        from cluster metadata when explicit values are not provided.

        Args:
            clusters: ClusterAnalysis from ClusterAgent

        Returns:
            IsolationAnalysis with per-cluster IIS scores and aggregate stats.
        """
        per_cluster: Dict[str, InformationIsolationScore] = {}

        for cluster in clusters.clusters:
            # Platform separation: fewer distinct platforms = more separated
            num_platforms = len(cluster.platform_distribution)
            plat_sep = 1.0 - (1.0 / max(1, num_platforms)) if num_platforms > 0 else 0.8

            # Source homogeneity: default moderate; would be refined by real data
            source_hom = 0.5

            # Echo chamber density: proxy from emotional uniformity
            # More dominant emotions listed = more emotionally charged = higher echo density
            echo = min(1.0, len(cluster.dominant_emotions) / 5.0)

            iis = self.compute_iis(cluster.cluster_id, plat_sep, source_hom, echo)
            per_cluster[cluster.cluster_id] = iis

        if not per_cluster:
            return IsolationAnalysis(
                per_cluster_iis={},
                most_isolated_cluster="",
                average_isolation=0.0,
                isolation_warning="No clusters to analyze"
            )

        avg = sum(v.iis_score for v in per_cluster.values()) / len(per_cluster)
        most_iso = max(per_cluster, key=lambda k: per_cluster[k].iis_score)

        if avg > 0.7:
            warning = "High isolation detected — groups are operating in near-complete information bubbles"
        elif avg > 0.4:
            warning = "Moderate isolation — significant filtering of cross-group information"
        else:
            warning = "Low isolation — information flows relatively freely between groups"

        return IsolationAnalysis(
            per_cluster_iis=per_cluster,
            most_isolated_cluster=most_iso,
            average_isolation=avg,
            isolation_warning=warning
        )
