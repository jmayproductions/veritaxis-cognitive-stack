"""
GEOFIN — Geopolitical Expansion of Western Financial Systems & Transnational Capital

Layer 2 Intelligence Module for Veritaxis Cognitive Stack.

Covers:
  GEOFIN-001  Chartered Corporations as Proto-Transnational Capital (1600–1800)
  GEOFIN-002  Economic Deindustrialization of India (1750–1900)
  GEOFIN-003  Opium Wars & Financial Subjugation of China (1800–1900)
  GEOFIN-004  Imperial Finance Playbook — 7-stage repeatable pattern
  GEOFIN-005  Transition to Modern Financial Imperialism (1900–Present)
  GEOFIN-006  Narrative Framing & Historical Obfuscation
  GEOFIN-007  India vs China Outcome Divergence
  GEOFIN-008  Transnational Capital Influence Engine (5 agents, 3 algorithms)

Usage:
    from layer_2_intelligence.geofin import GEOFINSystem

    geofin = GEOFINSystem()
    geofin.load()

    # Historical Extraction Index for India
    report = geofin.extract_analysis("india")
    print(report.summary())

    # India vs China outcome comparison
    compare = geofin.compare_outcomes("india_china_divergence")
    print(compare.outcome_verdict)

    # Narrative bias of the Opium War framing
    bias = geofin.analyze_narrative_bias("first_opium_war_1842")
    print(bias.flags)

    # Capital influence map
    for entry in geofin.influence_map()[:3]:
        print(entry.source_id, "→", entry.target_id, f"(score: {entry.influence_score})")

    # Veritaxis module registration
    meta = geofin.to_veritaxis_registry_entry()
"""
from __future__ import annotations

__version__ = "1.0.0"

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .models import (
    GEOFINRegistry, ImperialEntity, TargetNation, ExtractionEvent,
    PlaybookInstance, NarrativeFrame, OutcomeDivergence,
    ExtractionScore, DependencyScore, CapitalFlowEdge,
    ImperialEra, ExtractionMechanismType, NationRole,
    PlaybookStage, NarrativeFrameType, ExtractionSeverity,
)
from .data_loader import populate_geofin_registry
from .extraction_engine import ExtractionEngine, ExtractionReport, InfluenceMapEntry
from .agents.capital_flow import CapitalFlowAgent, CapitalFlowResult
from .agents.dependency_scorer import DependencyScorer, DependencyReport
from .agents.extraction_indexer import ExtractionIndexer
from .agents.narrative_bias import NarrativeBiasAgent, NarrativeBiasResult
from .agents.outcome_comparator import OutcomeComparator, ComparisonResult
from .graph.capital_graph import CapitalGraph, PathResult, CentralityResult


@dataclass
class GEOFINInfluenceReport:
    """Combined output from all GEOFIN agents for a given target nation."""
    target_id:          str
    extraction_report:  Optional[ExtractionReport]    = None
    dependency_report:  Optional[DependencyReport]    = None
    narrative_bias:     Optional[NarrativeBiasResult] = None
    flow_result:        Optional[CapitalFlowResult]   = None
    comparison:         Optional[ComparisonResult]    = None
    flags:              List[str]                     = field(default_factory=list)

    def summary(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {"target": self.target_id, "flags": self.flags}
        if self.extraction_report:
            out["hei"] = self.extraction_report.hei_score.hei
            out["hei_severity"] = self.extraction_report.hei_score.severity.value
        if self.dependency_report:
            out["drs"] = self.dependency_report.drs.drs
            out["dependency_risk"] = self.dependency_report.risk_level
        if self.narrative_bias:
            out["narrative_bias_score"] = self.narrative_bias.mean_bias_score
            out["dominant_narrative_frame"] = self.narrative_bias.dominant_frame
        if self.comparison:
            is_a = self.comparison.nation_a_id == self.target_id
            out["recovery_index"] = (
                self.comparison.recovery_index_a if is_a else self.comparison.recovery_index_b
            )
        return out


class GEOFINSystem:
    """
    Top-level GEOFIN system.

    Call .load() before using any analysis methods.
    Mirrors the WFLSSystem pattern for consistent Veritaxis integration.
    """

    def __init__(self) -> None:
        self._registry:        Optional[GEOFINRegistry]    = None
        self._engine:          Optional[ExtractionEngine]  = None
        self._graph:           Optional[CapitalGraph]      = None
        self._flow_agent:      Optional[CapitalFlowAgent]  = None
        self._dep_agent:       Optional[DependencyScorer]  = None
        self._index_agent:     Optional[ExtractionIndexer] = None
        self._narrative_agent: Optional[NarrativeBiasAgent] = None
        self._compare_agent:   Optional[OutcomeComparator] = None
        self._loaded = False

    def load(self, verbose: bool = True) -> None:
        """Load registry data and initialise all agents and graph."""
        self._registry       = populate_geofin_registry(verbose=verbose)
        self._engine         = ExtractionEngine(self._registry)
        self._graph          = CapitalGraph(self._registry)
        self._flow_agent     = CapitalFlowAgent(self._registry)
        self._dep_agent      = DependencyScorer(self._registry)
        self._index_agent    = ExtractionIndexer(self._registry)
        self._narrative_agent = NarrativeBiasAgent(self._registry)
        self._compare_agent  = OutcomeComparator(self._registry)
        self._loaded = True

        if verbose:
            reg = self._registry
            print(
                f"✅ GEOFINSystem ready | "
                f"{len(reg.target_nations)} nations | "
                f"{len(reg.extraction_events)} events | "
                f"{len(reg.narrative_frames)} frames | "
                f"{len(reg.capital_flows)} capital flows"
            )

    def _require_loaded(self) -> None:
        if not self._loaded:
            raise RuntimeError("Call .load() before using GEOFINSystem.")

    # ── Nation Analysis ────────────────────────────────────────────────────────

    def extract_analysis(self, nation_id: str) -> ExtractionReport:
        """Full HEI + extraction analysis for a target nation."""
        self._require_loaded()
        return self._index_agent.full_report(nation_id)

    def dependency_analysis(self, nation_id: str) -> DependencyReport:
        """Dependency Ratio Score report for a nation."""
        self._require_loaded()
        return self._dep_agent.report(nation_id)

    def full_analysis(self, nation_id: str) -> GEOFINInfluenceReport:
        """Run all 5 agents for a nation. Returns combined report."""
        self._require_loaded()
        ext_report  = self._index_agent.full_report(nation_id)
        dep_report  = self._dep_agent.report(nation_id)
        flow_result = self._flow_agent.analyze()

        # Pick first indexed event for this nation to get narrative bias
        events = self._registry.get_events_by_target(nation_id)
        bias_result = (
            self._narrative_agent.analyze_event(events[0].event_id) if events else None
        )

        # Find any stored comparison involving this nation
        comparison = None
        for cid, div in self._registry.outcome_divergences.items():
            if nation_id in (div.nation_a_id, div.nation_b_id):
                comparison = self._compare_agent.compare(cid)
                break

        flags = list(ext_report.flags) + list(dep_report.flags)
        return GEOFINInfluenceReport(
            target_id=nation_id,
            extraction_report=ext_report,
            dependency_report=dep_report,
            narrative_bias=bias_result,
            flow_result=flow_result,
            comparison=comparison,
            flags=flags,
        )

    # ── Comparative Analysis ───────────────────────────────────────────────────

    def compare_outcomes(self, comparison_id: str) -> ComparisonResult:
        """Run India vs China (or any stored) outcome comparison."""
        self._require_loaded()
        return self._compare_agent.compare(comparison_id)

    def response_model_effectiveness(self) -> Dict[str, float]:
        """Rank all response models by mean recovery index."""
        self._require_loaded()
        return self._compare_agent.response_model_effectiveness()

    # ── Narrative Analysis ─────────────────────────────────────────────────────

    def analyze_narrative_bias(self, event_id: str) -> NarrativeBiasResult:
        """Analyze narrative framing bias for a specific extraction event."""
        self._require_loaded()
        return self._narrative_agent.analyze_event(event_id)

    def obfuscation_index(self) -> float:
        """System-wide narrative obfuscation score (0–100)."""
        self._require_loaded()
        return self._narrative_agent.obfuscation_index()

    def most_suppressed_terms(self, top_n: int = 10) -> List[tuple]:
        """Most systematically suppressed terms across all indexed frames."""
        self._require_loaded()
        return self._narrative_agent.most_suppressed_terms(top_n)

    # ── Capital Flow & Graph ───────────────────────────────────────────────────

    def influence_map(self) -> List[InfluenceMapEntry]:
        """Geopolitical influence map sorted by influence score (GEOFIN-008)."""
        self._require_loaded()
        return self._engine.compute_influence_map()

    def capital_flows(self, era: Optional[ImperialEra] = None) -> CapitalFlowResult:
        """Capital flow graph analysis, optionally filtered by era."""
        self._require_loaded()
        return self._flow_agent.analyze(era=era)

    def trace_capital_path(self, source: str, target: str) -> Optional[PathResult]:
        """Trace shortest capital flow path between two actors."""
        self._require_loaded()
        return self._graph.shortest_path(source, target)

    def top_extractors(self, n: int = 5) -> List[str]:
        """Top capital extractors by total outflow volume."""
        self._require_loaded()
        return [c.node_id for c in self._graph.top_by_outflow(n)]

    # ── Rankings & Summaries ───────────────────────────────────────────────────

    def rank_nations_by_hei(self) -> List[tuple]:
        """Rank all nations by Historical Extraction Index, highest first."""
        self._require_loaded()
        return self._index_agent.rank_all()

    def playbook_completion(self) -> Dict[str, float]:
        """Playbook stage completion % for all documented instances."""
        self._require_loaded()
        return self._index_agent.playbook_completion_map()

    def era_summary(self, era: ImperialEra) -> dict:
        """Extraction summary for a specific imperial era."""
        self._require_loaded()
        return self._index_agent.era_summary(era)

    # ── Veritaxis Integration ──────────────────────────────────────────────────

    def to_veritaxis_registry_entry(self) -> Dict[str, Any]:
        """Emit module metadata for Veritaxis cognitive stack registration."""
        self._require_loaded()
        agent_hooks: Dict[str, Any] = {}
        for agent in [
            self._flow_agent, self._dep_agent, self._index_agent,
            self._narrative_agent, self._compare_agent,
        ]:
            if agent is not None:
                meta = agent.to_veritaxis_module()
                agent_hooks[meta["agent_id"]] = meta

        return {
            "module_id": "geofin",
            "version": __version__,
            "layer": "layer_2_intelligence",
            "description": (
                "Geopolitical Expansion of Western Financial Systems & Transnational Capital. "
                "Tracks imperial capital flows from chartered corporations (1600) to modern "
                "IMF/World Bank mechanisms. Computes HEI, DRS, and narrative bias scores. "
                "Covers India deindustrialization, Opium Wars, and India/China divergence."
            ),
            "geofin_items_covered": [
                "GEOFIN-001", "GEOFIN-002", "GEOFIN-003", "GEOFIN-004",
                "GEOFIN-005", "GEOFIN-006", "GEOFIN-007", "GEOFIN-008",
            ],
            "algorithms": [
                "Capital Flow Graph Analysis",
                "Dependency Ratio Scoring (DRS)",
                "Historical Extraction Index (HEI)",
                "Narrative Bias Scoring (NBS)",
                "Outcome Divergence Analysis",
            ],
            "agents": agent_hooks,
            "integration_targets": [
                "western_finance_lineage",   # BCI + bank cohesion from WFLS
                "geo_pol",                   # Sovereign actor overlaps
                "intel_miner",               # OSINT feeds for modern flows
                "politigon",                 # Political outcomes of financial pressure
            ],
        }

    def __repr__(self) -> str:
        status = "loaded" if self._loaded else "not loaded (call .load())"
        return f"GEOFINSystem({status})"


__all__ = [
    # System
    "GEOFINSystem",
    "GEOFINInfluenceReport",
    # Registry
    "GEOFINRegistry",
    # Models
    "ImperialEntity", "TargetNation", "ExtractionEvent",
    "PlaybookInstance", "NarrativeFrame", "OutcomeDivergence",
    "ExtractionScore", "DependencyScore", "CapitalFlowEdge",
    # Enums
    "ImperialEra", "ExtractionMechanismType", "NationRole",
    "PlaybookStage", "NarrativeFrameType", "ExtractionSeverity",
    # Engine
    "ExtractionEngine", "ExtractionReport", "InfluenceMapEntry",
    # Agents
    "CapitalFlowAgent", "CapitalFlowResult",
    "DependencyScorer", "DependencyReport",
    "ExtractionIndexer",
    "NarrativeBiasAgent", "NarrativeBiasResult",
    "OutcomeComparator", "ComparisonResult",
    # Graph
    "CapitalGraph", "PathResult", "CentralityResult",
]
