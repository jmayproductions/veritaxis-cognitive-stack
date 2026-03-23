"""
BSEWS Scoring Engines (BSEWS-002 through BSEWS-010)

Seven engines:
  AnomalyEngine       — recompute ADE metrics, rank
  CoverageGapEngine   — recompute CGI, threshold filters
  DivergenceEngine    — recompute CPDS, rank
  SuppressionEngine   — recompute SLM, threshold filters
  BlackSwanEngine     — recompute BSL, alert policy (40/60/80)
  ArchetypeEngine     — classify under-coverage archetype by rule set
  AuditEngine         — validate corroboration, surface failures

  BSEWSEngine         — unified facade delegating to all seven
"""
from __future__ import annotations

import math
from typing import Dict, List, Tuple

from layer_2_intelligence.bsews.models import (
    BSEWSRegistry,
    AnomalyRecord, CGIRecord, CPDSRecord, SLMRecord,
    BSLRecord, ArchetypeRecord, AuditRecord,
    BSLLevel, SLMLevel, CGILevel, AlertStatus,
    UndercoverageArchetype,
)


# ─────────────────────────────────────────────────────────────────────────────
class AnomalyEngine:
    """BSEWS-002 — Anomaly Detection Engine."""

    def __init__(self, reg: BSEWSRegistry) -> None:
        self.reg = reg

    def compute_anomaly(self, signal_id: str) -> AnomalyRecord:
        rec = self.reg.anomaly_records[signal_id]
        raw = (rec.content_anomaly + rec.engagement_anomaly + rec.source_rarity) / 3.0
        rec.raw_anomaly_score = round(raw, 2)
        if raw > 80:
            rec.flags = ["HIGH_ANOMALY"]
        elif raw > 60:
            rec.flags = ["MODERATE_ANOMALY"]
        else:
            rec.flags = ["LOW_ANOMALY"]
        return rec

    def rank_by_anomaly(self) -> List[Tuple[str, float]]:
        return sorted(
            [(sid, r.anomaly_score) for sid, r in self.reg.anomaly_records.items()],
            key=lambda x: x[1], reverse=True,
        )


# ─────────────────────────────────────────────────────────────────────────────
class CoverageGapEngine:
    """BSEWS-003 — Coverage Gap Index."""

    def __init__(self, reg: BSEWSRegistry) -> None:
        self.reg = reg

    def compute_cgi(self, signal_id: str) -> CGIRecord:
        rec = self.reg.cgi_records[signal_id]
        raw = max(0.0, min(100.0, (rec.expected_coverage - rec.observed_coverage)
                           * rec.impact_weight))
        rec.raw_cgi = round(raw, 2)
        if raw > 80:
            rec.cgi_level = CGILevel.EXTREME_GAP
        elif raw > 50:
            rec.cgi_level = CGILevel.SIGNIFICANT_GAP
        elif raw > 20:
            rec.cgi_level = CGILevel.MODERATE_GAP
        else:
            rec.cgi_level = CGILevel.NO_GAP
        return rec

    def rank_by_gap(self) -> List[Tuple[str, float]]:
        return sorted(
            [(sid, r.cgi_score) for sid, r in self.reg.cgi_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def significant_gaps(self, threshold: float = 50.0) -> List[str]:
        return [sid for sid, r in self.reg.cgi_records.items() if r.cgi_score > threshold]

    def extreme_gaps(self, threshold: float = 80.0) -> List[str]:
        return [sid for sid, r in self.reg.cgi_records.items() if r.cgi_score > threshold]


# ─────────────────────────────────────────────────────────────────────────────
class DivergenceEngine:
    """BSEWS-005 — Cross-Platform Divergence Score."""

    def __init__(self, reg: BSEWSRegistry) -> None:
        self.reg = reg

    def compute_cpds(self, signal_id: str) -> CPDSRecord:
        rec = self.reg.cpds_records[signal_id]
        if rec.total_mentions > 0:
            raw = (rec.mentions_t3_t5 / rec.total_mentions
                   - rec.mentions_t1_t2 / rec.total_mentions)
        else:
            raw = 0.0
        rec.cpds_raw        = round(raw, 4)
        rec.cpds_normalized = round((raw + 1.0) / 2.0 * 100.0, 2)
        return rec

    def rank_by_divergence(self) -> List[Tuple[str, float]]:
        return sorted(
            [(sid, r.cpds_normalized) for sid, r in self.reg.cpds_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def high_divergence(self, threshold: float = 70.0) -> List[str]:
        return [sid for sid, r in self.reg.cpds_records.items()
                if r.cpds_normalized > threshold]


# ─────────────────────────────────────────────────────────────────────────────
class SuppressionEngine:
    """BSEWS-004 — Suppression Likelihood Model."""

    def __init__(self, reg: BSEWSRegistry) -> None:
        self.reg = reg

    def compute_slm(self, signal_id: str) -> SLMRecord:
        rec = self.reg.slm_records[signal_id]
        raw = (rec.cgi_input + rec.cross_platform_divergence
               + rec.topic_sensitivity + rec.affiliation_exposure) / 4.0
        rec.raw_slm = round(raw, 2)
        if raw > 80:
            rec.slm_level = SLMLevel.HIGH_LIKELIHOOD
        elif raw > 50:
            rec.slm_level = SLMLevel.ELEVATED_LIKELIHOOD
        elif raw > 20:
            rec.slm_level = SLMLevel.POSSIBLE
        else:
            rec.slm_level = SLMLevel.UNLIKELY
        return rec

    def rank_by_slm(self) -> List[Tuple[str, float]]:
        return sorted(
            [(sid, r.slm_score) for sid, r in self.reg.slm_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def elevated_suppression(self, threshold: float = 50.0) -> List[str]:
        return [sid for sid, r in self.reg.slm_records.items()
                if r.slm_score > threshold]


# ─────────────────────────────────────────────────────────────────────────────
class BlackSwanEngine:
    """BSEWS-006 — Black Swan Likelihood with alert policy."""

    WATCH_THRESHOLD    = 40.0
    ELEVATED_THRESHOLD = 60.0
    CRITICAL_THRESHOLD = 80.0

    def __init__(self, reg: BSEWSRegistry) -> None:
        self.reg = reg

    def compute_bsl(self, signal_id: str) -> BSLRecord:
        rec = self.reg.bsl_records[signal_id]
        raw = (rec.anomaly_score + rec.cgi_score + rec.cpds_score
               + rec.early_velocity + rec.cross_domain_links) / 5.0
        rec.raw_bsl = round(raw, 2)
        # level
        if raw > 80:
            rec.bsl_level = BSLLevel.CRITICAL
        elif raw > 50:
            rec.bsl_level = BSLLevel.ELEVATED
        elif raw > 20:
            rec.bsl_level = BSLLevel.WATCH
        else:
            rec.bsl_level = BSLLevel.LOW
        # alert status
        if raw >= self.CRITICAL_THRESHOLD:
            rec.alert_status = AlertStatus.CRITICAL
        elif raw >= self.ELEVATED_THRESHOLD:
            rec.alert_status = AlertStatus.ELEVATED
        elif raw >= self.WATCH_THRESHOLD:
            rec.alert_status = AlertStatus.WATCH
        else:
            rec.alert_status = AlertStatus.NONE
        return rec

    def rank_by_bsl(self) -> List[Tuple[str, float]]:
        return sorted(
            [(sid, r.bsl_score) for sid, r in self.reg.bsl_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def critical_signals(self) -> List[str]:
        return [sid for sid, r in self.reg.bsl_records.items()
                if r.bsl_score >= self.CRITICAL_THRESHOLD]

    def elevated_signals(self) -> List[str]:
        return [sid for sid, r in self.reg.bsl_records.items()
                if r.bsl_score >= self.ELEVATED_THRESHOLD]

    def get_alerts(self) -> Dict[str, List[str]]:
        alerts: Dict[str, List[str]] = {"critical": [], "elevated": [], "watch": []}
        for sid, r in self.reg.bsl_records.items():
            score = r.bsl_score
            if score >= self.CRITICAL_THRESHOLD:
                alerts["critical"].append(sid)
            elif score >= self.ELEVATED_THRESHOLD:
                alerts["elevated"].append(sid)
            elif score >= self.WATCH_THRESHOLD:
                alerts["watch"].append(sid)
        return alerts


# ─────────────────────────────────────────────────────────────────────────────
class ArchetypeEngine:
    """BSEWS-007 — Classify under-coverage archetype from evidence features."""

    def __init__(self, reg: BSEWSRegistry) -> None:
        self.reg = reg

    @staticmethod
    def _classify(
        affiliation_exposure: float,
        topic_sensitivity:    float,
        content_anomaly:      float,
        cpds_normalized:      float,
        cgi_score:            float,
    ) -> UndercoverageArchetype:
        if affiliation_exposure >= 60:
            return UndercoverageArchetype.RISK_AVERSION
        if topic_sensitivity >= 70 and content_anomaly >= 80:
            return UndercoverageArchetype.COMPLEXITY_LAG
        if cpds_normalized >= 80 and cgi_score >= 40:
            return UndercoverageArchetype.VERIFICATION_DELAY
        if 40 <= cpds_normalized < 80 and cgi_score < 40:
            return UndercoverageArchetype.AGENDA_DISPLACEMENT
        return UndercoverageArchetype.STRUCTURAL_BLIND_SPOT

    def classify(self, signal_id: str) -> ArchetypeRecord:
        slm  = self.reg.slm_records[signal_id]
        anom = self.reg.anomaly_records[signal_id]
        cpds = self.reg.cpds_records[signal_id]
        cgi  = self.reg.cgi_records[signal_id]
        rec  = self.reg.archetype_records[signal_id]
        rec.archetype = self._classify(
            slm.affiliation_exposure,
            slm.topic_sensitivity,
            anom.content_anomaly,
            cpds.cpds_normalized,
            cgi.cgi_score,
        )
        return rec

    def by_archetype(self, archetype: UndercoverageArchetype) -> List[str]:
        return [sid for sid, r in self.reg.archetype_records.items()
                if r.archetype == archetype]


# ─────────────────────────────────────────────────────────────────────────────
class AuditEngine:
    """BSEWS-008 (AuditAgent) — Provenance, bias, and corroboration checks."""

    def __init__(self, reg: BSEWSRegistry) -> None:
        self.reg = reg

    def audit(self, signal_id: str) -> AuditRecord:
        return self.reg.audit_records[signal_id]

    def all_audits(self) -> List[AuditRecord]:
        return list(self.reg.audit_records.values())

    def failed_audits(self) -> List[str]:
        return [sid for sid, r in self.reg.audit_records.items() if not r.audit_passed]

    def corroboration_check(self, signal_id: str, min_count: int = 2) -> bool:
        return self.reg.audit_records[signal_id].corroboration_count >= min_count


# ─────────────────────────────────────────────────────────────────────────────
class BSEWSEngine:
    """Unified facade — delegates to all seven sub-engines."""

    def __init__(self, reg: BSEWSRegistry) -> None:
        self.reg       = reg
        self.anom_eng  = AnomalyEngine(reg)
        self.cgi_eng   = CoverageGapEngine(reg)
        self.div_eng   = DivergenceEngine(reg)
        self.slm_eng   = SuppressionEngine(reg)
        self.bsl_eng   = BlackSwanEngine(reg)
        self.arch_eng  = ArchetypeEngine(reg)
        self.audit_eng = AuditEngine(reg)

    # Record shortcuts
    def anomaly(self, signal_id: str) -> AnomalyRecord:
        return self.reg.anomaly_records[signal_id]

    def cgi(self, signal_id: str) -> CGIRecord:
        return self.reg.cgi_records[signal_id]

    def cpds(self, signal_id: str) -> CPDSRecord:
        return self.reg.cpds_records[signal_id]

    def slm(self, signal_id: str) -> SLMRecord:
        return self.reg.slm_records[signal_id]

    def bsl(self, signal_id: str) -> BSLRecord:
        return self.reg.bsl_records[signal_id]

    def archetype(self, signal_id: str) -> ArchetypeRecord:
        return self.reg.archetype_records[signal_id]

    def audit(self, signal_id: str) -> AuditRecord:
        return self.reg.audit_records[signal_id]

    # Ranked + filtered
    def rank_by_bsl(self)     -> List[Tuple[str, float]]: return self.bsl_eng.rank_by_bsl()
    def rank_by_anomaly(self) -> List[Tuple[str, float]]: return self.anom_eng.rank_by_anomaly()
    def rank_by_gap(self)     -> List[Tuple[str, float]]: return self.cgi_eng.rank_by_gap()
    def rank_by_slm(self)     -> List[Tuple[str, float]]: return self.slm_eng.rank_by_slm()
    def rank_by_divergence(self) -> List[Tuple[str, float]]: return self.div_eng.rank_by_divergence()

    def critical_signals(self)                          -> List[str]: return self.bsl_eng.critical_signals()
    def elevated_signals(self)                          -> List[str]: return self.bsl_eng.elevated_signals()
    def significant_gaps(self, threshold: float = 50.0) -> List[str]: return self.cgi_eng.significant_gaps(threshold)
    def high_divergence(self, threshold: float = 70.0)  -> List[str]: return self.div_eng.high_divergence(threshold)
    def elevated_suppression(self, threshold: float = 50.0) -> List[str]: return self.slm_eng.elevated_suppression(threshold)
    def failed_audits(self)                             -> List[str]: return self.audit_eng.failed_audits()
    def get_alerts(self)                                -> Dict[str, List[str]]: return self.bsl_eng.get_alerts()

    def summary(self) -> dict:
        return {
            "registry":             self.reg.summary(),
            "critical_signals":     self.bsl_eng.critical_signals(),
            "elevated_signals":     self.bsl_eng.elevated_signals(),
            "alerts":               self.bsl_eng.get_alerts(),
            "significant_gaps":     self.cgi_eng.significant_gaps(50.0),
            "elevated_suppression": self.slm_eng.elevated_suppression(50.0),
            "failed_audits":        self.audit_eng.failed_audits(),
        }
