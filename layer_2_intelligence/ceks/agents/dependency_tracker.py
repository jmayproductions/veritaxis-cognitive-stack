"""DependencyTrackerAgent — computes DRS and tracks dependency shifts (CEKS-007)."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Tuple

from ..extraction_engine import ExtractionEngine
from ..models import CEKSRegistry

THRESHOLDS = {"critical": 75.0, "high": 50.0, "moderate": 25.0}


@dataclass
class DependencyReport:
    colony_id:    str
    drs:          float
    risk_level:   str
    components:   Dict[str, float]
    flags:        List[str]
    recommendations: List[str]


class DependencyTrackerAgent:
    """Tracks and analyzes modern financial dependency ratios."""

    def __init__(self, registry: CEKSRegistry):
        self._r = registry
        self._engine = ExtractionEngine(registry)

    def report(self, colony_id: str) -> DependencyReport:
        drs_score = self._r.drs_scores.get(colony_id)
        if not drs_score:
            return DependencyReport(
                colony_id=colony_id, drs=0.0, risk_level="no_data",
                components={}, flags=[], recommendations=["Gather DRS data"],
            )
        drs = drs_score.drs
        if drs >= THRESHOLDS["critical"]:
            risk = "critical"
        elif drs >= THRESHOLDS["high"]:
            risk = "high"
        elif drs >= THRESHOLDS["moderate"]:
            risk = "moderate"
        else:
            risk = "low"

        flags: List[str] = []
        if drs_score.foreign_debt_score >= 70:
            flags.append("SEVERE_FOREIGN_DEBT")
        if drs_score.currency_control_score >= 70:
            flags.append("CURRENCY_SOVEREIGNTY_LOST")
        if drs_score.foreign_ownership_score >= 75:
            flags.append("STRATEGIC_ASSETS_FOREIGN_OWNED")
        if drs_score.import_dependency_score >= 60:
            flags.append("HIGH_IMPORT_DEPENDENCY")

        # Check historical continuity
        cei = self._r.cei_scores.get(colony_id)
        if cei and cei.raw_cei >= 60 and drs >= 50:
            flags.append("HISTORICAL_CONTINUITY_OF_EXTRACTION")

        recs: List[str] = []
        if drs >= 60:
            recs.append("Pursue currency reserve diversification")
            recs.append("Restrict strategic asset foreign ownership")
        if drs_score.import_dependency_score >= 50:
            recs.append("Develop domestic manufacturing capacity")
        if not flags:
            recs.append("Maintain current diversification trajectory")

        return DependencyReport(
            colony_id=colony_id, drs=drs, risk_level=risk,
            components={
                "foreign_debt":      drs_score.foreign_debt_score,
                "import_dependency": drs_score.import_dependency_score,
                "currency_control":  drs_score.currency_control_score,
                "foreign_ownership": drs_score.foreign_ownership_score,
            },
            flags=flags, recommendations=recs,
        )

    def rank_by_drs(self) -> List[Tuple[str, float]]:
        return self._engine.rank_by_drs()

    def critical_cases(self) -> List[str]:
        return [cid for cid, drs in self.rank_by_drs() if drs >= THRESHOLDS["critical"]]

    def all_reports(self) -> List[DependencyReport]:
        return [self.report(cid) for cid in self._r.drs_scores]
