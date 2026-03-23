"""
CMES — Concurrent Media Event System
Scoring Engine: 6 engines + CMESEngine facade
"""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import (
    CMESRegistry,
    AAIRecord, NCSRecord, DPSRecord, ASIRecord, NPSRecord, NVGRecord,
    NarrativeRole, ConcurrentArchetype, NCSLevel, DPSLevel, NPSLevel,
)


# ─── Individual Engines ───────────────────────────────────────────────────────

class AAIEngine:
    """Attention Allocation Index — validates AAI normalisation."""

    def validate(self, registry: CMESRegistry) -> Dict:
        total_pct = sum(r.aai_pct for r in registry.aai_records.values())
        return {
            "module": "AAI",
            "record_count": len(registry.aai_records),
            "total_pct": round(total_pct, 2),
            "normalised": abs(total_pct - 100.0) < 0.1,
            "levels": {nid: r.aai_level.value for nid, r in registry.aai_records.items()},
        }


class NCSEngine:
    """Narrative Collision Score — collision pair analysis."""

    def validate(self, registry: CMESRegistry) -> Dict:
        direct = [r for r in registry.ncs_records.values()
                  if r.ncs_level == NCSLevel.DIRECT_COLLISION]
        return {
            "module": "NCS",
            "pair_count": len(registry.ncs_records),
            "direct_collisions": [r.pair_id for r in direct],
            "direct_collision_count": len(direct),
            "scores": {pid: r.ncs for pid, r in registry.ncs_records.items()},
        }


class DPSEngine:
    """Distraction Probability Score — distraction pair analysis."""

    def validate(self, registry: CMESRegistry) -> Dict:
        critical = [r for r in registry.dps_records.values()
                    if r.dps_level == DPSLevel.CRITICAL]
        return {
            "module": "DPS",
            "pair_count": len(registry.dps_records),
            "critical_pairs": [r.pair_id for r in critical],
            "critical_count": len(critical),
            "scores": {pid: r.dps for pid, r in registry.dps_records.items()},
        }


class ASIEngine:
    """Agenda Saturation Index — window saturation analysis."""

    def validate(self, registry: CMESRegistry) -> Dict:
        return {
            "module": "ASI",
            "window_count": len(registry.asi_records),
            "windows": {
                wid: {"asi": r.asi, "level": r.asi_level.value}
                for wid, r in registry.asi_records.items()
            },
        }


class NPSEngine:
    """Narrative Priority Score — importance ranking."""

    def validate(self, registry: CMESRegistry) -> Dict:
        critical = [r for r in registry.nps_records.values()
                    if r.nps_level == NPSLevel.CRITICAL]
        return {
            "module": "NPS",
            "record_count": len(registry.nps_records),
            "critical_count": len(critical),
            "critical_narratives": [r.narrative_id for r in critical],
            "scores": {nid: r.nps for nid, r in registry.nps_records.items()},
        }


class NVGEngine:
    """Narrative Visibility Gap — signed exposure gap analysis."""

    def validate(self, registry: CMESRegistry) -> Dict:
        underexposed = [r for r in registry.nvg_records.values() if r.nvg > 0]
        overexposed  = [r for r in registry.nvg_records.values() if r.nvg < 0]
        return {
            "module": "NVG",
            "record_count": len(registry.nvg_records),
            "underexposed_count": len(underexposed),
            "overexposed_count": len(overexposed),
            "scores": {nid: r.nvg for nid, r in registry.nvg_records.items()},
        }


# ─── CMESEngine Facade ────────────────────────────────────────────────────────

class CMESEngine:
    def __init__(self, registry: CMESRegistry) -> None:
        self.registry  = registry
        self._aai = AAIEngine()
        self._ncs = NCSEngine()
        self._dps = DPSEngine()
        self._asi = ASIEngine()
        self._nps = NPSEngine()
        self._nvg = NVGEngine()

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_nps(self) -> List[Tuple[str, float]]:
        return sorted(
            ((nid, r.nps) for nid, r in self.registry.nps_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_nvg(self) -> List[Tuple[str, float]]:
        return sorted(
            ((nid, r.nvg) for nid, r in self.registry.nvg_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_aai(self) -> List[Tuple[str, float]]:
        return sorted(
            ((nid, r.aai_pct) for nid, r in self.registry.aai_records.items()),
            key=lambda x: x[1], reverse=True,
        )

    # ── Filters ───────────────────────────────────────────────────────────────

    def underexposed_narratives(self) -> List[str]:
        return [r.narrative_id for r in self.registry.nvg_records.values() if r.nvg > 0]

    def overexposed_narratives(self) -> List[str]:
        return [r.narrative_id for r in self.registry.nvg_records.values() if r.nvg < 0]

    def high_distraction_pairs(self) -> List[str]:
        return [pid for pid, r in self.registry.dps_records.items() if r.dps > 50]

    def direct_collision_pairs(self) -> List[str]:
        return [pid for pid, r in self.registry.ncs_records.items()
                if r.ncs_level.value == "Direct Collision"]

    def narratives_by_role(self, role: NarrativeRole) -> List[str]:
        return [nid for nid, n in self.registry.narratives.items() if n.role == role]

    def narratives_by_archetype(self, archetype: ConcurrentArchetype) -> List[str]:
        return [nid for nid, n in self.registry.narratives.items() if n.archetype == archetype]

    # ── Validation ────────────────────────────────────────────────────────────

    def validate_all(self) -> Dict:
        return {
            "aai": self._aai.validate(self.registry),
            "ncs": self._ncs.validate(self.registry),
            "dps": self._dps.validate(self.registry),
            "asi": self._asi.validate(self.registry),
            "nps": self._nps.validate(self.registry),
            "nvg": self._nvg.validate(self.registry),
        }

    # ── CNIR ─────────────────────────────────────────────────────────────────

    def cnir(self) -> Dict:
        top_nps  = self.rank_by_nps()[:3]
        top_nvg  = self.rank_by_nvg()[:3]
        top_aai  = self.rank_by_aai()[:3]
        collisions = self.direct_collision_pairs()
        distractions = self.high_distraction_pairs()
        asi_window = next(iter(self.registry.asi_records.values()))

        return {
            "report_type": "CNIR",
            "full_name": "Concurrent Narrative Intelligence Report",
            "module": "cmes",
            "narrative_count": len(self.registry.narratives),
            "attention_battlefield": {
                "top_by_nps":  [{"narrative_id": nid, "nps": v} for nid, v in top_nps],
                "top_by_nvg":  [{"narrative_id": nid, "nvg": v} for nid, v in top_nvg],
                "top_by_aai":  [{"narrative_id": nid, "aai_pct": v} for nid, v in top_aai],
            },
            "collision_alerts": collisions,
            "distraction_pairs": distractions,
            "agenda_saturation": {
                "window_id": asi_window.window_id,
                "asi": asi_window.asi,
                "level": asi_window.asi_level.value,
            },
            "underexposed_count": len(self.underexposed_narratives()),
            "overexposed_count": len(self.overexposed_narratives()),
            "suppressed_narratives": [
                n.narrative_id for n in self.registry.get_suppressed_narratives()
            ],
        }

    # ── Veritaxis entry ───────────────────────────────────────────────────────

    def veritaxis_entry(self) -> Dict:
        return {
            "module_id": "cmes",
            "full_name": "Concurrent Media Event System",
            "layer": "layer_2_intelligence",
            "stack_position": 7,
            "algorithms": 6,
            "agents": 6,
            "archetypes": 6,
            "output": "CNIR",
            "integration": ["mpss", "ngids", "msis", "bsews", "dcds", "ipmsis"],
            "narrative_roles": 4,
        }
