"""PathwayAgent — build and interrogate APM propagation graphs."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple

from layer_2_intelligence.ngids.scoring_engine import APMEngine
from layer_2_intelligence.ngids.models import NGIDSRegistry


@dataclass
class PathwayReport:
    narratives_mapped: int
    ranked_by_speed: List[Tuple[str, float]]
    top_down: List[str]
    bottom_up: List[str]
    flags: List[str] = field(default_factory=list)


class PathwayAgent:
    KEY = "pathway"

    def __init__(self, reg: NGIDSRegistry) -> None:
        self._engine = APMEngine(reg)
        self._reg    = reg

    def run(self) -> PathwayReport:
        ranked    = self._engine.rank_by_speed()
        top_down  = self._engine.top_down_narratives()
        bottom_up = self._engine.bottom_up_narratives()
        flags: List[str] = []
        fastest = ranked[0][1] if ranked else None
        if fastest is not None and fastest < 6.0:
            flags.append("ULTRA_RAPID_PROPAGATION")
        return PathwayReport(
            narratives_mapped = len(self._reg.apm_graphs),
            ranked_by_speed   = ranked,
            top_down          = top_down,
            bottom_up         = bottom_up,
            flags             = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "PathwayAgent",
            "key":     self.KEY,
            "role":    "Map amplification propagation paths; classify top-down vs bottom-up",
            "methods": ["get_graph", "rank_by_speed", "top_down_narratives", "bottom_up_narratives"],
        }
