"""agents/divergence_agent.py — DivergenceAgent.

Runs NDIEngine + NCDEngine across all 9 topics and produces a composite
divergence report with rankings, cluster analysis, and cohesion differentials.
"""
from __future__ import annotations

from typing import Dict, List

from ..models import IPMSISRegistry, NDILevel, NCDLevel
from ..scoring_engine import NDIEngine, NCDEngine


class DivergenceAgent:
    KEY = "divergence"

    def __init__(self, registry: IPMSISRegistry) -> None:
        self.registry = registry
        self._ndi = NDIEngine()
        self._ncd = NCDEngine()

    def run(self) -> Dict:
        reg = self.registry

        # NDI across all topics
        ndi_results: Dict[str, Dict] = {}
        ndi_dist: Dict[str, List[str]] = {
            NDILevel.ALIGNED.value: [],
            NDILevel.MODERATE_DIVERGENCE.value: [],
            NDILevel.HIGH_DIVERGENCE.value: [],
            NDILevel.OPPOSITIONAL.value: [],
        }
        for tid, rec in reg.ndi_records.items():
            v = self._ndi.validate_record(tid, reg)
            ndi_results[tid] = {
                "ndi": rec.raw_ndi,
                "level": rec.ndi_level.value,
                "components": {
                    "claim_embedding_distance": rec.claim_embedding_distance,
                    "topic_distribution_gap": rec.topic_distribution_gap,
                    "framing_vector_distance": rec.framing_vector_distance,
                },
                "validated": v["match"],
            }
            ndi_dist[rec.ndi_level.value].append(tid)

        # NCD across all topics
        ncd_results: Dict[str, Dict] = {}
        ncd_dist: Dict[str, List[str]] = {
            NCDLevel.STRONGLY_INDEPENDENT.value: [],
            NCDLevel.SLIGHTLY_INDEPENDENT.value: [],
            NCDLevel.EQUAL_COHESION.value: [],
            NCDLevel.SLIGHTLY_MAINSTREAM.value: [],
            NCDLevel.STRONGLY_MAINSTREAM.value: [],
        }
        for tid, rec in reg.ncd_records.items():
            v = self._ncd.validate_record(tid, reg)
            ncd_results[tid] = {
                "ncd": rec.raw_ncd,
                "level": rec.ncd_level.value,
                "mainstream_nci": rec.mainstream_nci,
                "independent_nci": rec.independent_nci,
                "validated": v["match"],
            }
            ncd_dist[rec.ncd_level.value].append(tid)

        # Ranked topics
        ranked_ndi = self._ndi.rank_topics(reg)

        # Most oppositional topic
        top_ndi = reg.ndi_records[ranked_ndi[0]]

        return {
            "agent": self.KEY,
            "ndi": {
                "by_topic": ndi_results,
                "distribution": ndi_dist,
                "ranked": ranked_ndi,
                "most_oppositional": {
                    "topic_id": ranked_ndi[0],
                    "ndi": top_ndi.raw_ndi,
                    "level": top_ndi.ndi_level.value,
                },
                "least_divergent": {
                    "topic_id": ranked_ndi[-1],
                    "ndi": reg.ndi_records[ranked_ndi[-1]].raw_ndi,
                    "level": reg.ndi_records[ranked_ndi[-1]].ndi_level.value,
                },
            },
            "ncd": {
                "by_topic": ncd_results,
                "distribution": ncd_dist,
            },
        }

    def describe(self) -> str:
        return (
            "DivergenceAgent: Computes Narrative Divergence Index (NDI) and Narrative "
            "Cohesion Differential (NCD) across all topics, producing divergence rankings "
            "and cluster analysis."
        )
