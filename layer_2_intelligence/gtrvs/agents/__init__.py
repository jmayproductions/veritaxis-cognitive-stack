"""GTRVS agents — 7-agent Ground Truth Arbitration Swarm."""
from __future__ import annotations
from typing import Any, Dict, List

from ..models import (
    GTRVSRegistry,
    EISLevel, CDSLevel, HSILevel, CCTLevel, IntegrityLevel,
    TruthArchetype,
)

_HIGH_UNCERTAINTY_THRESHOLD = 25.0   # uncertainty_penalty >= this → flagged


class EvidenceArbiterAgent:
    """Computes and ranks claims by Evidence Integrity Score (EIS)."""

    def __init__(self, registry: GTRVSRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        ranked = sorted(
            self._registry.eis_records.items(),
            key=lambda kv: kv[1].eis, reverse=True,
        )
        pristine = [cid for cid, r in self._registry.eis_records.items()
                    if r.eis_level == EISLevel.PRISTINE]
        compromised = [cid for cid, r in self._registry.eis_records.items()
                       if r.eis_level == EISLevel.COMPROMISED]
        avg = sum(r.eis for r in self._registry.eis_records.values()) / max(len(self._registry.eis_records), 1)

        return {
            "agent": "EvidenceArbiterAgent",
            "average_eis": round(avg, 3),
            "pristine_evidence_cases": pristine,
            "compromised_evidence_cases": compromised,
            "ranked_eis": [(cid, round(r.eis, 3)) for cid, r in ranked],
        }


class ContradictionAgent:
    """Computes CDS and flags high-contradiction claims."""

    def __init__(self, registry: GTRVSRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        ranked = sorted(
            self._registry.cds_records.items(),
            key=lambda kv: kv[1].cds, reverse=True,
        )
        critical = [cid for cid, r in self._registry.cds_records.items()
                    if r.cds_level == CDSLevel.CRITICAL_DENSITY]
        high_or_critical = [cid for cid, r in self._registry.cds_records.items()
                            if r.cds_level in (CDSLevel.HIGH_DENSITY, CDSLevel.CRITICAL_DENSITY)]
        avg_cds = sum(r.cds for r in self._registry.cds_records.values()) / max(len(self._registry.cds_records), 1)

        return {
            "agent": "ContradictionAgent",
            "average_cds": round(avg_cds, 4),
            "critical_contradiction_cases": critical,
            "high_or_critical_cases": high_or_critical,
            "ranked_cds": [(cid, round(r.cds, 4)) for cid, r in ranked],
        }


class StabilityAgent:
    """Evaluates HSI — detects fragile vs robust truth hypotheses."""

    def __init__(self, registry: GTRVSRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        ranked = sorted(
            self._registry.hsi_records.items(),
            key=lambda kv: kv[1].hsi, reverse=True,
        )
        anchored = [cid for cid, r in self._registry.hsi_records.items()
                    if r.hsi_level == HSILevel.ANCHORED]
        fragile = [cid for cid, r in self._registry.hsi_records.items()
                   if r.hsi_level == HSILevel.FRAGILE]
        avg_hsi = sum(r.hsi for r in self._registry.hsi_records.values()) / max(len(self._registry.hsi_records), 1)

        return {
            "agent": "StabilityAgent",
            "average_hsi": round(avg_hsi, 3),
            "anchored_cases": anchored,
            "fragile_cases": fragile,
            "ranked_hsi": [(cid, round(r.hsi, 3)) for cid, r in ranked],
        }


class CoordinationAgent:
    """Runs CCT — distinguishes coincidental from coordinated events."""

    def __init__(self, registry: GTRVSRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        ranked = sorted(
            self._registry.cct_records.items(),
            key=lambda kv: kv[1].cct, reverse=True,
        )
        coordinated = [cid for cid, r in self._registry.cct_records.items()
                       if r.cct_level == CCTLevel.COORDINATED]
        coincidental = [cid for cid, r in self._registry.cct_records.items()
                        if r.cct_level == CCTLevel.COINCIDENTAL]
        avg_cct = sum(r.cct for r in self._registry.cct_records.values()) / max(len(self._registry.cct_records), 1)

        return {
            "agent": "CoordinationAgent",
            "average_cct": round(avg_cct, 3),
            "coordinated_cases": coordinated,
            "coincidental_cases": coincidental,
            "ranked_cct": [(cid, round(r.cct, 3)) for cid, r in ranked],
        }


class TruthFusionAgent:
    """Computes GTCS and ranks claims by ground truth confidence."""

    def __init__(self, registry: GTRVSRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        ranked = sorted(
            self._registry.gtcs_records.items(),
            key=lambda kv: kv[1].gtcs, reverse=True,
        )
        verified_high = [cid for cid, r in self._registry.gtir_records.items()
                         if r.archetype == TruthArchetype.VERIFIED_TRUE]
        avg_gtcs = sum(r.gtcs for r in self._registry.gtcs_records.values()) / max(len(self._registry.gtcs_records), 1)

        return {
            "agent": "TruthFusionAgent",
            "average_gtcs": round(avg_gtcs, 3),
            "verified_true_cases": verified_high,
            "verified_count": len(verified_high),
            "ranked_gtcs": [(cid, round(r.gtcs, 3)) for cid, r in ranked],
            "top_claim": ranked[0][0] if ranked else None,
        }


class UncertaintyAgent:
    """Tracks unknowns — flags high uncertainty_penalty and UNCERTAIN verdicts."""

    HIGH_UP_THRESHOLD = _HIGH_UNCERTAINTY_THRESHOLD

    def __init__(self, registry: GTRVSRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        high_uncertainty = [
            cid for cid, r in self._registry.gtcs_records.items()
            if r.uncertainty_penalty >= self.HIGH_UP_THRESHOLD
        ]
        uncertain_verdict = [
            cid for cid, r in self._registry.gtir_records.items()
            if r.archetype == TruthArchetype.UNCERTAIN
        ]
        insufficient = [
            cid for cid, r in self._registry.gtir_records.items()
            if r.archetype == TruthArchetype.INSUFFICIENT_DATA
        ]
        avg_up = sum(r.uncertainty_penalty for r in self._registry.gtcs_records.values()) / max(len(self._registry.gtcs_records), 1)

        return {
            "agent": "UncertaintyAgent",
            "average_uncertainty_penalty": round(avg_up, 3),
            "high_uncertainty_cases": high_uncertainty,
            "high_uncertainty_count": len(high_uncertainty),
            "uncertain_verdict_cases": uncertain_verdict,
            "insufficient_data_cases": insufficient,
        }


class VerdictAgent:
    """Final verdict layer — outputs archetype distribution and system truth score."""

    def __init__(self, registry: GTRVSRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        distribution: Dict[str, int] = {}
        for r in self._registry.gtir_records.values():
            k = r.archetype.value
            distribution[k] = distribution.get(k, 0) + 1

        verified_count  = distribution.get("verified_true", 0)
        disproven_count = distribution.get("disproven", 0)
        total           = max(len(self._registry.gtir_records), 1)
        avg_gtcs        = sum(r.gtcs for r in self._registry.gtcs_records.values()) / total

        dominant = max(distribution, key=distribution.get) if distribution else "none"

        return {
            "agent": "VerdictAgent",
            "archetype_distribution": distribution,
            "verified_count": verified_count,
            "disproven_count": disproven_count,
            "dominant_archetype": dominant,
            "system_reality_score": round(avg_gtcs, 3),
            "system_verdict": (
                "TRUTH_RESOLVED"
                if verified_count >= total // 2
                else "INVESTIGATION_REQUIRED"
            ),
        }


__all__ = [
    "EvidenceArbiterAgent",
    "ContradictionAgent",
    "StabilityAgent",
    "CoordinationAgent",
    "TruthFusionAgent",
    "UncertaintyAgent",
    "VerdictAgent",
]
