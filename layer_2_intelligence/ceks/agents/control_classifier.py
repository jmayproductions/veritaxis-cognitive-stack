"""ControlClassifierAgent — determines control type per region (CEKS-007)."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional

from ..extraction_engine import ExtractionEngine, ControlClassification
from ..models import CEKSRegistry, ControlType


@dataclass
class ControlReport:
    colony_id:      str
    primary:        str
    secondary:      Optional[str]
    control_score:  float
    flags:          List[str]
    label:          str
    trajectory:     str   # "historical" | "neo_colonial" | "independent"


class ControlClassifierAgent:
    """Classifies and ranks control mechanisms across colonies."""

    def __init__(self, registry: CEKSRegistry):
        self._r = registry
        self._engine = ExtractionEngine(registry)

    def classify(self, colony_id: str) -> ControlReport:
        cc = self._engine.classify_control(colony_id)
        if not cc:
            return ControlReport(
                colony_id=colony_id, primary="unknown", secondary=None,
                control_score=0.0, flags=[], label="No data", trajectory="unknown",
            )
        if cc.primary == ControlType.FINANCIAL_CONTROL:
            trajectory = "neo_colonial"
        elif cc.primary in (ControlType.DIRECT_RULE, ControlType.CORPORATE_RULE):
            trajectory = "historical"
        else:
            trajectory = "transitional"

        return ControlReport(
            colony_id=colony_id,
            primary=cc.primary.value,
            secondary=cc.secondary.value if cc.secondary else None,
            control_score=cc.control_score,
            flags=cc.flags,
            label=cc.label(),
            trajectory=trajectory,
        )

    def classify_all(self) -> List[ControlReport]:
        seen = set()
        reports = []
        for a in self._r.control_assessments.values():
            if a.colony_id not in seen:
                reports.append(self.classify(a.colony_id))
                seen.add(a.colony_id)
        return sorted(reports, key=lambda r: r.control_score, reverse=True)

    def neo_colonial_cases(self) -> List[ControlReport]:
        return [r for r in self.classify_all() if r.trajectory == "neo_colonial"]

    def control_type_distribution(self) -> Dict[str, int]:
        dist: Dict[str, int] = {}
        for r in self.classify_all():
            dist[r.primary] = dist.get(r.primary, 0) + 1
        return dist
