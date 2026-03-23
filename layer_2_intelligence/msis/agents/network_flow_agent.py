"""
NetworkFlowAgent — MSIS-011 Agent 6

Responsibilities:
  - Compute ANFE (Amplification Network Flow Engine) metrics per cluster
  - Track CascadeDepth, CascadeBreadth, Velocity, InfluencerCentrality, CrossPlatformTransfer
  - Identify key amplifier nodes from outlet + signal data
  - Flag coordinated amplification patterns (high velocity + low source diversity)

ANFE metrics (MSIS-007):
  cascade_depth        — max hops in propagation tree
  cascade_breadth      — total unique audience reached
  velocity             — reach events per hour at peak
  influencer_centrality — 0–100 score of hub concentration
  cross_platform_transfer — 0–100 score of platform-crossing spread
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..models import MSISRegistry, ANFEMetrics


@dataclass
class FlowReport:
    cluster_id: str
    influencer_centrality: float
    cross_platform_transfer: float
    velocity: float
    flags: List[str] = field(default_factory=list)


class NetworkFlowAgent:
    """
    Agent 6 — ANFE cascade propagation metrics.

    Usage::
        agent = NetworkFlowAgent(registry)
        reports = agent.run()
    """

    HIGH_VELOCITY_THRESHOLD     = 100_000.0   # events/hr — flag for rapid spread
    HIGH_CENTRALITY_THRESHOLD   = 70.0        # 0–100 — flag for hub domination
    HIGH_CROSS_PLATFORM         = 60.0        # 0–100 — flag for coordinated cross-platform

    def __init__(self, registry: MSISRegistry) -> None:
        self.registry = registry

    # ── Public API ──────────────────────────────────────────────────────────

    def run(self) -> List[FlowReport]:
        """
        Validate and flag all ANFE metrics already in registry.
        Synthesises missing metrics for clusters without ANFE data.
        """
        reports: List[FlowReport] = []

        for cluster_id in self.registry.clusters:
            metrics = self.registry.anfe_metrics.get(cluster_id)
            if metrics is None:
                metrics = self._synthesize(cluster_id)
                self.registry.anfe_metrics[cluster_id] = metrics

            flags = self._evaluate(cluster_id, metrics)
            reports.append(FlowReport(
                cluster_id            = cluster_id,
                influencer_centrality = metrics.influencer_centrality,
                cross_platform_transfer = metrics.cross_platform_transfer,
                velocity              = metrics.velocity,
                flags                 = flags,
            ))

        return reports

    def top_amplifiers(self) -> Dict[str, List[str]]:
        """Return {cluster_id: [key_amplifier_ids]} for all clusters."""
        return {
            cid: m.key_amplifiers
            for cid, m in self.registry.anfe_metrics.items()
        }

    def rank_by_velocity(self) -> List[tuple]:
        """(cluster_id, velocity) sorted descending."""
        return sorted(
            [(cid, m.velocity) for cid, m in self.registry.anfe_metrics.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_centrality(self) -> List[tuple]:
        """(cluster_id, centrality) sorted descending."""
        return sorted(
            [(cid, m.influencer_centrality) for cid, m in self.registry.anfe_metrics.items()],
            key=lambda x: x[1], reverse=True,
        )

    def describe(self) -> dict:
        return {
            "agent": "NetworkFlowAgent",
            "role": "MSIS-011 Agent 6 — ANFE cascade propagation metrics",
            "anfe_records": len(self.registry.anfe_metrics),
        }

    # ── Internals ───────────────────────────────────────────────────────────

    def _evaluate(self, cluster_id: str, m: ANFEMetrics) -> List[str]:
        flags: List[str] = []
        if m.velocity >= self.HIGH_VELOCITY_THRESHOLD:
            flags.append(f"HIGH_VELOCITY:{cluster_id}:{m.velocity:.0f}/hr")
        if m.influencer_centrality >= self.HIGH_CENTRALITY_THRESHOLD:
            flags.append(f"CONCENTRATED_AMPLIFICATION:{cluster_id}:{m.influencer_centrality:.1f}")
        if m.cross_platform_transfer >= self.HIGH_CROSS_PLATFORM:
            flags.append(f"CROSS_PLATFORM_SPREAD:{cluster_id}:{m.cross_platform_transfer:.1f}")
        # Coordinated signal: high velocity + high cross-platform + high centrality
        if (m.velocity >= self.HIGH_VELOCITY_THRESHOLD
                and m.influencer_centrality >= self.HIGH_CENTRALITY_THRESHOLD
                and m.cross_platform_transfer >= self.HIGH_CROSS_PLATFORM):
            flags.append(f"POSSIBLE_COORDINATED_CAMPAIGN:{cluster_id}")
        return flags

    def _synthesize(self, cluster_id: str) -> ANFEMetrics:
        """Fallback ANFE when no seed data exists for a cluster."""
        cluster = self.registry.clusters.get(cluster_id)
        claim_count = len(cluster.claim_ids) if cluster else 0
        return ANFEMetrics(
            cluster_id              = cluster_id,
            topic                   = cluster.topic if cluster else cluster_id,
            cascade_depth           = max(1, claim_count),
            cascade_breadth         = claim_count * 10_000,
            velocity                = claim_count * 1_000.0,
            influencer_centrality   = 30.0,
            cross_platform_transfer = 20.0,
            key_amplifiers          = [],
            notes                   = "Auto-synthesized by NetworkFlowAgent",
        )
