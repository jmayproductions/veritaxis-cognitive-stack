"""MWVPS — Scoring Engine + CMESEngine facade."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import MWVPSRegistry, VCLevel, MRLevel, CPSLevel, CPLevel


class MWVPSEngine:
    def __init__(self, registry: MWVPSRegistry) -> None:
        self.r = registry

    def rank_by_vc(self)  -> List[Tuple[str, float]]:
        return sorted(((m, r.vc)  for m, r in self.r.vc_records.items()),  key=lambda x: x[1], reverse=True)
    def rank_by_mr(self)  -> List[Tuple[str, float]]:
        return sorted(((m, r.mr)  for m, r in self.r.mr_records.items()),  key=lambda x: x[1], reverse=True)
    def rank_by_cps(self) -> List[Tuple[str, float]]:
        return sorted(((m, r.cps) for m, r in self.r.cps_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_cp(self)  -> List[Tuple[str, float]]:
        return sorted(((m, r.cp)  for m, r in self.r.cp_records.items()),  key=lambda x: x[1], reverse=True)

    def extreme_memes(self)    -> List[str]: return [r.meme_id for r in self.r.get_extreme_memes()]
    def viral_memes(self)      -> List[str]: return [r.meme_id for r in self.r.get_viral_memes()]
    def ubiquitous_memes(self) -> List[str]: return [r.meme_id for r in self.r.get_ubiquitous_memes()]
    def mainstream_memes(self) -> List[str]: return [r.meme_id for r in self.r.get_mainstream_memes()]

    def validate_all(self) -> Dict:
        return {
            "vc":  {"record_count": len(self.r.vc_records),  "extreme_count":    len(self.r.get_extreme_memes())},
            "mr":  {"record_count": len(self.r.mr_records),  "viral_count":      len(self.r.get_viral_memes())},
            "cps": {"record_count": len(self.r.cps_records), "ubiquitous_count": len(self.r.get_ubiquitous_memes())},
            "cp":  {"record_count": len(self.r.cp_records),  "mainstream_count": len(self.r.get_mainstream_memes())},
        }

    def mwvps_report(self) -> Dict:
        top_vc  = self.rank_by_vc()[:3]
        top_cps = self.rank_by_cps()[:3]
        top_cp  = self.rank_by_cp()[:3]
        return {
            "report_type": "MPVR",
            "full_name": "Memetic Propagation & Virality Report",
            "module": "mwvps",
            "meme_count": len(self.r.memes),
            "extreme_virality": self.extreme_memes(),
            "viral_mutation": self.viral_memes(),
            "ubiquitous_spread": self.ubiquitous_memes(),
            "top_by_vc":  [{"meme_id": m, "vc": v}   for m, v in top_vc],
            "top_by_cps": [{"meme_id": m, "cps": v}  for m, v in top_cps],
            "top_by_cp":  [{"meme_id": m, "cp": v}   for m, v in top_cp],
        }

    def veritaxis_entry(self) -> Dict:
        return {
            "module_id": "mwvps", "full_name": "Memetic Warfare & Viral Propagation System",
            "layer": "layer_2_intelligence", "stack_position": 8,
            "algorithms": 4, "agents": 3, "output": "MPVR",
            "integration": ["msis", "cmes"],
        }
