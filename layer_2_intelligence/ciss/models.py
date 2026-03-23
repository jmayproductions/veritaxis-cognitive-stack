"""CISS — Civilizational Intelligence & Stewardship System
Models: enums, domain records, scored metrics, registry, and final report.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ── Domain enums ──────────────────────────────────────────────────────────────

class HealthDomain(Enum):
    ECONOMIC_STABILITY   = "Economic Stability"
    INSTITUTIONAL_TRUST  = "Institutional Trust"
    INFORMATION_INTEGRITY = "Information Integrity"
    SOCIAL_COHESION      = "Social Cohesion"
    PUBLIC_SAFETY        = "Public Safety"


class RiskTier(Enum):
    STABLE   = "Stable"
    WATCH    = "Watch"
    ELEVATED = "Elevated"
    CRITICAL = "Critical"


class InterventionType(Enum):
    PUBLIC_INFO     = "Public Information Campaign"
    MEDIA_LITERACY  = "Media Literacy Resource"
    POLICY_OPTION   = "Policy Option with Tradeoffs"
    RESOURCE_DEPLOY = "Resource Deployment"


class GuardrailStatus(Enum):
    PASSED  = "Passed"
    FLAGGED = "Flagged"
    BLOCKED = "Blocked"


# ── Level helpers ─────────────────────────────────────────────────────────────

def _chi_level(v: float) -> str:
    if v >= 75:
        return "Healthy"
    if v >= 50:
        return "Moderate"
    if v >= 25:
        return "Stressed"
    return "Critical"


def _risk_tier(v: float) -> RiskTier:
    if v >= 75:
        return RiskTier.CRITICAL
    if v >= 50:
        return RiskTier.ELEVATED
    if v >= 25:
        return RiskTier.WATCH
    return RiskTier.STABLE


# ── Domain & risk records ─────────────────────────────────────────────────────

@dataclass
class DomainHealthRecord:
    """Health score for one of the 5 civilizational domains."""
    domain:           HealthDomain
    score:            float           # 0–100
    trend:            str             # "improving" | "stable" | "declining"
    evidence_sources: List[str] = field(default_factory=list)
    uncertainty_band: float = 5.0    # ± points


@dataclass
class RiskRecord:
    """A single risk signal contributed by a source intelligence system."""
    risk_id:          str
    label:            str
    source_system:    str             # e.g. "RFPWS", "CMES", "DCDS"
    severity:         float           # 0–100 RSI contribution
    tier:             RiskTier
    confidence:       float           # 0.0–1.0
    evidence:         List[str] = field(default_factory=list)
    forecast_horizon: str = "30d"


@dataclass
class InterventionRecord:
    """A non-coercive intervention from the Non-Coercive Intervention Library (NCIL)."""
    intervention_id:          str
    label:                    str
    intervention_type:        InterventionType
    target_domain:            HealthDomain
    description:              str
    evidence_base:            List[str] = field(default_factory=list)
    tradeoffs:                List[str] = field(default_factory=list)
    requires_human_oversight: bool = True
    coercive:                 bool = False  # MUST always be False in NCIL


@dataclass
class OutcomeRecord:
    """Measured result of a past intervention for IRI computation."""
    intervention_id: str
    period:          str    # e.g. "2025-Q1"
    chi_delta:       float  # change in CHI after intervention (positive = improvement)
    rsi_delta:       float  # change in RSI after intervention (negative = improvement)
    notes:           str = ""


@dataclass
class AuditLogEntry:
    """Single immutable audit record for governance traceability."""
    timestamp:        str
    agent:            str
    action:           str
    inputs_summary:   str
    outputs_summary:  str
    guardrail_status: GuardrailStatus


# ── Computed score objects ────────────────────────────────────────────────────

@dataclass
class CivilizationalHealthIndex:
    """CHI — composite 0–100 plus per-domain scores."""
    composite:     float
    level:         str              # "Healthy" | "Moderate" | "Stressed" | "Critical"
    domain_scores: Dict[str, float]  # domain.value → score


@dataclass
class RiskSeverityIndex:
    """RSI — composite severity with tier and confidence band."""
    composite:        float
    tier:             RiskTier
    top_risks:        List[str]
    confidence_band:  float   # 1 − avg_confidence → uncertainty spread


@dataclass
class InformationClarityIndex:
    """ICI — ratio of verified signal to noise in the information environment."""
    score:        float          # 0–100 (derived from INFORMATION_INTEGRITY domain)
    signal_ratio: float          # 0.0–1.0
    noise_sources: List[str]


@dataclass
class TrustCohesionIndex:
    """TCI — composite of institutional trust and social cohesion."""
    score:               float
    institutional_trust: float
    social_cohesion:     float


@dataclass
class InterventionResultIndex:
    """IRI — aggregate effectiveness of tracked interventions over time."""
    score:                float   # 0–100
    tracked_interventions: int
    avg_chi_delta:         float
    avg_rsi_delta:         float


# ── Registry ──────────────────────────────────────────────────────────────────

@dataclass
class CISSRegistry:
    """Central in-memory store for all CISS records."""
    domain_records:       Dict[str, DomainHealthRecord]  = field(default_factory=dict)
    risk_records:         Dict[str, RiskRecord]          = field(default_factory=dict)
    intervention_records: Dict[str, InterventionRecord]  = field(default_factory=dict)
    outcome_records:      List[OutcomeRecord]            = field(default_factory=list)
    audit_log:            List[AuditLogEntry]            = field(default_factory=list)


# ── Final report ──────────────────────────────────────────────────────────────

@dataclass
class CISSReport:
    """Full CISS output: all metrics, EBIG briefs, interventions, audit summary."""
    chi:            CivilizationalHealthIndex
    rsi:            RiskSeverityIndex
    ici:            InformationClarityIndex
    tci:            TrustCohesionIndex
    iri:            InterventionResultIndex
    ebig_briefs:    List[Dict]
    interventions:  List[InterventionRecord]
    audit_summary:  str
    provenance:     str = "CISS v1.0 | GTRVS + UPACCS | No covert targeting"
