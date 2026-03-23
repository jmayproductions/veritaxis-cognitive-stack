"""SMCMS scoring engine — rankings, validation, reports."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from .models import (
    SMCMSRegistry, PCILevel, CCILevel, ACSLevel, DISLevel, DOLSLevel, CPDSLevel,
)


@dataclass
class SMCMSEngine:
    registry: SMCMSRegistry

    # ── PCI rankings ──────────────────────────────────────────────────────────

    def rank_by_pci(self) -> list[tuple[str, float]]:
        return sorted(
            ((pid, rec.pci) for pid, rec in self.registry.pci_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── CCI rankings ──────────────────────────────────────────────────────────

    def rank_by_cci(self) -> list[tuple[str, float]]:
        return sorted(
            ((pid, rec.cci) for pid, rec in self.registry.cci_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── ACS rankings ──────────────────────────────────────────────────────────

    def rank_by_acs(self) -> list[tuple[str, float]]:
        return sorted(
            ((pid, rec.acs) for pid, rec in self.registry.acs_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── DIS rankings ──────────────────────────────────────────────────────────

    def rank_by_dis(self) -> list[tuple[str, float]]:
        return sorted(
            ((pid, rec.dis) for pid, rec in self.registry.dis_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── DOLS rankings ─────────────────────────────────────────────────────────

    def rank_by_dols(self) -> list[tuple[str, float]]:
        return sorted(
            ((pid, rec.dols) for pid, rec in self.registry.dols_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── CPDS rankings ─────────────────────────────────────────────────────────

    def rank_by_cpds(self) -> list[tuple[str, float]]:
        return sorted(
            ((pid, rec.cpds) for pid, rec in self.registry.cpds_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── Specialised filters ───────────────────────────────────────────────────

    def monopoly_platforms(self) -> list[str]:
        return [pid for pid, rec in self.registry.pci_records.items() if rec.pci_level == PCILevel.MONOPOLY]

    def elite_capture_platforms(self) -> list[str]:
        return [pid for pid, rec in self.registry.cci_records.items() if rec.cci_level == CCILevel.ELITE_CAPTURE]

    def total_control_platforms(self) -> list[str]:
        return [pid for pid, rec in self.registry.acs_records.items() if rec.acs_level == ACSLevel.TOTAL_CONTROL]

    def crisis_platforms(self) -> list[str]:
        """Platforms with CRITICAL_RISK deplatforming impact."""
        return [pid for pid, rec in self.registry.dis_records.items() if rec.dis_level == DISLevel.CRITICAL_RISK]

    def total_lockin_platforms(self) -> list[str]:
        return [pid for pid, rec in self.registry.dols_records.items() if rec.dols_level == DOLSLevel.TOTAL_LOCKIN]

    def critical_dependency_platforms(self) -> list[str]:
        return [pid for pid, rec in self.registry.cpds_records.items() if rec.cpds_level == CPDSLevel.CRITICAL_DEPENDENCY]

    # ── Aggregate validation ──────────────────────────────────────────────────

    def validate_all(self) -> dict[str, dict[str, int]]:
        pci_counts: dict[str, int] = {}
        for rec in self.registry.pci_records.values():
            k = rec.pci_level.name
            pci_counts[k] = pci_counts.get(k, 0) + 1

        cci_counts: dict[str, int] = {}
        for rec in self.registry.cci_records.values():
            k = rec.cci_level.name
            cci_counts[k] = cci_counts.get(k, 0) + 1

        acs_counts: dict[str, int] = {}
        for rec in self.registry.acs_records.values():
            k = rec.acs_level.name
            acs_counts[k] = acs_counts.get(k, 0) + 1

        dis_counts: dict[str, int] = {}
        for rec in self.registry.dis_records.values():
            k = rec.dis_level.name
            dis_counts[k] = dis_counts.get(k, 0) + 1

        dols_counts: dict[str, int] = {}
        for rec in self.registry.dols_records.values():
            k = rec.dols_level.name
            dols_counts[k] = dols_counts.get(k, 0) + 1

        cpds_counts: dict[str, int] = {}
        for rec in self.registry.cpds_records.values():
            k = rec.cpds_level.name
            cpds_counts[k] = cpds_counts.get(k, 0) + 1

        return {
            "pci": pci_counts,
            "cci": cci_counts,
            "acs": acs_counts,
            "dis": dis_counts,
            "dols": dols_counts,
            "cpds": cpds_counts,
        }

    # ── Report ────────────────────────────────────────────────────────────────

    def smcms_report(self) -> dict[str, Any]:
        pci_rank = self.rank_by_pci()
        cci_rank = self.rank_by_cci()
        acs_rank = self.rank_by_acs()
        dis_rank = self.rank_by_dis()
        dols_rank = self.rank_by_dols()
        cpds_rank = self.rank_by_cpds()
        validation = self.validate_all()
        return {
            "report_type": "CMIR",
            "module_id": "smcms",
            "stack_position": 17,
            "platform_count": len(self.registry.platforms),
            "top_3_pci": pci_rank[:3],
            "top_3_cci": cci_rank[:3],
            "top_3_acs": acs_rank[:3],
            "top_3_dis": dis_rank[:3],
            "top_3_dols": dols_rank[:3],
            "top_3_cpds": cpds_rank[:3],
            "monopoly_platforms": self.monopoly_platforms(),
            "elite_capture_platforms": self.elite_capture_platforms(),
            "total_control_platforms": self.total_control_platforms(),
            "crisis_platforms": self.crisis_platforms(),
            "total_lockin_platforms": self.total_lockin_platforms(),
            "critical_dependency_platforms": self.critical_dependency_platforms(),
            "validation": validation,
        }

    # ── Veritaxis entry ───────────────────────────────────────────────────────

    def veritaxis_entry(self) -> dict[str, Any]:
        return {
            "module_id": "smcms",
            "name": "Social Media Communication Monopoly System",
            "stack_position": 17,
            "report_type": "CMIR",
            "algorithms": ["PCI_platform", "CCI", "ACS", "DIS", "DOLS", "CPDS_social"],
            "integration": ["mpss", "msis", "aapbs", "cmes", "bsews", "ipmsis"],
            "platforms_tracked": list(self.registry.platforms.keys()),
            "status": "active",
        }
