"""
UPACCS agent layer — 6 specialized provenance agents.
"""
from __future__ import annotations

import statistics
from typing import Dict, List

from ..models import ArtifactType, UPACCSRegistry


class IngestProvenanceAgent:
    """Assigns IDs, hashes, timestamps; counts artifacts by type."""

    name = "IngestProvenanceAgent"

    def __init__(self, registry: UPACCSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        counts: Dict[str, int] = {}
        for art in self._reg.artifacts.values():
            key = art.artifact_type.value
            counts[key] = counts.get(key, 0) + 1
        return {
            "agent":           self.name,
            "total_ingested":  len(self._reg),
            "by_type":         counts,
        }


class LineageBuilderAgent:
    """Constructs DAG stats — total nodes and average lineage depth."""

    name = "LineageBuilderAgent"

    def __init__(self, registry: UPACCSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        total_nodes = sum(a.node_count for a in self._reg.artifacts.values())
        depths = [r.eld_depth for r in self._reg.eld_records.values()]
        avg_depth = statistics.mean(depths) if depths else 0.0
        return {
            "agent":              self.name,
            "total_nodes":        total_nodes,
            "avg_lineage_depth":  round(avg_depth, 3),
            "artifacts_tracked":  len(self._reg.eld_records),
        }


class SignatureAgent:
    """Ranks artifacts by CCIS; surfaces PRISTINE vs BROKEN."""

    name = "SignatureAgent"

    def __init__(self, registry: UPACCSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        from ..models import CCISLevel
        ranked = sorted(
            self._reg.ccis_records.items(),
            key=lambda kv: kv[1].ccis,
            reverse=True,
        )
        pristine = [k for k, r in ranked if r.ccis_level == CCISLevel.PRISTINE]
        broken   = [k for k, r in ranked if r.ccis_level == CCISLevel.BROKEN]
        return {
            "agent":          self.name,
            "ranked_by_ccis": [k for k, _ in ranked],
            "pristine":       pristine,
            "broken":         broken,
        }


class ReplayAgent:
    """Ranks artifacts by RI; surfaces DETERMINISTIC vs NON_REPRODUCIBLE."""

    name = "ReplayAgent"

    def __init__(self, registry: UPACCSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        from ..models import RILevel
        ranked = sorted(
            self._reg.ri_records.items(),
            key=lambda kv: kv[1].ri,
            reverse=True,
        )
        deterministic = [k for k, r in ranked if r.ri_level == RILevel.DETERMINISTIC]
        non_repro     = [k for k, r in ranked if r.ri_level == RILevel.NON_REPRODUCIBLE]
        return {
            "agent":            self.name,
            "ranked_by_ri":     [k for k, _ in ranked],
            "deterministic":    deterministic,
            "non_reproducible": non_repro,
        }


class AuditAgent:
    """Unified CCIS + PCS + TAS audit view; flags HIGH_ANOMALY and CRITICAL."""

    name = "AuditAgent"

    def __init__(self, registry: UPACCSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        from ..models import TASLevel
        flagged = [
            k for k, r in self._reg.tas_records.items()
            if r.tas_level in (TASLevel.HIGH_ANOMALY, TASLevel.CRITICAL)
        ]
        summary: List[Dict] = []
        for aid in self._reg.artifacts:
            ccis_r = self._reg.ccis_records.get(aid)
            pcs_r  = self._reg.pcs_records.get(aid)
            tas_r  = self._reg.tas_records.get(aid)
            if ccis_r and pcs_r and tas_r:
                summary.append({
                    "artifact_id": aid,
                    "ccis":        round(ccis_r.ccis, 2),
                    "pcs":         round(pcs_r.pcs, 2),
                    "tas":         round(tas_r.tas, 2),
                })
        return {
            "agent":                self.name,
            "high_anomaly_flagged": flagged,
            "audit_summary":        summary,
        }


class RemediationAgent:
    """Flags low PCS + high TAS; produces a scored remediation priority list."""

    name = "RemediationAgent"

    def __init__(self, registry: UPACCSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        from ..models import PCSLevel, TASLevel
        priority: List[Dict] = []
        for aid, art in self._reg.artifacts.items():
            pcs_r = self._reg.pcs_records.get(aid)
            tas_r = self._reg.tas_records.get(aid)
            if pcs_r and tas_r:
                pcs_low  = pcs_r.pcs_level in (PCSLevel.INCOMPLETE, PCSLevel.PARTIAL)
                tas_high = tas_r.tas_level in (TASLevel.HIGH_ANOMALY, TASLevel.CRITICAL)
                if pcs_low or tas_high:
                    score = (100 - pcs_r.pcs) + tas_r.tas
                    priority.append({
                        "artifact_id":      aid,
                        "failure_archetype": (
                            art.failure_archetype.value
                            if art.failure_archetype else None
                        ),
                        "pcs":               round(pcs_r.pcs, 2),
                        "tas":               round(tas_r.tas, 2),
                        "remediation_score": round(score, 2),
                    })
        priority.sort(key=lambda x: x["remediation_score"], reverse=True)
        return {
            "agent":             self.name,
            "remediation_count": len(priority),
            "priority_list":     priority,
        }
