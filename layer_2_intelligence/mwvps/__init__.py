"""MWVPS — Public facade."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import MWVPSRegistry, MemeRecord, VCRecord, MRRecord, CPSRecord, CPRecord, MemeType
from .data_loader import populate_mwvps_registry
from .scoring_engine import MWVPSEngine
from .agents import run_all_agents


class MWVPSSystem:
    def __init__(self):
        self.registry = MWVPSRegistry()
        self.engine: MWVPSEngine = None
        self._agent_results: List[Dict] = []

    @classmethod
    def load(cls) -> "MWVPSSystem":
        s = cls()
        populate_mwvps_registry(s.registry)
        s.engine = MWVPSEngine(s.registry)
        s._agent_results = run_all_agents(s.registry)
        return s

    def meme(self, meme_id: str) -> MemeRecord:    return self.registry.memes[meme_id]
    def vc(self, meme_id: str)   -> VCRecord:      return self.registry.vc_records[meme_id]
    def mr(self, meme_id: str)   -> MRRecord:      return self.registry.mr_records[meme_id]
    def cps(self, meme_id: str)  -> CPSRecord:     return self.registry.cps_records[meme_id]
    def cp(self, meme_id: str)   -> CPRecord:      return self.registry.cp_records[meme_id]

    def rank_by_vc(self)   -> List[Tuple[str, float]]: return self.engine.rank_by_vc()
    def rank_by_mr(self)   -> List[Tuple[str, float]]: return self.engine.rank_by_mr()
    def rank_by_cps(self)  -> List[Tuple[str, float]]: return self.engine.rank_by_cps()
    def rank_by_cp(self)   -> List[Tuple[str, float]]: return self.engine.rank_by_cp()

    def extreme_memes(self)    -> List[str]: return self.engine.extreme_memes()
    def viral_memes(self)      -> List[str]: return self.engine.viral_memes()
    def ubiquitous_memes(self) -> List[str]: return self.engine.ubiquitous_memes()
    def mainstream_memes(self) -> List[str]: return self.engine.mainstream_memes()

    def memes_by_type(self, t: MemeType) -> List[str]:
        return [m.meme_id for m in self.registry.get_by_type(t)]

    def mwvps_report(self)  -> Dict: return self.engine.mwvps_report()
    def veritaxis_entry(self) -> Dict: return self.engine.veritaxis_entry()
    def agent_results(self)  -> List[Dict]: return self._agent_results
    def validate_all(self)   -> Dict: return self.engine.validate_all()


__all__ = ["MWVPSSystem"]
