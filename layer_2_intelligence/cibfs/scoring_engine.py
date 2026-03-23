"""CIBFS scoring engine — rankings, validation, reports."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from .models import (
    CIBFSRegistry, CPSLevel, IASLevel, EAILevel, BRLSLevel, CDRLevel, BISLevel,
)


@dataclass
class CIBFSEngine:
    registry: CIBFSRegistry

    # ── CPS rankings ──────────────────────────────────────────────────────────

    def rank_by_cps(self) -> list[tuple[str, float]]:
        return sorted(
            ((sid, rec.cps) for sid, rec in self.registry.cps_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── IAS rankings ──────────────────────────────────────────────────────────

    def rank_by_ias(self) -> list[tuple[str, float]]:
        return sorted(
            ((sid, rec.ias) for sid, rec in self.registry.ias_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── EAI rankings ──────────────────────────────────────────────────────────

    def rank_by_eai(self) -> list[tuple[str, float]]:
        return sorted(
            ((sid, rec.eai) for sid, rec in self.registry.eai_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── BRLS rankings ─────────────────────────────────────────────────────────

    def rank_by_brls(self) -> list[tuple[str, float]]:
        return sorted(
            ((sid, rec.brls) for sid, rec in self.registry.brls_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── CDR rankings ──────────────────────────────────────────────────────────

    def rank_by_cdr(self) -> list[tuple[str, float]]:
        return sorted(
            ((sid, rec.cdr) for sid, rec in self.registry.cdr_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── BIS rankings ──────────────────────────────────────────────────────────

    def rank_by_bis(self) -> list[tuple[str, float]]:
        return sorted(
            ((sid, rec.bis) for sid, rec in self.registry.bis_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── Specialised filters ───────────────────────────────────────────────────

    def deep_penetration_subjects(self) -> list[str]:
        return [sid for sid, rec in self.registry.cps_records.items() if rec.cps_level == CPSLevel.DEEP_INTEGRATION]

    def total_alignment_subjects(self) -> list[str]:
        return [sid for sid, rec in self.registry.ias_records.items() if rec.ias_level == IASLevel.TOTAL_ALIGNMENT]

    def extreme_activation_subjects(self) -> list[str]:
        return [sid for sid, rec in self.registry.eai_records.items() if rec.eai_level == EAILevel.EXTREME_ACTIVATION]

    def closed_loop_subjects(self) -> list[str]:
        return [sid for sid, rec in self.registry.brls_records.items() if rec.brls_level == BRLSLevel.CLOSED_LOOP]

    def total_resistance_subjects(self) -> list[str]:
        return [sid for sid, rec in self.registry.cdr_records.items() if rec.cdr_level == CDRLevel.TOTAL_RESISTANCE]

    def behavioral_lock_subjects(self) -> list[str]:
        return [sid for sid, rec in self.registry.bis_records.items() if rec.bis_level == BISLevel.BEHAVIORAL_LOCK]

    def crisis_subjects(self) -> list[str]:
        """Subjects with high/extreme activation AND total resistance — hardest to change."""
        high_extreme = set(self.extreme_activation_subjects() + 
                          [sid for sid, rec in self.registry.eai_records.items() if rec.eai_level == EAILevel.HIGH_ACTIVATION])
        total_resist = set(self.total_resistance_subjects())
        return list(high_extreme & total_resist)

    # ── Aggregate validation ──────────────────────────────────────────────────

    def validate_all(self) -> dict[str, dict[str, int]]:
        cps_counts: dict[str, int] = {}
        for rec in self.registry.cps_records.values():
            k = rec.cps_level.name
            cps_counts[k] = cps_counts.get(k, 0) + 1

        ias_counts: dict[str, int] = {}
        for rec in self.registry.ias_records.values():
            k = rec.ias_level.name
            ias_counts[k] = ias_counts.get(k, 0) + 1

        eai_counts: dict[str, int] = {}
        for rec in self.registry.eai_records.values():
            k = rec.eai_level.name
            eai_counts[k] = eai_counts.get(k, 0) + 1

        brls_counts: dict[str, int] = {}
        for rec in self.registry.brls_records.values():
            k = rec.brls_level.name
            brls_counts[k] = brls_counts.get(k, 0) + 1

        cdr_counts: dict[str, int] = {}
        for rec in self.registry.cdr_records.values():
            k = rec.cdr_level.name
            cdr_counts[k] = cdr_counts.get(k, 0) + 1

        bis_counts: dict[str, int] = {}
        for rec in self.registry.bis_records.values():
            k = rec.bis_level.name
            bis_counts[k] = bis_counts.get(k, 0) + 1

        return {
            "cps": cps_counts,
            "ias": ias_counts,
            "eai": eai_counts,
            "brls": brls_counts,
            "cdr": cdr_counts,
            "bis": bis_counts,
        }

    # ── Report ────────────────────────────────────────────────────────────────

    def cibfs_report(self) -> dict[str, Any]:
        cps_rank = self.rank_by_cps()
        ias_rank = self.rank_by_ias()
        eai_rank = self.rank_by_eai()
        brls_rank = self.rank_by_brls()
        cdr_rank = self.rank_by_cdr()
        bis_rank = self.rank_by_bis()
        validation = self.validate_all()
        return {
            "report_type": "CIBR",
            "module_id": "cibfs",
            "stack_position": 18,
            "subject_count": len(self.registry.subjects),
            "top_3_cps": cps_rank[:3],
            "top_3_ias": ias_rank[:3],
            "top_3_eai": eai_rank[:3],
            "top_3_brls": brls_rank[:3],
            "top_3_cdr": cdr_rank[:3],
            "top_3_bis": bis_rank[:3],
            "deep_penetration_subjects": self.deep_penetration_subjects(),
            "total_alignment_subjects": self.total_alignment_subjects(),
            "extreme_activation_subjects": self.extreme_activation_subjects(),
            "closed_loop_subjects": self.closed_loop_subjects(),
            "total_resistance_subjects": self.total_resistance_subjects(),
            "behavioral_lock_subjects": self.behavioral_lock_subjects(),
            "crisis_subjects": self.crisis_subjects(),
            "validation": validation,
        }

    # ── Veritaxis entry ───────────────────────────────────────────────────────

    def veritaxis_entry(self) -> dict[str, Any]:
        return {
            "module_id": "cibfs",
            "name": "Cognitive Influence & Belief Formation System",
            "stack_position": 18,
            "report_type": "CIBR",
            "algorithms": ["CPS", "IAS", "EAI", "BRLS", "CDR", "BIS"],
            "integration": ["smcms", "cmes", "msis", "bsews", "ipmsis", "ngids"],
            "subjects_tracked": list(self.registry.subjects.keys()),
            "status": "active",
        }