"""SupplyChainAgent — MSC-006: Corporate Supply Chains & Labor Arbitrage."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional
from ..models import SupplyChainSystem, MSCRegistry


@dataclass
class SupplyChainReport:
    system_id:           str
    buyer_id:            str
    supplier_region:     str
    mechanism:           str
    supplier_margin_pct: float
    wage_index:          float
    switching_cost_score: float
    buyer_concentration: float
    pressure_score:      float   # 0–100
    flags:               List[str]
    notes:               str = ""

    def summary(self) -> Dict:
        return {
            "system_id":      self.system_id,
            "buyer_id":       self.buyer_id,
            "supplier_region": self.supplier_region,
            "pressure_score": self.pressure_score,
            "flags":          self.flags,
        }


class SupplyChainAgent:
    """Evaluates supply chain power asymmetry and labor wage suppression."""

    THRESHOLDS = {
        "thin_margin":          5.0,    # supplier_margin_pct → exploitative
        "low_wage":            40.0,    # wage_index → below living wage
        "low_switching_cost":  25.0,    # buyer can walk → suppresses wages
        "high_concentration":  65.0,    # buyer concentration → monopsony risk
    }

    def __init__(self, registry: MSCRegistry):
        self.registry = registry

    def assess(self, system_id: str) -> Optional[SupplyChainReport]:
        sc = self.registry.supply_chains.get(system_id)
        if sc is None:
            return None
        score = self._pressure_score(sc)
        flags = self._flags(sc)
        return SupplyChainReport(
            system_id=sc.system_id,
            buyer_id=sc.buyer_id,
            supplier_region=sc.supplier_region,
            mechanism=sc.mechanism.value,
            supplier_margin_pct=sc.supplier_margin_pct,
            wage_index=sc.wage_index,
            switching_cost_score=sc.switching_cost_score,
            buyer_concentration=sc.buyer_concentration,
            pressure_score=score,
            flags=flags,
            notes=sc.notes,
        )

    def assess_all(self) -> List[SupplyChainReport]:
        return [r for sid in self.registry.supply_chains if (r := self.assess(sid))]

    def rank_by_pressure(self) -> List[SupplyChainReport]:
        return sorted(self.assess_all(), key=lambda r: r.pressure_score, reverse=True)

    def critical_cases(self, threshold: float = 70.0) -> List[SupplyChainReport]:
        return [r for r in self.assess_all() if r.pressure_score >= threshold]

    # ── Internal ──────────────────────────────────────────────────────────────

    def _pressure_score(self, sc: SupplyChainSystem) -> float:
        margin_score = max(0.0, 100 - sc.supplier_margin_pct * 5)
        wage_score   = max(0.0, 100 - sc.wage_index)
        switch_score = max(0.0, 100 - sc.switching_cost_score)
        conc_score   = sc.buyer_concentration
        return round((margin_score + wage_score + switch_score + conc_score) / 4, 2)

    def _flags(self, sc: SupplyChainSystem) -> List[str]:
        flags = []
        if sc.supplier_margin_pct <= self.THRESHOLDS["thin_margin"]:
            flags.append("MARGIN_EXPLOITATION")
        if sc.wage_index <= self.THRESHOLDS["low_wage"]:
            flags.append("BELOW_LIVING_WAGE")
        if sc.switching_cost_score <= self.THRESHOLDS["low_switching_cost"]:
            flags.append("SUPPLIER_DISPOSABILITY")
        if sc.buyer_concentration >= self.THRESHOLDS["high_concentration"]:
            flags.append("BUYER_MONOPSONY")
        if sc.wage_index <= 30 and sc.buyer_concentration >= 70:
            flags.append("RACE_TO_BOTTOM_DYNAMIC")
        return flags
