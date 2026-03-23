"""AAPBS — Public facade."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import AAPBSRegistry, PlatformRecord, ABSRecord, RDIRecord, PDSRecord, PlatformType
from .data_loader import populate_aapbs_registry
from .scoring_engine import AAPBSEngine
from .agents import run_all_agents


class AAPBSSystem:
    def __init__(self):
        self.registry = AAPBSRegistry()
        self.engine: AAPBSEngine = None
        self._agent_results: List[Dict] = []

    @classmethod
    def load(cls) -> "AAPBSSystem":
        s = cls()
        populate_aapbs_registry(s.registry)
        s.engine = AAPBSEngine(s.registry)
        s._agent_results = run_all_agents(s.registry)
        return s

    def platform(self, pid: str) -> PlatformRecord: return self.registry.platforms[pid]
    def abs(self, pid: str)      -> ABSRecord:       return self.registry.abs_records[pid]
    def rdi(self, pid: str)      -> RDIRecord:       return self.registry.rdi_records[pid]
    def pds(self, pid: str)      -> PDSRecord:       return self.registry.pds_records[pid]

    def rank_by_abs(self) -> List[Tuple[str, float]]: return self.engine.rank_by_abs()
    def rank_by_rdi(self) -> List[Tuple[str, float]]: return self.engine.rank_by_rdi()
    def rank_by_pds(self) -> List[Tuple[str, float]]: return self.engine.rank_by_pds()

    def extreme_bias_platforms(self)       -> List[str]: return self.engine.extreme_bias_platforms()
    def severe_distortion_platforms(self)  -> List[str]: return self.engine.severe_distortion_platforms()
    def critical_dependency_platforms(self) -> List[str]: return self.engine.critical_dependency_platforms()

    def aapbs_report(self)   -> Dict: return self.engine.aapbs_report()
    def veritaxis_entry(self) -> Dict: return self.engine.veritaxis_entry()
    def agent_results(self)   -> List[Dict]: return self._agent_results
    def validate_all(self)    -> Dict: return self.engine.validate_all()


__all__ = ["AAPBSSystem"]
