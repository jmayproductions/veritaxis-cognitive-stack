"""
BSEWS — Black Swan & Suppression Early Warning System
======================================================
Layer-2 intelligence module (BSEWS-001 through BSEWS-010)

Facade:      BSEWSSystem
Registry:    BSEWSRegistry (8 typed dicts, 5 seeded signals)
Engines (7): AnomalyEngine, CoverageGapEngine, DivergenceEngine,
             SuppressionEngine, BlackSwanEngine, ArchetypeEngine,
             AuditEngine → unified BSEWSEngine
Agents  (7): AnomalyAgent, CoverageGapAgent, DivergenceAgent,
             SuppressionModelAgent, BlackSwanAgent, ArchetypeAgent,
             AuditAgent

Pipeline:    anomaly → coverage_gap → divergence → suppression_model
             → black_swan → archetype → audit

Alert policy: BSL >= 40 → WATCH | >= 60 → ELEVATED | >= 80 → CRITICAL

Integration targets: mpss, msis, ngids, ceks, geofin, wfls
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

from layer_2_intelligence.bsews.models import (
    BSEWSRegistry,
    AnomalyRecord, CGIRecord, CPDSRecord, SLMRecord,
    BSLRecord, ArchetypeRecord, AuditRecord,
    UndercoverageArchetype, BSLLevel, SLMLevel, CGILevel, AlertStatus,
)
from layer_2_intelligence.bsews.data_loader import populate_bsews_registry
from layer_2_intelligence.bsews.scoring_engine import BSEWSEngine
from layer_2_intelligence.bsews.agents import (
    AnomalyAgent,
    CoverageGapAgent,
    DivergenceAgent,
    SuppressionModelAgent,
    BlackSwanAgent,
    ArchetypeAgent,
    AuditAgent,
)

__all__ = ["BSEWSSystem"]

_AGENT_KEYS = [
    "anomaly",
    "coverage_gap",
    "divergence",
    "suppression_model",
    "black_swan",
    "archetype",
    "audit",
]

_VERSION   = "1.0.0"
_MODULE_ID = "bsews"


class BSEWSSystem:
    """
    Top-level facade for the Black Swan & Suppression Early Warning System.

    Usage::

        m = BSEWSSystem()
        m.load()
        score = m.bsl("disinformation_campaign")
        print(score.bsl_score, score.alert_status)  # 84.67  critical
    """

    def __init__(self) -> None:
        self.registry: BSEWSRegistry | None = None
        self.engine:   BSEWSEngine   | None = None
        self.agents:   Dict[str, Any]       = {}
        self._loaded = False

    # ── Bootstrap ─────────────────────────────────────────────────────────────
    def load(self, verbose: bool = True) -> "BSEWSSystem":
        if verbose:
            print(f"[BSEWS] Loading v{_VERSION} …")

        # 1. Seed registry
        self.registry = populate_bsews_registry()
        if verbose:
            print(f"[BSEWS]   Registry: {self.registry.summary()}")

        # 2. Instantiate 7 agents
        reg = self.registry
        self.agents = {
            "anomaly":           AnomalyAgent(reg),
            "coverage_gap":      CoverageGapAgent(reg),
            "divergence":        DivergenceAgent(reg),
            "suppression_model": SuppressionModelAgent(reg),
            "black_swan":        BlackSwanAgent(reg),
            "archetype":         ArchetypeAgent(reg),
            "audit":             AuditAgent(reg),
        }

        # 3. Run pipeline in order
        for key in _AGENT_KEYS:
            self.agents[key].run()
            if verbose:
                print(f"[BSEWS]   {key}: done")

        # 4. Build unified engine (reads recomputed registry)
        self.engine = BSEWSEngine(self.registry)

        self._loaded = True
        if verbose:
            print(f"[BSEWS] Ready — {len(self.agents)} agents active.")
        return self

    # ── Guard ─────────────────────────────────────────────────────────────────
    def _check(self) -> None:
        if not self._loaded:
            raise RuntimeError("Call .load() first.")

    # ── Record shortcuts ───────────────────────────────────────────────────────
    def anomaly(self, signal_id: str) -> AnomalyRecord:
        self._check(); return self.engine.anomaly(signal_id)

    def cgi(self, signal_id: str) -> CGIRecord:
        self._check(); return self.engine.cgi(signal_id)

    def cpds(self, signal_id: str) -> CPDSRecord:
        self._check(); return self.engine.cpds(signal_id)

    def slm(self, signal_id: str) -> SLMRecord:
        self._check(); return self.engine.slm(signal_id)

    def bsl(self, signal_id: str) -> BSLRecord:
        self._check(); return self.engine.bsl(signal_id)

    def archetype(self, signal_id: str) -> ArchetypeRecord:
        self._check(); return self.engine.archetype(signal_id)

    def audit(self, signal_id: str) -> AuditRecord:
        self._check(); return self.engine.audit(signal_id)

    # ── Ranked / filtered ─────────────────────────────────────────────────────
    def rank_by_bsl(self)     -> List[Tuple[str, float]]:
        self._check(); return self.engine.rank_by_bsl()

    def rank_by_anomaly(self) -> List[Tuple[str, float]]:
        self._check(); return self.engine.rank_by_anomaly()

    def rank_by_gap(self)     -> List[Tuple[str, float]]:
        self._check(); return self.engine.rank_by_gap()

    def rank_by_slm(self)     -> List[Tuple[str, float]]:
        self._check(); return self.engine.rank_by_slm()

    def critical_signals(self)                               -> List[str]:
        self._check(); return self.engine.critical_signals()

    def elevated_signals(self)                               -> List[str]:
        self._check(); return self.engine.elevated_signals()

    def get_alerts(self)                                     -> Dict[str, List[str]]:
        self._check(); return self.engine.get_alerts()

    def significant_gaps(self, threshold: float = 50.0)     -> List[str]:
        self._check(); return self.engine.significant_gaps(threshold)

    def high_divergence(self, threshold: float = 70.0)      -> List[str]:
        self._check(); return self.engine.high_divergence(threshold)

    def elevated_suppression(self, threshold: float = 50.0) -> List[str]:
        self._check(); return self.engine.elevated_suppression(threshold)

    def failed_audits(self)                                  -> List[str]:
        self._check(); return self.engine.failed_audits()

    # ── Summary & Veritaxis ───────────────────────────────────────────────────
    def summary(self) -> dict:
        self._check()
        return {
            "module":  _MODULE_ID,
            "version": _VERSION,
            "engine":  self.engine.summary(),
            "agents":  list(self.agents.keys()),
        }

    def to_veritaxis_registry_entry(self) -> dict:
        self._check()
        return {
            "module_id":   _MODULE_ID,
            "version":     _VERSION,
            "description": (
                "Black Swan & Suppression Early Warning System — "
                "detects low-visibility, high-impact signals and "
                "systematic under-coverage using ADE, CGI, CPDS, SLM, "
                "and BSL probabilistic scoring with full audit trails."
            ),
            "agents":              _AGENT_KEYS,
            "algorithms":          ["ADE", "CGI", "CPDS", "SLM", "BSL",
                                    "ArchetypeClassifier", "AuditEngine"],
            "model_types":         ["anomaly_detection", "coverage_gap", "divergence",
                                    "suppression_likelihood", "black_swan_likelihood",
                                    "archetype_classification", "audit"],
            "alert_thresholds":    {"watch": 40, "elevated": 60, "critical": 80},
            "integration_targets": ["mpss", "msis", "ngids", "ceks", "geofin",
                                    "wfls", "msc", "fallax_core"],
            "governance":          [
                "multi-source corroboration required",
                "uncertainty propagation on all scores",
                "counter-hypothesis generation mandatory",
                "correlation vs causation strictly separated",
                "provenance-first reporting",
            ],
            "registry_summary":    self.registry.summary(),
            "status":              "production",
        }
