"""
BSEWS Models — Black Swan & Suppression Early Warning System
(BSEWS-001 through BSEWS-010)

Enums (5):
  UndercoverageArchetype, BSLLevel, SLMLevel, CGILevel, AlertStatus

Dataclasses (8):
  SignalRecord, AnomalyRecord, CGIRecord, CPDSRecord,
  SLMRecord, BSLRecord, ArchetypeRecord, AuditRecord

Registry:
  BSEWSRegistry — 8 typed dicts, summary(), get_critical_signals(),
                  get_elevated_signals()
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List

# ─────────────────────────────────────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────────────────────────────────────

class UndercoverageArchetype(str, Enum):
    """BSEWS-007 — Why coverage gaps exist (no intent assumed)."""
    COMPLEXITY_LAG        = "complexity_lag"        # hard-to-explain topic
    VERIFICATION_DELAY    = "verification_delay"    # lack of early confirmation
    RISK_AVERSION         = "risk_aversion"         # legal/brand concerns
    AGENDA_DISPLACEMENT   = "agenda_displacement"   # competing high-salience events
    STRUCTURAL_BLIND_SPOT = "structural_blind_spot" # coverage norms/misalignment


class BSLLevel(str, Enum):
    """Black Swan Likelihood bands (0–100)."""
    LOW      = "low"       # 0–20
    WATCH    = "watch"     # 21–50
    ELEVATED = "elevated"  # 51–80
    CRITICAL = "critical"  # 81–100


class SLMLevel(str, Enum):
    """Suppression Likelihood Model bands."""
    UNLIKELY            = "unlikely"             # 0–20
    POSSIBLE            = "possible"             # 21–50
    ELEVATED_LIKELIHOOD = "elevated_likelihood"  # 51–80
    HIGH_LIKELIHOOD     = "high_likelihood"      # 81–100


class CGILevel(str, Enum):
    """Coverage Gap Index interpretation bands."""
    NO_GAP          = "no_gap"           # 0–20
    MODERATE_GAP    = "moderate_gap"     # 21–50
    SIGNIFICANT_GAP = "significant_gap"  # 51–80
    EXTREME_GAP     = "extreme_gap"      # 81–100


class AlertStatus(str, Enum):
    """BSEWS-010 alert policy thresholds."""
    NONE     = "none"     # BSL < 40
    WATCH    = "watch"    # BSL >= 40
    ELEVATED = "elevated" # BSL >= 60
    CRITICAL = "critical" # BSL >= 80


# ─────────────────────────────────────────────────────────────────────────────
# Dataclasses
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class SignalRecord:
    """Core signal metadata."""
    signal_id:      str
    title:          str
    topic_domain:   str
    domains_linked: int   # distinct sectors touched
    notes:          str = ""
    flags:          List[str] = field(default_factory=list)


@dataclass
class AnomalyRecord:
    """BSEWS-002 — Anomaly Detection Engine (ADE) outputs."""
    signal_id:          str
    content_anomaly:    float  # z-score vs baseline 0–100
    engagement_anomaly: float  # engagement/reach deviation 0–100
    source_rarity:      float  # inverse source-topic frequency 0–100
    raw_anomaly_score:  float  # pre-computed mean; recomputed by engine
    flags:              List[str] = field(default_factory=list)
    notes:              str = ""

    @property
    def anomaly_score(self) -> float:
        return round(self.raw_anomaly_score, 2)


@dataclass
class CGIRecord:
    """BSEWS-003 — Coverage Gap Index."""
    signal_id:         str
    expected_coverage: float    # 0–100  predicted from topic risk + analogs
    observed_coverage: float    # 0–100  weighted Tier 1+2 mentions
    impact_weight:     float    # 0–1    severity proxy
    raw_cgi:           float    # (expected – observed) * weight; clamped [0,100]
    cgi_level:         CGILevel
    flags:             List[str] = field(default_factory=list)
    notes:             str = ""

    @property
    def cgi_score(self) -> float:
        return round(self.raw_cgi, 2)


@dataclass
class CPDSRecord:
    """BSEWS-005 — Cross-Platform Divergence Score."""
    signal_id:       str
    mentions_t3_t5:  int    # non-mainstream (Tier 3–5) mentions
    mentions_t1_t2:  int    # mainstream (Tier 1–2) mentions
    total_mentions:  int
    cpds_raw:        float  # -1 to +1
    cpds_normalized: float  # 0–100  = (cpds_raw + 1) / 2 * 100
    flags:           List[str] = field(default_factory=list)


@dataclass
class SLMRecord:
    """BSEWS-004 — Suppression Likelihood Model."""
    signal_id:                 str
    cgi_input:                 float   # CGI score (0–100) used as SLM input
    cross_platform_divergence: float   # CPDS normalized (0–100)
    topic_sensitivity:         float   # historical under-reporting propensity (0–100)
    affiliation_exposure:      float   # entity-outlet overlap, bounded (0–100)
    raw_slm:                   float   # mean of 4 inputs
    slm_level:                 SLMLevel
    confidence:                float   # 0–1
    flags:                     List[str] = field(default_factory=list)
    notes:                     str = ""

    @property
    def slm_score(self) -> float:
        return round(self.raw_slm, 2)


@dataclass
class BSLRecord:
    """BSEWS-006 — Black Swan Likelihood composite."""
    signal_id:          str
    anomaly_score:      float   # ADE output (0–100)
    cgi_score:          float   # coverage gap  (0–100)
    cpds_score:         float   # divergence normalized (0–100)
    early_velocity:     float   # ANFE early-stage velocity (0–100)
    cross_domain_links: float   # domain score 0–100 (count-derived)
    raw_bsl:            float   # (anomaly+cgi+cpds+vel+links) / 5
    bsl_level:          BSLLevel
    confidence:         float   # 0–1
    alert_status:       AlertStatus
    flags:              List[str] = field(default_factory=list)

    @property
    def bsl_score(self) -> float:
        return round(self.raw_bsl, 2)


@dataclass
class ArchetypeRecord:
    """BSEWS-007 — Under-coverage archetype."""
    signal_id:  str
    archetype:  UndercoverageArchetype
    confidence: float
    evidence:   str
    flags:      List[str] = field(default_factory=list)


@dataclass
class AuditRecord:
    """BSEWS-008 (AuditAgent) — Bias checks, provenance, counter-hypotheses."""
    signal_id:           str
    bias_flags:          List[str]
    counter_hypotheses:  List[str]
    provenance_sources:  List[str]
    corroboration_count: int
    audit_passed:        bool   # corroboration_count >= 2
    notes:               str = ""


# ─────────────────────────────────────────────────────────────────────────────
# Registry
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class BSEWSRegistry:
    """Central registry — 8 tables, 5 seeded signals."""
    signals:           Dict[str, SignalRecord]    = field(default_factory=dict)
    anomaly_records:   Dict[str, AnomalyRecord]  = field(default_factory=dict)
    cgi_records:       Dict[str, CGIRecord]      = field(default_factory=dict)
    cpds_records:      Dict[str, CPDSRecord]     = field(default_factory=dict)
    slm_records:       Dict[str, SLMRecord]      = field(default_factory=dict)
    bsl_records:       Dict[str, BSLRecord]      = field(default_factory=dict)
    archetype_records: Dict[str, ArchetypeRecord] = field(default_factory=dict)
    audit_records:     Dict[str, AuditRecord]    = field(default_factory=dict)

    def summary(self) -> dict:
        return {
            "signals":           len(self.signals),
            "anomaly_records":   len(self.anomaly_records),
            "cgi_records":       len(self.cgi_records),
            "cpds_records":      len(self.cpds_records),
            "slm_records":       len(self.slm_records),
            "bsl_records":       len(self.bsl_records),
            "archetype_records": len(self.archetype_records),
            "audit_records":     len(self.audit_records),
        }

    def get_critical_signals(self) -> List[str]:
        return [sid for sid, r in self.bsl_records.items()
                if r.alert_status == AlertStatus.CRITICAL]

    def get_elevated_signals(self) -> List[str]:
        return [sid for sid, r in self.bsl_records.items()
                if r.alert_status in (AlertStatus.ELEVATED, AlertStatus.CRITICAL)]
