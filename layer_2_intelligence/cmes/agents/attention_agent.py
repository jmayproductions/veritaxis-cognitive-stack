"""CMES Agent — AttentionAgent: computes and ranks Attention Allocation Index (AAI)."""
from __future__ import annotations
from typing import Dict, List, Tuple
from ..models import CMESRegistry, AAILevel


KEY = "attention"


class AttentionAgent:
    KEY = KEY

    def __init__(self, registry: CMESRegistry) -> None:
        self.registry = registry

    def run(self) -> Dict:
        records = self.registry.aai_records
        ranked: List[Tuple[str, float]] = sorted(
            ((nid, r.aai_pct) for nid, r in records.items()),
            key=lambda x: x[1], reverse=True,
        )
        dominant = [nid for nid, r in records.items() if r.aai_level == AAILevel.DOMINANT]
        minimal  = [nid for nid, r in records.items() if r.aai_level == AAILevel.MINIMAL]
        total_pct = round(sum(r.aai_pct for r in records.values()), 2)
        return {
            "agent": KEY,
            "algorithm": "AAI",
            "record_count": len(records),
            "ranked": [{"narrative_id": nid, "aai_pct": pct} for nid, pct in ranked],
            "dominant_narratives": dominant,
            "minimal_narratives": minimal,
            "total_pct": total_pct,
            "normalised": abs(total_pct - 100.0) < 0.1,
        }
