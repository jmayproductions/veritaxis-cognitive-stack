"""ContractAuditAgent — MSC-004: Creative & Contractual Control Systems."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional
from ..models import ContractSystem, MSCRegistry


@dataclass
class ContractAuditReport:
    system_id:            str
    entity_id:            str
    sector:               str
    mechanism:            str
    artist_share_pct:     float
    recoupment_multiple:  float
    rights_retention_pct: float
    contract_duration_yr: float
    capture_score:        float   # 0–100 severity of control
    flags:                List[str]
    notes:                str = ""

    def summary(self) -> Dict:
        return {
            "system_id":       self.system_id,
            "entity_id":       self.entity_id,
            "capture_score":   self.capture_score,
            "mechanism":       self.mechanism,
            "flags":           self.flags,
        }


class ContractAuditAgent:
    """Audits contractual structures for exploitative control patterns."""

    THRESHOLDS = {
        "low_artist_share":    15.0,   # below this → exploitative
        "high_recoupment":     2.5,    # above this → recoupment capture
        "low_rights":          20.0,   # below this → IP dispossession
        "long_duration":       5.0,    # years — creates indenture risk
    }

    def __init__(self, registry: MSCRegistry):
        self.registry = registry

    def audit(self, system_id: str) -> Optional[ContractAuditReport]:
        cs = self.registry.contract_systems.get(system_id)
        if cs is None:
            return None
        score = self._capture_score(cs)
        flags = self._flags(cs)
        return ContractAuditReport(
            system_id=cs.system_id,
            entity_id=cs.entity_id,
            sector=cs.sector.value,
            mechanism=cs.mechanism.value,
            artist_share_pct=cs.artist_share_pct,
            recoupment_multiple=cs.recoupment_multiple,
            rights_retention_pct=cs.rights_retention_pct,
            contract_duration_yr=cs.contract_duration_yr,
            capture_score=score,
            flags=flags,
            notes=cs.notes,
        )

    def audit_all(self) -> List[ContractAuditReport]:
        return [r for sid in self.registry.contract_systems if (r := self.audit(sid))]

    def rank_by_capture(self) -> List[ContractAuditReport]:
        return sorted(self.audit_all(), key=lambda r: r.capture_score, reverse=True)

    def exploitative_cases(self, threshold: float = 70.0) -> List[ContractAuditReport]:
        return [r for r in self.audit_all() if r.capture_score >= threshold]

    # ── Internal ──────────────────────────────────────────────────────────────

    def _capture_score(self, cs: ContractSystem) -> float:
        share_score  = max(0.0, 100 - cs.artist_share_pct * 3)
        recoup_score = min(100.0, cs.recoupment_multiple * 20)
        rights_score = max(0.0, 100 - cs.rights_retention_pct)
        dur_score    = min(100.0, cs.contract_duration_yr * 8)
        return round((share_score + recoup_score + rights_score + dur_score) / 4, 2)

    def _flags(self, cs: ContractSystem) -> List[str]:
        flags = []
        if cs.artist_share_pct <= self.THRESHOLDS["low_artist_share"]:
            flags.append("EXPLOITATIVE_REVENUE_SPLIT")
        if cs.recoupment_multiple >= self.THRESHOLDS["high_recoupment"]:
            flags.append("RECOUPMENT_CAPTURE")
        if cs.rights_retention_pct <= self.THRESHOLDS["low_rights"]:
            flags.append("IP_DISPOSSESSION")
        if cs.contract_duration_yr >= self.THRESHOLDS["long_duration"]:
            flags.append("INDENTURE_RISK")
        if cs.artist_share_pct <= 10 and cs.rights_retention_pct <= 10:
            flags.append("TOTAL_CREATIVE_CAPTURE")
        return flags
