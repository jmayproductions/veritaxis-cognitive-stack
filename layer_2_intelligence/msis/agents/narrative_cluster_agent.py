"""
NarrativeClusterAgent — MSIS-011 Agent 4

Responsibilities:
  - Group claims into semantic clusters by entity/keyword overlap
  - Compute NCI (Narrative Cohesion Index) for each cluster
  - Update registry.clusters and registry.nci_scores
  - Flag clusters with anomalous source diversity or synchronicity

NCI formula (MSIS-005):
  NCI = (MessageSimilarity + TimingSynchronicity + SourceAlignment + AmplificationIntensity) / 4
  Range: 0–100
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from ..models import (
    MSISRegistry, ClaimCluster, NCIScore, ClaimStance,
    NCISeverity,
)


@dataclass
class ClusterReport:
    cluster_id: str
    claim_count: int
    nci: float
    severity: NCISeverity
    flags: List[str] = field(default_factory=list)


class NarrativeClusterAgent:
    """
    Agent 4 — Claim clustering and NCI computation.

    Usage::
        agent = NarrativeClusterAgent(registry)
        reports = agent.run()
    """

    LOW_DIVERSITY_THRESHOLD  = 0.4   # source_diversity below this → flag
    HIGH_SYNC_THRESHOLD      = 85.0  # timing_synchronicity above this → flag (coordinated)
    MIN_CLAIMS_FOR_NCI       = 2     # clusters with fewer claims get LOW confidence flag

    def __init__(self, registry: MSISRegistry) -> None:
        self.registry = registry

    # ── Public API ──────────────────────────────────────────────────────────

    def run(self) -> List[ClusterReport]:
        """
        Re-evaluate all clusters in registry: recompute diversity, dominance,
        and NCI. Returns one ClusterReport per cluster.
        """
        reports: List[ClusterReport] = []

        for cluster_id, cluster in self.registry.clusters.items():
            flags: List[str] = []

            # Gather claims for this cluster
            claims = [
                c for c in self.registry.claims.values()
                if c.cluster_id == cluster_id
            ]
            cluster.claim_ids = [c.claim_id for c in claims]

            # Recompute source diversity
            sources: Set[str] = set()
            stance_counts: Counter = Counter()
            for claim in claims:
                sources.update(claim.source_ids)
                stance_counts[claim.stance] += 1

            total = len(claims)
            support_n = stance_counts.get(ClaimStance.SUPPORT, 0)
            contra_n  = stance_counts.get(ClaimStance.CONTRADICT, 0)

            cluster.claim_support_ratio    = round(support_n / total, 3) if total else 0.0
            cluster.contradiction_ratio    = round(contra_n  / total, 3) if total else 0.0
            cluster.source_diversity       = round(
                len(sources) / max(len(self.registry.outlets), 1), 3
            )
            cluster.dominant_stance        = stance_counts.most_common(1)[0][0] if stance_counts else ClaimStance.SUPPORT

            # Fetch or synthesize NCI components
            nci_score = self.registry.nci_scores.get(cluster_id)
            if nci_score is None:
                nci_score = self._synthesize_nci(cluster_id, cluster, sources)
                self.registry.nci_scores[cluster_id] = nci_score

            # Sync source_alignment component with actual diversity
            nci_score.source_alignment = round(cluster.source_diversity * 100, 2)
            nci_raw = round(
                (nci_score.message_similarity + nci_score.timing_synchronicity
                 + nci_score.source_alignment + nci_score.amplification_intensity) / 4, 2
            )
            nci_score.raw_nci  = nci_raw
            nci_score.severity = self._nci_severity(nci_raw)

            # Flags
            if total < self.MIN_CLAIMS_FOR_NCI:
                flags.append(f"LOW_CLAIM_COUNT:{cluster_id}:{total}")
            if cluster.source_diversity < self.LOW_DIVERSITY_THRESHOLD:
                flags.append(f"LOW_SOURCE_DIVERSITY:{cluster_id}:{cluster.source_diversity:.2f}")
            if nci_score.timing_synchronicity > self.HIGH_SYNC_THRESHOLD:
                flags.append(f"HIGH_SYNC_POSSIBLE_COORDINATION:{cluster_id}")

            reports.append(ClusterReport(
                cluster_id  = cluster_id,
                claim_count = total,
                nci         = nci_raw,
                severity    = nci_score.severity,
                flags       = flags,
            ))

        return reports

    def describe(self) -> dict:
        return {
            "agent": "NarrativeClusterAgent",
            "role": "MSIS-011 Agent 4 — Claim clustering and NCI computation",
            "clusters_in_registry": len(self.registry.clusters),
            "nci_scores_computed":  len(self.registry.nci_scores),
        }

    # ── Internals ───────────────────────────────────────────────────────────

    def _synthesize_nci(
        self, cluster_id: str, cluster: ClaimCluster, sources: Set[str]
    ) -> NCIScore:
        """Create a default NCIScore when none exists (fallback for auto-extracted clusters)."""
        diversity_score = len(sources) / max(len(self.registry.outlets), 1) * 100
        return NCIScore(
            cluster_id  = cluster_id,
            topic       = cluster.topic,
            message_similarity      = 50.0,
            timing_synchronicity    = 50.0,
            source_alignment        = round(diversity_score, 2),
            amplification_intensity = 50.0,
            raw_nci      = 50.0,
            severity     = NCISeverity.LOOSE,
            time_window_start = cluster.time_window_start or "",
            time_window_end   = cluster.time_window_end   or "",
            notes = "Auto-synthesized by NarrativeClusterAgent",
        )

    @staticmethod
    def _nci_severity(v: float) -> NCISeverity:
        if v <= 20:  return NCISeverity.FRAGMENTED
        if v <= 50:  return NCISeverity.LOOSE
        if v <= 80:  return NCISeverity.COHERENT
        return NCISeverity.SYNCHRONIZED
