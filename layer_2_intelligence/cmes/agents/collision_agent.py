"""CMES Agent — CollisionAgent: identifies high-competition and direct-collision narrative pairs (NCS)."""
from __future__ import annotations
from typing import Dict, List
from ..models import CMESRegistry, NCSLevel


KEY = "collision"


class CollisionAgent:
    KEY = KEY

    def __init__(self, registry: CMESRegistry) -> None:
        self.registry = registry

    def run(self) -> Dict:
        records = self.registry.ncs_records
        direct   = [r for r in records.values() if r.ncs_level == NCSLevel.DIRECT_COLLISION]
        high     = [r for r in records.values() if r.ncs_level == NCSLevel.HIGH_COMPETITION]
        moderate = [r for r in records.values() if r.ncs_level == NCSLevel.MODERATE_OVERLAP]
        return {
            "agent": KEY,
            "algorithm": "NCS",
            "pair_count": len(records),
            "direct_collision_count": len(direct),
            "high_competition_count": len(high),
            "moderate_overlap_count": len(moderate),
            "direct_collision_pairs": [
                {"pair_id": r.pair_id, "ncs": r.ncs} for r in direct
            ],
            "high_competition_pairs": [
                {"pair_id": r.pair_id, "ncs": r.ncs} for r in high
            ],
        }
