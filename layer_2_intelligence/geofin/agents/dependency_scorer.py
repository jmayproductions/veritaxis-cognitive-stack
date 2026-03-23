"""
GEOFIN Agent 2: Dependency Ratio Scoring (GEOFIN-008).

Scores modern financial dependency of nations and detects
continuity between historical extraction and modern dependence.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple

from ..models import GEOFINRegistry, DependencyScore, ExtractionSeverity
from ..extraction_engine import ExtractionEngine


@dataclass
class DependencyReport:
    """Full dependency analysis for a nation."""
    nation_id:       str
    drs:             DependencyScore
    risk_level:      str        # "low", "moderate", "high", "critical"
    flags:           List[str]  = field(default_factory=list)
    recommendations: List[str]  = field(default_factory=list)


class DependencyScorer:
    """
    GEOFIN-008 Agent 2: Dependency Ratio Scoring.

    DRS = (debt_to_gdp * 0.4) + (trade_concentration * 0.3) + (foreign_ownership * 0.3)
    """

    THRESHOLDS = {"critical": 75.0, "high": 50.0, "moderate": 25.0}

    def __init__(self, registry: GEOFINRegistry) -> None:
        self.registry = registry
        self._engine = ExtractionEngine(registry)

    def score(self, nation_id: str) -> DependencyScore:
        """Return pre-computed or registry DRS."""
        if nation_id in self.registry.dependency_scores:
            return self.registry.dependency_scores[nation_id]
        raise KeyError(
            f"No DRS data for '{nation_id}'. Compute via ExtractionEngine.compute_drs()."
        )

    def report(self, nation_id: str) -> DependencyReport:
        """Full dependency report with flags and recommendations."""
        drs = self.score(nation_id)
        risk_level = self._classify(drs.drs)

        flags: List[str] = []
        recommendations: List[str] = []

        if drs.debt_to_gdp_score >= 70:
            flags.append(f"HIGH_DEBT_RATIO: Debt-to-GDP component {drs.debt_to_gdp_score:.0f}/100.")
            recommendations.append(
                "Diversify debt instruments; reduce reliance on conditional foreign lending."
            )
        if drs.trade_concentration_score >= 70:
            flags.append("TRADE_CONCENTRATION: Heavy reliance on narrow trade partner set.")
            recommendations.append("Expand trading partner diversification; build regional blocs.")
        if drs.foreign_ownership_score >= 70:
            flags.append("FOREIGN_OWNERSHIP_RISK: High foreign control of domestic strategic assets.")
            recommendations.append("Consider strategic sector protection legislation.")

        if risk_level in ("high", "critical"):
            hei = self.registry.extraction_scores.get(nation_id)
            if hei and hei.raw_hei >= 75:
                flags.append(
                    "HISTORICAL_CONTINUITY: High historical extraction + high modern dependency "
                    "— pattern consistent with colonial-to-financial imperialism transition."
                )
                recommendations.append(
                    "Review post-colonial financial integration agreements for asymmetric conditions."
                )

        return DependencyReport(
            nation_id=nation_id,
            drs=drs,
            risk_level=risk_level,
            flags=flags,
            recommendations=recommendations,
        )

    def rank_by_drs(self, nation_ids: List[str], top_n: int = 10) -> List[Tuple[str, float]]:
        """Rank nations by DRS, highest dependency first."""
        results = []
        for nid in nation_ids:
            try:
                results.append((nid, self.score(nid).drs))
            except KeyError:
                pass
        return sorted(results, key=lambda x: x[1], reverse=True)[:top_n]

    def _classify(self, score: float) -> str:
        if score >= self.THRESHOLDS["critical"]:
            return "critical"
        elif score >= self.THRESHOLDS["high"]:
            return "high"
        elif score >= self.THRESHOLDS["moderate"]:
            return "moderate"
        return "low"

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "geofin_dependency_scorer",
            "name": "Financial Dependency Ratio Scorer",
            "layer": "layer_2_intelligence",
            "module": "geofin",
            "primary_method": "score",
            "output_type": "DependencyScore",
        }
