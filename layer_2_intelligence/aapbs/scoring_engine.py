"""AAPBS — Scoring Engine."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import AAPBSRegistry, ABSLevel, RDILevel, PDSLevel


class AAPBSEngine:
    def __init__(self, registry: AAPBSRegistry) -> None:
        self.r = registry

    def rank_by_abs(self) -> List[Tuple[str, float]]:
        return sorted(((p, r.abs_score) for p, r in self.r.abs_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_rdi(self) -> List[Tuple[str, float]]:
        return sorted(((p, r.rdi) for p, r in self.r.rdi_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_pds(self) -> List[Tuple[str, float]]:
        return sorted(((p, r.pds) for p, r in self.r.pds_records.items()), key=lambda x: x[1], reverse=True)

    def extreme_bias_platforms(self)    -> List[str]: return [r.platform_id for r in self.r.get_extreme_bias()]
    def severe_distortion_platforms(self) -> List[str]: return [r.platform_id for r in self.r.get_severe_distortion()]
    def critical_dependency_platforms(self) -> List[str]: return [r.platform_id for r in self.r.get_critical_dependency()]

    def validate_all(self) -> Dict:
        return {
            "abs": {"record_count": len(self.r.abs_records), "extreme_count": len(self.r.get_extreme_bias())},
            "rdi": {"record_count": len(self.r.rdi_records), "severe_count": len(self.r.get_severe_distortion())},
            "pds": {"record_count": len(self.r.pds_records), "critical_count": len(self.r.get_critical_dependency())},
        }

    def aapbs_report(self) -> Dict:
        return {
            "report_type": "PABAR",
            "full_name": "Platform Algorithmic Bias Assessment Report",
            "module": "aapbs",
            "platform_count": len(self.r.platforms),
            "extreme_bias": self.extreme_bias_platforms(),
            "severe_distortion": self.severe_distortion_platforms(),
            "critical_dependency": self.critical_dependency_platforms(),
            "top_by_abs": [{"platform_id": p, "abs": v} for p, v in self.rank_by_abs()[:3]],
            "top_by_pds": [{"platform_id": p, "pds": v} for p, v in self.rank_by_pds()[:3]],
        }

    def veritaxis_entry(self) -> Dict:
        return {
            "module_id": "aapbs", "full_name": "Algorithmic Amplification & Platform Bias System",
            "layer": "layer_2_intelligence", "stack_position": 9,
            "algorithms": 3, "agents": 3, "output": "PABAR",
            "integration": ["msis", "ipmsis"],
        }
