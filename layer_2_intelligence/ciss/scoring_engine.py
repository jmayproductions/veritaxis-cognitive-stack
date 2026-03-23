"""CISS scoring engine — computes CHI, RSI, ICI, TCI, IRI and assembles CISSReport."""
from __future__ import annotations
from dataclasses import dataclass
from statistics import mean
from typing import Dict, List

from .models import (
    CISSRegistry,
    CivilizationalHealthIndex,
    RiskSeverityIndex,
    InformationClarityIndex,
    TrustCohesionIndex,
    InterventionResultIndex,
    CISSReport,
    HealthDomain,
    RiskTier,
    _chi_level,
    _risk_tier,
)


@dataclass
class CISSEngine:
    registry: CISSRegistry

    # ── CHI — Civilizational Health Index ─────────────────────────────────────

    def compute_chi(self) -> CivilizationalHealthIndex:
        """Aggregate all domain scores into a composite CHI (0–100)."""
        scores: Dict[str, float] = {
            name: rec.score
            for name, rec in self.registry.domain_records.items()
        }
        composite = round(mean(scores.values()), 1) if scores else 0.0
        return CivilizationalHealthIndex(
            composite=composite,
            level=_chi_level(composite),
            domain_scores=scores,
        )

    # ── RSI — Risk Severity Index ──────────────────────────────────────────────

    def compute_rsi(self) -> RiskSeverityIndex:
        """Aggregate risk records into composite RSI with tier and confidence band."""
        risks = list(self.registry.risk_records.values())
        if not risks:
            return RiskSeverityIndex(
                composite=0.0,
                tier=RiskTier.STABLE,
                top_risks=[],
                confidence_band=0.0,
            )
        composite = round(mean(r.severity for r in risks), 1)
        avg_conf = mean(r.confidence for r in risks)
        top = sorted(risks, key=lambda r: r.severity, reverse=True)[:3]
        return RiskSeverityIndex(
            composite=composite,
            tier=_risk_tier(composite),
            top_risks=[r.label for r in top],
            confidence_band=round(1.0 - avg_conf, 2),
        )

    # ── ICI — Information Clarity Index ───────────────────────────────────────

    def compute_ici(self) -> InformationClarityIndex:
        """Derive ICI from the Information Integrity domain score (signal/noise proxy)."""
        ii_rec = self.registry.domain_records.get(HealthDomain.INFORMATION_INTEGRITY.value)
        score = ii_rec.score if ii_rec else 50.0
        signal_ratio = round(score / 100.0, 2)
        noise_sources = ii_rec.evidence_sources if ii_rec else []
        return InformationClarityIndex(
            score=score,
            signal_ratio=signal_ratio,
            noise_sources=noise_sources,
        )

    # ── TCI — Trust Cohesion Index ────────────────────────────────────────────

    def compute_tci(self) -> TrustCohesionIndex:
        """Composite of Institutional Trust and Social Cohesion domain scores."""
        trust = self.registry.domain_records.get(HealthDomain.INSTITUTIONAL_TRUST.value)
        cohesion = self.registry.domain_records.get(HealthDomain.SOCIAL_COHESION.value)
        t_score = trust.score if trust else 50.0
        c_score = cohesion.score if cohesion else 50.0
        composite = round((t_score + c_score) / 2.0, 1)
        return TrustCohesionIndex(
            score=composite,
            institutional_trust=t_score,
            social_cohesion=c_score,
        )

    # ── IRI — Intervention Result Index ───────────────────────────────────────

    def compute_iri(self) -> InterventionResultIndex:
        """Score intervention effectiveness from historical outcome records."""
        outcomes = self.registry.outcome_records
        if not outcomes:
            return InterventionResultIndex(
                score=50.0,
                tracked_interventions=0,
                avg_chi_delta=0.0,
                avg_rsi_delta=0.0,
            )
        avg_chi = round(mean(o.chi_delta for o in outcomes), 2)
        avg_rsi = round(mean(o.rsi_delta for o in outcomes), 2)
        # Positive chi_delta and negative rsi_delta both push IRI higher.
        iri_score = min(100.0, max(0.0, 50.0 + (avg_chi * 5.0) + (-avg_rsi * 5.0)))
        return InterventionResultIndex(
            score=round(iri_score, 1),
            tracked_interventions=len(outcomes),
            avg_chi_delta=avg_chi,
            avg_rsi_delta=avg_rsi,
        )

    # ── EBIG — Evidence-Backed Insight Generator ───────────────────────────────

    def generate_ebig_briefs(
        self,
        chi: CivilizationalHealthIndex,
        rsi: RiskSeverityIndex,
    ) -> List[Dict]:
        """Generate auditable, uncertainty-tagged briefs for all domains and risks."""
        briefs: List[Dict] = []

        # Domain briefs
        for name, score in chi.domain_scores.items():
            rec = self.registry.domain_records[name]
            briefs.append({
                "brief_type":         "domain",
                "domain":             name,
                "score":              score,
                "trend":              rec.trend,
                "what_is_happening":  f"{name} at {score:.0f}/100 — trend: {rec.trend}",
                "what_is_verified":   f"Sources: {', '.join(rec.evidence_sources)}",
                "what_is_uncertain":  f"±{rec.uncertainty_band:.1f} pts uncertainty band",
                "what_to_watch_next": "Monitor 30-day trend; re-evaluate if score shifts ≥5 pts",
                "provenance":         "CISS v1.0 | UPACCS",
            })

        # Risk briefs
        for risk in self.registry.risk_records.values():
            briefs.append({
                "brief_type":         "risk",
                "risk_id":            risk.risk_id,
                "label":              risk.label,
                "what_is_happening":  f"{risk.tier.value} risk from {risk.source_system}",
                "what_is_verified":   "; ".join(risk.evidence),
                "what_is_uncertain":  f"Confidence: {risk.confidence:.0%} | ±{(1 - risk.confidence):.0%} uncertainty",
                "what_to_watch_next": f"Forecast horizon: {risk.forecast_horizon}",
                "provenance":         f"CISS v1.0 | {risk.source_system} | GTRVS",
            })

        return briefs

    # ── Full report ────────────────────────────────────────────────────────────

    def generate_report(self) -> CISSReport:
        """Assemble a complete, auditable CISSReport from all computed metrics."""
        chi = self.compute_chi()
        rsi = self.compute_rsi()
        ici = self.compute_ici()
        tci = self.compute_tci()
        iri = self.compute_iri()
        briefs = self.generate_ebig_briefs(chi, rsi)

        # NCIL: only non-coercive interventions are surfaced
        safe_interventions = [
            i for i in self.registry.intervention_records.values()
            if not i.coercive
        ]

        audit_count = len(self.registry.audit_log)
        audit_summary = (
            f"{audit_count} audit log entries. "
            "All interventions verified non-coercive. "
            "Human oversight required for all recommendations. "
            "No individual or group targeting. "
            "Analysis strictly separated from advocacy."
        )

        return CISSReport(
            chi=chi,
            rsi=rsi,
            ici=ici,
            tci=tci,
            iri=iri,
            ebig_briefs=briefs,
            interventions=safe_interventions,
            audit_summary=audit_summary,
            provenance="CISS v1.0 | GTRVS + UPACCS | No covert targeting",
        )

    # ── Domain rankings ───────────────────────────────────────────────────────

    def rank_domains_by_health(self) -> List[tuple]:
        return sorted(
            ((name, rec.score) for name, rec in self.registry.domain_records.items()),
            key=lambda x: x[1],
        )

    def rank_risks_by_severity(self) -> List[tuple]:
        return sorted(
            ((rid, rec.severity) for rid, rec in self.registry.risk_records.items()),
            key=lambda x: x[1],
            reverse=True,
        )

    def critical_risks(self) -> List[str]:
        return [
            rid for rid, rec in self.registry.risk_records.items()
            if rec.tier == RiskTier.CRITICAL
        ]

    def declining_domains(self) -> List[str]:
        return [
            name for name, rec in self.registry.domain_records.items()
            if rec.trend == "declining"
        ]
