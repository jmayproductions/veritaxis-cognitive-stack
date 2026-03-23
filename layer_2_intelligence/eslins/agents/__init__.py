"""ESLINS agents — LeakDetectionAgent, ConsensusAgent, PreNarrativeAgent."""
from __future__ import annotations
from typing import List
from ..models import ESLINSRegistry, LSSLevel, ECSLevel, PNILevel
from ..scoring_engine import ESLINSEngine


class LeakDetectionAgent:
    KEY = "leak_detection"

    def __init__(self, registry: ESLINSRegistry, engine: ESLINSEngine):
        self._r = registry
        self._e = engine

    def run(self) -> dict:
        critical = self._r.get_critical_lss()
        ranked   = self._e.rank_by_lss()
        return {
            "agent":           self.KEY,
            "critical_lss_count": len(critical),
            "top_event":       ranked[0][0] if ranked else None,
            "critical_events": critical,
        }


class ConsensusAgent:
    KEY = "consensus"

    def __init__(self, registry: ESLINSRegistry, engine: ESLINSEngine):
        self._r = registry
        self._e = engine

    def run(self) -> dict:
        critical   = self._r.get_critical_ecs()
        high_or_crit = [
            k for k, v in self._r.ecs_records.items()
            if v.ecs_level in {ECSLevel.HIGH, ECSLevel.CRITICAL}
        ]
        ranked = self._e.rank_by_ecs()
        return {
            "agent":             self.KEY,
            "critical_ecs_count":   len(critical),
            "high_or_critical_count": len(high_or_crit),
            "top_event":         ranked[0][0] if ranked else None,
            "consensus_events":  critical,
        }


class PreNarrativeAgent:
    KEY = "pre_narrative"

    def __init__(self, registry: ESLINSRegistry, engine: ESLINSEngine):
        self._r = registry
        self._e = engine

    def run(self) -> dict:
        critical = self._r.get_critical_pni()
        ranked   = self._e.rank_by_pni()
        three_way = self._e.critical_signals()
        return {
            "agent":               self.KEY,
            "critical_pni_count":  len(critical),
            "top_event":           ranked[0][0] if ranked else None,
            "critical_pni_events": critical,
            "three_way_critical":  three_way,
        }


def build_agents(registry: ESLINSRegistry, engine: ESLINSEngine) -> list:
    return [
        LeakDetectionAgent(registry, engine),
        ConsensusAgent(registry, engine),
        PreNarrativeAgent(registry, engine),
    ]


def run_all_agents(registry: ESLINSRegistry, engine: ESLINSEngine) -> List[dict]:
    return [a.run() for a in build_agents(registry, engine)]
