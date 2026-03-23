"""IOCSS agents — DensityAgent, CognitiveLoadAgent, SignalNoiseAgent."""
from __future__ import annotations
from typing import List
from ..models import IOCSSRegistry, IDLevel, CLLevel, SNRLevel
from ..scoring_engine import IOCSSEngine


class DensityAgent:
    KEY = "density"

    def __init__(self, registry: IOCSSRegistry, engine: IOCSSEngine):
        self._r = registry
        self._e = engine

    def run(self) -> dict:
        critical = self._r.get_critical_density()
        ranked   = self._e.rank_by_id()
        return {
            "agent":              self.KEY,
            "critical_id_count":  len(critical),
            "top_env":            ranked[0][0] if ranked else None,
            "critical_envs":      critical,
        }


class CognitiveLoadAgent:
    KEY = "cognitive_load"

    def __init__(self, registry: IOCSSRegistry, engine: IOCSSEngine):
        self._r = registry
        self._e = engine

    def run(self) -> dict:
        overwhelming = self._r.get_overwhelming_cl()
        high_or_over = [
            k for k, v in self._r.cl_records.items()
            if v.cl_level in {CLLevel.HIGH, CLLevel.OVERWHELMING}
        ]
        ranked = self._e.rank_by_cl()
        return {
            "agent":              self.KEY,
            "overwhelming_count": len(overwhelming),
            "high_or_overwhelming_count": len(high_or_over),
            "top_cl_env":         ranked[0][0] if ranked else None,
        }


class SignalNoiseAgent:
    KEY = "signal_noise"

    def __init__(self, registry: IOCSSRegistry, engine: IOCSSEngine):
        self._r = registry
        self._e = engine

    def run(self) -> dict:
        low_snr  = self._r.get_low_snr()
        ranked   = self._e.rank_by_snr()
        return {
            "agent":            self.KEY,
            "low_snr_count":    len(low_snr),
            "best_snr_env":     ranked[0][0]  if ranked else None,  # highest SNR = best
            "worst_snr_env":    ranked[-1][0] if ranked else None,  # lowest SNR = worst
            "low_snr_envs":     low_snr,
        }


def build_agents(registry: IOCSSRegistry, engine: IOCSSEngine) -> list:
    return [
        DensityAgent(registry, engine),
        CognitiveLoadAgent(registry, engine),
        SignalNoiseAgent(registry, engine),
    ]


def run_all_agents(registry: IOCSSRegistry, engine: IOCSSEngine) -> List[dict]:
    return [a.run() for a in build_agents(registry, engine)]
