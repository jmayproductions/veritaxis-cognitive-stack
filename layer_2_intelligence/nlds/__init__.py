"""NLDS — Public facade."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import NLDSRegistry, NarrativeRecord, HLRecord, DRRecord, RPRecord, LifecycleStage
from .data_loader import populate_nlds_registry
from .scoring_engine import NLDSEngine
from .agents import run_all_agents


class NLDSSystem:
    def __init__(self):
        self.registry = NLDSRegistry()
        self.engine: NLDSEngine = None
        self._agent_results: List[Dict] = []

    @classmethod
    def load(cls) -> "NLDSSystem":
        s = cls()
        populate_nlds_registry(s.registry)
        s.engine = NLDSEngine(s.registry)
        s._agent_results = run_all_agents(s.registry)
        return s

    def narrative(self, nid: str) -> NarrativeRecord: return self.registry.narratives[nid]
    def hl(self, nid: str) -> HLRecord:  return self.registry.hl_records[nid]
    def dr(self, nid: str) -> DRRecord:  return self.registry.dr_records[nid]
    def rp(self, nid: str) -> RPRecord:  return self.registry.rp_records[nid]

    def rank_by_hl(self) -> List[Tuple[str, float]]: return self.engine.rank_by_hl()
    def rank_by_dr(self) -> List[Tuple[str, float]]: return self.engine.rank_by_dr()
    def rank_by_rp(self) -> List[Tuple[str, float]]: return self.engine.rank_by_rp()

    def persistent_narratives(self)    -> List[str]: return self.engine.persistent_narratives()
    def rapid_decay_narratives(self)   -> List[str]: return self.engine.rapid_decay_narratives()
    def very_high_rp_narratives(self)  -> List[str]: return self.engine.very_high_rp_narratives()
    def narratives_by_stage(self, stage: LifecycleStage) -> List[str]:
        return [n.narrative_id for n in self.registry.get_by_stage(stage)]

    def nlds_report(self)     -> Dict: return self.engine.nlds_report()
    def veritaxis_entry(self) -> Dict: return self.engine.veritaxis_entry()
    def agent_results(self)   -> List[Dict]: return self._agent_results
    def validate_all(self)    -> Dict: return self.engine.validate_all()
    def stage_counts(self)    -> Dict: return self.engine.stage_counts()


__all__ = ["NLDSSystem"]
