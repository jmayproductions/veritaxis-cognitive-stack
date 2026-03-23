"""
AIDDS scoring engine — rankings, filters, validation, and report generation.
"""
from __future__ import annotations

from typing import Dict, List

from .models import (
    AIDDSRegistry, DeceptionArchetype, AdversarialDomain,
    DPSLevel, ACILevel, ThreatLevel,
)


class AIDDSEngine:
    def __init__(self, registry: AIDDSRegistry) -> None:
        self._reg = registry

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_dps(self) -> List[str]:
        """Descending — highest deception probability first."""
        return sorted(
            self._reg.dps_records,
            key=lambda k: self._reg.dps_records[k].dps,
            reverse=True,
        )

    def rank_by_ffli(self) -> List[str]:
        """Descending — most likely false flag first."""
        return sorted(
            self._reg.ffli_records,
            key=lambda k: self._reg.ffli_records[k].ffli,
            reverse=True,
        )

    def rank_by_nps(self) -> List[str]:
        """Descending — most poisoned narratives first."""
        return sorted(
            self._reg.nps_records,
            key=lambda k: self._reg.nps_records[k].nps,
            reverse=True,
        )

    def rank_by_mvs(self) -> List[str]:
        """Descending — strongest misdirection first."""
        return sorted(
            self._reg.mvs_records,
            key=lambda k: self._reg.mvs_records[k].mvs,
            reverse=True,
        )

    def rank_by_aci(self) -> List[str]:
        """Descending — most sophisticated operations first."""
        return sorted(
            self._reg.aci_records,
            key=lambda k: self._reg.aci_records[k].aci,
            reverse=True,
        )

    def rank_by_threat(self) -> List[str]:
        """Descending — highest overall threat first."""
        return sorted(
            self._reg.threat_records,
            key=lambda k: self._reg.threat_records[k].threat_score,
            reverse=True,
        )

    # ── Filters ───────────────────────────────────────────────────────────────

    def high_dps_operations(self) -> List[str]:
        """DPS >= SUSPECTED (> 50)."""
        return [k for k, r in self._reg.dps_records.items()
                if r.dps > 50.0]

    def organic_dps_operations(self) -> List[str]:
        """DPS at ORGANIC level (<= 25)."""
        return [k for k, r in self._reg.dps_records.items()
                if r.dps_level == DPSLevel.ORGANIC]

    def confirmed_deceptive_operations(self) -> List[str]:
        """DPS at CONFIRMED_DECEPTIVE (>= 90)."""
        return [k for k, r in self._reg.dps_records.items()
                if r.dps_level == DPSLevel.CONFIRMED_DECEPTIVE]

    def advanced_aci_operations(self) -> List[str]:
        """ACI >= ADVANCED (>= 75)."""
        return [k for k, r in self._reg.aci_records.items()
                if r.aci_level in (ACILevel.ADVANCED, ACILevel.SOPHISTICATED)]

    def high_threat_operations(self) -> List[str]:
        """Threat >= HIGH (>= 75)."""
        return [k for k, r in self._reg.threat_records.items()
                if r.threat_level in (ThreatLevel.HIGH, ThreatLevel.CRITICAL)]

    def low_threat_operations(self) -> List[str]:
        """Threat <= LOW (<= 50)."""
        return [k for k, r in self._reg.threat_records.items()
                if r.threat_level in (ThreatLevel.NEGLIGIBLE, ThreatLevel.LOW)]

    def by_archetype(self, archetype: DeceptionArchetype) -> List[str]:
        return [k for k, op in self._reg.operations.items()
                if op.archetype == archetype]

    def by_domain(self, domain: AdversarialDomain) -> List[str]:
        return [k for k, op in self._reg.operations.items()
                if op.domain == domain]

    def high_narrative_poisoning(self) -> List[str]:
        """NPS >= HIGH_POISONING (>= 75)."""
        from .models import NPSLevel
        return [k for k, r in self._reg.nps_records.items()
                if r.nps_level in (NPSLevel.HIGH_POISONING, NPSLevel.SATURATED)]

    def strong_false_flags(self) -> List[str]:
        """FFLI >= STRONG (>= 75)."""
        from .models import FFLILevel
        return [k for k, r in self._reg.ffli_records.items()
                if r.ffli_level in (FFLILevel.STRONG, FFLILevel.DEFINITIVE)]

    # ── Validation & reporting ────────────────────────────────────────────────

    def validate_all(self) -> Dict[str, Dict]:
        from .models import (
            DPSLevel, FFLILevel, NPSLevel, MVSLevel, ACILevel, ThreatLevel
        )

        dps_dist:    Dict[str, int] = {e.value: 0 for e in DPSLevel}
        ffli_dist:   Dict[str, int] = {e.value: 0 for e in FFLILevel}
        nps_dist:    Dict[str, int] = {e.value: 0 for e in NPSLevel}
        mvs_dist:    Dict[str, int] = {e.value: 0 for e in MVSLevel}
        aci_dist:    Dict[str, int] = {e.value: 0 for e in ACILevel}
        threat_dist: Dict[str, int] = {e.value: 0 for e in ThreatLevel}

        for r in self._reg.dps_records.values():
            dps_dist[r.dps_level.value] += 1
        for r in self._reg.ffli_records.values():
            ffli_dist[r.ffli_level.value] += 1
        for r in self._reg.nps_records.values():
            nps_dist[r.nps_level.value] += 1
        for r in self._reg.mvs_records.values():
            mvs_dist[r.mvs_level.value] += 1
        for r in self._reg.aci_records.values():
            aci_dist[r.aci_level.value] += 1
        for r in self._reg.threat_records.values():
            threat_dist[r.threat_level.value] += 1

        return {
            "dps":    dps_dist,
            "ffli":   ffli_dist,
            "nps":    nps_dist,
            "mvs":    mvs_dist,
            "aci":    aci_dist,
            "threat": threat_dist,
        }

    def system_threat_score(self) -> float:
        if not self._reg.threat_records:
            return 0.0
        return (
            sum(r.threat_score for r in self._reg.threat_records.values())
            / len(self._reg.threat_records)
        )

    def generate_aidds_report(self) -> Dict:
        threat_rank = self.rank_by_threat()
        return {
            "system_threat_score":       round(self.system_threat_score(), 3),
            "total_operations":          len(self._reg),
            "highest_threat_operations": threat_rank[:3],
            "lowest_threat_operations":  threat_rank[-3:],
            "high_dps":                  self.high_dps_operations(),
            "strong_false_flags":        self.strong_false_flags(),
            "high_narrative_poisoning":  self.high_narrative_poisoning(),
            "advanced_aci":              self.advanced_aci_operations(),
            "validation":                self.validate_all(),
        }

    def veritaxis_entry(self) -> Dict:
        return {
            "module":             "AIDDS",
            "stack_position":     24,
            "final_output":       "Adversarial Truth Intelligence Engine (ATIE)",
            "system_threat_score": round(self.system_threat_score(), 3),
            "total_operations":   len(self._reg),
            "algorithms":         ["DPS_adv", "FFLI", "NPS_adv", "MVS", "ACI", "ThreatScore"],
            "team_sides":         ["red", "blue"],
        }
