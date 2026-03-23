"""
Western Financial Power Lineage & Influence Mapping System (WFLS)
=================================================================
Layer 2 Intelligence Module | Veritaxis Cognitive Stack

Covers 8 WFLS items:
  WFLS-001  Medieval Financial Genesis: Church, Templars, Lombards (1200–1500)
  WFLS-002  Medici Banking System: double-entry ledger, debt-for-politics (1400–1600)
  WFLS-003  Habsburg Financial-Military Complex: Fuggers, war finance (1500–1800)
  WFLS-004  Rothschild Network & Central Banking: bond markets, information arbitrage (1700–1900)
  WFLS-005  20th Century Consolidation: Fed, IMF, World Bank, Goldman, JPMorgan (1900–2000)
  WFLS-006  Financial-Media-Political Nexus: BlackRock, Vanguard, media capture (2000–present)
  WFLS-007  Bank Cohesion Index (BCI):
              BCI = (EquityOverlap + BoardInterlocks + CapitalFlows +
                     NarrativeAlignment + PoliticalDonations) / 5
  WFLS-008  6-Agent Swarm: LineageTracer, OwnershipGraph, InfluenceCorrelation,
              NarrativeAlignment, DonorFlow, CohesionScoring

Quick start:
    from layer_2_intelligence.western_finance_lineage import WFLSSystem
    wfls = WFLSSystem()
    wfls.load()
    report = wfls.full_analysis("blackrock")
    big_three = wfls.score_big_three()
    print(big_three.narrative)

Cross-module integrations:
    financial_systems  → WealthFlow, ObfuscationTactic (modern era enrichment)
    geo_pol            → sovereign nation actors, chokepoint dependencies
    intel_miner        → OSINT data feeds for BCI component enrichment
    politigon          → political donation graph cross-reference
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .agents import (
    CohesionScoringAgent,
    DonorFlowAgent,
    InfluenceCorrelationAgent,
    LineageTracerAgent,
    NarrativeAlignmentAgent,
    OwnershipGraphAgent,
)
from .agents.cohesion_scoring import ClusterCohesionReport
from .agents.influence_correlation import CrossDomainInfluenceResult
from .agents.lineage_tracer import LineageTraceResult
from .agents.narrative_alignment import NarrativeAlignmentResult
from .agents.donor_flow import DonorFlowResult
from .agents.ownership_graph import OwnershipGraphResult
from .bci_engine import BCIEngine, BCIReport
from .data_loader import populate_wfls_registry
from .graph import InfluenceGraph
from .models import (
    BCIScore,
    DynasticChain,
    FinancialEntity,
    FinancialEra,
    InfluenceNetwork,
    InstitutionProfile,
    WFLSRegistry,
)

__version__ = "1.0.0"
__author__ = "Veritaxis Cognitive Stack"


@dataclass
class WFLSInfluenceReport:
    """
    Comprehensive output from WFLSSystem.full_analysis().
    Aggregates results from all 6 agents for a single target institution.
    """
    target_id: str
    lineage: Optional[LineageTraceResult] = None
    ownership: Optional[OwnershipGraphResult] = None
    cross_domain: Optional[CrossDomainInfluenceResult] = None
    narrative_alignment: Optional[NarrativeAlignmentResult] = None
    donor_flow: Optional[DonorFlowResult] = None
    cluster_cohesion: Optional[ClusterCohesionReport] = None
    bci_scores: List[BCIScore] = field(default_factory=list)
    flags: List[str] = field(default_factory=list)

    def summary(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {"target": self.target_id, "flags": self.flags}
        if self.cross_domain:
            out["multi_domain_index"] = self.cross_domain.multi_domain_index
            out["structural_risk"] = self.cross_domain.structural_risk_flag
        if self.narrative_alignment:
            out["narrative_alignment_score"] = self.narrative_alignment.alignment_score
        if self.donor_flow:
            out["political_capital_score"] = self.donor_flow.political_capital_score
        if self.cluster_cohesion:
            out["cluster_mean_bci"] = self.cluster_cohesion.mean_bci
        if self.lineage:
            out["lineage_span_years"] = self.lineage.span_years
        return out


class WFLSSystem:
    """
    Top-level WFLS system — mirrors FinancialIntelligenceSystem pattern.

    Manages:
    - Registry population (all WFLS data)
    - BCIEngine
    - All 6 agents
    - InfluenceGraph utilities

    Usage:
        wfls = WFLSSystem()
        wfls.load()                          # load all WFLS-001–006 data
        report = wfls.full_analysis("blackrock")
        big3 = wfls.score_big_three()
        path = wfls.trace_path("catholic_church_medieval", "blackrock")
    """

    def __init__(self) -> None:
        self.registry: Optional[WFLSRegistry] = None
        self._bci_engine: Optional[BCIEngine] = None
        self._lineage_agent: Optional[LineageTracerAgent] = None
        self._ownership_agent: Optional[OwnershipGraphAgent] = None
        self._correlation_agent: Optional[InfluenceCorrelationAgent] = None
        self._narrative_agent: Optional[NarrativeAlignmentAgent] = None
        self._donor_agent: Optional[DonorFlowAgent] = None
        self._cohesion_agent: Optional[CohesionScoringAgent] = None
        self._graph: Optional[InfluenceGraph] = None
        self._loaded = False

    # ── Lifecycle ──────────────────────────────────────

    def load(self, verbose: bool = True) -> "WFLSSystem":
        """
        Populate the registry and initialise all agents.
        Call this before any analysis method.
        """
        self.registry = populate_wfls_registry()
        self._init_agents()
        self._loaded = True
        if verbose:
            s = self.registry.summary()
            print(f"✅ WFLSSystem ready | {s['total_entities']} entities | "
                  f"{s['total_institutions']} institutions | "
                  f"{s['total_chains']} chains | {s['total_bci_scores']} BCI scores")
        return self

    def _init_agents(self) -> None:
        r = self.registry
        primary_net_id = "modern_finance_media_political_nexus"
        self._bci_engine = BCIEngine(r, primary_net_id)
        self._lineage_agent = LineageTracerAgent(r)
        self._ownership_agent = OwnershipGraphAgent(r)
        self._correlation_agent = InfluenceCorrelationAgent(r)
        self._narrative_agent = NarrativeAlignmentAgent(r)
        self._donor_agent = DonorFlowAgent(r)
        self._cohesion_agent = CohesionScoringAgent(r, primary_net_id)

        # Build influence graph from primary network
        net = r.networks.get(primary_net_id)
        if net:
            self._graph = InfluenceGraph(net)

    def _require_loaded(self) -> None:
        if not self._loaded:
            raise RuntimeError(
                "WFLSSystem not loaded. Call wfls.load() before running analysis."
            )

    # ── Full Analysis ──────────────────────────────────

    def full_analysis(
        self,
        target_id: str,
        cluster_ids: Optional[List[str]] = None,
        year: int = 2024,
    ) -> WFLSInfluenceReport:
        """
        Run all 6 agents against a target institution.

        Args:
            target_id: Institution ID (e.g. "blackrock").
            cluster_ids: Additional institutions for cohesion scoring context.
                         Defaults to all registered institutions.
            year: Reference year for BCI engine.

        Returns:
            WFLSInfluenceReport aggregating all agent outputs.
        """
        self._require_loaded()

        report = WFLSInfluenceReport(target_id=target_id)
        flags: List[str] = []

        # Agent 1: Lineage trace (only for FinancialEntity, not InstitutionProfile)
        if target_id in self.registry.entities:
            try:
                report.lineage = self._lineage_agent.trace(target_id, direction="full")
            except Exception as e:
                flags.append(f"LineageTracer warning: {e}")

        # Agent 2: Ownership graph (centered on target + related institutions)
        scope = cluster_ids or list(self.registry.institutions.keys())
        try:
            report.ownership = self._ownership_agent.build_graph(scope)
        except Exception as e:
            flags.append(f"OwnershipGraph warning: {e}")

        # Agents 3–5: Only for InstitutionProfile targets
        if target_id in self.registry.institutions:
            try:
                report.cross_domain = self._correlation_agent.analyze(target_id)
                if report.cross_domain.structural_risk_flag:
                    flags.append(
                        f"STRUCTURAL_RISK: {target_id} controls finance + media + politics simultaneously."
                    )
            except Exception as e:
                flags.append(f"InfluenceCorrelation warning: {e}")

            try:
                report.narrative_alignment = self._narrative_agent.analyze(target_id)
                if report.narrative_alignment.alignment_score >= 70:
                    flags.append(
                        f"NARRATIVE_CAPTURE: {target_id} alignment score "
                        f"{report.narrative_alignment.alignment_score:.0f}/100."
                    )
            except Exception as e:
                flags.append(f"NarrativeAlignment warning: {e}")

            try:
                report.donor_flow = self._donor_agent.analyze(target_id)
                if report.donor_flow.political_capital_score >= 70:
                    flags.append(
                        f"HIGH_POLITICAL_CAPITAL: {target_id} score "
                        f"{report.donor_flow.political_capital_score:.0f}/100."
                    )
            except Exception as e:
                flags.append(f"DonorFlow warning: {e}")

        # Agent 6: Cohesion scoring (target against cluster)
        cluster_for_scoring = [i for i in scope if i != target_id and i in self.registry.institutions]
        if cluster_for_scoring and target_id in self.registry.institutions:
            all_ids = [target_id] + cluster_for_scoring[:4]  # limit to manageable size
            try:
                report.cluster_cohesion = self._cohesion_agent.score_cluster(
                    f"{target_id}_cluster", all_ids, year
                )
            except Exception as e:
                flags.append(f"CohesionScoring warning: {e}")

        # Collect BCI scores involving target
        report.bci_scores = [
            s for s in self.registry.bci_scores
            if s.entity_a == target_id or s.entity_b == target_id
        ]

        report.flags = flags
        return report

    # ── Convenience methods ────────────────────────────

    def score_big_three(self, year: int = 2024) -> ClusterCohesionReport:
        """Score BCI for BlackRock, Vanguard, State Street cluster."""
        self._require_loaded()
        return self._cohesion_agent.score_big_three(year)

    def score_finance_media_nexus(self, year: int = 2024) -> ClusterCohesionReport:
        """Score BCI for the finance-media-political nexus."""
        self._require_loaded()
        return self._cohesion_agent.score_finance_media_nexus(year)

    def trace_lineage(
        self,
        start_entity_id: str,
        direction: str = "full",
    ) -> LineageTraceResult:
        """Trace wealth lineage from start_entity_id."""
        self._require_loaded()
        return self._lineage_agent.trace(start_entity_id, direction)

    def lineage_summary(self, chain_id: str = "western_banking_mainline") -> str:
        """Summarise the main dynastic chain."""
        self._require_loaded()
        return self._lineage_agent.summarise_chain(chain_id)

    def trace_path(self, source: str, target: str) -> Optional[Any]:
        """Trace influence graph path between two entities."""
        self._require_loaded()
        if self._graph is None:
            return None
        return self._graph.shortest_path(source, target)

    def top_influencers(self, n: int = 10) -> List[Any]:
        """Top-N most connected nodes in the influence graph."""
        self._require_loaded()
        if self._graph is None:
            return []
        return self._graph.top_influencers(n)

    def bci_pair(
        self,
        entity_a: str,
        entity_b: str,
        year: int = 2024,
    ) -> BCIReport:
        """Full BCI report for a specific pair."""
        self._require_loaded()
        return self._cohesion_agent.full_pair_report(entity_a, entity_b, year)

    def risk_profile(self, target_id: str) -> Dict[str, Any]:
        """Quick risk profile — summary without full agent run."""
        self._require_loaded()
        report = self.full_analysis(target_id)
        return report.summary()

    # ── Veritaxis module registry hook ─────────────────

    def to_veritaxis_registry_entry(self) -> Dict[str, Any]:
        """Emit module metadata for Veritaxis cognitive stack registration."""
        agent_hooks = {}
        for agent in [
            self._lineage_agent, self._ownership_agent, self._correlation_agent,
            self._narrative_agent, self._donor_agent, self._cohesion_agent,
        ]:
            if agent is not None:
                meta = agent.to_veritaxis_module()
                agent_hooks[meta["agent_id"]] = meta

        return {
            "module_id": "western_finance_lineage",
            "version": __version__,
            "layer": "layer_2_intelligence",
            "description": (
                "Western Financial Power Lineage & Influence Mapping System. "
                "Traces wealth from medieval Church capital (1200) to modern asset managers (2026). "
                "Computes Bank Cohesion Index (BCI) and cross-domain influence scores."
            ),
            "wfls_items_covered": ["WFLS-001", "WFLS-002", "WFLS-003", "WFLS-004",
                                    "WFLS-005", "WFLS-006", "WFLS-007", "WFLS-008"],
            "agents": agent_hooks,
            "integration_targets": [
                "financial_systems",   # WealthFlow, ObfuscationTactic
                "geo_pol",             # sovereign actors, chokepoints
                "intel_miner",         # OSINT feeds
                "politigon",           # political donation graphs
                "znie",                # financial crime detection
                "epstein_bridge",      # elite network mapping
            ],
        }

    def __repr__(self) -> str:
        status = "loaded" if self._loaded else "not loaded (call .load())"
        return f"WFLSSystem({status})"


# ── Module-level exports ───────────────────────────────

__all__ = [
    # System
    "WFLSSystem",
    "WFLSInfluenceReport",
    # Data
    "WFLSRegistry",
    "populate_wfls_registry",
    # Models
    "FinancialEntity",
    "InstitutionProfile",
    "DynasticChain",
    "InfluenceNetwork",
    "BCIScore",
    "FinancialEra",
    # Engine
    "BCIEngine",
    "BCIReport",
    # Agents
    "LineageTracerAgent",
    "OwnershipGraphAgent",
    "InfluenceCorrelationAgent",
    "NarrativeAlignmentAgent",
    "DonorFlowAgent",
    "CohesionScoringAgent",
    # Graph
    "InfluenceGraph",
]
