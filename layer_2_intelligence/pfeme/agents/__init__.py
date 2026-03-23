"""PFEME — Agents."""
from __future__ import annotations
from typing import Dict, List
from ..models import PFEMERegistry, EILevel, PSLevel, FBLevel, NarrativeType


class EmotionAgent:
    KEY = "emotion"
    def __init__(self, registry: PFEMERegistry): self.r = registry
    def run(self) -> Dict:
        extreme = self.r.get_extreme_ei()
        ranked  = sorted(self.r.ei_records.values(), key=lambda x: x.ei, reverse=True)
        return {"agent": self.KEY, "algorithm": "EI", "record_count": len(self.r.ei_records),
                "extreme_count": len(extreme), "extreme_narratives": [r.narrative_id for r in extreme],
                "top": ranked[0].narrative_id if ranked else None,
                "scores": {nid: r.ei for nid, r in self.r.ei_records.items()}}


class PolarizationAgent:
    KEY = "polarization"
    def __init__(self, registry: PFEMERegistry): self.r = registry
    def run(self) -> Dict:
        extreme = self.r.get_extreme_ps()
        low_ps  = [r for r in self.r.ps_records.values() if r.ps_level == PSLevel.LOW]
        return {"agent": self.KEY, "algorithm": "PS", "record_count": len(self.r.ps_records),
                "extreme_count": len(extreme), "low_polarization_count": len(low_ps),
                "extreme_narratives": [r.narrative_id for r in extreme]}


class FramingAgent:
    KEY = "framing"
    def __init__(self, registry: PFEMERegistry): self.r = registry
    def run(self) -> Dict:
        extreme = self.r.get_extreme_fb()
        high_fb = [r for r in self.r.fb_records.values() if r.fb_level in (FBLevel.HIGH, FBLevel.EXTREME)]
        return {"agent": self.KEY, "algorithm": "FB", "record_count": len(self.r.fb_records),
                "extreme_count": len(extreme), "high_or_extreme_count": len(high_fb),
                "extreme_narratives": [r.narrative_id for r in extreme]}


_AGENT_CLASSES = [EmotionAgent, PolarizationAgent, FramingAgent]


def build_agents(registry: PFEMERegistry) -> Dict:
    return {cls.KEY: cls(registry) for cls in _AGENT_CLASSES}


def run_all_agents(registry: PFEMERegistry) -> List[Dict]:
    return [a.run() for a in build_agents(registry).values()]
