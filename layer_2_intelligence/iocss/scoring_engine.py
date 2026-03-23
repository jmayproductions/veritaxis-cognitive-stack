"""IOCSS scoring engine."""
from __future__ import annotations
from typing import List, Tuple
from .models import IOCSSRegistry, IDLevel, CLLevel, SNRLevel


class IOCSSEngine:
    def __init__(self, registry: IOCSSRegistry):
        self.registry = registry

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_id(self) -> List[Tuple[str, float]]:
        """Highest density first."""
        return sorted(
            [(k, v.id_score) for k, v in self.registry.id_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_cl(self) -> List[Tuple[str, float]]:
        """Highest cognitive load first."""
        return sorted(
            [(k, v.cl_score) for k, v in self.registry.cl_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_snr(self) -> List[Tuple[str, float]]:
        """Highest SNR (best signal) first."""
        return sorted(
            [(k, v.snr_score) for k, v in self.registry.snr_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    # ── Filters ───────────────────────────────────────────────────────────────

    def saturation_environments(self) -> List[str]:
        """Environments that are CRITICAL density AND OVERWHELMING cognitive load."""
        crit_id  = set(self.registry.get_critical_density())
        over_cl  = set(self.registry.get_overwhelming_cl())
        return sorted(crit_id & over_cl)

    # ── Validation ────────────────────────────────────────────────────────────

    def validate_all(self) -> dict:
        rank_snr = self.rank_by_snr()
        return {
            "id": {
                "critical_count":  len(self.registry.get_critical_density()),
                "high_count":      sum(1 for v in self.registry.id_records.values()
                                       if v.id_level == IDLevel.HIGH),
            },
            "cl": {
                "overwhelming_count": len(self.registry.get_overwhelming_cl()),
                "high_count":         sum(1 for v in self.registry.cl_records.values()
                                          if v.cl_level == CLLevel.HIGH),
                "moderate_count":     sum(1 for v in self.registry.cl_records.values()
                                          if v.cl_level == CLLevel.MODERATE),
            },
            "snr": {
                "low_count":          len(self.registry.get_low_snr()),
                "high_count":         sum(1 for v in self.registry.snr_records.values()
                                          if v.snr_level == SNRLevel.HIGH),
                "clear_count":        sum(1 for v in self.registry.snr_records.values()
                                          if v.snr_level == SNRLevel.CLEAR),
                "best_snr_env":       rank_snr[0][0] if rank_snr else None,
                "worst_snr_env":      rank_snr[-1][0] if rank_snr else None,
            },
            "saturation_count": len(self.saturation_environments()),
        }

    # ── Report ────────────────────────────────────────────────────────────────

    def iocss_report(self) -> dict:
        top_id  = self.rank_by_id()
        top_cl  = self.rank_by_cl()
        top_snr = self.rank_by_snr()
        val = self.validate_all()
        return {
            "report_type":       "IOSR",
            "module":            "iocss",
            "env_count":         len(self.registry.environments),
            "critical_density_count": val["id"]["critical_count"],
            "overwhelming_cl_count":  val["cl"]["overwhelming_count"],
            "low_snr_count":          val["snr"]["low_count"],
            "saturation_environments": self.saturation_environments(),
            "top_by_id":  [{"env_id": k, "id_score":  v} for k, v in top_id[:3]],
            "top_by_cl":  [{"env_id": k, "cl_score":  v} for k, v in top_cl[:3]],
            "top_by_snr": [{"env_id": k, "snr_score": v} for k, v in top_snr[:3]],
        }

    def veritaxis_entry(self) -> dict:
        return {
            "module_id":    "iocss",
            "stack_position": 16,
            "algorithms":   3,
            "subjects":     len(self.registry.environments),
            "output":       "IOSR",
            "integration":  ["cmes", "bsews"],
        }
