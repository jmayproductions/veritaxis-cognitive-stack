"""AAPBS — Agents."""
from __future__ import annotations
from typing import Dict, List
from ..models import AAPBSRegistry, ABSLevel, RDILevel, PDSLevel


class AmplificationAgent:
    KEY = "amplification"
    def __init__(self, registry: AAPBSRegistry): self.r = registry
    def run(self) -> Dict:
        extreme = self.r.get_extreme_bias()
        ranked = sorted(self.r.abs_records.values(), key=lambda x: x.abs_score, reverse=True)
        return {"agent": self.KEY, "algorithm": "ABS", "record_count": len(self.r.abs_records),
                "extreme_bias_count": len(extreme), "extreme_platforms": [r.platform_id for r in extreme],
                "top": ranked[0].platform_id if ranked else None}


class DistortionAgent:
    KEY = "distortion"
    def __init__(self, registry: AAPBSRegistry): self.r = registry
    def run(self) -> Dict:
        severe = self.r.get_severe_distortion()
        return {"agent": self.KEY, "algorithm": "RDI", "record_count": len(self.r.rdi_records),
                "severe_count": len(severe), "severe_platforms": [r.platform_id for r in severe],
                "scores": {pid: r.rdi for pid, r in self.r.rdi_records.items()}}


class DependencyAgent:
    KEY = "dependency"
    def __init__(self, registry: AAPBSRegistry): self.r = registry
    def run(self) -> Dict:
        critical = self.r.get_critical_dependency()
        return {"agent": self.KEY, "algorithm": "PDS", "record_count": len(self.r.pds_records),
                "critical_count": len(critical), "critical_platforms": [r.platform_id for r in critical]}


_AGENT_CLASSES = [AmplificationAgent, DistortionAgent, DependencyAgent]


def build_agents(registry: AAPBSRegistry) -> Dict:
    return {cls.KEY: cls(registry) for cls in _AGENT_CLASSES}


def run_all_agents(registry: AAPBSRegistry) -> List[Dict]:
    return [a.run() for a in build_agents(registry).values()]
