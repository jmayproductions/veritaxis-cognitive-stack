"""
AuditAgent — MSIS-011 Agent 9

Responsibilities:
  - Run bias checks across all scored dimensions (NAS, CEW, NCI, MIC)
  - Identify data gaps: missing SPAV vectors, CEW scores, ANFE metrics
  - Flag uncertainty bands on scores below confidence thresholds
  - Produce a provenance log: which agents contributed to each record
  - Generate a final system audit report before Veritaxis integration

Bias checks performed:
  1. Source concentration bias  — all claims in a cluster from ≤1 outlet polarity
  2. Credibility inversion      — high NAS but low CEW (aligned but uncredible)
  3. Missing coverage           — clusters with no CEW scores at all
  4. Amplification asymmetry    — ANFE centrality >> NCI (few nodes, low message cohesion)
  5. Donor-editorial alignment  — outlet has high NAS AND high donor_exposure
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..models import MSISRegistry


@dataclass
class AuditFinding:
    check_id: str           # e.g. "CREDIBILITY_INVERSION"
    severity: str           # "HIGH" | "MEDIUM" | "LOW"
    entity_id: str          # outlet_id / cluster_id / claim_id
    detail: str
    recommendation: str = ""


@dataclass
class AuditReport:
    findings: List[AuditFinding] = field(default_factory=list)
    data_gaps: List[str]         = field(default_factory=list)
    provenance_log: Dict[str, List[str]] = field(default_factory=dict)
    overall_confidence: float    = 1.0    # degrades with each gap/low-confidence field

    def summary(self) -> dict:
        by_severity = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for f in self.findings:
            by_severity[f.severity] = by_severity.get(f.severity, 0) + 1
        return {
            "total_findings": len(self.findings),
            "by_severity":    by_severity,
            "data_gaps":      len(self.data_gaps),
            "overall_confidence": self.overall_confidence,
        }


class AuditAgent:
    """
    Agent 9 — Bias checks, uncertainty flags, and provenance logging.

    Usage::
        agent = AuditAgent(registry)
        report = agent.run()
    """

    CREDIBILITY_INVERSION_NAS_MIN   = 75.0   # NAS above this…
    CREDIBILITY_INVERSION_CEW_MAX   = 50.0   # …but CEW below this → flag
    AMPLIFICATION_ASYMMETRY_RATIO   = 2.0    # centrality / NCI > this → flag
    DONOR_EDITORIAL_EXPOSURE_MIN    = 40.0
    DONOR_EDITORIAL_NAS_MIN         = 75.0
    CONFIDENCE_PENALTY_PER_GAP      = 0.05

    def __init__(self, registry: MSISRegistry) -> None:
        self.registry = registry

    # ── Public API ──────────────────────────────────────────────────────────

    def run(self) -> AuditReport:
        report = AuditReport()

        self._check_source_concentration(report)
        self._check_credibility_inversion(report)
        self._check_missing_cew(report)
        self._check_amplification_asymmetry(report)
        self._check_donor_editorial_alignment(report)
        self._detect_data_gaps(report)
        self._build_provenance_log(report)

        # Confidence decay per data gap
        report.overall_confidence = max(
            0.0,
            round(1.0 - len(report.data_gaps) * self.CONFIDENCE_PENALTY_PER_GAP, 3),
        )

        return report

    def describe(self) -> dict:
        return {
            "agent": "AuditAgent",
            "role": "MSIS-011 Agent 9 — Bias checks, uncertainty, provenance logs",
            "checks_performed": 5,
            "outlets_audited": len(self.registry.outlets),
            "clusters_audited": len(self.registry.clusters),
        }

    # ── Bias Checks ──────────────────────────────────────────────────────────

    def _check_source_concentration(self, report: AuditReport) -> None:
        """Flag clusters whose claims come from outlets with overlapping SPAV polarity."""
        for cluster_id, cluster in self.registry.clusters.items():
            outlet_ids = set()
            for cid in cluster.claim_ids:
                claim = self.registry.claims.get(cid)
                if claim:
                    outlet_ids.update(claim.source_ids)

            if len(outlet_ids) <= 1:
                report.findings.append(AuditFinding(
                    check_id   = "SOURCE_CONCENTRATION_BIAS",
                    severity   = "HIGH",
                    entity_id  = cluster_id,
                    detail     = f"Cluster has claims from only {len(outlet_ids)} outlet(s): {outlet_ids}",
                    recommendation = "Seek corroborating coverage from outlets with differing SPAV vectors.",
                ))

    def _check_credibility_inversion(self, report: AuditReport) -> None:
        """Flag outlet×topic pairs that are highly aligned but citing low-credibility claims."""
        # Build outlet→mean_cew
        outlet_cew: Dict[str, List[float]] = {}
        for claim_id, cew in self.registry.cew_scores.items():
            claim = self.registry.claims.get(claim_id)
            if not claim:
                continue
            for oid in claim.source_ids:
                outlet_cew.setdefault(oid, []).append(cew.credibility_score)

        mean_cew: Dict[str, float] = {
            oid: sum(scores) / len(scores) for oid, scores in outlet_cew.items()
        }

        for nas_key, nas in self.registry.nas_scores.items():
            oid = nas.source_id
            cew_mean = mean_cew.get(oid, None)
            if cew_mean is None:
                continue
            if nas.nas >= self.CREDIBILITY_INVERSION_NAS_MIN and cew_mean <= self.CREDIBILITY_INVERSION_CEW_MAX:
                report.findings.append(AuditFinding(
                    check_id   = "CREDIBILITY_INVERSION",
                    severity   = "HIGH",
                    entity_id  = nas_key,
                    detail     = f"NAS={nas.nas:.1f} (strongly aligned) but mean CEW={cew_mean:.1f} (low credibility)",
                    recommendation = "High editorial alignment combined with poor sourcing quality — review claims.",
                ))

    def _check_missing_cew(self, report: AuditReport) -> None:
        """Flag clusters where no claims have CEW scores."""
        for cluster_id, cluster in self.registry.clusters.items():
            has_cew = any(cid in self.registry.cew_scores for cid in cluster.claim_ids)
            if not has_cew:
                report.findings.append(AuditFinding(
                    check_id   = "MISSING_CREDIBILITY_SCORES",
                    severity   = "MEDIUM",
                    entity_id  = cluster_id,
                    detail     = "No CEW scores found for any claims in this cluster.",
                    recommendation = "Run CEW scoring on all cluster claims before computing MIC.",
                ))

    def _check_amplification_asymmetry(self, report: AuditReport) -> None:
        """Flag clusters where ANFE centrality >> NCI (few powerful nodes, low coherence)."""
        for cluster_id, anfe in self.registry.anfe_metrics.items():
            nci = self.registry.nci_scores.get(cluster_id)
            if nci is None or nci.raw_nci == 0:
                continue
            ratio = anfe.influencer_centrality / nci.raw_nci
            if ratio >= self.AMPLIFICATION_ASYMMETRY_RATIO:
                report.findings.append(AuditFinding(
                    check_id   = "AMPLIFICATION_ASYMMETRY",
                    severity   = "MEDIUM",
                    entity_id  = cluster_id,
                    detail     = (f"Centrality={anfe.influencer_centrality:.1f}, "
                                  f"NCI={nci.raw_nci:.1f}, ratio={ratio:.2f}. "
                                  f"Few powerful amplifiers driving low-coherence narrative."),
                    recommendation = "Investigate key amplifier accounts for coordinated inauthentic behaviour.",
                ))

    def _check_donor_editorial_alignment(self, report: AuditReport) -> None:
        """Flag outlets with high donor exposure that also score high NAS on aligned topics."""
        for nas_key, nas in self.registry.nas_scores.items():
            oid = nas.source_id
            aff = self.registry.affiliations.get(oid)
            if aff is None:
                continue
            if (nas.nas >= self.DONOR_EDITORIAL_NAS_MIN
                    and aff.donor_exposure >= self.DONOR_EDITORIAL_EXPOSURE_MIN):
                report.findings.append(AuditFinding(
                    check_id   = "DONOR_EDITORIAL_ALIGNMENT",
                    severity   = "MEDIUM",
                    entity_id  = nas_key,
                    detail     = (f"Outlet '{oid}' has NAS={nas.nas:.1f} and "
                                  f"donor_exposure={aff.donor_exposure:.1f}."),
                    recommendation = "Review donor interests vs editorial line on this topic for conflict of interest.",
                ))

    # ── Data Gaps ─────────────────────────────────────────────────────────

    def _detect_data_gaps(self, report: AuditReport) -> None:
        for oid in self.registry.outlets:
            if oid not in self.registry.spav_vectors:
                report.data_gaps.append(f"MISSING_SPAV:{oid}")
            if oid not in self.registry.affiliations:
                report.data_gaps.append(f"MISSING_FAM:{oid}")

        for cluster_id in self.registry.clusters:
            if cluster_id not in self.registry.nci_scores:
                report.data_gaps.append(f"MISSING_NCI:{cluster_id}")
            if cluster_id not in self.registry.anfe_metrics:
                report.data_gaps.append(f"MISSING_ANFE:{cluster_id}")

        for topic in self.registry.mic_scores:
            mic = self.registry.mic_scores[topic]
            if mic.raw_mic == 0:
                report.data_gaps.append(f"ZERO_MIC:{topic}")

    # ── Provenance Log ─────────────────────────────────────────────────────

    def _build_provenance_log(self, report: AuditReport) -> None:
        """Record which agents contributed data to each registry section."""
        log = {
            "signals":        ["IngestAgent"],
            "claims":         ["IngestAgent", "ClaimExtractionAgent"],
            "clusters":       ["NarrativeClusterAgent"],
            "spav_vectors":   ["SourceProfilerAgent"],
            "nci_scores":     ["NarrativeClusterAgent"],
            "ilm_scores":     ["IntentModelAgent"],
            "anfe_metrics":   ["NetworkFlowAgent"],
            "affiliations":   ["AffiliationAgent"],
            "nas_scores":     ["ScoringAgent"],
            "cew_scores":     ["ScoringAgent"],
            "mic_scores":     ["ScoringAgent"],
        }
        report.provenance_log = log
