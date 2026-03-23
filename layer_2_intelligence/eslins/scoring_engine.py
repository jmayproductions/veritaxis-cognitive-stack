"""ESLINS scoring engine."""
from __future__ import annotations
from typing import List, Tuple
from .models import ESLINSRegistry, LSSLevel, ECSLevel, PNILevel


class ESLINSEngine:
    def __init__(self, registry: ESLINSRegistry):
        self.registry = registry

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_lss(self) -> List[Tuple[str, float]]:
        return sorted(
            [(k, v.lss) for k, v in self.registry.lss_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_ecs(self) -> List[Tuple[str, float]]:
        return sorted(
            [(k, v.ecs) for k, v in self.registry.ecs_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_pni(self) -> List[Tuple[str, float]]:
        return sorted(
            [(k, v.pni) for k, v in self.registry.pni_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    # ── Filters ───────────────────────────────────────────────────────────────

    def critical_signals(self) -> List[str]:
        """Events that are CRITICAL across all three dimensions."""
        crit = set(self.registry.get_critical_lss()) \
             & set(self.registry.get_critical_ecs()) \
             & set(self.registry.get_critical_pni())
        return sorted(crit)

    def high_risk_events(self) -> List[str]:
        """Events that are HIGH or CRITICAL on at least two dimensions."""
        high_levels = {LSSLevel.HIGH, LSSLevel.CRITICAL}
        ech_levels  = {ECSLevel.HIGH, ECSLevel.CRITICAL}
        pni_levels  = {PNILevel.HIGH, PNILevel.CRITICAL}
        results = []
        for eid in self.registry.events:
            score = 0
            if self.registry.lss_records[eid].lss_level in high_levels: score += 1
            if self.registry.ecs_records[eid].ecs_level in ech_levels:  score += 1
            if self.registry.pni_records[eid].pni_level in pni_levels:  score += 1
            if score >= 2:
                results.append(eid)
        return results

    # ── Validation ────────────────────────────────────────────────────────────

    def validate_all(self) -> dict:
        critical_lss = self.registry.get_critical_lss()
        critical_ecs = self.registry.get_critical_ecs()
        critical_pni = self.registry.get_critical_pni()
        return {
            "lss": {
                "critical_count": len(critical_lss),
                "high_count":     sum(1 for v in self.registry.lss_records.values() if v.lss_level == LSSLevel.HIGH),
                "critical_ids":   critical_lss,
            },
            "ecs": {
                "critical_count": len(critical_ecs),
                "high_count":     sum(1 for v in self.registry.ecs_records.values() if v.ecs_level == ECSLevel.HIGH),
                "critical_ids":   critical_ecs,
            },
            "pni": {
                "critical_count": len(critical_pni),
                "high_count":     sum(1 for v in self.registry.pni_records.values() if v.pni_level == PNILevel.HIGH),
                "critical_ids":   critical_pni,
            },
            "three_way_critical_count": len(self.critical_signals()),
        }

    # ── Report ────────────────────────────────────────────────────────────────

    def eslins_report(self) -> dict:
        top_lss = self.rank_by_lss()
        top_ecs = self.rank_by_ecs()
        top_pni = self.rank_by_pni()
        val = self.validate_all()
        return {
            "report_type":   "ELSR",
            "module":        "eslins",
            "event_count":   len(self.registry.events),
            "critical_lss":  val["lss"]["critical_count"],
            "critical_ecs":  val["ecs"]["critical_count"],
            "critical_pni":  val["pni"]["critical_count"],
            "three_way_critical": self.critical_signals(),
            "high_risk_events":   self.high_risk_events(),
            "top_by_lss": [{"event_id": k, "lss": v} for k, v in top_lss[:3]],
            "top_by_ecs": [{"event_id": k, "ecs": v} for k, v in top_ecs[:3]],
            "top_by_pni": [{"event_id": k, "pni": v} for k, v in top_pni[:3]],
        }

    def veritaxis_entry(self) -> dict:
        return {
            "module_id":    "eslins",
            "stack_position": 14,
            "algorithms":   3,
            "subjects":     len(self.registry.events),
            "output":       "ELSR",
            "integration":  ["pcpps", "ngids"],
        }
