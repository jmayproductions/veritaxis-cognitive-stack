"""PFEME — Public facade."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import PFEMERegistry, NarrativeRecord, EIRecord, PSRecord, FBRecord, NarrativeType
from .data_loader import populate_pfeme_registry
from .scoring_engine import PFEMEEngine
from .agents import run_all_agents


class PFEMESystem:
    def __init__(self):
        self.registry = PFEMERegistry()
        self.engine: PFEMEEngine = None
        self._agent_results: List[Dict] = []

    @classmethod
    def load(cls) -> "PFEMESystem":
        s = cls()
        populate_pfeme_registry(s.registry)
        s.engine = PFEMEEngine(s.registry)
        s._agent_results = run_all_agents(s.registry)
        return s

    def narrative(self, nid: str) -> NarrativeRecord: return self.registry.narratives[nid]
    def ei(self, nid: str) -> EIRecord:  return self.registry.ei_records[nid]
    def ps(self, nid: str) -> PSRecord:  return self.registry.ps_records[nid]
    def fb(self, nid: str) -> FBRecord:  return self.registry.fb_records[nid]

    def rank_by_ei(self) -> List[Tuple[str, float]]: return self.engine.rank_by_ei()
    def rank_by_ps(self) -> List[Tuple[str, float]]: return self.engine.rank_by_ps()
    def rank_by_fb(self) -> List[Tuple[str, float]]: return self.engine.rank_by_fb()

    def extreme_intensity_narratives(self)    -> List[str]: return self.engine.extreme_intensity_narratives()
    def extreme_polarization_narratives(self) -> List[str]: return self.engine.extreme_polarization_narratives()
    def extreme_framing_narratives(self)      -> List[str]: return self.engine.extreme_framing_narratives()
    def narratives_by_type(self, t: NarrativeType) -> List[str]:
        return [n.narrative_id for n in self.registry.get_by_type(t)]

    def pfeme_report(self)    -> Dict: return self.engine.pfeme_report()
    def veritaxis_entry(self) -> Dict: return self.engine.veritaxis_entry()
    def agent_results(self)   -> List[Dict]: return self._agent_results
    def validate_all(self)    -> Dict: return self.engine.validate_all()


__all__ = ["PFEMESystem"]
