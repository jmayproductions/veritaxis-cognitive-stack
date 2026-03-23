"""GTRVS scoring_engine — rankings, filters, validation, and report generation."""
from typing import Any, Dict, List, Tuple

from .models import (
    GTRVSRegistry,
    GTCSLevel, HSILevel, CDSLevel, EISLevel, CCTLevel,
    IntegrityLevel, TruthArchetype,
)


class GTRVSEngine:
    """GTRVS truth scoring and analysis engine."""

    def __init__(self, registry: GTRVSRegistry):
        self.registry = registry

    # ── Ranking methods ───────────────────────────────────────────────────────

    def rank_by_gtcs(self) -> List[Tuple[str, float]]:
        """Rank claims by Ground Truth Confidence Score (descending)."""
        return sorted(
            [(cid, r.gtcs) for cid, r in self.registry.gtcs_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_hsi(self) -> List[Tuple[str, float]]:
        """Rank claims by Hypothesis Stability Index (descending)."""
        return sorted(
            [(cid, r.hsi) for cid, r in self.registry.hsi_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_eis(self) -> List[Tuple[str, float]]:
        """Rank claims by Evidence Integrity Score (descending)."""
        return sorted(
            [(cid, r.eis) for cid, r in self.registry.eis_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_cct(self) -> List[Tuple[str, float]]:
        """Rank claims by Coincidence vs Coordination Test score (descending)."""
        return sorted(
            [(cid, r.cct) for cid, r in self.registry.cct_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_cds(self) -> List[Tuple[str, float]]:
        """Rank claims by Contradiction Density Score (ascending — lower = more reliable)."""
        return sorted(
            [(cid, r.cds) for cid, r in self.registry.cds_records.items()],
            key=lambda x: x[1],
        )

    def rank_by_integrity(self) -> List[Tuple[str, float]]:
        """Rank claims by Reality Integrity Firewall score (descending)."""
        return sorted(
            [(cid, r.integrity_score) for cid, r in self.registry.integrity_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    # ── Category filters ──────────────────────────────────────────────────────

    def verified_true_cases(self) -> List[str]:
        """Claims resolved as VERIFIED_TRUE."""
        return [cid for cid, r in self.registry.gtir_records.items()
                if r.archetype == TruthArchetype.VERIFIED_TRUE]

    def disproven_cases(self) -> List[str]:
        """Claims resolved as DISPROVEN."""
        return [cid for cid, r in self.registry.gtir_records.items()
                if r.archetype == TruthArchetype.DISPROVEN]

    def uncertain_cases(self) -> List[str]:
        """Claims resolved as UNCERTAIN — require more evidence."""
        return [cid for cid, r in self.registry.gtir_records.items()
                if r.archetype == TruthArchetype.UNCERTAIN]

    def likely_true_cases(self) -> List[str]:
        """Claims resolved as LIKELY_TRUE."""
        return [cid for cid, r in self.registry.gtir_records.items()
                if r.archetype == TruthArchetype.LIKELY_TRUE]

    def likely_false_cases(self) -> List[str]:
        """Claims resolved as LIKELY_FALSE."""
        return [cid for cid, r in self.registry.gtir_records.items()
                if r.archetype == TruthArchetype.LIKELY_FALSE]

    def insufficient_data_cases(self) -> List[str]:
        """Claims with INSUFFICIENT_DATA — no reliable verdict possible."""
        return [cid for cid, r in self.registry.gtir_records.items()
                if r.archetype == TruthArchetype.INSUFFICIENT_DATA]

    def high_integrity_cases(self) -> List[str]:
        """Claims with HIGH or PRISTINE Reality Integrity Firewall score."""
        return [cid for cid, r in self.registry.integrity_records.items()
                if r.integrity_level in (IntegrityLevel.HIGH, IntegrityLevel.PRISTINE)]

    def critical_contradiction_cases(self) -> List[str]:
        """Claims with CRITICAL_DENSITY contradictions — structurally unreliable."""
        return [cid for cid, r in self.registry.cds_records.items()
                if r.cds_level == CDSLevel.CRITICAL_DENSITY]

    def coordinated_cases(self) -> List[str]:
        """Claims where CCT indicates COORDINATED action (not mere coincidence)."""
        return [cid for cid, r in self.registry.cct_records.items()
                if r.cct_level == CCTLevel.COORDINATED]

    def anchored_stability_cases(self) -> List[str]:
        """Claims with ANCHORED hypothesis stability — robust across time."""
        return [cid for cid, r in self.registry.hsi_records.items()
                if r.hsi_level == HSILevel.ANCHORED]

    def pristine_evidence_cases(self) -> List[str]:
        """Claims with PRISTINE evidence integrity."""
        return [cid for cid, r in self.registry.eis_records.items()
                if r.eis_level == EISLevel.PRISTINE]

    # ── Aggregate validation ──────────────────────────────────────────────────

    def validate_all(self) -> Dict[str, Dict[str, int]]:
        """Tally level distribution for all scored dimensions + archetypes."""
        def _counts(items, level_attr):
            result: Dict[str, int] = {}
            for rec in items:
                k = getattr(rec, level_attr).name
                result[k] = result.get(k, 0) + 1
            return result

        return {
            "gtcs":      _counts(self.registry.gtcs_records.values(),      "gtcs_level"),
            "hsi":       _counts(self.registry.hsi_records.values(),       "hsi_level"),
            "cds":       _counts(self.registry.cds_records.values(),       "cds_level"),
            "eis":       _counts(self.registry.eis_records.values(),       "eis_level"),
            "cct":       _counts(self.registry.cct_records.values(),       "cct_level"),
            "integrity": _counts(self.registry.integrity_records.values(), "integrity_level"),
            "archetype": _counts(self.registry.gtir_records.values(),      "archetype"),
        }

    def system_reality_score(self) -> float:
        """Average GTCS across all claims — overall truth confidence of the dataset."""
        if not self.registry.gtcs_records:
            return 0.0
        return sum(r.gtcs for r in self.registry.gtcs_records.values()) / len(self.registry.gtcs_records)

    # ── Reports ───────────────────────────────────────────────────────────────

    def generate_gtrvs_report(self) -> Dict[str, Any]:
        """Generate comprehensive Ground Truth Intelligence Report (GTIR)."""
        gtcs_top = self.rank_by_gtcs()
        val      = self.validate_all()
        verified = self.verified_true_cases()
        disproven = self.disproven_cases()

        return {
            "module": "GTRVS",
            "stack_position": 22,
            "total_claims": len(self.registry.claims),
            "system_reality_score": round(self.system_reality_score(), 3),
            "rankings": {
                "by_gtcs":      gtcs_top,
                "by_hsi":       self.rank_by_hsi(),
                "by_eis":       self.rank_by_eis(),
                "by_cct":       self.rank_by_cct(),
                "by_cds_asc":   self.rank_by_cds(),
                "by_integrity": self.rank_by_integrity(),
            },
            "level_distribution": val,
            "verified_true":          verified,
            "likely_true":            self.likely_true_cases(),
            "uncertain":              self.uncertain_cases(),
            "likely_false":           self.likely_false_cases(),
            "disproven":              disproven,
            "insufficient_data":      self.insufficient_data_cases(),
            "high_integrity_cases":   self.high_integrity_cases(),
            "critical_contradictions": self.critical_contradiction_cases(),
            "coordinated_cases":      self.coordinated_cases(),
            "anchored_stability":     self.anchored_stability_cases(),
            "top_truth_case":         gtcs_top[0][0] if gtcs_top else None,
            "system_verdict": (
                "TRUTH_RESOLVED"
                if len(verified) >= len(self.registry.claims) // 2
                else "INVESTIGATION_REQUIRED"
            ),
        }

    def veritaxis_entry(self) -> Dict[str, Any]:
        """Return GTRVS Veritaxis stack integration metadata."""
        return {
            "module": "GTRVS",
            "version": "1.0.0",
            "stack_position": 22,
            "full_name": "Ground Truth & Reality Verification System",
            "final_output": "Total Reality Intelligence Engine (TRIE)",
            "algorithms": ["GTCS", "HSI", "CDS", "EIS", "CCT", "IntegrityScore"],
            "truth_archetypes": [
                "VERIFIED_TRUE", "LIKELY_TRUE", "UNCERTAIN",
                "LIKELY_FALSE", "DISPROVEN", "INSUFFICIENT_DATA",
            ],
            "claim_count": len(self.registry.claims),
            "pipeline": [
                "Claim Intake",
                "Signal Aggregation",
                "Evidence Weighting",
                "Contradiction Mapping",
                "Bayesian Resolution",
                "Confidence Output",
            ],
            "agents": [
                "EvidenceArbiterAgent",
                "ContradictionAgent",
                "StabilityAgent",
                "CoordinationAgent",
                "TruthFusionAgent",
                "UncertaintyAgent",
                "VerdictAgent",
            ],
            "layer": "layer_2_intelligence",
            "role": "final_truth_arbitration",
            "principle": "Truth = convergence of independent high-quality signals; contradictions reduce certainty",
            "stack_completes": "Total Reality Intelligence Engine (TRIE)",
        }
