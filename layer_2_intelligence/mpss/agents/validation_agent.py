"""
ValidationAgent (MPSS-007, MPSS-010)
Audits registry for balance, bias risk, and misclassification.
Implements neutrality controls and calibration checks.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from layer_2_intelligence.mpss.models import MPSSRegistry, MediaTier


@dataclass
class ValidationFinding:
    check_id:       str
    severity:       str    # "HIGH" / "MEDIUM" / "LOW"
    entity_id:      str
    detail:         str
    recommendation: str


@dataclass
class ValidationReport:
    findings:           List[ValidationFinding] = field(default_factory=list)
    overall_confidence: float                   = 1.0
    notes:              List[str]               = field(default_factory=list)

    def summary(self) -> dict:
        return {
            "total_findings":     len(self.findings),
            "high_severity":      sum(1 for f in self.findings if f.severity == "HIGH"),
            "medium_severity":    sum(1 for f in self.findings if f.severity == "MEDIUM"),
            "low_severity":       sum(1 for f in self.findings if f.severity == "LOW"),
            "overall_confidence": self.overall_confidence,
            "notes":              self.notes,
        }

    def describe(self) -> dict:
        return {"agent": "ValidationAgent", **self.summary()}


class ValidationAgent:
    """Ensures registry balance and prevents systematic misclassification."""

    CONFIDENCE_PENALTY       = 0.05
    LOW_CONFIDENCE_THRESHOLD = 0.70
    HIGH_MAGNITUDE_THRESHOLD = 200.0   # NPV magnitude indicating very extreme position
    TIER_DOMINANCE_THRESHOLD = 0.60    # Single tier >60 % of all outlets

    def __init__(self, registry: MPSSRegistry) -> None:
        self.registry = registry
        self._result: Optional[ValidationReport] = None

    def run(self) -> ValidationReport:
        report = ValidationReport()
        self._check_tier_balance(report)
        self._check_outliers(report)
        self._check_missing_calibrations(report)
        self._check_low_confidence(report)
        # Decay confidence by one unit per finding
        report.overall_confidence = round(
            max(0.0, 1.0 - len(report.findings) * self.CONFIDENCE_PENALTY), 3
        )
        self._result = report
        return report

    # ── checks ────────────────────────────────────────────────────────────────

    def _check_tier_balance(self, report: ValidationReport) -> None:
        """Flag when any single tier dominates (>60 % of outlets)."""
        total = len(self.registry.outlets)
        if total == 0:
            return
        tier_counts: Dict[str, int] = {}
        for o in self.registry.outlets.values():
            tier_counts[o.tier.value] = tier_counts.get(o.tier.value, 0) + 1
        for tier, count in tier_counts.items():
            ratio = count / total
            if ratio > self.TIER_DOMINANCE_THRESHOLD:
                report.findings.append(ValidationFinding(
                    check_id       = "TIER_IMBALANCE",
                    severity       = "MEDIUM",
                    entity_id      = tier,
                    detail         = f"{tier} represents {ratio:.0%} of outlets ({count}/{total})",
                    recommendation = "Add outlets from underrepresented tiers for balanced analysis.",
                ))

    def _check_outliers(self, report: ValidationReport) -> None:
        """Flag outlets with NPV magnitude above threshold."""
        for oid, outlet in self.registry.outlets.items():
            mag = outlet.npv.magnitude()
            if mag >= self.HIGH_MAGNITUDE_THRESHOLD:
                report.findings.append(ValidationFinding(
                    check_id       = "EXTREME_NPV",
                    severity       = "MEDIUM",
                    entity_id      = oid,
                    detail         = f"NPV magnitude={mag:.1f} exceeds threshold {self.HIGH_MAGNITUDE_THRESHOLD}",
                    recommendation = "Verify NPV with multi-source evidence before using as prior.",
                ))
                if oid in self.registry.calibrations:
                    self.registry.calibrations[oid].outlier_flag = True

    def _check_missing_calibrations(self, report: ValidationReport) -> None:
        """Flag outlets that lack a CalibrationRecord."""
        for oid in self.registry.outlets:
            if oid not in self.registry.calibrations:
                report.findings.append(ValidationFinding(
                    check_id       = "MISSING_CALIBRATION",
                    severity       = "HIGH",
                    entity_id      = oid,
                    detail         = f"No calibration record for outlet '{oid}'",
                    recommendation = "Run SpectrumInitializerAgent to create calibration record.",
                ))

    def _check_low_confidence(self, report: ValidationReport) -> None:
        """Flag calibration records with confidence below threshold."""
        for oid, cal in self.registry.calibrations.items():
            if cal.confidence_score < self.LOW_CONFIDENCE_THRESHOLD:
                report.findings.append(ValidationFinding(
                    check_id       = "LOW_CALIBRATION_CONFIDENCE",
                    severity       = "LOW",
                    entity_id      = oid,
                    detail         = (
                        f"Calibration confidence={cal.confidence_score:.2f} "
                        f"below threshold {self.LOW_CONFIDENCE_THRESHOLD}"
                    ),
                    recommendation = "Gather additional source evidence for this outlet.",
                ))

    def describe(self) -> dict:
        if self._result:
            return self._result.describe()
        return {"agent": "ValidationAgent", "status": "not_run"}
