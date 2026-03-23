"""ArchetypeAgent — classifies under-coverage archetypes; avoids intent assumptions."""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List

from layer_2_intelligence.bsews.scoring_engine import ArchetypeEngine
from layer_2_intelligence.bsews.models import BSEWSRegistry, UndercoverageArchetype


@dataclass
class ArchetypeReport:
    classified: List[str]
    archetype_map: Dict[str, str]
    distribution: Dict[str, int]
    flags: List[str] = field(default_factory=list)


class ArchetypeAgent:
    KEY = "archetype"

    def __init__(self, reg: BSEWSRegistry) -> None:
        self._engine = ArchetypeEngine(reg)
        self._reg    = reg

    def run(self) -> ArchetypeReport:
        classified: List[str] = []
        archetype_map: Dict[str, str] = {}
        for sid in list(self._reg.archetype_records):
            rec = self._engine.classify(sid)
            classified.append(sid)
            archetype_map[sid] = rec.archetype.value
        distribution = dict(Counter(archetype_map.values()))
        flags: List[str] = []
        risk_av = self._engine.by_archetype(UndercoverageArchetype.RISK_AVERSION)
        if len(risk_av) >= 2:
            flags.append("MULTIPLE_RISK_AVERSION_ARCHETYPES")
        return ArchetypeReport(
            classified    = classified,
            archetype_map = archetype_map,
            distribution  = distribution,
            flags         = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "ArchetypeAgent",
            "key":     self.KEY,
            "role":    "Classify under-coverage pattern (BSEWS-007); no intent assumed",
            "methods": ["classify", "by_archetype"],
            "archetypes": [a.value for a in UndercoverageArchetype],
        }
