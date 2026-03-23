"""
CMES — Concurrent Media Event System
Public facade: CMESSystem
"""
from __future__ import annotations
from typing import Dict, List, Optional, Tuple

from .models import (
    CMESRegistry, NarrativeRecord, AAIRecord, NCSRecord,
    DPSRecord, ASIRecord, NPSRecord, NVGRecord,
    NarrativeRole, ConcurrentArchetype,
)
from .data_loader import populate_cmes_registry
from .scoring_engine import CMESEngine
from .agents import run_all_agents


class CMESSystem:
    def __init__(self) -> None:
        self.registry = CMESRegistry()
        self.engine: Optional[CMESEngine] = None
        self._agent_results: List[Dict] = []

    @classmethod
    def load(cls) -> "CMESSystem":
        system = cls()
        populate_cmes_registry(system.registry)
        system.engine = CMESEngine(system.registry)
        system._agent_results = run_all_agents(system.registry)
        return system

    # ── Record accessors ─────────────────────────────────────────────────────

    def narrative(self, narrative_id: str) -> NarrativeRecord:
        return self.registry.narratives[narrative_id]

    def aai(self, narrative_id: str) -> AAIRecord:
        return self.registry.aai_records[narrative_id]

    def ncs(self, pair_id: str) -> NCSRecord:
        return self.registry.ncs_records[pair_id]

    def dps(self, pair_id: str) -> DPSRecord:
        return self.registry.dps_records[pair_id]

    def asi(self, window_id: str) -> ASIRecord:
        return self.registry.asi_records[window_id]

    def nps(self, narrative_id: str) -> NPSRecord:
        return self.registry.nps_records[narrative_id]

    def nvg(self, narrative_id: str) -> NVGRecord:
        return self.registry.nvg_records[narrative_id]

    # ── Rankings ─────────────────────────────────────────────────────────────

    def rank_by_nps(self) -> List[Tuple[str, float]]:
        return self.engine.rank_by_nps()

    def rank_by_nvg(self) -> List[Tuple[str, float]]:
        return self.engine.rank_by_nvg()

    def rank_by_aai(self) -> List[Tuple[str, float]]:
        return self.engine.rank_by_aai()

    # ── Filters ──────────────────────────────────────────────────────────────

    def underexposed_narratives(self) -> List[str]:
        return self.engine.underexposed_narratives()

    def overexposed_narratives(self) -> List[str]:
        return self.engine.overexposed_narratives()

    def high_distraction_pairs(self) -> List[str]:
        return self.engine.high_distraction_pairs()

    def direct_collision_pairs(self) -> List[str]:
        return self.engine.direct_collision_pairs()

    def narratives_by_role(self, role: NarrativeRole) -> List[str]:
        return self.engine.narratives_by_role(role)

    def narratives_by_archetype(self, archetype: ConcurrentArchetype) -> List[str]:
        return self.engine.narratives_by_archetype(archetype)

    # ── Output ───────────────────────────────────────────────────────────────

    def cnir(self) -> Dict:
        return self.engine.cnir()

    def veritaxis_entry(self) -> Dict:
        return self.engine.veritaxis_entry()

    def agent_results(self) -> List[Dict]:
        return self._agent_results

    def validate_all(self) -> Dict:
        return self.engine.validate_all()


__all__ = ["CMESSystem"]
