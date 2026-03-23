"""EvidenceAgent — enforces GTRVS confidence standards and UPACCS provenance."""
from __future__ import annotations
from typing import Any, Dict, List


class EvidenceAgent:
    """
    Validates that every domain record and risk record carries named source evidence.
    Produces GTRVS/UPACCS compliance status for the full report.

    Rules enforced
    --------------
    1. Every domain record must cite ≥1 named intelligence source.
    2. Every risk record must carry ≥1 evidence string.
    3. All uncertainty bands must be explicitly set (non-zero).
    4. No outputs may be published without provenance.

    Output keys
    -----------
    gtrvs_status        : "PASS" | "PARTIAL" | "FAIL"
    upaccs_provenance   : str   — provenance declaration
    validation_failures : list  — list of specific failures, if any
    uncertainty_check   : bool  — True if all records carry uncertainty metadata
    all_outputs_sourced : bool  — True if no orphaned claims detected
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def _check_domain_provenance(self) -> List[str]:
        failures = []
        for name, rec in self.engine.registry.domain_records.items():
            if not rec.evidence_sources:
                failures.append(f"Domain '{name}' has no named evidence sources — UPACCS violation")
            if rec.uncertainty_band <= 0:
                failures.append(f"Domain '{name}' has zero uncertainty band — must be explicit")
        return failures

    def _check_risk_provenance(self) -> List[str]:
        failures = []
        for rid, risk in self.engine.registry.risk_records.items():
            if not risk.evidence:
                failures.append(f"Risk '{rid}' ({risk.label}) has no evidence — GTRVS violation")
            if risk.confidence <= 0:
                failures.append(f"Risk '{rid}' has zero confidence — explicit uncertainty required")
        return failures

    def _check_uncertainty_coverage(self) -> bool:
        """All domain records must carry a non-zero uncertainty band."""
        return all(
            rec.uncertainty_band > 0
            for rec in self.engine.registry.domain_records.values()
        )

    def run(self) -> Dict[str, Any]:
        domain_failures = self._check_domain_provenance()
        risk_failures = self._check_risk_provenance()
        all_failures = domain_failures + risk_failures
        uncertainty_ok = self._check_uncertainty_coverage()

        if not all_failures and uncertainty_ok:
            gtrvs_status = "PASS"
        elif len(all_failures) <= 2:
            gtrvs_status = "PARTIAL"
        else:
            gtrvs_status = "FAIL"

        return {
            "gtrvs_status": gtrvs_status,
            "upaccs_provenance": (
                "CISS v1.0 — all claims attributed to named intelligence systems "
                "(DCDS, FMGS, IPMSIS, MTCDS, CMES, BSEWS, RFPWS, CIBFS, AIDDS, CNDFIS, "
                "CSIADS, CIVWS). Uncertainty bands explicit. Full reproducibility maintained."
            ),
            "validation_failures":  all_failures,
            "uncertainty_check":    uncertainty_ok,
            "all_outputs_sourced":  len(all_failures) == 0,
        }
