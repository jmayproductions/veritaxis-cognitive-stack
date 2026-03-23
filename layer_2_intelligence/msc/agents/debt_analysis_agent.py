"""DebtAnalysisAgent — MSC-002: Sovereign & Structural Debt Dependency."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional
from ..models import DebtSystem, MSCRegistry, SCISSeverity


@dataclass
class DebtAnalysisReport:
    system_id:           str
    debtor_id:           str
    debt_service_ratio:  float
    conditionality_index: float
    refinance_frequency: float
    total_debt_usd_b:    float
    risk_level:          str
    flags:               List[str]
    creditor_ids:        List[str]
    notes:               str = ""

    def summary(self) -> Dict:
        return {
            "system_id":           self.system_id,
            "debtor_id":           self.debtor_id,
            "debt_service_ratio":  self.debt_service_ratio,
            "conditionality_index": self.conditionality_index,
            "risk_level":          self.risk_level,
            "flags":               self.flags,
        }


class DebtAnalysisAgent:
    """Analyses debt systems for structural dependency and conditionality capture."""

    THRESHOLDS = {
        "debt_trap":        85.0,   # debt_service_ratio → DEBT_TRAP
        "high_cond":        65.0,   # conditionality_index → HIGH_CONDITIONALITY
        "churn":            2.0,    # refinance_frequency → REFINANCING_CHURN
    }

    def __init__(self, registry: MSCRegistry):
        self.registry = registry

    def analyse(self, system_id: str) -> Optional[DebtAnalysisReport]:
        ds = self.registry.debt_systems.get(system_id)
        if ds is None:
            return None
        flags = self._flags(ds)
        risk = self._risk(ds)
        return DebtAnalysisReport(
            system_id=ds.system_id,
            debtor_id=ds.debtor_id,
            debt_service_ratio=ds.debt_service_ratio,
            conditionality_index=ds.conditionality_index,
            refinance_frequency=ds.refinance_frequency,
            total_debt_usd_b=ds.total_debt_usd_b,
            risk_level=risk,
            flags=flags,
            creditor_ids=ds.creditor_ids,
            notes=ds.notes,
        )

    def analyse_all(self) -> List[DebtAnalysisReport]:
        return [r for sid in self.registry.debt_systems if (r := self.analyse(sid))]

    def rank_by_conditionality(self) -> List[DebtAnalysisReport]:
        return sorted(self.analyse_all(), key=lambda r: r.conditionality_index, reverse=True)

    def debt_trap_cases(self) -> List[DebtAnalysisReport]:
        return [r for r in self.analyse_all()
                if r.debt_service_ratio >= self.THRESHOLDS["debt_trap"]]

    def _flags(self, ds: DebtSystem) -> List[str]:
        flags = []
        if ds.debt_service_ratio >= self.THRESHOLDS["debt_trap"]:
            flags.append("DEBT_TRAP")
        if ds.conditionality_index >= self.THRESHOLDS["high_cond"]:
            flags.append("HIGH_CONDITIONALITY")
        if ds.refinance_frequency >= self.THRESHOLDS["churn"]:
            flags.append("REFINANCING_CHURN")
        if len(ds.creditor_ids) == 1:
            flags.append("SINGLE_CREDITOR_DEPENDENCY")
        if ds.debt_service_ratio >= 90 and ds.conditionality_index >= 60:
            flags.append("STRUCTURAL_ADJUSTMENT_LOCK_IN")
        return flags

    def _risk(self, ds: DebtSystem) -> str:
        score = (ds.debt_service_ratio + ds.conditionality_index) / 2
        if score >= 80:
            return "CRITICAL"
        elif score >= 60:
            return "HIGH"
        elif score >= 35:
            return "MODERATE"
        return "LOW"
