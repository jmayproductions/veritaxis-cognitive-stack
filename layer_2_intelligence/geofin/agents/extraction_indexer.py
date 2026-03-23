"""
GEOFIN Agent 3: Historical Extraction Index (GEOFIN-008).

Computes and ranks HEI scores; summarizes playbook completion
and era-level extraction statistics.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

from ..models import GEOFINRegistry, ExtractionScore, ExtractionSeverity, ImperialEra
from ..extraction_engine import ExtractionEngine, ExtractionReport


class ExtractionIndexer:
    """
    GEOFIN-008 Agent 3: Historical Extraction Index.

    Thin orchestration layer over ExtractionEngine for agent-pattern consistency.
    """

    def __init__(self, registry: GEOFINRegistry) -> None:
        self.registry = registry
        self._engine = ExtractionEngine(registry)

    def index(self, nation_id: str) -> ExtractionScore:
        """Compute or retrieve HEI for a nation."""
        return self._engine.compute_hei(nation_id)

    def full_report(self, nation_id: str) -> ExtractionReport:
        """Full extraction analysis report."""
        return self._engine.full_report(nation_id)

    def rank_all(self) -> List[Tuple[str, float]]:
        """Rank all registered target nations by HEI."""
        return self._engine.rank_by_hei()

    def critical_cases(self) -> List[str]:
        """Return nation IDs where extraction severity is CRITICAL."""
        return [
            nation_id
            for nation_id, _ in self._engine.rank_by_hei()
            if self.registry.extraction_scores.get(nation_id) and
               self.registry.extraction_scores[nation_id].severity == ExtractionSeverity.CRITICAL
        ]

    def era_summary(self, era: ImperialEra) -> Dict:
        """Summary of extraction events for a specific imperial era."""
        events = self.registry.get_events_by_era(era)
        targets = {ev.target_id for ev in events}
        avg_impact = (
            sum(ev.gdp_impact_pct for ev in events) / len(events) if events else 0.0
        )
        return {
            "era": era.value,
            "event_count": len(events),
            "targets_affected": list(targets),
            "mechanisms": list({ev.mechanism.value for ev in events}),
            "avg_gdp_impact_pct": round(avg_impact, 2),
        }

    def playbook_completion_map(self) -> Dict[str, float]:
        """Return playbook completion % for each registered instance."""
        return {
            pid: pi.completion_pct
            for pid, pi in self.registry.playbook_instances.items()
        }

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "geofin_extraction_indexer",
            "name": "Historical Extraction Indexer",
            "layer": "layer_2_intelligence",
            "module": "geofin",
            "primary_method": "full_report",
            "output_type": "ExtractionReport",
        }
