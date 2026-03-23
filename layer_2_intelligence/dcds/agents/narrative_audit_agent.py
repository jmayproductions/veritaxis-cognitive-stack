"""dcds/agents/narrative_audit_agent.py — NarrativeAuditAgent: checks narrative suppression (SLM)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from ..models import DCDSRegistry


@dataclass
class NarrativeAuditReport:
    event_id: str
    slm_score: float
    pattern_markers: List[str]
    corroboration_count: int
    suppression_detected: bool
    narrative_note: str


class NarrativeAuditAgent:
    KEY = "narrative_audit"
    DESCRIPTION = (
        "Audits narrative suppression patterns using SLM input from BSEWS "
        "and pattern markers from the audit registry."
    )
    SUPPRESSION_THRESHOLD = 60.0

    def __init__(self, registry: DCDSRegistry) -> None:
        self._reg = registry
        self._reports: Dict[str, NarrativeAuditReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "suppression_threshold": self.SUPPRESSION_THRESHOLD,
            "output": "NarrativeAuditReport per event",
        }

    def run(self) -> Dict[str, NarrativeAuditReport]:
        for event_id in self._reg.dcl_records:
            dcl_r = self._reg.dcl_records[event_id]
            audit_r = self._reg.audit_records.get(event_id)
            slm = dcl_r.slm_input
            markers = audit_r.pattern_markers if audit_r else []
            corroboration = audit_r.corroboration_count if audit_r else 0
            suppression = slm >= self.SUPPRESSION_THRESHOLD
            note = (
                f"Narrative suppression {'DETECTED' if suppression else 'not flagged'}"
                f" — SLM={slm:.1f}, markers={len(markers)}, corroboration={corroboration}"
            )
            self._reports[event_id] = NarrativeAuditReport(
                event_id=event_id,
                slm_score=slm,
                pattern_markers=markers,
                corroboration_count=corroboration,
                suppression_detected=suppression,
                narrative_note=note,
            )
        return self._reports
