"""
UPACCS scoring engine — rankings, filters, validation, and report generation.
"""
from __future__ import annotations

from typing import Dict, List

from .models import ArtifactType, ProvenanceFailureArchetype, UPACCSRegistry


class UPACCSEngine:
    def __init__(self, registry: UPACCSRegistry) -> None:
        self._reg = registry

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_ccis(self) -> List[str]:
        """Descending — highest integrity first."""
        return sorted(
            self._reg.ccis_records,
            key=lambda k: self._reg.ccis_records[k].ccis,
            reverse=True,
        )

    def rank_by_pcs(self) -> List[str]:
        """Descending — most complete provenance first."""
        return sorted(
            self._reg.pcs_records,
            key=lambda k: self._reg.pcs_records[k].pcs,
            reverse=True,
        )

    def rank_by_ri(self) -> List[str]:
        """Descending — most reproducible first."""
        return sorted(
            self._reg.ri_records,
            key=lambda k: self._reg.ri_records[k].ri,
            reverse=True,
        )

    def rank_by_eld(self) -> List[str]:
        """Ascending — shallowest lineage depth first."""
        return sorted(
            self._reg.eld_records,
            key=lambda k: self._reg.eld_records[k].eld_depth,
        )

    def rank_by_tas(self) -> List[str]:
        """Ascending — least anomalous first."""
        return sorted(
            self._reg.tas_records,
            key=lambda k: self._reg.tas_records[k].tas,
        )

    def rank_by_trust(self) -> List[str]:
        """Descending — highest TrustScore first."""
        return sorted(
            self._reg.trust_records,
            key=lambda k: self._reg.trust_records[k].trust_score,
            reverse=True,
        )

    # ── Filters ───────────────────────────────────────────────────────────────

    def pristine_ccis_artifacts(self) -> List[str]:
        from .models import CCISLevel
        return [k for k, r in self._reg.ccis_records.items()
                if r.ccis_level == CCISLevel.PRISTINE]

    def high_anomaly_artifacts(self) -> List[str]:
        from .models import TASLevel
        return [k for k, r in self._reg.tas_records.items()
                if r.tas_level in (TASLevel.HIGH_ANOMALY, TASLevel.CRITICAL)]

    def incomplete_provenance_artifacts(self) -> List[str]:
        from .models import PCSLevel
        return [k for k, r in self._reg.pcs_records.items()
                if r.pcs_level in (PCSLevel.INCOMPLETE, PCSLevel.PARTIAL)]

    def deterministic_artifacts(self) -> List[str]:
        from .models import RILevel
        return [k for k, r in self._reg.ri_records.items()
                if r.ri_level == RILevel.DETERMINISTIC]

    def trusted_artifacts(self) -> List[str]:
        from .models import TrustScoreLevel
        return [k for k, r in self._reg.trust_records.items()
                if r.trust_level in (TrustScoreLevel.TRUSTED, TrustScoreLevel.VERIFIED)]

    def untrusted_artifacts(self) -> List[str]:
        from .models import TrustScoreLevel
        return [k for k, r in self._reg.trust_records.items()
                if r.trust_level == TrustScoreLevel.UNTRUSTED]

    def by_artifact_type(self, artifact_type: ArtifactType) -> List[str]:
        return [k for k, a in self._reg.artifacts.items()
                if a.artifact_type == artifact_type]

    def by_failure_archetype(self, archetype: ProvenanceFailureArchetype) -> List[str]:
        return [k for k, a in self._reg.artifacts.items()
                if a.failure_archetype == archetype]

    # ── Validation & reporting ────────────────────────────────────────────────

    def validate_all(self) -> Dict[str, Dict]:
        from .models import CCISLevel, PCSLevel, RILevel, TASLevel, TrustScoreLevel

        ccis_dist:  Dict[str, int] = {e.value: 0 for e in CCISLevel}
        pcs_dist:   Dict[str, int] = {e.value: 0 for e in PCSLevel}
        ri_dist:    Dict[str, int] = {e.value: 0 for e in RILevel}
        tas_dist:   Dict[str, int] = {e.value: 0 for e in TASLevel}
        trust_dist: Dict[str, int] = {e.value: 0 for e in TrustScoreLevel}

        for r in self._reg.ccis_records.values():
            ccis_dist[r.ccis_level.value] += 1
        for r in self._reg.pcs_records.values():
            pcs_dist[r.pcs_level.value] += 1
        for r in self._reg.ri_records.values():
            ri_dist[r.ri_level.value] += 1
        for r in self._reg.tas_records.values():
            tas_dist[r.tas_level.value] += 1
        for r in self._reg.trust_records.values():
            trust_dist[r.trust_level.value] += 1

        return {
            "ccis":  ccis_dist,
            "pcs":   pcs_dist,
            "ri":    ri_dist,
            "tas":   tas_dist,
            "trust": trust_dist,
        }

    def system_trust_score(self) -> float:
        if not self._reg.trust_records:
            return 0.0
        return (
            sum(r.trust_score for r in self._reg.trust_records.values())
            / len(self._reg.trust_records)
        )

    def generate_upaccs_report(self) -> Dict:
        trust_rank = self.rank_by_trust()
        return {
            "system_trust_score":       round(self.system_trust_score(), 3),
            "total_artifacts":          len(self._reg),
            "top_trusted_artifacts":    trust_rank[:3],
            "lowest_trusted_artifacts": trust_rank[-3:],
            "pristine_ccis":            self.pristine_ccis_artifacts(),
            "high_anomaly":             self.high_anomaly_artifacts(),
            "deterministic":            self.deterministic_artifacts(),
            "incomplete_provenance":    self.incomplete_provenance_artifacts(),
            "validation":               self.validate_all(),
        }

    def veritaxis_entry(self) -> Dict:
        return {
            "module":             "UPACCS",
            "stack_position":     23,
            "final_output":       "Verifiable Intelligence Dossier (VID)",
            "system_trust_score": round(self.system_trust_score(), 3),
            "total_artifacts":    len(self._reg),
            "algorithms":         ["CCIS", "PCS", "RI", "ELD", "TAS", "TrustScore"],
        }
