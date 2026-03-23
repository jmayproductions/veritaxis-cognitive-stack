"""CISS data loader — seeds the CISSRegistry with representative baseline data.

Sources referenced align with the stack integration map:
  DCDS / FMGS     → economic signals
  IPMSIS / MTCDS  → trust & media signals
  CMES / BSEWS    → narrative instability
  RFPWS / CIBFS   → polarisation & belief
  AIDDS / CNDFIS  → deception & forensic integrity
  CSIADS / CIVWS  → crowd signal validation
"""
from __future__ import annotations
from .models import (
    CISSRegistry,
    DomainHealthRecord,
    RiskRecord,
    InterventionRecord,
    OutcomeRecord,
    HealthDomain,
    RiskTier,
    InterventionType,
)


def populate_ciss_registry(r: CISSRegistry) -> None:
    """Load baseline domain health, risks, interventions, and outcome history."""

    # ── Domain health records ─────────────────────────────────────────────────

    _domains = [
        DomainHealthRecord(
            domain=HealthDomain.ECONOMIC_STABILITY,
            score=58.0,
            trend="declining",
            evidence_sources=["DCDS", "FMGS"],
            uncertainty_band=6.0,
        ),
        DomainHealthRecord(
            domain=HealthDomain.INSTITUTIONAL_TRUST,
            score=44.0,
            trend="declining",
            evidence_sources=["IPMSIS", "MTCDS"],
            uncertainty_band=8.0,
        ),
        DomainHealthRecord(
            domain=HealthDomain.INFORMATION_INTEGRITY,
            score=41.0,
            trend="declining",
            evidence_sources=["CMES", "BSEWS", "AIDDS"],
            uncertainty_band=9.0,
        ),
        DomainHealthRecord(
            domain=HealthDomain.SOCIAL_COHESION,
            score=50.0,
            trend="stable",
            evidence_sources=["RFPWS", "CIBFS"],
            uncertainty_band=7.0,
        ),
        DomainHealthRecord(
            domain=HealthDomain.PUBLIC_SAFETY,
            score=65.0,
            trend="stable",
            evidence_sources=["CNDFIS", "CSIADS"],
            uncertainty_band=5.0,
        ),
    ]
    for d in _domains:
        r.domain_records[d.domain.value] = d

    # ── Risk records ──────────────────────────────────────────────────────────

    _risks = [
        RiskRecord(
            risk_id="RISK-001",
            label="Narrative Instability Wave",
            source_system="CMES/BSEWS",
            severity=72.0,
            tier=RiskTier.ELEVATED,
            confidence=0.82,
            evidence=[
                "CMES cross-platform narrative divergence at +34% (30-day baseline)",
                "BSEWS Alert Level 2 — belief system stress threshold breached",
            ],
            forecast_horizon="14d",
        ),
        RiskRecord(
            risk_id="RISK-002",
            label="Polarization Spike — Economic Grievance Vector",
            source_system="RFPWS/CIBFS",
            severity=68.0,
            tier=RiskTier.ELEVATED,
            confidence=0.76,
            evidence=[
                "RFPWS fracture index +18 pts over 30d — economic identity fracture widening",
                "CIBFS outrage cycle pattern detected across 3 major platforms",
            ],
            forecast_horizon="30d",
        ),
        RiskRecord(
            risk_id="RISK-003",
            label="Institutional Trust Erosion",
            source_system="IPMSIS/MTCDS",
            severity=61.0,
            tier=RiskTier.WATCH,
            confidence=0.71,
            evidence=[
                "IPMSIS institutional credibility score −12% over 90d",
                "MTCDS media trust amplification index +22% (negative framing dominant)",
            ],
            forecast_horizon="60d",
        ),
        RiskRecord(
            risk_id="RISK-004",
            label="Coordinated Disinformation Campaign",
            source_system="AIDDS/CNDFIS",
            severity=55.0,
            tier=RiskTier.WATCH,
            confidence=0.68,
            evidence=[
                "AIDDS synthetic amplification signature detected — 3 coordinated account clusters",
                "CNDFIS forensic trace: narrative seeding pattern consistent with prior RISK-001 precursors",
            ],
            forecast_horizon="21d",
        ),
    ]
    for risk in _risks:
        r.risk_records[risk.risk_id] = risk

    # ── Intervention records (NCIL) ───────────────────────────────────────────

    _interventions = [
        InterventionRecord(
            intervention_id="INT-001",
            label="Media Literacy Public Campaign",
            intervention_type=InterventionType.MEDIA_LITERACY,
            target_domain=HealthDomain.INFORMATION_INTEGRITY,
            description=(
                "Distribute sourced, plain-language guides on identifying misinformation "
                "and understanding source provenance. Deployment via public broadcasters, "
                "community centres, and public libraries. All materials openly licensed."
            ),
            evidence_base=[
                "Pennycook & Rand (2021): literacy nudges reduce false belief by 18–32%",
                "CMES narrative stress correlated with low ICI — targeting ICI uplift reduces RSI",
            ],
            tradeoffs=[
                "High upfront production and distribution cost",
                "Effectiveness varies significantly by demographic and delivery channel",
                "Impact timeline: 6–12 months to reach measurable CHI improvement",
            ],
            requires_human_oversight=True,
            coercive=False,
        ),
        InterventionRecord(
            intervention_id="INT-002",
            label="Economic Stress Early Relief Package",
            intervention_type=InterventionType.RESOURCE_DEPLOY,
            target_domain=HealthDomain.ECONOMIC_STABILITY,
            description=(
                "Targeted short-term economic support for highest-stress regions identified "
                "by DCDS stress clustering and FMGS liquidity index readings. "
                "Allocation criteria published publicly prior to deployment."
            ),
            evidence_base=[
                "DCDS regional stress clusters — Q4 data shows 3 regions below critical threshold",
                "FMGS household liquidity index <0.3 in affected zones",
            ],
            tradeoffs=[
                "Budget requires temporary reallocation from other programmes",
                "Risk of perceived inequity if targeting criteria are not clearly communicated",
                "Effectiveness diminishes without longer-term structural reform",
            ],
            requires_human_oversight=True,
            coercive=False,
        ),
        InterventionRecord(
            intervention_id="INT-003",
            label="Cross-Community Dialogue Programme",
            intervention_type=InterventionType.PUBLIC_INFO,
            target_domain=HealthDomain.SOCIAL_COHESION,
            description=(
                "Fund structured, voluntary cross-partisan dialogue events in high-fracture "
                "zones identified by RFPWS. Events are open to the public, facilitated by "
                "neutral mediators, and outcomes reported transparently."
            ),
            evidence_base=[
                "RFPWS top-5 fracture zones — economic grievance and identity fracture dominant",
                "Paluck et al. (2019): contact-based dialogue reduces intergroup prejudice in controlled settings",
            ],
            tradeoffs=[
                "Participation is entirely voluntary — reach uncertain in high-fracture zones",
                "May face resistance from polarised actors invested in maintaining fractures",
                "Single-event interventions have limited long-term impact without follow-up",
            ],
            requires_human_oversight=True,
            coercive=False,
        ),
        InterventionRecord(
            intervention_id="INT-004",
            label="Transparent Institutional Communication Initiative",
            intervention_type=InterventionType.PUBLIC_INFO,
            target_domain=HealthDomain.INSTITUTIONAL_TRUST,
            description=(
                "Support institutions in adopting plain-language, proactive communication "
                "standards. Publish decision rationales with evidence citations. "
                "All communication templates open-source and independently auditable."
            ),
            evidence_base=[
                "IPMSIS: trust erosion correlates with perceived opacity in decision-making",
                "MTCDS: negative framing amplification decreases when institutions proactively explain decisions",
            ],
            tradeoffs=[
                "Requires significant internal culture change within institutions",
                "Benefit accrues slowly — trust rebuilding is a long-term process",
            ],
            requires_human_oversight=True,
            coercive=False,
        ),
    ]
    for intv in _interventions:
        r.intervention_records[intv.intervention_id] = intv

    # ── Historical outcome records ─────────────────────────────────────────────

    _outcomes = [
        OutcomeRecord(
            intervention_id="INT-001",
            period="2025-Q1",
            chi_delta=+2.3,
            rsi_delta=-4.1,
            notes="ICI improved +3.8 pts post-campaign rollout in 2 pilot regions (n=340,000)",
        ),
        OutcomeRecord(
            intervention_id="INT-002",
            period="2025-Q2",
            chi_delta=+3.1,
            rsi_delta=-5.8,
            notes="DCDS stress index fell −8% in 3 targeted regions within 60d of deployment",
        ),
        OutcomeRecord(
            intervention_id="INT-003",
            period="2025-Q3",
            chi_delta=+1.4,
            rsi_delta=-2.2,
            notes="RFPWS fracture index reduced −4 pts in 2 of 5 high-fracture zones post-events",
        ),
    ]
    r.outcome_records.extend(_outcomes)
