"""ExtractionAnalyzerAgent — calculates CEI across regions and time (CEKS-007)."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from ..extraction_engine import ExtractionEngine, ExtractionReport
from ..models import CEKSRegistry, ColonialEra


@dataclass
class ExtractionAnalysisResult:
    colony_id:    str
    cei:          float
    severity:     str
    top_mechanisms: List[str]
    worst_event:  Optional[str]
    era_breakdown: Dict[str, float]
    report:       ExtractionReport


class ExtractionAnalyzerAgent:
    """Calculates and ranks CEI scores across colonies and eras."""

    def __init__(self, registry: CEKSRegistry):
        self._r = registry
        self._engine = ExtractionEngine(registry)

    def analyze(self, colony_id: str) -> ExtractionAnalysisResult:
        report = self._engine.full_report(colony_id)
        events = self._r.get_events_by_colony(colony_id)
        mechanisms = [e.mechanism.value for e in events]
        mech_freq: Dict[str, int] = {}
        for m in mechanisms:
            mech_freq[m] = mech_freq.get(m, 0) + 1
        top_mechs = sorted(mech_freq, key=lambda k: mech_freq[k], reverse=True)[:3]

        worst = max(events, key=lambda e: e.gdp_impact_pct, default=None)
        era_breakdown: Dict[str, float] = {}
        for e in events:
            era_breakdown[e.era.value] = era_breakdown.get(e.era.value, 0.0) + e.magnitude_usd_b

        return ExtractionAnalysisResult(
            colony_id=colony_id, cei=report.cei, severity=report.severity,
            top_mechanisms=top_mechs,
            worst_event=worst.event_id if worst else None,
            era_breakdown=era_breakdown,
            report=report,
        )

    def rank_all(self) -> List[Tuple[str, float]]:
        return self._engine.rank_by_cei()

    def severe_cases(self) -> List[str]:
        return [cid for cid, score in self.rank_all() if score >= 81.0]

    def era_analysis(self, era: ColonialEra) -> Dict:
        events = self._r.get_events_by_era(era)
        if not events:
            return {"era": era.value, "event_count": 0}
        total = sum(e.magnitude_usd_b for e in events)
        colonies = list({e.colony_id for e in events})
        avg_gdp = sum(e.gdp_impact_pct for e in events) / len(events)
        return {
            "era":          era.value,
            "event_count":  len(events),
            "colonies":     colonies,
            "total_extracted_usd_b": total,
            "avg_gdp_impact_pct":    round(avg_gdp, 2),
        }
