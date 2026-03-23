"""CMES Agent — GapAgent: detects under/over-exposed narratives via NVG (Narrative Visibility Gap)."""
from __future__ import annotations
from typing import Dict, List, Tuple
from ..models import CMESRegistry, NVGLevel


KEY = "gap"


class GapAgent:
    KEY = KEY

    def __init__(self, registry: CMESRegistry) -> None:
        self.registry = registry

    def run(self) -> Dict:
        records = self.registry.nvg_records
        ranked: List[Tuple[str, float]] = sorted(
            ((nid, r.nvg) for nid, r in records.items()),
            key=lambda x: x[1], reverse=True,
        )
        severely_under = [
            r for r in records.values()
            if r.nvg_level == NVGLevel.SEVERELY_UNDEREXPOSED
        ]
        underexposed  = [r for r in records.values() if r.nvg > 0]
        overexposed   = [r for r in records.values() if r.nvg < 0]
        return {
            "agent": KEY,
            "algorithm": "NVG",
            "record_count": len(records),
            "severely_underexposed_count": len(severely_under),
            "underexposed_count": len(underexposed),
            "overexposed_count": len(overexposed),
            "ranked": [{"narrative_id": nid, "nvg": nvg} for nid, nvg in ranked],
            "severely_underexposed": [r.narrative_id for r in severely_under],
        }
