"""agents/balance_agent.py — BalanceAgent.

Runs SABEngine across all 9 topics and produces a Suppression vs Amplification
Balance report with topic-level coverage asymmetry analysis and rankings.
"""
from __future__ import annotations

from typing import Dict, List

from ..models import IPMSISRegistry, SABLevel
from ..scoring_engine import SABEngine


class BalanceAgent:
    KEY = "balance"

    def __init__(self, registry: IPMSISRegistry) -> None:
        self.registry = registry
        self._sab = SABEngine()

    def run(self) -> Dict:
        reg = self.registry

        sab_results: Dict[str, Dict] = {}
        sab_dist: Dict[str, List[str]] = {
            SABLevel.MAINSTREAM_DOMINANT.value: [],
            SABLevel.MAINSTREAM_LEANING.value: [],
            SABLevel.BALANCED.value: [],
            SABLevel.INDEPENDENT_LEANING.value: [],
            SABLevel.INDEPENDENT_DOMINANT.value: [],
        }

        for tid, rec in reg.sab_records.items():
            v = self._sab.validate_record(tid, reg)
            sab_results[tid] = {
                "sab": rec.raw_sab,
                "level": rec.sab_level.value,
                "independent_coverage": rec.independent_coverage,
                "mainstream_coverage": rec.mainstream_coverage,
                "validated": v["match"],
            }
            sab_dist[rec.sab_level.value].append(tid)

        ranked = self._sab.rank_topics(reg)
        most_indep_dominant = ranked[0]
        most_ms_dominant = ranked[-1]

        return {
            "agent": self.KEY,
            "by_topic": sab_results,
            "distribution": sab_dist,
            "ranked": ranked,
            "coverage_extremes": {
                "most_independent_dominant": {
                    "topic_id": most_indep_dominant,
                    "sab": reg.sab_records[most_indep_dominant].raw_sab,
                    "level": reg.sab_records[most_indep_dominant].sab_level.value,
                },
                "most_mainstream_dominant": {
                    "topic_id": most_ms_dominant,
                    "sab": reg.sab_records[most_ms_dominant].raw_sab,
                    "level": reg.sab_records[most_ms_dominant].sab_level.value,
                },
            },
            "summary": {
                "independent_dominant_count": len(sab_dist[SABLevel.INDEPENDENT_DOMINANT.value]),
                "independent_leaning_count": len(sab_dist[SABLevel.INDEPENDENT_LEANING.value]),
                "mainstream_leaning_count": len(sab_dist[SABLevel.MAINSTREAM_LEANING.value]),
                "mainstream_dominant_count": len(sab_dist[SABLevel.MAINSTREAM_DOMINANT.value]),
                "balanced_count": len(sab_dist[SABLevel.BALANCED.value]),
            },
        }

    def describe(self) -> str:
        return (
            "BalanceAgent: Computes Suppression vs Amplification Balance (SAB) across all topics, "
            "ranking topics by coverage asymmetry and identifying coverage gaps."
        )
