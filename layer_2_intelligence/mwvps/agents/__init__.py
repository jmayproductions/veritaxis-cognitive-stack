"""MWVPS — All agents in one file."""
from __future__ import annotations
from typing import Dict, List
from ..models import MWVPSRegistry, VCLevel, MRLevel, CPSLevel, CPLevel


class ViralityAgent:
    KEY = "virality"
    def __init__(self, registry: MWVPSRegistry): self.r = registry
    def run(self) -> Dict:
        ranked = sorted(self.r.vc_records.values(), key=lambda x: x.vc, reverse=True)
        extreme = [r for r in self.r.vc_records.values() if r.vc_level == VCLevel.EXTREME]
        return {"agent": self.KEY, "algorithm": "VC", "record_count": len(self.r.vc_records),
                "extreme_count": len(extreme), "extreme_memes": [r.meme_id for r in extreme],
                "top": ranked[0].meme_id if ranked else None,
                "ranked": [{"meme_id": r.meme_id, "vc": r.vc} for r in ranked]}


class SpreadAgent:
    KEY = "spread"
    def __init__(self, registry: MWVPSRegistry): self.r = registry
    def run(self) -> Dict:
        viral_mr  = [r for r in self.r.mr_records.values()  if r.mr_level  == MRLevel.VIRAL]
        ubiq_cps  = [r for r in self.r.cps_records.values() if r.cps_level == CPSLevel.UBIQUITOUS]
        return {"agent": self.KEY, "algorithms": ["MR", "CPS"],
                "mr_record_count": len(self.r.mr_records), "viral_mutation_count": len(viral_mr),
                "viral_memes": [r.meme_id for r in viral_mr],
                "cps_record_count": len(self.r.cps_records), "ubiquitous_count": len(ubiq_cps),
                "ubiquitous_memes": [r.meme_id for r in ubiq_cps]}


class PenetrationAgent:
    KEY = "penetration"
    def __init__(self, registry: MWVPSRegistry): self.r = registry
    def run(self) -> Dict:
        mainstream = [r for r in self.r.cp_records.values() if r.cp_level == CPLevel.MAINSTREAM]
        dominant   = [r for r in self.r.cp_records.values() if r.cp_level == CPLevel.DOMINANT]
        return {"agent": self.KEY, "algorithm": "CP", "record_count": len(self.r.cp_records),
                "mainstream_count": len(mainstream), "dominant_count": len(dominant),
                "mainstream_memes": [r.meme_id for r in mainstream]}


_AGENT_CLASSES = [ViralityAgent, SpreadAgent, PenetrationAgent]


def build_agents(registry: MWVPSRegistry) -> Dict:
    return {cls.KEY: cls(registry) for cls in _AGENT_CLASSES}


def run_all_agents(registry: MWVPSRegistry) -> List[Dict]:
    return [a.run() for a in build_agents(registry).values()]
