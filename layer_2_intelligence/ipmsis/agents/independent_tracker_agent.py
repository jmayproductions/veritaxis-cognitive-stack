"""agents/independent_tracker_agent.py — IndependentTrackerAgent.

Produces ecosystem-level intelligence on the independent creator ecosystem:
entity counts, archetype distribution, engagement stats, reach totals,
NFSI/VVS performance across all topics.
"""
from __future__ import annotations

from typing import Dict, List

from ..models import IPMSISRegistry, MediaEcosystem, IndependentArchetype, NFSILevel, VVSLevel
from ..scoring_engine import NFSIEngine, VVSEngine


class IndependentTrackerAgent:
    KEY = "independent_tracker"

    def __init__(self, registry: IPMSISRegistry) -> None:
        self.registry = registry
        self._nfsi = NFSIEngine()
        self._vvs = VVSEngine()

    def run(self) -> Dict:
        reg = self.registry
        entities = reg.get_independent_entities()

        # Archetype distribution
        archetype_dist: Dict[str, int] = {}
        for e in entities:
            archetype_dist[e.archetype] = archetype_dist.get(e.archetype, 0) + 1

        # Engagement stats
        engagement_scores = [e.engagement_rate for e in entities]
        avg_engagement = round(sum(engagement_scores) / len(engagement_scores), 2) if engagement_scores else 0.0

        # NFSI distribution across topics
        rapid_count = sum(
            1 for rec in reg.nfsi_records.values()
            if rec.independent_nfsi_level == NFSILevel.RAPID
        )
        # VVS distribution
        extreme_speed_count = sum(
            1 for rec in reg.vvs_records.values()
            if rec.independent_vvs_level == VVSLevel.EXTREME_SPEED
        )
        speed_weighted_count = sum(
            1 for rec in reg.vvs_records.values()
            if rec.independent_vvs_level == VVSLevel.SPEED_WEIGHTED
        )

        # NFSI scores across topics
        nfsi_scores = {
            tid: rec.independent_nfsi
            for tid, rec in reg.nfsi_records.items()
        }
        avg_nfsi = round(sum(nfsi_scores.values()) / len(nfsi_scores), 2)

        # Platform mix aggregation
        all_platforms: Dict[str, int] = {}
        for e in entities:
            for p in e.platform_mix:
                all_platforms[p] = all_platforms.get(p, 0) + 1

        return {
            "agent": self.KEY,
            "ecosystem": MediaEcosystem.INDEPENDENT.value,
            "entity_count": len(entities),
            "archetype_distribution": archetype_dist,
            "avg_engagement_rate": avg_engagement,
            "platform_presence": all_platforms,
            "nfsi": {
                "avg": avg_nfsi,
                "rapid_topics": rapid_count,
                "scores": nfsi_scores,
            },
            "vvs": {
                "extreme_speed_topics": extreme_speed_count,
                "speed_weighted_topics": speed_weighted_count,
            },
        }

    def describe(self) -> str:
        return (
            "IndependentTrackerAgent: Tracks entity composition, archetype distribution, "
            "and NFSI/VVS performance of the independent creator ecosystem."
        )
