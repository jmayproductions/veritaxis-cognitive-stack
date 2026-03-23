"""
CSIADS scoring engine — rankings, filters, validation, report, veritaxis entry.
"""
from __future__ import annotations

from typing import Dict, List

from .models import (
    ASLevel, BCDSLevel, CommentArchetype,
    CSIADSRegistry, Platform, TCSLevel, TPSLevel,
)


class CSIADSEngine:
    def __init__(self, registry: CSIADSRegistry) -> None:
        self._reg = registry

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_as(self) -> List[str]:
        """Descending — most authentic first."""
        return sorted(
            self._reg.as_records,
            key=lambda k: self._reg.as_records[k].as_score,
            reverse=True,
        )

    def rank_by_tps(self) -> List[str]:
        """Descending — highest troll activity first."""
        return sorted(
            self._reg.tps_records,
            key=lambda k: self._reg.tps_records[k].tps,
            reverse=True,
        )

    def rank_by_bcds(self) -> List[str]:
        """Descending — most coordinated/bot-driven first."""
        return sorted(
            self._reg.bcds_records,
            key=lambda k: self._reg.bcds_records[k].bcds,
            reverse=True,
        )

    def rank_by_tcs(self) -> List[str]:
        """Descending — strongest theme convergence first."""
        return sorted(
            self._reg.tcs_records,
            key=lambda k: self._reg.tcs_records[k].tcs,
            reverse=True,
        )

    # ── Filters ───────────────────────────────────────────────────────────────

    def high_authenticity_ecosystems(self) -> List[str]:
        """AS >= LIKELY_REAL (> 50)."""
        return [k for k, r in self._reg.as_records.items()
                if r.as_score > 50.0]

    def bot_dominated_ecosystems(self) -> List[str]:
        """AS at BOT_FAKE level (<= 20)."""
        return [k for k, r in self._reg.as_records.items()
                if r.as_level == ASLevel.BOT_FAKE]

    def confirmed_authentic_ecosystems(self) -> List[str]:
        """AS at AUTHENTIC level (> 80)."""
        return [k for k, r in self._reg.as_records.items()
                if r.as_level == ASLevel.AUTHENTIC]

    def high_troll_ecosystems(self) -> List[str]:
        """TPS >= HIGH (> 74)."""
        return [k for k, r in self._reg.tps_records.items()
                if r.tps_level in (TPSLevel.HIGH, TPSLevel.EXTREME_TROLL)]

    def bot_coordinated_ecosystems(self) -> List[str]:
        """BCDS >= HIGH_COORDINATION (> 74)."""
        return [k for k, r in self._reg.bcds_records.items()
                if r.bcds_level in (BCDSLevel.HIGH_COORDINATION, BCDSLevel.CONFIRMED_BOT)]

    def convergent_ecosystems(self) -> List[str]:
        """TCS >= MODERATE_CONVERGENCE (> 50)."""
        return [k for k, r in self._reg.tcs_records.items()
                if r.tcs_level in (
                    TCSLevel.MODERATE_CONVERGENCE,
                    TCSLevel.STRONG_CONVERGENCE,
                    TCSLevel.DOMINANT_NARRATIVE,
                )]

    def by_archetype(self, archetype: CommentArchetype) -> List[str]:
        return [k for k, eco in self._reg.ecosystems.items()
                if eco.archetype == archetype]

    def by_platform(self, platform: Platform) -> List[str]:
        return [k for k, eco in self._reg.ecosystems.items()
                if eco.platform == platform]

    # ── Validation ────────────────────────────────────────────────────────────

    def validate_all(self) -> Dict[str, Dict]:
        as_dist:   Dict[str, int] = {e.value: 0 for e in ASLevel}
        tps_dist:  Dict[str, int] = {e.value: 0 for e in TPSLevel}
        bcds_dist: Dict[str, int] = {e.value: 0 for e in BCDSLevel}
        tcs_dist:  Dict[str, int] = {e.value: 0 for e in TCSLevel}

        for r in self._reg.as_records.values():
            as_dist[r.as_level.value] += 1
        for r in self._reg.tps_records.values():
            tps_dist[r.tps_level.value] += 1
        for r in self._reg.bcds_records.values():
            bcds_dist[r.bcds_level.value] += 1
        for r in self._reg.tcs_records.values():
            tcs_dist[r.tcs_level.value] += 1

        return {"as": as_dist, "tps": tps_dist, "bcds": bcds_dist, "tcs": tcs_dist}

    # ── Aggregates ────────────────────────────────────────────────────────────

    def system_as_avg(self) -> float:
        if not self._reg.as_records:
            return 0.0
        return sum(r.as_score for r in self._reg.as_records.values()) / len(self._reg)

    def system_tps_avg(self) -> float:
        if not self._reg.tps_records:
            return 0.0
        return sum(r.tps for r in self._reg.tps_records.values()) / len(self._reg)

    def system_bcds_avg(self) -> float:
        if not self._reg.bcds_records:
            return 0.0
        return sum(r.bcds for r in self._reg.bcds_records.values()) / len(self._reg)

    def system_tcs_avg(self) -> float:
        if not self._reg.tcs_records:
            return 0.0
        return sum(r.tcs for r in self._reg.tcs_records.values()) / len(self._reg)

    # ── Report & Veritaxis ────────────────────────────────────────────────────

    def generate_csiads_report(self) -> Dict:
        as_rank   = self.rank_by_as()
        tps_rank  = self.rank_by_tps()
        bcds_rank = self.rank_by_bcds()
        return {
            "total_ecosystems":        len(self._reg),
            "system_as_avg":           round(self.system_as_avg(), 4),
            "system_tps_avg":          round(self.system_tps_avg(), 4),
            "system_bcds_avg":         round(self.system_bcds_avg(), 4),
            "system_tcs_avg":          round(self.system_tcs_avg(), 4),
            "most_authentic":          as_rank[:3],
            "most_bot_dominated":      bcds_rank[:3],
            "highest_troll":           tps_rank[:3],
            "convergent_ecosystems":   self.convergent_ecosystems(),
            "bot_dominated":           self.bot_dominated_ecosystems(),
            "high_authenticity":       self.high_authenticity_ecosystems(),
            "validation":              self.validate_all(),
        }

    def veritaxis_entry(self) -> Dict:
        return {
            "module":         "CSIADS",
            "stack_position": 25,
            "final_output":   "Crowd Intelligence Report (CIR)",
            "algorithms":     ["AS", "TPS", "BCDS", "CSV", "TCS", "CHG"],
            "archetypes":     6,
            "agents":         7,
            "platforms":      [p.value for p in Platform],
        }
