"""CDNAS — Agents."""
from __future__ import annotations
from typing import Dict, List
from ..models import CDNASRegistry, ARLevel, CCTSLevel, LILevel


class AdoptionAgent:
    KEY = "adoption"
    def __init__(self, registry: CDNASRegistry): self.r = registry
    def run(self) -> Dict:
        rapid = self.r.get_rapid_adoption()
        ranked = sorted(self.r.ar_records.values(), key=lambda x: x.ar, reverse=True)
        return {"agent": self.KEY, "algorithm": "AR", "record_count": len(self.r.ar_records),
                "rapid_count": len(rapid), "rapid_pairs": [r.pair_id for r in rapid],
                "top": ranked[0].pair_id if ranked else None,
                "scores": {pid: r.ar for pid, r in self.r.ar_records.items()}}


class TransferAgent:
    KEY = "transfer"
    def __init__(self, registry: CDNASRegistry): self.r = registry
    def run(self) -> Dict:
        seamless = self.r.get_seamless_transfer()
        high_plus = [r for r in self.r.ccts_records.values() if r.ccts_level in (CCTSLevel.HIGH, CCTSLevel.SEAMLESS)]
        return {"agent": self.KEY, "algorithm": "CCTS", "record_count": len(self.r.ccts_records),
                "seamless_count": len(seamless), "high_or_seamless_count": len(high_plus),
                "seamless_pairs": [r.pair_id for r in seamless]}


class LocalizationAgent:
    KEY = "localization"
    def __init__(self, registry: CDNASRegistry): self.r = registry
    def run(self) -> Dict:
        deep = self.r.get_deep_localization()
        return {"agent": self.KEY, "algorithm": "LI", "record_count": len(self.r.li_records),
                "deep_count": len(deep), "deep_pairs": [r.pair_id for r in deep],
                "scores": {pid: r.li for pid, r in self.r.li_records.items()}}


_AGENT_CLASSES = [AdoptionAgent, TransferAgent, LocalizationAgent]


def build_agents(registry: CDNASRegistry) -> Dict:
    return {cls.KEY: cls(registry) for cls in _AGENT_CLASSES}


def run_all_agents(registry: CDNASRegistry) -> List[Dict]:
    return [a.run() for a in build_agents(registry).values()]
