"""CDNAS — Public facade."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import CDNASRegistry, NarrativeCultureRecord, ARRecord, CCTSRecord, LIRecord, CultureRegion
from .data_loader import populate_cdnas_registry
from .scoring_engine import CDNASEngine
from .agents import run_all_agents


class CDNASSystem:
    def __init__(self):
        self.registry = CDNASRegistry()
        self.engine: CDNASEngine = None
        self._agent_results: List[Dict] = []

    @classmethod
    def load(cls) -> "CDNASSystem":
        s = cls()
        populate_cdnas_registry(s.registry)
        s.engine = CDNASEngine(s.registry)
        s._agent_results = run_all_agents(s.registry)
        return s

    def pair(self, pid: str) -> NarrativeCultureRecord: return self.registry.pairs[pid]
    def ar(self, pid: str)   -> ARRecord:   return self.registry.ar_records[pid]
    def ccts(self, pid: str) -> CCTSRecord: return self.registry.ccts_records[pid]
    def li(self, pid: str)   -> LIRecord:   return self.registry.li_records[pid]

    def rank_by_ar(self)   -> List[Tuple[str, float]]: return self.engine.rank_by_ar()
    def rank_by_ccts(self) -> List[Tuple[str, float]]: return self.engine.rank_by_ccts()
    def rank_by_li(self)   -> List[Tuple[str, float]]: return self.engine.rank_by_li()

    def rapid_adoption_pairs(self)    -> List[str]: return self.engine.rapid_adoption_pairs()
    def seamless_transfer_pairs(self) -> List[str]: return self.engine.seamless_transfer_pairs()
    def deep_localization_pairs(self) -> List[str]: return self.engine.deep_localization_pairs()
    def pairs_by_region(self, region: CultureRegion) -> List[str]:
        return [p.pair_id for p in self.registry.get_by_region(region)]

    def cdnas_report(self)    -> Dict: return self.engine.cdnas_report()
    def veritaxis_entry(self) -> Dict: return self.engine.veritaxis_entry()
    def agent_results(self)   -> List[Dict]: return self._agent_results
    def validate_all(self)    -> Dict: return self.engine.validate_all()


__all__ = ["CDNASSystem"]
