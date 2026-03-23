"""CMES Agent — PriorityAgent: ranks narratives by Narrative Priority Score (NPS)."""
from __future__ import annotations
from typing import Dict, List, Tuple
from ..models import CMESRegistry, NPSLevel


KEY = "priority"


class PriorityAgent:
    KEY = KEY

    def __init__(self, registry: CMESRegistry) -> None:
        self.registry = registry

    def run(self) -> Dict:
        records = self.registry.nps_records
        ranked: List[Tuple[str, float]] = sorted(
            ((nid, r.nps) for nid, r in records.items()),
            key=lambda x: x[1], reverse=True,
        )
        critical = [r for r in records.values() if r.nps_level == NPSLevel.CRITICAL]
        return {
            "agent": KEY,
            "algorithm": "NPS",
            "record_count": len(records),
            "critical_count": len(critical),
            "critical_narratives": [r.narrative_id for r in critical],
            "ranked": [{"narrative_id": nid, "nps": nps} for nid, nps in ranked],
        }
