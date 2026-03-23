"""MTCDS scoring engine."""
from __future__ import annotations
from typing import List, Tuple
from .models import MTCDSRegistry, TSLevel, CDLevel, AMRLevel


class MTCDSEngine:
    def __init__(self, registry: MTCDSRegistry):
        self.registry = registry

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_ts(self) -> List[Tuple[str, float]]:
        return sorted(
            [(k, v.ts) for k, v in self.registry.ts_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_cd(self) -> List[Tuple[str, float]]:
        return sorted(
            [(k, v.cd) for k, v in self.registry.cd_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_amr(self) -> List[Tuple[str, float]]:
        return sorted(
            [(k, v.amr) for k, v in self.registry.amr_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    # ── Filters ───────────────────────────────────────────────────────────────

    def credibility_crisis_entities(self) -> List[str]:
        """Entities with LOW/UNTRUSTED trust AND SIGNIFICANT_DRIFT/COLLAPSED."""
        bad_trust = {TSLevel.LOW_TRUST, TSLevel.UNTRUSTED}
        bad_cd    = {CDLevel.SIGNIFICANT_DRIFT, CDLevel.COLLAPSED}
        return [
            k for k in self.registry.entities
            if self.registry.ts_records[k].ts_level in bad_trust
            and self.registry.cd_records[k].cd_level in bad_cd
        ]

    # ── Validation ────────────────────────────────────────────────────────────

    def validate_all(self) -> dict:
        return {
            "ts": {
                "high_trust_count":        len(self.registry.get_high_trust()),
                "low_or_untrusted_count":  len(self.registry.get_low_or_untrusted()),
                "moderate_trust_count":    sum(1 for v in self.registry.ts_records.values()
                                               if v.ts_level == TSLevel.MODERATE_TRUST),
            },
            "cd": {
                "collapsed_count":         len(self.registry.get_collapsed()),
                "stable_count":            len(self.registry.get_stable()),
                "significant_drift_count": sum(1 for v in self.registry.cd_records.values()
                                               if v.cd_level == CDLevel.SIGNIFICANT_DRIFT),
            },
            "amr": {
                "critical_count":          len(self.registry.get_critical_amr()),
                "high_count":              sum(1 for v in self.registry.amr_records.values()
                                               if v.amr_level == AMRLevel.HIGH),
                "low_count":               sum(1 for v in self.registry.amr_records.values()
                                               if v.amr_level == AMRLevel.LOW),
            },
            "credibility_crisis_count":    len(self.credibility_crisis_entities()),
        }

    # ── Report ────────────────────────────────────────────────────────────────

    def mtcds_report(self) -> dict:
        top_ts  = self.rank_by_ts()
        top_cd  = self.rank_by_cd()
        top_amr = self.rank_by_amr()
        val = self.validate_all()
        return {
            "report_type":             "MTCR",
            "module":                  "mtcds",
            "entity_count":            len(self.registry.entities),
            "high_trust_count":        val["ts"]["high_trust_count"],
            "low_or_untrusted_count":  val["ts"]["low_or_untrusted_count"],
            "collapsed_cd_count":      val["cd"]["collapsed_count"],
            "critical_amr_count":      val["amr"]["critical_count"],
            "credibility_crisis":      self.credibility_crisis_entities(),
            "top_by_ts":  [{"entity_id": k, "ts":  v} for k, v in top_ts[:3]],
            "top_by_cd":  [{"entity_id": k, "cd":  v} for k, v in top_cd[:3]],
            "top_by_amr": [{"entity_id": k, "amr": v} for k, v in top_amr[:3]],
        }

    def veritaxis_entry(self) -> dict:
        return {
            "module_id":    "mtcds",
            "stack_position": 15,
            "algorithms":   3,
            "subjects":     len(self.registry.entities),
            "output":       "MTCR",
            "integration":  ["ipmsis", "cmes"],
        }
