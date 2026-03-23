"""PlatformDependencyAgent — MSC-005: Platform Capitalism & Data Control."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional
from ..models import PlatformSystem, MSCRegistry


@dataclass
class PlatformDependencyReport:
    system_id:              str
    platform_id:            str
    mechanism:              str
    platform_revenue_share: float
    reach_volatility:       float
    data_portability_score: float
    concentration_index:    float
    lock_in_score:          float    # 0–100
    flags:                  List[str]
    notes:                  str = ""

    def summary(self) -> Dict:
        return {
            "system_id":      self.system_id,
            "platform_id":    self.platform_id,
            "lock_in_score":  self.lock_in_score,
            "mechanism":      self.mechanism,
            "flags":          self.flags,
        }


class PlatformDependencyAgent:
    """Assesses platform lock-in and creator dependency risk."""

    THRESHOLDS = {
        "low_portability":      30.0,
        "high_concentration":   70.0,
        "high_volatility":      60.0,
        "low_creator_share":    50.0,   # platform_revenue_share > 50 → creator gets <50%
    }

    def __init__(self, registry: MSCRegistry):
        self.registry = registry

    def assess(self, system_id: str) -> Optional[PlatformDependencyReport]:
        ps = self.registry.platform_systems.get(system_id)
        if ps is None:
            return None
        score = self._lock_in_score(ps)
        flags = self._flags(ps)
        return PlatformDependencyReport(
            system_id=ps.system_id,
            platform_id=ps.platform_id,
            mechanism=ps.mechanism.value,
            platform_revenue_share=ps.platform_revenue_share,
            reach_volatility=ps.reach_volatility,
            data_portability_score=ps.data_portability_score,
            concentration_index=ps.concentration_index,
            lock_in_score=score,
            flags=flags,
            notes=ps.notes,
        )

    def assess_all(self) -> List[PlatformDependencyReport]:
        return [r for sid in self.registry.platform_systems if (r := self.assess(sid))]

    def rank_by_lock_in(self) -> List[PlatformDependencyReport]:
        return sorted(self.assess_all(), key=lambda r: r.lock_in_score, reverse=True)

    def high_risk_cases(self, threshold: float = 65.0) -> List[PlatformDependencyReport]:
        return [r for r in self.assess_all() if r.lock_in_score >= threshold]

    # ── Internal ──────────────────────────────────────────────────────────────

    def _lock_in_score(self, ps: PlatformSystem) -> float:
        portability_risk = max(0.0, 100 - ps.data_portability_score)
        concentration    = ps.concentration_index
        volatility       = ps.reach_volatility
        share_capture    = ps.platform_revenue_share
        return round((portability_risk + concentration + volatility + share_capture) / 4, 2)

    def _flags(self, ps: PlatformSystem) -> List[str]:
        flags = []
        if ps.data_portability_score <= self.THRESHOLDS["low_portability"]:
            flags.append("DATA_LOCK_IN")
        if ps.concentration_index >= self.THRESHOLDS["high_concentration"]:
            flags.append("MONOPOLISTIC_CONCENTRATION")
        if ps.reach_volatility >= self.THRESHOLDS["high_volatility"]:
            flags.append("ALGORITHMIC_PRECARITY")
        if ps.platform_revenue_share >= self.THRESHOLDS["low_creator_share"]:
            flags.append("EXTRACTIVE_REVENUE_SHARE")
        if ps.data_portability_score <= 20 and ps.concentration_index >= 75:
            flags.append("PLATFORM_FEUDALISM")
        return flags
