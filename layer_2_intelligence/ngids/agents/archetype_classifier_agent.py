"""ArchetypeClassifierAgent — classify injection archetype using APM + NAC + NIS."""
from __future__ import annotations
from dataclasses import dataclass, field
from collections import Counter
from typing import Dict, List

from layer_2_intelligence.ngids.scoring_engine import ArchetypeEngine
from layer_2_intelligence.ngids.models import NGIDSRegistry, InjectionArchetype


@dataclass
class ArchetypeReport:
    classified: List[str]
    archetype_map: Dict[str, str]
    distribution: Dict[str, int]
    flags: List[str] = field(default_factory=list)


class ArchetypeClassifierAgent:
    KEY = "archetype_classifier"

    def __init__(self, reg: NGIDSRegistry) -> None:
        self._engine = ArchetypeEngine(reg)
        self._reg    = reg

    def run(self) -> ArchetypeReport:
        classified: List[str] = []
        archetype_map: Dict[str, str] = {}
        for nid in list(self._reg.archetype_records):
            rec = self._engine.classify(nid)
            classified.append(nid)
            archetype_map[nid] = rec.archetype.value
        distribution = dict(Counter(archetype_map.values()))
        flags: List[str] = []
        shock_drops = self._engine.by_archetype(InjectionArchetype.SHOCK_DROP)
        if shock_drops:
            flags.append(f"SHOCK_DROP_DETECTED:{','.join(shock_drops)}")
        stealth = self._engine.by_archetype(InjectionArchetype.STEALTH_SEEDING)
        if stealth:
            flags.append(f"STEALTH_SEEDING_DETECTED:{','.join(stealth)}")
        return ArchetypeReport(
            classified    = classified,
            archetype_map = archetype_map,
            distribution  = distribution,
            flags         = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "ArchetypeClassifierAgent",
            "key":     self.KEY,
            "role":    "Classify narrative injection archetype from APM direction + NAC + NIS",
            "methods": ["classify", "by_archetype"],
        }
