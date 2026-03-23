"""
StabilityAgent — Computes Reality Stability Score (RSS_reality) per belief cluster.
Measures how stable each group's perceived reality is.

CRITICAL NOTE: Stable ≠ True.
A group can have a stable, internally consistent reality that is entirely false.
High RSS means the group's reality is self-reinforcing and resistant to correction.
"""

from typing import Dict
from ..schemas import (
    ClusterAnalysis,
    IsolationAnalysis,
    RealityStabilityScore,
    StabilityAnalysis,
)


class StabilityAgent:
    """
    Computes RSS_reality (Reality Stability Score) for each belief cluster.

    Formula: RSS_reality = (InternalConsistency + ReinforcementLoops + LowContradictionExposure) / 3
    Range: 0.0 (unstable, shifting) to 1.0 (locked-in, immovable)

    High RSS clusters are:
    - Resistant to new information
    - Self-reinforcing
    - Hard to shift even with overwhelming counter-evidence
    """

    # A group's reality is considered "stable" at this threshold
    STABILITY_THRESHOLD: float = 0.6

    def compute_rss(
        self,
        group_id: str,
        internal_consistency: float,
        reinforcement_loops: float,
        low_contradiction_exposure: float
    ) -> RealityStabilityScore:
        """
        Compute Reality Stability Score for a single group.

        Args:
            group_id: Identifier for the group being measured
            internal_consistency: How internally coherent the belief system is (0.0–1.0)
            reinforcement_loops: Strength of self-reinforcing feedback (0.0–1.0)
            low_contradiction_exposure: How insulated from contradicting info (0.0–1.0)

        Returns:
            RealityStabilityScore with rss_score and is_stable flag.
        """
        rss_score = (internal_consistency + reinforcement_loops + low_contradiction_exposure) / 3.0
        rss_score = max(0.0, min(1.0, rss_score))
        is_stable = rss_score >= self.STABILITY_THRESHOLD

        return RealityStabilityScore(
            rss_score=rss_score,
            group_id=group_id,
            internal_consistency=internal_consistency,
            reinforcement_loops=reinforcement_loops,
            low_contradiction_exposure=low_contradiction_exposure,
            is_stable=is_stable
        )

    def analyze(
        self,
        clusters: ClusterAnalysis,
        isolation: IsolationAnalysis
    ) -> StabilityAnalysis:
        """
        Compute RSS_reality for all clusters.

        Infers stability components from cluster metadata and IIS scores:
        - High isolation → high low_contradiction_exposure (bubbles block contradictions)
        - More beliefs in cluster → higher internal consistency
        - Concentrated platform use → stronger reinforcement loops

        Args:
            clusters: ClusterAnalysis from ClusterAgent
            isolation: IsolationAnalysis from IsolationAgent

        Returns:
            StabilityAnalysis with per-cluster scores and stability summary.
        """
        per_cluster: Dict[str, RealityStabilityScore] = {}

        for cluster in clusters.clusters:
            iis = isolation.per_cluster_iis.get(cluster.cluster_id)

            # High isolation = high insulation from contradicting information
            low_contra = iis.iis_score if iis else 0.5

            # Internal consistency: more beliefs = more developed, coherent worldview
            # Cap at 1.0 once the belief system has enough pillars (5+)
            internal = min(1.0, len(cluster.core_beliefs) / 5.0) if cluster.core_beliefs else 0.3

            # Reinforcement loops: concentrated platform use creates feedback chambers
            num_platforms = len(cluster.platform_distribution)
            reinf = 1.0 - (1.0 / max(1, num_platforms)) if num_platforms > 0 else 0.5

            rss = self.compute_rss(
                group_id=cluster.cluster_id,
                internal_consistency=internal,
                reinforcement_loops=reinf,
                low_contradiction_exposure=low_contra
            )
            per_cluster[cluster.cluster_id] = rss

        if not per_cluster:
            return StabilityAnalysis(
                per_cluster_rss={},
                most_stable_cluster="",
                least_stable_cluster="",
                stability_warning="No clusters to analyze"
            )

        most_stable = max(per_cluster, key=lambda k: per_cluster[k].rss_score)
        least_stable = min(per_cluster, key=lambda k: per_cluster[k].rss_score)
        all_stable = all(v.is_stable for v in per_cluster.values())

        if all_stable:
            warning = "All clusters highly stable — reality fracture is self-reinforcing and resistant to correction"
        elif any(v.is_stable for v in per_cluster.values()):
            warning = "Mixed stability — some clusters locked in, others may be open to reality correction"
        else:
            warning = "All clusters unstable — potential for rapid reality shifts in both directions"

        return StabilityAnalysis(
            per_cluster_rss=per_cluster,
            most_stable_cluster=most_stable,
            least_stable_cluster=least_stable,
            stability_warning=warning
        )
