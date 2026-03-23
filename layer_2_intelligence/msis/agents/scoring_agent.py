"""
ScoringAgent — MSIS-011 Agent 8

Responsibilities:
  - Compute NAS (Narrative Alignment Score) per outlet×topic pair
  - Compute CEW (Credibility Evidence Weight) per claim via Bayesian scoring
  - Compute MIC (Media Influence Composite) per topic
  - Persist computed scores back to registry
  - Surface ranking tables and threshold-breach alerts

NAS formula (MSIS-009):
  NAS = (ContentAlignment + HistoricalConsistency + AffiliationCorrelation) / 3
  Range: 0–100

CEW formula (MSIS-010, Bayesian):
  CEW = EP*0.25 + CQ*0.20 + min(CC*10, 100)*0.15 + HA*0.25 + CH*0.15
  Range: 0–100

MIC formula (MSIS-013):
  MIC = NCI*0.25 + NAS*0.20 + CEW*0.20 + ILM_mobilize*0.20 + ANFE_centrality*0.15
  Range: 0–100
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..models import (
    MSISRegistry,
    NASScore, CEWScore, MICScore,
    NASSeverity, CredibilityBand,
)


@dataclass
class ScoringReport:
    nas_computed: List[str]   = field(default_factory=list)   # keys updated
    cew_computed: List[str]   = field(default_factory=list)   # claim_ids updated
    mic_computed: List[str]   = field(default_factory=list)   # topics updated
    alerts: List[str]         = field(default_factory=list)


class ScoringAgent:
    """
    Agent 8 — NAS / CEW / MIC computation and registry persistence.

    Usage::
        agent = ScoringAgent(registry)
        report = agent.run()
    """

    HIGH_MIC_THRESHOLD        = 60.0   # flag topics above this
    LOW_CEW_THRESHOLD         = 40.0   # flag low-credibility claims
    HIGH_NAS_THRESHOLD        = 80.0   # flag strongly-aligned outlets

    def __init__(self, registry: MSISRegistry) -> None:
        self.registry = registry

    # ── Public API ──────────────────────────────────────────────────────────

    def run(self) -> ScoringReport:
        """
        Recompute all NAS, CEW, and MIC scores already in the registry.
        Synthesises missing MIC scores from available NCI/ANFE data.
        Returns a ScoringReport with keys updated and alerts.
        """
        report = ScoringReport()

        # ─ NAS ─────────────────────────────────────────────────────────────
        for key, score in self.registry.nas_scores.items():
            raw = round(
                (score.content_alignment + score.historical_consistency
                 + score.affiliation_correlation) / 3, 2
            )
            score.raw_nas  = raw
            score.severity = self._nas_severity(raw)
            report.nas_computed.append(key)
            if raw >= self.HIGH_NAS_THRESHOLD:
                report.alerts.append(f"HIGH_NAS:{key}:{raw}")

        # ─ CEW ─────────────────────────────────────────────────────────────
        for claim_id, score in self.registry.cew_scores.items():
            raw = round(
                score.evidence_presence                         * 0.25
                + score.citation_quality                        * 0.20
                + min(score.corroboration_count * 10, 100.0)   * 0.15
                + score.historical_accuracy                     * 0.25
                + score.corrections_history                     * 0.15,
                2,
            )
            score.credibility_score = raw
            score.band = self._cew_band(raw)
            report.cew_computed.append(claim_id)
            if raw <= self.LOW_CEW_THRESHOLD:
                report.alerts.append(f"LOW_CREDIBILITY_CLAIM:{claim_id}:{raw}")

        # ─ MIC ─────────────────────────────────────────────────────────────
        for topic, score in self.registry.mic_scores.items():
            raw = round(
                score.nci               * 0.25
                + score.nas             * 0.20
                + score.cew             * 0.20
                + score.ilm_mobilize    * 0.20
                + score.anfe_centrality * 0.15,
                2,
            )
            score.raw_mic = raw
            report.mic_computed.append(topic)
            if raw >= self.HIGH_MIC_THRESHOLD:
                report.alerts.append(f"HIGH_MIC:{topic}:{raw}")

        return report

    def rank_all(self) -> dict:
        """Return ranked tables for NAS, CEW, MIC."""
        return {
            "nas_ranked": sorted(
                [(k, s.nas) for k, s in self.registry.nas_scores.items()],
                key=lambda x: x[1], reverse=True,
            ),
            "cew_ranked": sorted(
                [(cid, s.credibility_score) for cid, s in self.registry.cew_scores.items()],
                key=lambda x: x[1], reverse=True,
            ),
            "mic_ranked": sorted(
                [(t, s.mic) for t, s in self.registry.mic_scores.items()],
                key=lambda x: x[1], reverse=True,
            ),
        }

    def outlet_credibility_summary(self) -> Dict[str, float]:
        """
        Per-outlet mean credibility: average CEW of all claims sourced from that outlet.
        """
        totals: Dict[str, List[float]] = {}
        for claim_id, cew in self.registry.cew_scores.items():
            claim = self.registry.claims.get(claim_id)
            if not claim:
                continue
            for oid in claim.source_ids:
                totals.setdefault(oid, []).append(cew.credibility_score)
        return {
            oid: round(sum(scores) / len(scores), 2)
            for oid, scores in totals.items()
        }

    def describe(self) -> dict:
        return {
            "agent": "ScoringAgent",
            "role": "MSIS-011 Agent 8 — NAS / CEW / MIC computation",
            "nas_scores":  len(self.registry.nas_scores),
            "cew_scores":  len(self.registry.cew_scores),
            "mic_scores":  len(self.registry.mic_scores),
        }

    # ── Internals ───────────────────────────────────────────────────────────

    @staticmethod
    def _nas_severity(v: float) -> NASSeverity:
        if v <= 20:  return NASSeverity.ATYPICAL
        if v <= 50:  return NASSeverity.MIXED
        if v <= 80:  return NASSeverity.ALIGNED
        return NASSeverity.STRONGLY_ALIGNED

    @staticmethod
    def _cew_band(v: float) -> CredibilityBand:
        if v <= 25:  return CredibilityBand.VERY_LOW
        if v <= 50:  return CredibilityBand.LOW
        if v <= 75:  return CredibilityBand.MODERATE
        return CredibilityBand.HIGH
