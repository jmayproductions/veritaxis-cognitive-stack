"""CMES Agent — SaturationAgent: monitors Agenda Saturation Index (ASI) per window."""
from __future__ import annotations
from typing import Dict
from ..models import CMESRegistry, ASILevel


KEY = "saturation"


class SaturationAgent:
    KEY = KEY

    def __init__(self, registry: CMESRegistry) -> None:
        self.registry = registry

    def run(self) -> Dict:
        records = self.registry.asi_records
        overloaded  = [r for r in records.values() if r.asi_level == ASILevel.OVERLOADED]
        saturated   = [r for r in records.values() if r.asi_level == ASILevel.SATURATED]
        return {
            "agent": KEY,
            "algorithm": "ASI",
            "window_count": len(records),
            "overloaded_count": len(overloaded),
            "saturated_count": len(saturated),
            "windows": {
                wid: {"asi": r.asi, "level": r.asi_level.value,
                      "n_narratives": r.number_of_active_narratives}
                for wid, r in records.items()
            },
        }
