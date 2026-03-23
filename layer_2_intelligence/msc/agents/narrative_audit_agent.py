"""NarrativeAuditAgent — MSC-007: Media Ownership & Cultural Frame Control."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional
from ..models import NarrativeSystem, MSCRegistry


@dataclass
class NarrativeAuditReport:
    system_id:               str
    entity_id:               str
    mechanism:               str
    ownership_concentration: float
    ad_dependency_pct:       float
    frame_alignment_score:   float
    reach_usd_b:             float
    narrative_capture_score: float   # 0–100
    flags:                   List[str]
    notes:                   str = ""

    def summary(self) -> Dict:
        return {
            "system_id":              self.system_id,
            "entity_id":              self.entity_id,
            "narrative_capture_score": self.narrative_capture_score,
            "mechanism":              self.mechanism,
            "flags":                  self.flags,
        }


class NarrativeAuditAgent:
    """Audits media systems for ownership concentration and frame alignment capture."""

    THRESHOLDS = {
        "high_concentration": 70.0,
        "high_ad_dependency": 65.0,
        "high_frame_align":   65.0,
        "mega_reach":        100.0,  # USD billions
    }

    def __init__(self, registry: MSCRegistry):
        self.registry = registry

    def audit(self, system_id: str) -> Optional[NarrativeAuditReport]:
        ns = self.registry.narrative_systems.get(system_id)
        if ns is None:
            return None
        score = self._capture_score(ns)
        flags = self._flags(ns)
        return NarrativeAuditReport(
            system_id=ns.system_id,
            entity_id=ns.entity_id,
            mechanism=ns.mechanism.value,
            ownership_concentration=ns.ownership_concentration,
            ad_dependency_pct=ns.ad_dependency_pct,
            frame_alignment_score=ns.frame_alignment_score,
            reach_usd_b=ns.reach_usd_b,
            narrative_capture_score=score,
            flags=flags,
            notes=ns.notes,
        )

    def audit_all(self) -> List[NarrativeAuditReport]:
        return [r for sid in self.registry.narrative_systems if (r := self.audit(sid))]

    def rank_by_capture(self) -> List[NarrativeAuditReport]:
        return sorted(self.audit_all(), key=lambda r: r.narrative_capture_score, reverse=True)

    def high_capture_cases(self, threshold: float = 70.0) -> List[NarrativeAuditReport]:
        return [r for r in self.audit_all() if r.narrative_capture_score >= threshold]

    def mean_capture_score(self) -> float:
        reports = self.audit_all()
        if not reports:
            return 0.0
        return round(sum(r.narrative_capture_score for r in reports) / len(reports), 2)

    # ── Internal ──────────────────────────────────────────────────────────────

    def _capture_score(self, ns: NarrativeSystem) -> float:
        return round(
            (ns.ownership_concentration + ns.ad_dependency_pct + ns.frame_alignment_score) / 3,
            2,
        )

    def _flags(self, ns: NarrativeSystem) -> List[str]:
        flags = []
        if ns.ownership_concentration >= self.THRESHOLDS["high_concentration"]:
            flags.append("OLIGOPOLISTIC_OWNERSHIP")
        if ns.ad_dependency_pct >= self.THRESHOLDS["high_ad_dependency"]:
            flags.append("ADVERTISER_CAPTURE")
        if ns.frame_alignment_score >= self.THRESHOLDS["high_frame_align"]:
            flags.append("IDEOLOGICAL_FRAME_LOCK")
        if ns.reach_usd_b >= self.THRESHOLDS["mega_reach"]:
            flags.append("MEGA_REACH_ENTITY")
        if ns.ownership_concentration >= 80 and ns.frame_alignment_score >= 70:
            flags.append("NARRATIVE_MONOPOLY")
        return flags
