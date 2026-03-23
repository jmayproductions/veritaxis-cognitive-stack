"""MTCDS agents — TrustAgent, DriftAgent, MigrationAgent."""
from __future__ import annotations
from typing import List
from ..models import MTCDSRegistry, TSLevel, CDLevel, AMRLevel
from ..scoring_engine import MTCDSEngine


class TrustAgent:
    KEY = "trust"

    def __init__(self, registry: MTCDSRegistry, engine: MTCDSEngine):
        self._r = registry
        self._e = engine

    def run(self) -> dict:
        ranked = self._e.rank_by_ts()
        return {
            "agent":               self.KEY,
            "high_trust_count":    len(self._r.get_high_trust()),
            "low_or_untrusted_count": len(self._r.get_low_or_untrusted()),
            "top_entity":          ranked[0][0] if ranked else None,
            "bottom_entity":       ranked[-1][0] if ranked else None,
        }


class DriftAgent:
    KEY = "drift"

    def __init__(self, registry: MTCDSRegistry, engine: MTCDSEngine):
        self._r = registry
        self._e = engine

    def run(self) -> dict:
        collapsed = self._r.get_collapsed()
        stable    = self._r.get_stable()
        ranked    = self._e.rank_by_cd()
        sig_drift = sum(1 for v in self._r.cd_records.values()
                        if v.cd_level == CDLevel.SIGNIFICANT_DRIFT)
        return {
            "agent":                  self.KEY,
            "collapsed_count":        len(collapsed),
            "significant_drift_count": sig_drift,
            "stable_count":           len(stable),
            "top_drifting_entity":    ranked[0][0] if ranked else None,
            "collapsed_entities":     collapsed,
        }


class MigrationAgent:
    KEY = "migration"

    def __init__(self, registry: MTCDSRegistry, engine: MTCDSEngine):
        self._r = registry
        self._e = engine

    def run(self) -> dict:
        critical = self._r.get_critical_amr()
        ranked   = self._e.rank_by_amr()
        high_or_crit = [
            k for k, v in self._r.amr_records.items()
            if v.amr_level in {AMRLevel.HIGH, AMRLevel.CRITICAL}
        ]
        return {
            "agent":              self.KEY,
            "critical_amr_count": len(critical),
            "high_or_critical_count": len(high_or_crit),
            "top_migration_entity": ranked[0][0] if ranked else None,
        }


def build_agents(registry: MTCDSRegistry, engine: MTCDSEngine) -> list:
    return [
        TrustAgent(registry, engine),
        DriftAgent(registry, engine),
        MigrationAgent(registry, engine),
    ]


def run_all_agents(registry: MTCDSRegistry, engine: MTCDSEngine) -> List[dict]:
    return [a.run() for a in build_agents(registry, engine)]
