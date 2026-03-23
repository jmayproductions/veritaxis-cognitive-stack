"""
MSC — Modern Soft Colonialism & Capital-Driven Control Systems.

Public facade: MSCSystem
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .models import MSCRegistry, SCISScore, SCISSeverity, Sector, ControlAxis
from .data_loader import populate_msc_registry
from .scoring_engine import SCISEngine, SCISReport, InfluenceMapEntry
from .agents import (
    DebtAnalysisAgent,
    LaborConstraintAgent,
    ContractAuditAgent,
    PlatformDependencyAgent,
    SupplyChainAgent,
    NarrativeAuditAgent,
    SCISScoringAgent,
)
from .agents.debt_analysis_agent import DebtAnalysisReport
from .agents.labor_constraint_agent import LaborConstraintReport
from .agents.contract_audit_agent import ContractAuditReport
from .agents.platform_dependency_agent import PlatformDependencyReport
from .agents.supply_chain_agent import SupplyChainReport
from .agents.narrative_audit_agent import NarrativeAuditReport
from .agents.scis_scoring_agent import SCISSummaryReport

__all__ = ["MSCSystem"]

VERSION = "1.0.0"
MODULE_ID = "msc"


class MSCSystem:
    """Unified facade for the MSC module.

    Usage::

        msc = MSCSystem()
        msc.load()
        print(msc.rank_by_scis())
        print(msc.full_report("sc_005_nigeria").summary())
    """

    def __init__(self) -> None:
        self.registry: MSCRegistry = MSCRegistry()
        self._engine:  Optional[SCISEngine] = None

        # Agents (initialised after load)
        self.debt_agent:     Optional[DebtAnalysisAgent]     = None
        self.labor_agent:    Optional[LaborConstraintAgent]  = None
        self.contract_agent: Optional[ContractAuditAgent]    = None
        self.platform_agent: Optional[PlatformDependencyAgent] = None
        self.supply_agent:   Optional[SupplyChainAgent]      = None
        self.narrative_agent: Optional[NarrativeAuditAgent]  = None
        self.scis_agent:     Optional[SCISScoringAgent]      = None

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self, verbose: bool = True) -> "MSCSystem":
        """Populate registry and initialise all agents."""
        self.registry = populate_msc_registry()
        self._engine  = SCISEngine(self.registry)

        self.debt_agent     = DebtAnalysisAgent(self.registry)
        self.labor_agent    = LaborConstraintAgent(self.registry)
        self.contract_agent = ContractAuditAgent(self.registry)
        self.platform_agent = PlatformDependencyAgent(self.registry)
        self.supply_agent   = SupplyChainAgent(self.registry)
        self.narrative_agent = NarrativeAuditAgent(self.registry)
        self.scis_agent     = SCISScoringAgent(self.registry)

        if verbose:
            s = self.registry.summary()
            print(f"[MSC] loaded — {s['scis_scores']} cases, "
                  f"{s['entities']} entities, "
                  f"{s['debt']} debt / {s['labor']} labor / "
                  f"{s['contracts']} contract / {s['platforms']} platform / "
                  f"{s['supply_chains']} supply / {s['narratives']} narrative systems")
        return self

    # ── SCIS scoring ──────────────────────────────────────────────────────────

    def rank_by_scis(self) -> List[Tuple[str, float]]:
        return self._engine.rank_by_scis()

    def full_report(self, case_id: str) -> Optional[SCISReport]:
        return self._engine.full_report(case_id)

    def entrenched_cases(self) -> List[str]:
        return self.scis_agent.entrenched_cases()

    def summary_report(self) -> SCISSummaryReport:
        return self.scis_agent.summary_report()

    def mean_scis(self) -> float:
        return self.summary_report().mean_scis

    def highest_scis(self) -> Optional[Tuple[str, float]]:
        return self.scis_agent.highest_scis()

    def cases_above(self, threshold: float) -> List[Tuple[str, float]]:
        return self.scis_agent.cases_above(threshold)

    # ── Debt analysis ─────────────────────────────────────────────────────────

    def debt_report(self, system_id: str) -> Optional[DebtAnalysisReport]:
        return self.debt_agent.analyse(system_id)

    def debt_trap_cases(self) -> List[DebtAnalysisReport]:
        return self.debt_agent.debt_trap_cases()

    def rank_by_conditionality(self) -> List[DebtAnalysisReport]:
        return self.debt_agent.rank_by_conditionality()

    # ── Labor analysis ────────────────────────────────────────────────────────

    def labor_report(self, system_id: str) -> Optional[LaborConstraintReport]:
        return self.labor_agent.analyse(system_id)

    def critical_labor_cases(self) -> List[LaborConstraintReport]:
        return self.labor_agent.critical_cases()

    def rank_by_exploitation(self) -> List[LaborConstraintReport]:
        return self.labor_agent.rank_by_exploitation()

    # ── Contract analysis ─────────────────────────────────────────────────────

    def contract_report(self, system_id: str) -> Optional[ContractAuditReport]:
        return self.contract_agent.audit(system_id)

    def exploitative_contracts(self, threshold: float = 70.0) -> List[ContractAuditReport]:
        return self.contract_agent.exploitative_cases(threshold)

    def rank_by_capture(self) -> List[ContractAuditReport]:
        return self.contract_agent.rank_by_capture()

    # ── Platform analysis ─────────────────────────────────────────────────────

    def platform_report(self, system_id: str) -> Optional[PlatformDependencyReport]:
        return self.platform_agent.assess(system_id)

    def high_lock_in_cases(self, threshold: float = 65.0) -> List[PlatformDependencyReport]:
        return self.platform_agent.high_risk_cases(threshold)

    def rank_by_lock_in(self) -> List[PlatformDependencyReport]:
        return self.platform_agent.rank_by_lock_in()

    # ── Supply chain analysis ─────────────────────────────────────────────────

    def supply_report(self, system_id: str) -> Optional[SupplyChainReport]:
        return self.supply_agent.assess(system_id)

    def critical_supply_cases(self, threshold: float = 70.0) -> List[SupplyChainReport]:
        return self.supply_agent.critical_cases(threshold)

    def rank_by_supply_pressure(self) -> List[SupplyChainReport]:
        return self.supply_agent.rank_by_pressure()

    # ── Narrative analysis ────────────────────────────────────────────────────

    def narrative_report(self, system_id: str) -> Optional[NarrativeAuditReport]:
        return self.narrative_agent.audit(system_id)

    def high_capture_narratives(self, threshold: float = 70.0) -> List[NarrativeAuditReport]:
        return self.narrative_agent.high_capture_cases(threshold)

    def mean_narrative_capture(self) -> float:
        return self.narrative_agent.mean_capture_score()

    # ── Influence map & cross-module ──────────────────────────────────────────

    def influence_map(self) -> List[InfluenceMapEntry]:
        return self._engine.compute_influence_map()

    def cross_module_flags(self) -> Dict[str, List[str]]:
        return self._engine.cross_module_flags()

    def dominant_axis_distribution(self) -> Dict[str, int]:
        return self._engine.dominant_axis_distribution()

    # ── Veritaxis registry integration ────────────────────────────────────────

    def to_veritaxis_registry_entry(self) -> Dict:
        sr = self.summary_report()
        return {
            "module_id":   MODULE_ID,
            "version":     VERSION,
            "description": "Modern Soft Colonialism & Capital-Driven Control Systems",
            "algorithm":   "SCIS = mean(debt, labor, contract, platform, narrative, supply_chain)",
            "severity_bands": {
                "LOW":        "0–20",
                "MODERATE":   "21–50",
                "HIGH":       "51–80",
                "ENTRENCHED": "81–100",
            },
            "stats": {
                "total_cases":     sr.total_cases,
                "mean_scis":       sr.mean_scis,
                "entrenched":      sr.entrenched_cases,
                "dominant_axis":   sr.dominant_axis,
            },
            "agents": {
                "DebtAnalysisAgent":       "MSC-002 sovereign/structural debt dependency",
                "LaborConstraintAgent":    "MSC-003 incarceration & labor market restriction",
                "ContractAuditAgent":      "MSC-004 creative & contractual control",
                "PlatformDependencyAgent": "MSC-005 platform capitalism & data lock-in",
                "SupplyChainAgent":        "MSC-006 supply chain labor arbitrage",
                "NarrativeAuditAgent":     "MSC-007 media ownership & frame capture",
                "SCISScoringAgent":        "MSC-008 SCIS aggregation & portfolio ranking",
            },
            "integration_targets": ["ceks", "geofin", "wfls", "fallax_core"],
            "cross_module_flags": self.cross_module_flags(),
        }
