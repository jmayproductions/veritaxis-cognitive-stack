"""agents/mainstream_tracker_agent.py — MainstreamTrackerAgent.

Produces ecosystem-level intelligence on the institutional mainstream media ecosystem:
entity counts, archetype distribution, engagement stats, NFSI/VVS performance,
and suppression signature detection (topics where mainstream NFSI is LOW).
"""
from __future__ import annotations

from typing import Dict, List

from ..models import IPMSISRegistry, MediaEcosystem, NFSILevel, VVSLevel
from ..scoring_engine import NFSIEngine, VVSEngine


class MainstreamTrackerAgent:
    KEY = "mainstream_tracker"

    def __init__(self, registry: IPMSISRegistry) -> None:
        self.registry = registry
        self._nfsi = NFSIEngine()
        self._vvs = VVSEngine()

    def run(self) -> Dict:
        reg = self.registry
        entities = reg.get_mainstream_entities()

        # Archetype distribution
        archetype_dist: Dict[str, int] = {}
        for e in entities:
            archetype_dist[e.archetype] = archetype_dist.get(e.archetype, 0) + 1

        # Engagement stats
        engagement_scores = [e.engagement_rate for e in entities]
        avg_engagement = round(sum(engagement_scores) / len(engagement_scores), 2) if engagement_scores else 0.0

        # NFSI distribution across topics
        nfsi_dist: Dict[str, List[str]] = {
            NFSILevel.LOW.value: [],
            NFSILevel.MODERATE.value: [],
            NFSILevel.HIGH.value: [],
            NFSILevel.RAPID.value: [],
        }
        for tid, rec in reg.nfsi_records.items():
            nfsi_dist[rec.mainstream_nfsi_level.value].append(tid)

        nfsi_scores = {
            tid: rec.mainstream_nfsi
            for tid, rec in reg.nfsi_records.items()
        }
        avg_nfsi = round(sum(nfsi_scores.values()) / len(nfsi_scores), 2)

        # VVS distribution
        vvs_dist: Dict[str, List[str]] = {
            VVSLevel.EXTREME_SPEED.value: [],
            VVSLevel.SPEED_WEIGHTED.value: [],
            VVSLevel.VERIFICATION_WEIGHTED.value: [],
            VVSLevel.DEEPLY_VERIFIED.value: [],
        }
        for tid, rec in reg.vvs_records.items():
            vvs_dist[rec.mainstream_vvs_level.value].append(tid)

        # Suppression signature: topics where mainstream NFSI == LOW
        suppression_topics = nfsi_dist[NFSILevel.LOW.value]

        # Also flag topics where mainstream VVS is negative (speed-weighted) —
        # indicates rushed suppression rather than careful non-coverage
        rushed_suppression = vvs_dist[VVSLevel.SPEED_WEIGHTED.value]

        return {
            "agent": self.KEY,
            "ecosystem": MediaEcosystem.MAINSTREAM.value,
            "entity_count": len(entities),
            "archetype_distribution": archetype_dist,
            "avg_engagement_rate": avg_engagement,
            "nfsi": {
                "avg": avg_nfsi,
                "distribution": nfsi_dist,
                "scores": nfsi_scores,
            },
            "vvs": {
                "distribution": vvs_dist,
            },
            "suppression_signatures": {
                "nfsi_low_topics": suppression_topics,
                "vvs_speed_weighted_topics": rushed_suppression,
            },
        }

    def describe(self) -> str:
        return (
            "MainstreamTrackerAgent: Tracks entity composition, archetype distribution, "
            "NFSI/VVS performance, and suppression signatures of the institutional mainstream "
            "media ecosystem."
        )
