"""AuditAgent — bias checks, counter-hypothesis validation, provenance audit."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List

from layer_2_intelligence.bsews.scoring_engine import AuditEngine
from layer_2_intelligence.bsews.models import BSEWSRegistry


@dataclass
class AuditReport:
    total_audited: int
    passed: int
    failed: List[str]
    low_corroboration: List[str]   # corroboration_count < 2
    flags: List[str] = field(default_factory=list)


class AuditAgent:
    KEY = "audit"

    def __init__(self, reg: BSEWSRegistry) -> None:
        self._engine = AuditEngine(reg)
        self._reg    = reg

    def run(self) -> AuditReport:
        all_records   = self._engine.all_audits()
        failed        = self._engine.failed_audits()
        low_corr      = [r.signal_id for r in all_records
                         if not self._engine.corroboration_check(r.signal_id, 2)]
        flags: List[str] = []
        if failed:
            flags.append(f"AUDIT_FAILURES_DETECTED:{','.join(failed)}")
        if low_corr:
            flags.append(f"LOW_CORROBORATION_SIGNALS:{','.join(low_corr)}")
        return AuditReport(
            total_audited      = len(all_records),
            passed             = len(all_records) - len(failed),
            failed             = failed,
            low_corroboration  = low_corr,
            flags              = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "AuditAgent",
            "key":     self.KEY,
            "role":    "Apply bias checks, provenance validation, and counter-hypothesis audit",
            "methods": ["audit", "all_audits", "failed_audits", "corroboration_check"],
            "note":    "Enforces separation of correlation vs causation",
        }
