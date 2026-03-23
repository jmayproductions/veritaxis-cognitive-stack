"""CMES Agent — DistractionAgent: scores distraction probability pairs (DPS)."""
from __future__ import annotations
from typing import Dict, List
from ..models import CMESRegistry, DPSLevel


KEY = "distraction"


class DistractionAgent:
    KEY = KEY

    def __init__(self, registry: CMESRegistry) -> None:
        self.registry = registry

    def run(self) -> Dict:
        records = self.registry.dps_records
        critical = [r for r in records.values() if r.dps_level == DPSLevel.CRITICAL]
        high     = [r for r in records.values() if r.dps_level == DPSLevel.HIGH]
        return {
            "agent": KEY,
            "algorithm": "DPS",
            "pair_count": len(records),
            "critical_pair_count": len(critical),
            "high_pair_count": len(high),
            "critical_pairs": [
                {"pair_id": r.pair_id, "dps": r.dps,
                 "distractor": r.distractor_narrative,
                 "target": r.target_narrative} for r in critical
            ],
            "high_pairs": [
                {"pair_id": r.pair_id, "dps": r.dps} for r in high
            ],
        }
