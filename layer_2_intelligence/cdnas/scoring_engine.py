"""CDNAS — Scoring Engine."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import CDNASRegistry


class CDNASEngine:
    def __init__(self, registry: CDNASRegistry) -> None:
        self.r = registry

    def rank_by_ar(self)   -> List[Tuple[str, float]]:
        return sorted(((p, r.ar)   for p, r in self.r.ar_records.items()),   key=lambda x: x[1], reverse=True)
    def rank_by_ccts(self) -> List[Tuple[str, float]]:
        return sorted(((p, r.ccts) for p, r in self.r.ccts_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_li(self)   -> List[Tuple[str, float]]:
        return sorted(((p, r.li)   for p, r in self.r.li_records.items()),   key=lambda x: x[1], reverse=True)

    def rapid_adoption_pairs(self)    -> List[str]: return [r.pair_id for r in self.r.get_rapid_adoption()]
    def seamless_transfer_pairs(self) -> List[str]: return [r.pair_id for r in self.r.get_seamless_transfer()]
    def deep_localization_pairs(self) -> List[str]: return [r.pair_id for r in self.r.get_deep_localization()]

    def validate_all(self) -> Dict:
        return {
            "ar":   {"record_count": len(self.r.ar_records),   "rapid_count":    len(self.r.get_rapid_adoption())},
            "ccts": {"record_count": len(self.r.ccts_records), "seamless_count": len(self.r.get_seamless_transfer())},
            "li":   {"record_count": len(self.r.li_records),   "deep_count":     len(self.r.get_deep_localization())},
        }

    def cdnas_report(self) -> Dict:
        return {
            "report_type": "CDAR",
            "full_name": "Cultural Diffusion Analysis Report",
            "module": "cdnas",
            "pair_count": len(self.r.pairs),
            "rapid_adoption": self.rapid_adoption_pairs(),
            "seamless_transfer": self.seamless_transfer_pairs(),
            "deep_localization": self.deep_localization_pairs(),
            "top_by_ar":   [{"pair_id": p, "ar":   v} for p, v in self.rank_by_ar()[:3]],
            "top_by_ccts": [{"pair_id": p, "ccts": v} for p, v in self.rank_by_ccts()[:3]],
        }

    def veritaxis_entry(self) -> Dict:
        return {
            "module_id": "cdnas", "full_name": "Cultural Diffusion & Narrative Adoption System",
            "layer": "layer_2_intelligence", "stack_position": 12,
            "algorithms": 3, "agents": 3, "output": "CDAR",
            "integration": ["cmes", "ngids"],
        }
