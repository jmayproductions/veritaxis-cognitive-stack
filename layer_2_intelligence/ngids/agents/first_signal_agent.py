"""FirstSignalAgent — FSDE: detect first signals, rank by confidence."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple

from layer_2_intelligence.ngids.scoring_engine import FirstSignalEngine
from layer_2_intelligence.ngids.models import NGIDSRegistry


@dataclass
class FirstSignalReport:
    processed: int
    ranked: List[Tuple[str, float]]
    flags: List[str] = field(default_factory=list)


class FirstSignalAgent:
    KEY = "first_signal"

    def __init__(self, reg: NGIDSRegistry) -> None:
        self._engine = FirstSignalEngine(reg)
        self._reg    = reg

    def run(self) -> FirstSignalReport:
        ranked = self._engine.rank_by_confidence()
        flags: List[str] = []
        for nid, conf in ranked:
            if conf < 0.6:
                flags.append(f"{nid}:LOW_CONFIDENCE")
        return FirstSignalReport(
            processed = len(ranked),
            ranked    = ranked,
            flags     = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":    "FirstSignalAgent",
            "key":      self.KEY,
            "role":     "Detect earliest signal of narrative injection (FSDE)",
            "methods":  ["detect", "rank_by_confidence"],
        }
