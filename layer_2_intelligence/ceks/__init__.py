"""
CEKS — Colonial Expansion Knowledge System.
Master facade: load registry, access all agents, run full analyses.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .data_loader import populate_ceks_registry
from .models import CEKSRegistry, ColonialEra
from .extraction_engine import ExtractionEngine, ExtractionReport, InfluenceMapEntry
from .lifecycle import LifecycleEngine
from .graph import ColonialGraph, PathResult, CentralityResult
from .agents import (
    ExtractionAnalyzerAgent, ExtractionAnalysisResult,
    ControlClassifierAgent, ControlReport,
    DependencyTrackerAgent, DependencyReport,
    LineageAgent, LineageReport,
    NarrativeAuditAgent, NarrativeAuditResult,
    SimulationAgent, SimulationResult,
)


@dataclass
class CEKSFullReport:
    colony_id:    str
    extraction:   ExtractionReport
    dependency:   DependencyReport
    control:      ControlReport
    narrative:    NarrativeAuditResult
    simulation:   SimulationResult
    flags:        List[str]

    def summary(self) -> Dict:
        all_flags = list(set(
            self.extraction.flags + self.dependency.flags + self.control.flags
            + self.narrative.flags + self.simulation.risk_flags + self.flags
        ))
        return {
            "colony_id":   self.colony_id,
            "cei":         self.extraction.cei,
            "cei_severity": self.extraction.severity,
            "drs":         self.dependency.drs,
            "drs_risk":    self.dependency.risk_level,
            "control":     self.control.label,
            "narrative_bias": self.narrative.mean_bias_score,
            "sim_stage":   self.simulation.current_stage,
            "sim_completion": self.simulation.completion_pct,
            "flags":       all_flags,
        }


class CEKSSystem:
    """Colonial Expansion Knowledge System — Veritaxis module entry point."""

    def __init__(self):
        self._registry:  Optional[CEKSRegistry]        = None
        self._engine:    Optional[ExtractionEngine]    = None
        self._lifecycle: Optional[LifecycleEngine]     = None
        self._graph:     Optional[ColonialGraph]        = None
        # agents
        self._extractor:    Optional[ExtractionAnalyzerAgent] = None
        self._controller:   Optional[ControlClassifierAgent]  = None
        self._dependency:   Optional[DependencyTrackerAgent]  = None
        self._lineage:      Optional[LineageAgent]            = None
        self._narrative:    Optional[NarrativeAuditAgent]     = None
        self._simulation:   Optional[SimulationAgent]         = None

    def load(self, verbose: bool = True) -> "CEKSSystem":
        self._registry  = populate_ceks_registry(verbose=verbose)
        self._engine    = ExtractionEngine(self._registry)
        self._lifecycle = LifecycleEngine(self._registry)
        self._graph     = ColonialGraph(self._registry)
        self._extractor   = ExtractionAnalyzerAgent(self._registry)
        self._controller  = ControlClassifierAgent(self._registry)
        self._dependency  = DependencyTrackerAgent(self._registry)
        self._lineage     = LineageAgent(self._registry)
        self._narrative   = NarrativeAuditAgent(self._registry)
        self._simulation  = SimulationAgent(self._registry)
        return self

    # ── CEI ──────────────────────────────────────────────────────────────────

    def extraction_analysis(self, colony_id: str) -> ExtractionAnalysisResult:
        return self._extractor.analyze(colony_id)

    def rank_by_cei(self) -> List[Tuple[str, float]]:
        return self._extractor.rank_all()

    def severe_extraction_cases(self) -> List[str]:
        return self._extractor.severe_cases()

    def era_analysis(self, era: ColonialEra) -> Dict:
        return self._extractor.era_analysis(era)

    # ── Control ───────────────────────────────────────────────────────────────

    def control_report(self, colony_id: str) -> ControlReport:
        return self._controller.classify(colony_id)

    def neo_colonial_cases(self) -> List[ControlReport]:
        return self._controller.neo_colonial_cases()

    def control_distribution(self) -> Dict[str, int]:
        return self._controller.control_type_distribution()

    # ── Dependency ────────────────────────────────────────────────────────────

    def dependency_report(self, colony_id: str) -> DependencyReport:
        return self._dependency.report(colony_id)

    def rank_by_drs(self) -> List[Tuple[str, float]]:
        return self._dependency.rank_by_drs()

    def critical_dependency_cases(self) -> List[str]:
        return self._dependency.critical_cases()

    # ── Lineage ───────────────────────────────────────────────────────────────

    def trace_lineage(self, source: str, target: Optional[str] = None) -> LineageReport:
        return self._lineage.trace(source, target)

    def top_source_lineages(self, n: int = 5) -> List[Tuple[str, float]]:
        return self._lineage.top_source_lineages(n)

    def institutional_successors(self, empire_id: str) -> List[str]:
        return self._lineage.institutional_successors(empire_id)

    # ── Narrative ─────────────────────────────────────────────────────────────

    def narrative_audit(self, event_id: Optional[str] = None) -> NarrativeAuditResult:
        if event_id:
            return self._narrative.audit_event(event_id)
        return self._narrative.audit_all()

    def obfuscation_index(self) -> float:
        return self._narrative.obfuscation_index()

    def most_suppressed_terms(self, n: int = 5) -> List[Tuple[str, int]]:
        return self._narrative.most_suppressed_terms(n)

    def narrative_bias_ranking(self) -> List[Tuple[str, float]]:
        return self._narrative.rank_by_bias()

    # ── Simulation ────────────────────────────────────────────────────────────

    def simulate(self, colony_id: str, modern: bool = False) -> SimulationResult:
        if modern:
            return self._simulation.simulate_modern(colony_id)
        lc_ids = [lid for lid, ls in self._registry.lifecycle_states.items()
                  if ls.colony_id == colony_id]
        if lc_ids:
            return self._simulation.simulate_historical(lc_ids[0])
        return self._simulation.simulate_modern(colony_id)

    def high_risk_simulations(self) -> List[SimulationResult]:
        return self._simulation.high_risk_simulations()

    def imf_analog_cases(self) -> List[SimulationResult]:
        return self._simulation.imf_analog_cases()

    # ── Graph ─────────────────────────────────────────────────────────────────

    def trace_capital_path(self, source: str, target: str) -> Optional[PathResult]:
        return self._graph.shortest_path(source, target)

    def top_extractors(self, n: int = 5) -> List[CentralityResult]:
        return self._graph.top_by_net_extraction(n)

    def influence_map(self) -> List[InfluenceMapEntry]:
        return self._engine.compute_influence_map()

    # ── Full report ────────────────────────────────────────────────────────────

    def full_report(self, colony_id: str) -> CEKSFullReport:
        extraction = self._engine.full_report(colony_id)
        dependency = self._dependency.report(colony_id)
        control    = self._controller.classify(colony_id)
        narrative  = self._narrative.audit_all()
        simulation = self.simulate(colony_id)

        global_flags: List[str] = []
        if extraction.cei >= 81 and dependency.drs >= 50:
            global_flags.append("NEO_COLONIAL_CONTINUITY")
        if simulation.looping:
            global_flags.append("MODERN_LIFECYCLE_RE_ENTRY")

        return CEKSFullReport(
            colony_id=colony_id,
            extraction=extraction,
            dependency=dependency,
            control=control,
            narrative=narrative,
            simulation=simulation,
            flags=global_flags,
        )

    # ── Veritaxis integration ──────────────────────────────────────────────────

    def to_veritaxis_registry_entry(self) -> Dict:
        return {
            "module_id":   "ceks",
            "version":     "1.0.0",
            "description": "Colonial Expansion Knowledge System — CEKS-001 to CEKS-010",
            "algorithms":  {
                "CEI": "Colonial Extraction Index (0–100)",
                "DRS": "Dependency Ratio Score (0–100)",
                "Control_Score": "Composite military+financial control (0–100)",
                "Influence_Score": "Capital flow magnitude normalised (0–100)",
                "Continuity_Score": "Multi-era lineage continuity (0–100)",
            },
            "agents": {
                "ceks_extraction_analyzer":  "CEI scoring across regions and eras",
                "ceks_control_classifier":   "Control type classification",
                "ceks_dependency_tracker":   "DRS and dependency shift tracking",
                "ceks_lineage_agent":        "Capital and institutional lineage tracing",
                "ceks_narrative_audit":      "Narrative framing bias detection",
                "ceks_simulation_agent":     "Lifecycle simulation (historical + modern)",
            },
            "integration_targets": ["wfls", "geofin", "geo_pol", "fallax_core"],
        }


__all__ = [
    "CEKSSystem", "CEKSFullReport",
    "CEKSRegistry", "ColonialEra",
    "ExtractionReport", "ExtractionAnalysisResult",
    "ControlReport", "DependencyReport",
    "LineageReport", "NarrativeAuditResult",
    "SimulationResult", "PathResult", "CentralityResult",
    "InfluenceMapEntry",
]
