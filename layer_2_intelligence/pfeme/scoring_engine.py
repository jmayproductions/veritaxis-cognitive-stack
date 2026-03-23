"""PFEME — Scoring Engine."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import PFEMERegistry, EILevel, PSLevel, FBLevel


class PFEMEEngine:
    def __init__(self, registry: PFEMERegistry) -> None:
        self.r = registry

    def rank_by_ei(self) -> List[Tuple[str, float]]:
        return sorted(((n, r.ei) for n, r in self.r.ei_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_ps(self) -> List[Tuple[str, float]]:
        return sorted(((n, r.ps) for n, r in self.r.ps_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_fb(self) -> List[Tuple[str, float]]:
        return sorted(((n, r.fb) for n, r in self.r.fb_records.items()), key=lambda x: x[1], reverse=True)

    def extreme_intensity_narratives(self) -> List[str]: return [r.narrative_id for r in self.r.get_extreme_ei()]
    def extreme_polarization_narratives(self) -> List[str]: return [r.narrative_id for r in self.r.get_extreme_ps()]
    def extreme_framing_narratives(self) -> List[str]: return [r.narrative_id for r in self.r.get_extreme_fb()]

    def validate_all(self) -> Dict:
        return {
            "ei": {"record_count": len(self.r.ei_records), "extreme_count": len(self.r.get_extreme_ei())},
            "ps": {"record_count": len(self.r.ps_records), "extreme_count": len(self.r.get_extreme_ps())},
            "fb": {"record_count": len(self.r.fb_records), "extreme_count": len(self.r.get_extreme_fb())},
        }

    def pfeme_report(self) -> Dict:
        return {
            "report_type": "EFAR",
            "full_name": "Emotional Framing Analysis Report",
            "module": "pfeme",
            "narrative_count": len(self.r.narratives),
            "extreme_intensity": self.extreme_intensity_narratives(),
            "extreme_polarization": self.extreme_polarization_narratives(),
            "extreme_framing": self.extreme_framing_narratives(),
            "top_by_ei": [{"narrative_id": n, "ei": v} for n, v in self.rank_by_ei()[:3]],
            "top_by_ps": [{"narrative_id": n, "ps": v} for n, v in self.rank_by_ps()[:3]],
        }

    def veritaxis_entry(self) -> Dict:
        return {
            "module_id": "pfeme", "full_name": "Psychological Framing & Emotional Manipulation Engine",
            "layer": "layer_2_intelligence", "stack_position": 11,
            "algorithms": 3, "agents": 3, "output": "EFAR",
            "integration": ["msis", "ipmsis"],
        }
