"""LaborConstraintAgent — MSC-003: Incarceration & Labor Market Restriction."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional
from ..models import LaborSystem, MSCRegistry


@dataclass
class LaborConstraintReport:
    system_id:                    str
    jurisdiction:                 str
    constraint_type:              str
    incarceration_rate_per_100k:  float
    labor_participation_post_pct: float
    wage_delta_pct:               float
    program_utilization_pct:      float
    exploitation_index:           float   # composite 0–100
    flags:                        List[str]
    notes:                        str = ""

    def summary(self) -> Dict:
        return {
            "system_id":         self.system_id,
            "jurisdiction":      self.jurisdiction,
            "constraint_type":   self.constraint_type,
            "exploitation_index": self.exploitation_index,
            "flags":             self.flags,
        }


class LaborConstraintAgent:
    """Scores labor market constraint systems by exploitation intensity."""

    THRESHOLDS = {
        "high_incarceration": 500.0,  # per 100k
        "low_post_release":    35.0,  # % employment
        "severe_wage_gap":     30.0,  # % below comparable free labor
        "high_program_util":   60.0,  # % in work programs
    }

    def __init__(self, registry: MSCRegistry):
        self.registry = registry

    def analyse(self, system_id: str) -> Optional[LaborConstraintReport]:
        ls = self.registry.labor_systems.get(system_id)
        if ls is None:
            return None
        ei = self._exploitation_index(ls)
        flags = self._flags(ls)
        return LaborConstraintReport(
            system_id=ls.system_id,
            jurisdiction=ls.jurisdiction,
            constraint_type=ls.constraint_type.value,
            incarceration_rate_per_100k=ls.incarceration_rate_per_100k,
            labor_participation_post_pct=ls.labor_participation_post_pct,
            wage_delta_pct=ls.wage_delta_pct,
            program_utilization_pct=ls.program_utilization_pct,
            exploitation_index=ei,
            flags=flags,
            notes=ls.notes,
        )

    def analyse_all(self) -> List[LaborConstraintReport]:
        return [r for sid in self.registry.labor_systems if (r := self.analyse(sid))]

    def rank_by_exploitation(self) -> List[LaborConstraintReport]:
        return sorted(self.analyse_all(), key=lambda r: r.exploitation_index, reverse=True)

    def critical_cases(self) -> List[LaborConstraintReport]:
        return [r for r in self.analyse_all() if r.exploitation_index >= 70]

    # ── Internal ──────────────────────────────────────────────────────────────

    def _exploitation_index(self, ls: LaborSystem) -> float:
        """Composite index: incarceration rate, post-release barrier, wage suppression."""
        inc_score = min(100.0, ls.incarceration_rate_per_100k / 10.0)
        post_score = max(0.0, 100 - ls.labor_participation_post_pct * 2)
        wage_score = min(100.0, ls.wage_delta_pct * 2)
        util_score = min(100.0, ls.program_utilization_pct)
        return round((inc_score + post_score + wage_score + util_score) / 4, 2)

    def _flags(self, ls: LaborSystem) -> List[str]:
        flags = []
        if ls.incarceration_rate_per_100k >= self.THRESHOLDS["high_incarceration"]:
            flags.append("HIGH_INCARCERATION_RATE")
        if ls.labor_participation_post_pct <= self.THRESHOLDS["low_post_release"]:
            flags.append("POST_RELEASE_EXCLUSION")
        if ls.wage_delta_pct >= self.THRESHOLDS["severe_wage_gap"]:
            flags.append("SEVERE_WAGE_SUPPRESSION")
        if ls.program_utilization_pct >= self.THRESHOLDS["high_program_util"]:
            flags.append("CAPTIVE_LABOR_POOL")
        if (ls.incarceration_rate_per_100k >= 600
                and ls.program_utilization_pct >= 60):
            flags.append("PRISON_INDUSTRIAL_COMPLEX")
        return flags
