"""CNDFIS scoring_engine — rankings, filters, validation, and report generation."""
from typing import Any, Dict, List, Tuple
from .models import (
    CNDFISRegistry,
    CPSLevel, ICILevel, NSILevel, DSDSLevel,
    EACSLevel, FMGSLevel, ValidationLevel, FCIRLevel,
    ConspiracyArchetype,
)


class CNDFISEngine:
    """CNDFIS scoring and analysis engine — the forensic evaluation core."""

    def __init__(self, registry: CNDFISRegistry):
        self.registry = registry

    # ── Ranking methods ───────────────────────────────────────────────────────

    def rank_by_cps(self) -> List[Tuple[str, float]]:
        """Rank cases by Conspiracy Probability Score (descending)."""
        return sorted(
            [(cid, r.cps) for cid, r in self.registry.cps_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_ici(self) -> List[Tuple[str, float]]:
        """Rank cases by Institutional Capture Index (descending)."""
        return sorted(
            [(cid, r.ici) for cid, r in self.registry.ici_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_nsi(self) -> List[Tuple[str, float]]:
        """Rank cases by Narrative Suppression Index (descending)."""
        return sorted(
            [(cid, r.nsi) for cid, r in self.registry.nsi_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_dsds(self) -> List[Tuple[str, float]]:
        """Rank cases by Discredit Strategy Detection Score (descending)."""
        return sorted(
            [(cid, r.dsds) for cid, r in self.registry.dsds_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_eacs(self) -> List[Tuple[str, float]]:
        """Rank cases by Event Anomaly & Coincidence Score (descending)."""
        return sorted(
            [(cid, r.eacs) for cid, r in self.registry.eacs_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_fmgs(self) -> List[Tuple[str, float]]:
        """Rank cases by Follow-the-Money Graph Score (descending)."""
        return sorted(
            [(cid, r.fmgs) for cid, r in self.registry.fmgs_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_fcir(self) -> List[Tuple[str, float]]:
        """Rank cases by FCIR composite score (descending)."""
        return sorted(
            [(cid, r.fcir) for cid, r in self.registry.fcir_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    # ── Category filters ──────────────────────────────────────────────────────

    def probable_cases(self) -> List[str]:
        """Cases with PROBABLE or HIGH_PROBABILITY CPS."""
        return [cid for cid, r in self.registry.cps_records.items()
                if r.cps_level in (CPSLevel.PROBABLE, CPSLevel.HIGH_PROBABILITY)]

    def high_suppression_cases(self) -> List[str]:
        """Cases with HIGH_SUPPRESSION or TOTAL_SUPPRESSION NSI."""
        return [cid for cid, r in self.registry.nsi_records.items()
                if r.nsi_level in (NSILevel.HIGH_SUPPRESSION, NSILevel.TOTAL_SUPPRESSION)]

    def clear_financial_trail_cases(self) -> List[str]:
        """Cases with CLEAR_TRAIL or DEFINITIVE_TRAIL FMGS."""
        return [cid for cid, r in self.registry.fmgs_records.items()
                if r.fmgs_level in (FMGSLevel.CLEAR_TRAIL, FMGSLevel.DEFINITIVE_TRAIL)]

    def anomalous_cases(self) -> List[str]:
        """Cases with SUSPICIOUS or ANOMALOUS EACS — require deep investigation."""
        return [cid for cid, r in self.registry.eacs_records.items()
                if r.eacs_level in (EACSLevel.SUSPICIOUS, EACSLevel.ANOMALOUS)]

    def verified_cases(self) -> List[str]:
        """Cases with VERIFIED evidence quality — highest forensic confidence."""
        return [cid for cid, r in self.registry.validation_records.items()
                if r.validation_level == ValidationLevel.VERIFIED]

    def high_confidence_cases(self) -> List[str]:
        """PROBABLE+ CPS AND CORROBORATED+ validation — elite forensic tier."""
        probable = set(self.probable_cases())
        corroborated = set(
            cid for cid, r in self.registry.validation_records.items()
            if r.validation_level in (ValidationLevel.CORROBORATED, ValidationLevel.VERIFIED)
        )
        return list(probable & corroborated)

    def implausible_cases(self) -> List[str]:
        """FCIR in IMPLAUSIBLE tier — insufficient evidence for credible hypothesis."""
        return [cid for cid, r in self.registry.fcir_records.items()
                if r.fcir_level == FCIRLevel.IMPLAUSIBLE]

    def targeted_disinfo_cases(self) -> List[str]:
        """TARGETED or WEAPONIZED DSDS — coordinated smear beyond organic critique."""
        return [cid for cid, r in self.registry.dsds_records.items()
                if r.dsds_level in (DSDSLevel.TARGETED, DSDSLevel.WEAPONIZED)]

    def by_archetype(self, archetype: ConspiracyArchetype) -> List[str]:
        """Cases matching primary or secondary archetype."""
        return [
            cid for cid, case in self.registry.cases.items()
            if case.primary_archetype == archetype
            or case.secondary_archetype == archetype
        ]

    # ── Aggregate validation ──────────────────────────────────────────────────

    def validate_all(self) -> Dict[str, Dict[str, int]]:
        """Tally level distribution for all 7 algorithms + FCIR."""
        def _counts(items, level_attr):
            result: Dict[str, int] = {}
            for rec in items:
                k = getattr(rec, level_attr).name
                result[k] = result.get(k, 0) + 1
            return result

        return {
            "cps":        _counts(self.registry.cps_records.values(), "cps_level"),
            "ici":        _counts(self.registry.ici_records.values(), "ici_level"),
            "nsi":        _counts(self.registry.nsi_records.values(), "nsi_level"),
            "dsds":       _counts(self.registry.dsds_records.values(), "dsds_level"),
            "eacs":       _counts(self.registry.eacs_records.values(), "eacs_level"),
            "fmgs":       _counts(self.registry.fmgs_records.values(), "fmgs_level"),
            "validation": _counts(self.registry.validation_records.values(), "validation_level"),
            "fcir":       _counts(self.registry.fcir_records.values(), "fcir_level"),
        }

    # ── Reports ───────────────────────────────────────────────────────────────

    def generate_cndfis_report(self) -> Dict[str, Any]:
        """Generate comprehensive CNDFIS forensic intelligence report."""
        fcir_top  = self.rank_by_fcir()
        val       = self.validate_all()
        probable  = self.probable_cases()
        high_conf = self.high_confidence_cases()

        return {
            "module": "CNDFIS",
            "stack_position": 21,
            "total_cases": len(self.registry.cases),
            "rankings": {
                "by_cps":  self.rank_by_cps(),
                "by_ici":  self.rank_by_ici(),
                "by_nsi":  self.rank_by_nsi(),
                "by_dsds": self.rank_by_dsds(),
                "by_eacs": self.rank_by_eacs(),
                "by_fmgs": self.rank_by_fmgs(),
                "by_fcir": fcir_top,
            },
            "level_distribution": val,
            "probable_cases":         probable,
            "high_confidence_cases":  high_conf,
            "high_suppression_cases": self.high_suppression_cases(),
            "clear_financial_trail":  self.clear_financial_trail_cases(),
            "anomalous_cases":        self.anomalous_cases(),
            "implausible_cases":      self.implausible_cases(),
            "targeted_disinfo_cases": self.targeted_disinfo_cases(),
            "top_fcir_case":          fcir_top[0][0] if fcir_top else None,
            "system_verdict":         "HIGH_CONFIDENCE_CONSPIRACY" if len(high_conf) >= 2 else "INVESTIGATION_REQUIRED",
        }

    def veritaxis_entry(self) -> Dict[str, Any]:
        """Return CNDFIS Veritaxis stack integration metadata."""
        return {
            "module": "CNDFIS",
            "version": "1.0.0",
            "stack_position": 21,
            "full_name": "Conspiracy Network Detection & Forensic Integrity System",
            "final_output": "Global Forensic Intelligence Engine (GFIE)",
            "algorithms": ["CPS", "ICI", "NSI", "DSDS", "EACS", "FMGS", "FCIR"],
            "validation_layer": "Strict Evidence Validation (ValidationScore)",
            "case_count": len(self.registry.cases),
            "pipeline": [
                "Claim Ingestion",
                "Entity Mapping",
                "Signal Extraction",
                "Evidence Scoring",
                "Contradiction Testing",
                "Probability Output",
            ],
            "agents": [
                "ClaimIngestAgent",
                "EntityGraphAgent",
                "EvidenceAgent",
                "MoneyTrailAgent",
                "SuppressionAgent",
                "AnomalyAgent",
                "ProbabilityAgent",
                "RedTeamAgent",
            ],
            "layer": "layer_2_intelligence",
            "role": "truth_engine_capstone",
            "principle": "Truth emerges from converging verified signals, not narratives",
        }
