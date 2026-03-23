"""SIBND — Public facade."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import SIBNDRegistry, NetworkRecord, BPSRecord, CIRecord, NDRecord
from .data_loader import populate_sibnd_registry
from .scoring_engine import SIBNDEngine
from .agents import run_all_agents


class SIBNDSystem:
    def __init__(self):
        self.registry = SIBNDRegistry()
        self.engine: SIBNDEngine = None
        self._agent_results: List[Dict] = []

    @classmethod
    def load(cls) -> "SIBNDSystem":
        s = cls()
        populate_sibnd_registry(s.registry)
        s.engine = SIBNDEngine(s.registry)
        s._agent_results = run_all_agents(s.registry)
        return s

    def network(self, nid: str) -> NetworkRecord: return self.registry.networks[nid]
    def bps(self, nid: str)     -> BPSRecord:     return self.registry.bps_records[nid]
    def ci(self, nid: str)      -> CIRecord:      return self.registry.ci_records[nid]
    def nd(self, nid: str)      -> NDRecord:      return self.registry.nd_records[nid]

    def rank_by_bps(self) -> List[Tuple[str, float]]: return self.engine.rank_by_bps()
    def rank_by_ci(self)  -> List[Tuple[str, float]]: return self.engine.rank_by_ci()
    def rank_by_nd(self)  -> List[Tuple[str, float]]: return self.engine.rank_by_nd()

    def confirmed_bot_networks(self)      -> List[str]: return self.engine.confirmed_bot_networks()
    def highly_coordinated_networks(self) -> List[str]: return self.engine.highly_coordinated_networks()
    def highly_dense_networks(self)       -> List[str]: return self.engine.highly_dense_networks()

    def sibnd_report(self)    -> Dict: return self.engine.sibnd_report()
    def veritaxis_entry(self) -> Dict: return self.engine.veritaxis_entry()
    def agent_results(self)   -> List[Dict]: return self._agent_results
    def validate_all(self)    -> Dict: return self.engine.validate_all()


__all__ = ["SIBNDSystem"]
