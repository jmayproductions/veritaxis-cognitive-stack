"""NLDS Scoring Engine."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import NLDSRegistry, LifecycleStage


class NLDSEngine:
    def __init__(self, registry: NLDSRegistry) -> None:
        self.r = registry

    def rank_by_hl(self) -> List[Tuple[str, float]]:
        return sorted(((n, r.hl) for n, r in self.r.hl_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_dr(self) -> List[Tuple[str, float]]:
        return sorted(((n, r.dr) for n, r in self.r.dr_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_rp(self) -> List[Tuple[str, float]]:
        return sorted(((n, r.rp) for n, r in self.r.rp_records.items()), key=lambda x: x[1], reverse=True)

    def persistent_narratives(self)   -> List[str]: return [r.narrative_id for r in self.r.get_persistent()]
    def rapid_decay_narratives(self)  -> List[str]: return [r.narrative_id for r in self.r.get_rapid_decay()]
    def very_high_rp_narratives(self) -> List[str]: return [r.narrative_id for r in self.r.get_very_high_rp()]

    def stage_counts(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for stage in LifecycleStage:
            counts[stage.value] = len(self.r.get_by_stage(stage))
        return counts

    def validate_all(self) -> Dict:
        return {
            "hl": {"record_count": len(self.r.hl_records), "persistent_count": len(self.r.get_persistent())},
            "dr": {"record_count": len(self.r.dr_records), "rapid_decay_count": len(self.r.get_rapid_decay())},
            "rp": {"record_count": len(self.r.rp_records), "very_high_count": len(self.r.get_very_high_rp())},
        }

    def nlds_report(self) -> Dict:
        return {
            "report_type": "NLDR",
            "full_name": "Narrative Lifecycle & Decay Report",
            "module": "nlds",
            "narrative_count": len(self.r.narratives),
            "persistent_narratives": self.persistent_narratives(),
            "rapid_decay_narratives": self.rapid_decay_narratives(),
            "very_high_rp_narratives": self.very_high_rp_narratives(),
            "stage_counts": self.stage_counts(),
            "top_by_hl": [{"narrative_id": n, "hl": v} for n, v in self.rank_by_hl()[:3]],
            "top_by_rp": [{"narrative_id": n, "rp": v} for n, v in self.rank_by_rp()[:3]],
        }

    def veritaxis_entry(self) -> Dict:
        return {
            "module_id": "nlds", "full_name": "Narrative Lifecycle & Decay System",
            "layer": "layer_2_intelligence", "stack_position": 13,
            "algorithms": 3, "agents": 3, "output": "NLDR",
            "integration": ["ngids", "cmes"],
        }
