"""
NGIDS — Narrative Genesis & Injection Detection System
=======================================================
Layer-2 intelligence module (NGIDS-001 through NGIDS-010)

Facade:  NGIDSSystem
Registry:    NGIDSRegistry (7 typed dicts, 5 seeded narratives)
Engines (6): FirstSignalEngine, NISEngine, APMEngine, NACEngine,
             NOCrEngine, ArchetypeEngine  →  unified NGIDSEngine
Agents  (6): FirstSignalAgent, InjectionAnalysisAgent, PathwayAgent,
             AdoptionAgent, OriginCredibilityAgent, ArchetypeClassifierAgent

Pipeline order: first_signal → injection_analysis → pathway →
                adoption → origin_credibility → archetype_classifier

Integration targets: msis, mpss, ceks, geofin, wfls, msc
"""
from __future__ import annotations

from typing import Dict, List, Tuple, Any

from layer_2_intelligence.ngids.models import (
    NGIDSRegistry,
    NISScore, APMGraph, NACCurve, NOCrScore, ArchetypeRecord,
    FirstSignalRecord, NACClass, InjectionArchetype,
)
from layer_2_intelligence.ngids.data_loader import populate_ngids_registry
from layer_2_intelligence.ngids.scoring_engine import NGIDSEngine
from layer_2_intelligence.ngids.agents import (
    FirstSignalAgent,
    InjectionAnalysisAgent,
    PathwayAgent,
    AdoptionAgent,
    OriginCredibilityAgent,
    ArchetypeClassifierAgent,
)

__all__ = ["NGIDSSystem"]

_AGENT_KEYS = [
    "first_signal",
    "injection_analysis",
    "pathway",
    "adoption",
    "origin_credibility",
    "archetype_classifier",
]

_VERSION = "1.0.0"
_MODULE_ID = "ngids"


class NGIDSSystem:
    """
    Top-level facade for the Narrative Genesis & Injection Detection System.

    Usage::

        m = NGIDSSystem()
        m.load()
        score = m.nis("vaccine_doubt")
        print(score.nis)  # 83.25
    """

    def __init__(self) -> None:
        self.registry: NGIDSRegistry | None = None
        self.engine:   NGIDSEngine   | None = None
        self.agents:   Dict[str, Any]       = {}
        self._loaded = False

    # ── Bootstrap ─────────────────────────────────────────────────────────────
    def load(self, verbose: bool = True) -> "NGIDSSystem":
        if verbose:
            print(f"[NGIDS] Loading v{_VERSION} …")

        # 1. Seed registry
        self.registry = populate_ngids_registry()
        if verbose:
            print(f"[NGIDS]   Registry: {self.registry.summary()}")

        # 2. Instantiate 6 agents
        reg = self.registry
        self.agents = {
            "first_signal":         FirstSignalAgent(reg),
            "injection_analysis":   InjectionAnalysisAgent(reg),
            "pathway":              PathwayAgent(reg),
            "adoption":             AdoptionAgent(reg),
            "origin_credibility":   OriginCredibilityAgent(reg),
            "archetype_classifier": ArchetypeClassifierAgent(reg),
        }

        # 3. Run pipeline
        pipeline_results: Dict[str, Any] = {}
        for key in _AGENT_KEYS:
            report = self.agents[key].run()
            pipeline_results[key] = report
            if verbose:
                print(f"[NGIDS]   {key}: done")

        # 4. Build unified engine
        self.engine = NGIDSEngine(self.registry)

        self._loaded = True
        if verbose:
            print(f"[NGIDS] Ready — {len(self.agents)} agents active.")
        return self

    # ── Guard ─────────────────────────────────────────────────────────────────
    def _check(self) -> None:
        if not self._loaded:
            raise RuntimeError("Call .load() first.")

    # ── Query shortcuts ───────────────────────────────────────────────────────
    def nis(self, narrative_id: str) -> NISScore:
        self._check()
        return self.engine.nis(narrative_id)

    def apm(self, narrative_id: str) -> APMGraph:
        self._check()
        return self.engine.apm(narrative_id)

    def nac(self, narrative_id: str) -> NACCurve:
        self._check()
        return self.engine.nac(narrative_id)

    def nocr(self, narrative_id: str) -> NOCrScore:
        self._check()
        return self.engine.nocr(narrative_id)

    def archetype(self, narrative_id: str) -> ArchetypeRecord:
        self._check()
        return self.engine.archetype(narrative_id)

    def first_signal(self, narrative_id: str) -> FirstSignalRecord:
        self._check()
        return self.engine.first_signal(narrative_id)

    # ── Ranked / filtered queries ─────────────────────────────────────────────
    def rank_by_nis(self) -> List[Tuple[str, float]]:
        self._check()
        return self.engine.rank_by_nis()

    def rank_by_reach(self) -> List[Tuple[str, float]]:
        self._check()
        return self.engine.rank_by_reach()

    def likely_injected(self, threshold: float = 50.0) -> List[str]:
        self._check()
        return self.engine.likely_injected(threshold)

    def viral_narratives(self) -> List[str]:
        self._check()
        return self.engine.viral_narratives()

    def low_credibility_origins(self, threshold: float = 40.0) -> List[str]:
        self._check()
        return self.engine.low_credibility_origins(threshold)

    # ── Summary & Veritaxis entry ─────────────────────────────────────────────
    def summary(self) -> dict:
        self._check()
        return {
            "module":         _MODULE_ID,
            "version":        _VERSION,
            "engine_summary": self.engine.summary(),
            "agents":         [k for k in self.agents],
        }

    def to_veritaxis_registry_entry(self) -> dict:
        self._check()
        return {
            "module_id":           _MODULE_ID,
            "version":             _VERSION,
            "description":         (
                "Narrative Genesis & Injection Detection System — "
                "detects, scores, and classifies narrative injection campaigns "
                "using FSDE, NIS, APM, NAC, NOCr, and ArchetypeEngine."
            ),
            "agents":              _AGENT_KEYS,
            "algorithms":          ["FSDE", "NIS", "APM", "NAC", "NOCr", "ArchetypeEngine"],
            "model_types":         ["scoring", "propagation_graph", "logistic_growth", "credibility"],
            "integration_targets": ["msis", "mpss", "ceks", "geofin", "wfls", "msc", "fallax_core"],
            "registry_summary":    self.registry.summary(),
            "status":              "production",
        }
