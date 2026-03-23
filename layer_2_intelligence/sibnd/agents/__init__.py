"""SIBND — Agents."""
from __future__ import annotations
from typing import Dict, List
from ..models import SIBNDRegistry, BPSLevel, CILevel, NDLevel


class BotDetectionAgent:
    KEY = "bot_detection"
    def __init__(self, registry: SIBNDRegistry): self.r = registry
    def run(self) -> Dict:
        confirmed = self.r.get_confirmed_bots()
        high_plus = self.r.get_high_bot_or_above()
        return {"agent": self.KEY, "algorithm": "BPS", "record_count": len(self.r.bps_records),
                "confirmed_count": len(confirmed), "high_or_above_count": len(high_plus),
                "confirmed_networks": [r.network_id for r in confirmed],
                "scores": {nid: r.bps for nid, r in self.r.bps_records.items()}}


class CoordinationAgent:
    KEY = "coordination"
    def __init__(self, registry: SIBNDRegistry): self.r = registry
    def run(self) -> Dict:
        hc = self.r.get_highly_coordinated()
        return {"agent": self.KEY, "algorithm": "CI", "record_count": len(self.r.ci_records),
                "highly_coordinated_count": len(hc),
                "highly_coordinated": [r.network_id for r in hc],
                "scores": {nid: r.ci for nid, r in self.r.ci_records.items()}}


class NetworkDensityAgent:
    KEY = "network_density"
    def __init__(self, registry: SIBNDRegistry): self.r = registry
    def run(self) -> Dict:
        hd = self.r.get_highly_dense()
        return {"agent": self.KEY, "algorithm": "ND", "record_count": len(self.r.nd_records),
                "highly_dense_count": len(hd),
                "highly_dense": [r.network_id for r in hd],
                "state_sponsored_count": len(self.r.get_state_sponsored())}


_AGENT_CLASSES = [BotDetectionAgent, CoordinationAgent, NetworkDensityAgent]


def build_agents(registry: SIBNDRegistry) -> Dict:
    return {cls.KEY: cls(registry) for cls in _AGENT_CLASSES}


def run_all_agents(registry: SIBNDRegistry) -> List[Dict]:
    return [a.run() for a in build_agents(registry).values()]
