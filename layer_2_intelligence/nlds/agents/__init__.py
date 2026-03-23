"""NLDS — Agents."""
from __future__ import annotations
from typing import Dict, List
from ..models import NLDSRegistry, HLLevel, DRLevel, RPLevel, LifecycleStage


class LifecycleAgent:
    KEY = "lifecycle"
    def __init__(self, registry: NLDSRegistry): self.r = registry
    def run(self) -> Dict:
        persistent = self.r.get_persistent()
        ranked = sorted(self.r.hl_records.values(), key=lambda x: x.hl, reverse=True)
        stage_counts = {s.value: len(self.r.get_by_stage(s)) for s in LifecycleStage}
        return {"agent": self.KEY, "algorithm": "HL", "record_count": len(self.r.hl_records),
                "persistent_count": len(persistent), "persistent_narratives": [r.narrative_id for r in persistent],
                "top": ranked[0].narrative_id if ranked else None,
                "stage_distribution": stage_counts}


class DecayAgent:
    KEY = "decay"
    def __init__(self, registry: NLDSRegistry): self.r = registry
    def run(self) -> Dict:
        rapid = self.r.get_rapid_decay()
        fast_plus = [r for r in self.r.dr_records.values() if r.dr_level in (DRLevel.FAST, DRLevel.RAPID_DECAY)]
        slow = [r for r in self.r.dr_records.values() if r.dr_level == DRLevel.SLOW]
        return {"agent": self.KEY, "algorithm": "DR", "record_count": len(self.r.dr_records),
                "rapid_decay_count": len(rapid), "fast_or_rapid_count": len(fast_plus),
                "slow_count": len(slow),
                "fast_decaying": [r.narrative_id for r in fast_plus]}


class ReactivationAgent:
    KEY = "reactivation"
    def __init__(self, registry: NLDSRegistry): self.r = registry
    def run(self) -> Dict:
        very_high = self.r.get_very_high_rp()
        high_plus = [r for r in self.r.rp_records.values() if r.rp_level in (RPLevel.HIGH, RPLevel.VERY_HIGH)]
        return {"agent": self.KEY, "algorithm": "RP", "record_count": len(self.r.rp_records),
                "very_high_count": len(very_high), "high_or_very_high_count": len(high_plus),
                "very_high_narratives": [r.narrative_id for r in very_high]}


_AGENT_CLASSES = [LifecycleAgent, DecayAgent, ReactivationAgent]


def build_agents(registry: NLDSRegistry) -> Dict:
    return {cls.KEY: cls(registry) for cls in _AGENT_CLASSES}


def run_all_agents(registry: NLDSRegistry) -> List[Dict]:
    return [a.run() for a in build_agents(registry).values()]
