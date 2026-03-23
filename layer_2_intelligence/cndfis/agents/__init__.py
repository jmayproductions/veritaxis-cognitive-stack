"""CNDFIS agents — 8 forensic intelligence agents."""
from __future__ import annotations
from typing import Any, Dict, List

from ..models import (
    CNDFISRegistry,
    ConspiracyArchetype,
    CPSLevel, NSILevel, DSDSLevel, EACSLevel, FMGSLevel, ValidationLevel,
    FCIRLevel,
)


class ClaimIngestAgent:
    """Normalises raw case records into structured forensic hypotheses."""

    def __init__(self, registry: CNDFISRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        archetype_counts: Dict[str, int] = {}
        for case in self._registry.cases.values():
            key = case.primary_archetype.value
            archetype_counts[key] = archetype_counts.get(key, 0) + 1
            if case.secondary_archetype:
                key2 = case.secondary_archetype.value
                archetype_counts[key2] = archetype_counts.get(key2, 0) + 1

        return {
            "agent": "ClaimIngestAgent",
            "total_cases": len(self._registry.cases),
            "archetype_frequency": archetype_counts,
            "hypotheses": [
                {"case_id": cid, "hypothesis": f"Coordinated action in {case.name}",
                 "archetype": case.primary_archetype.value}
                for cid, case in self._registry.cases.items()
            ],
        }


class EntityGraphAgent:
    """Maps actor networks and archetype distributions across cases."""

    def __init__(self, registry: CNDFISRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        actor_map: Dict[str, List[str]] = {}
        for cid, case in self._registry.cases.items():
            for actor in case.alleged_actors:
                actor_map.setdefault(actor, []).append(cid)

        shared_actors = {actor: cases for actor, cases in actor_map.items() if len(cases) > 1}
        archetype_dist: Dict[str, int] = {}
        for case in self._registry.cases.values():
            k = case.primary_archetype.value
            archetype_dist[k] = archetype_dist.get(k, 0) + 1

        return {
            "agent": "EntityGraphAgent",
            "total_actors": len(actor_map),
            "shared_actors": shared_actors,
            "archetype_distribution": archetype_dist,
            "network_density": len(shared_actors) / max(len(actor_map), 1),
        }


class EvidenceAgent:
    """Evaluates verified evidence; identifies cases with PROBABLE+ CPS."""

    def __init__(self, registry: CNDFISRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        ranked = sorted(
            self._registry.cps_records.items(),
            key=lambda kv: kv[1].cps, reverse=True,
        )
        probable = [cid for cid, r in self._registry.cps_records.items()
                    if r.cps_level in (CPSLevel.PROBABLE, CPSLevel.HIGH_PROBABILITY)]
        avg_cps = sum(r.cps for r in self._registry.cps_records.values()) / max(len(self._registry.cps_records), 1)

        return {
            "agent": "EvidenceAgent",
            "average_cps": round(avg_cps, 3),
            "probable_cases": probable,
            "probable_count": len(probable),
            "ranked_cps": [(cid, round(r.cps, 3)) for cid, r in ranked],
        }


class MoneyTrailAgent:
    """Tracks financial patterns; identifies cases with clear funding trails."""

    def __init__(self, registry: CNDFISRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        ranked = sorted(
            self._registry.fmgs_records.items(),
            key=lambda kv: kv[1].fmgs, reverse=True,
        )
        clear_trail = [cid for cid, r in self._registry.fmgs_records.items()
                       if r.fmgs_level in (FMGSLevel.CLEAR_TRAIL, FMGSLevel.DEFINITIVE_TRAIL)]
        avg_fmgs = sum(r.fmgs for r in self._registry.fmgs_records.values()) / max(len(self._registry.fmgs_records), 1)

        return {
            "agent": "MoneyTrailAgent",
            "average_fmgs": round(avg_fmgs, 3),
            "clear_trail_cases": clear_trail,
            "clear_trail_count": len(clear_trail),
            "ranked_fmgs": [(cid, round(r.fmgs, 3)) for cid, r in ranked],
        }


class SuppressionAgent:
    """Combines NSI + DSDS into a composite suppression index per case."""

    def __init__(self, registry: CNDFISRegistry):
        self._registry = registry

    def _suppression_index(self, cid: str) -> float:
        nsi = self._registry.nsi_records[cid].nsi
        dsds = self._registry.dsds_records[cid].dsds
        return (nsi + dsds) / 2.0

    def run(self) -> Dict[str, Any]:
        indices = {cid: self._suppression_index(cid) for cid in self._registry.cases}
        ranked = sorted(indices.items(), key=lambda kv: kv[1], reverse=True)
        high_suppression = [cid for cid, r in self._registry.nsi_records.items()
                            if r.nsi_level in (NSILevel.HIGH_SUPPRESSION, NSILevel.TOTAL_SUPPRESSION)]
        avg_index = sum(indices.values()) / max(len(indices), 1)

        return {
            "agent": "SuppressionAgent",
            "suppression_index": {cid: round(v, 3) for cid, v in indices.items()},
            "ranked_suppression": [(cid, round(v, 3)) for cid, v in ranked],
            "high_suppression_cases": high_suppression,
            "average_suppression_index": round(avg_index, 3),
        }


class AnomalyAgent:
    """Flags statistically anomalous timing and actor overlaps via EACS."""

    def __init__(self, registry: CNDFISRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        ranked = sorted(
            self._registry.eacs_records.items(),
            key=lambda kv: kv[1].eacs, reverse=True,
        )
        suspicious = [cid for cid, r in self._registry.eacs_records.items()
                      if r.eacs_level in (EACSLevel.SUSPICIOUS, EACSLevel.ANOMALOUS)]
        avg_eacs = sum(r.eacs for r in self._registry.eacs_records.values()) / max(len(self._registry.eacs_records), 1)

        return {
            "agent": "AnomalyAgent",
            "average_eacs": round(avg_eacs, 3),
            "anomalous_cases": suspicious,
            "anomalous_count": len(suspicious),
            "ranked_eacs": [(cid, round(r.eacs, 3)) for cid, r in ranked],
        }


class ProbabilityAgent:
    """Outputs final FCIR scores and identifies PLAUSIBLE+ forensic cases."""

    def __init__(self, registry: CNDFISRegistry):
        self._registry = registry

    def run(self) -> Dict[str, Any]:
        ranked = sorted(
            self._registry.fcir_records.items(),
            key=lambda kv: kv[1].fcir, reverse=True,
        )
        plausible = [cid for cid, r in self._registry.fcir_records.items()
                     if r.fcir_level in (FCIRLevel.PLAUSIBLE, FCIRLevel.SUBSTANTIATED, FCIRLevel.CONFIRMED_PATTERN)]
        avg_fcir = sum(r.fcir for r in self._registry.fcir_records.values()) / max(len(self._registry.fcir_records), 1)

        return {
            "agent": "ProbabilityAgent",
            "average_fcir": round(avg_fcir, 3),
            "plausible_cases": plausible,
            "plausible_count": len(plausible),
            "ranked_fcir": [(cid, round(r.fcir, 3)) for cid, r in ranked],
            "apex_case": ranked[0][0] if ranked else None,
        }


class RedTeamAgent:
    """Attempts to falsify each hypothesis using contradiction and coincidence penalties."""

    ROBUST_THRESHOLD = 30.0

    def __init__(self, registry: CNDFISRegistry):
        self._registry = registry

    def _falsification_score(self, cid: str) -> float:
        rec = self._registry.cps_records[cid]
        return (rec.coincidence_penalty + rec.contradiction_penalty) / 2.0

    def run(self) -> Dict[str, Any]:
        scores = {cid: self._falsification_score(cid) for cid in self._registry.cases}
        robust = [cid for cid, v in scores.items() if v < self.ROBUST_THRESHOLD]
        not_robust = [cid for cid, v in scores.items() if v >= self.ROBUST_THRESHOLD]
        ranked = sorted(scores.items(), key=lambda kv: kv[1])

        return {
            "agent": "RedTeamAgent",
            "falsification_scores": {cid: round(v, 3) for cid, v in scores.items()},
            "falsification_resistant": robust,
            "not_robust": not_robust,
            "falsification_resistant_count": len(robust),
            "not_robust_count": len(not_robust),
            "ranked_robustness": [(cid, round(v, 3)) for cid, v in ranked],
        }


__all__ = [
    "ClaimIngestAgent",
    "EntityGraphAgent",
    "EvidenceAgent",
    "MoneyTrailAgent",
    "SuppressionAgent",
    "AnomalyAgent",
    "ProbabilityAgent",
    "RedTeamAgent",
]
