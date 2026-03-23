"""
AIDDS agent layer — 3 red-team + 3 blue-team agents.
"""
from __future__ import annotations

import statistics
from typing import Dict, List

from ..models import AIDDSRegistry, TeamSide


class DeceptionAgent:
    """RED — Simulates adversarial strategies; profiles high-DPS operations."""

    name = "DeceptionAgent"
    side = TeamSide.RED

    def __init__(self, registry: AIDDSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        ranked = sorted(
            self._reg.dps_records.items(),
            key=lambda kv: kv[1].dps,
            reverse=True,
        )
        high_dps = [k for k, r in ranked if r.dps > 50.0]
        return {
            "agent":          self.name,
            "side":           self.side.value,
            "total_ops":      len(self._reg),
            "ranked_by_dps":  [k for k, _ in ranked],
            "high_dps_count": len(high_dps),
            "high_dps_ops":   high_dps,
            "avg_dps":        round(
                statistics.mean(r.dps for r in self._reg.dps_records.values()), 3
            ) if self._reg.dps_records else 0.0,
        }


class MisdirectionAgent:
    """RED — Designs diversion patterns; identifies high-MVS targets."""

    name = "MisdirectionAgent"
    side = TeamSide.RED

    def __init__(self, registry: AIDDSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        ranked = sorted(
            self._reg.mvs_records.items(),
            key=lambda kv: kv[1].mvs,
            reverse=True,
        )
        from ..models import MVSLevel
        high_mvs = [k for k, r in ranked
                    if r.mvs_level in (MVSLevel.HIGH, MVSLevel.CRITICAL)]
        return {
            "agent":         self.name,
            "side":          self.side.value,
            "ranked_by_mvs": [k for k, _ in ranked],
            "high_mvs_ops":  high_mvs,
            "avg_mvs":       round(
                statistics.mean(r.mvs for r in self._reg.mvs_records.values()), 3
            ) if self._reg.mvs_records else 0.0,
        }


class NarrativeAttackAgent:
    """RED — Tests narrative vulnerabilities; surfaces high NPS operations."""

    name = "NarrativeAttackAgent"
    side = TeamSide.RED

    def __init__(self, registry: AIDDSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        ranked = sorted(
            self._reg.nps_records.items(),
            key=lambda kv: kv[1].nps,
            reverse=True,
        )
        from ..models import NPSLevel
        poisoned = [k for k, r in ranked
                    if r.nps_level in (NPSLevel.HIGH_POISONING, NPSLevel.SATURATED)]
        return {
            "agent":           self.name,
            "side":            self.side.value,
            "ranked_by_nps":   [k for k, _ in ranked],
            "poisoned_ops":    poisoned,
            "avg_nps":         round(
                statistics.mean(r.nps for r in self._reg.nps_records.values()), 3
            ) if self._reg.nps_records else 0.0,
        }


class DetectionAgent:
    """BLUE — Computes combined DPS + FFLI detection view."""

    name = "DetectionAgent"
    side = TeamSide.BLUE

    def __init__(self, registry: AIDDSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        combined: List[Dict] = []
        for oid in self._reg.operations:
            dps_r  = self._reg.dps_records.get(oid)
            ffli_r = self._reg.ffli_records.get(oid)
            if dps_r and ffli_r:
                detection_score = (dps_r.dps + ffli_r.ffli) / 2.0
                combined.append({
                    "op_id":           oid,
                    "dps":             round(dps_r.dps, 2),
                    "ffli":            round(ffli_r.ffli, 2),
                    "detection_score": round(detection_score, 2),
                })
        combined.sort(key=lambda x: x["detection_score"], reverse=True)
        return {
            "agent":           self.name,
            "side":            self.side.value,
            "detection_view":  combined,
            "flagged_count":   sum(1 for c in combined if c["detection_score"] > 50),
        }


class DefenseAgent:
    """BLUE — Counters deception; prioritises ops needing immediate response."""

    name = "DefenseAgent"
    side = TeamSide.BLUE

    def __init__(self, registry: AIDDSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        from ..models import ThreatLevel
        priority: List[Dict] = []
        for oid, tr in self._reg.threat_records.items():
            if tr.threat_level in (ThreatLevel.HIGH, ThreatLevel.CRITICAL):
                op = self._reg.operations[oid]
                priority.append({
                    "op_id":        oid,
                    "archetype":    op.archetype.value,
                    "domain":       op.domain.value,
                    "threat_score": round(tr.threat_score, 2),
                    "threat_level": tr.threat_level.value,
                })
        priority.sort(key=lambda x: x["threat_score"], reverse=True)
        return {
            "agent":          self.name,
            "side":           self.side.value,
            "priority_ops":   priority,
            "response_count": len(priority),
        }


class IntegrityAgent:
    """BLUE — Validates truth signals; identifies organic / low-deception ops."""

    name = "IntegrityAgent"
    side = TeamSide.BLUE

    def __init__(self, registry: AIDDSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        from ..models import DPSLevel
        clean: List[str] = []
        suspected: List[str] = []
        for oid, r in self._reg.dps_records.items():
            if r.dps_level == DPSLevel.ORGANIC:
                clean.append(oid)
            elif r.dps_level in (DPSLevel.SUSPECTED,
                                 DPSLevel.LIKELY_DECEPTIVE,
                                 DPSLevel.CONFIRMED_DECEPTIVE):
                suspected.append(oid)
        return {
            "agent":          self.name,
            "side":           self.side.value,
            "clean_ops":      clean,
            "suspected_ops":  suspected,
            "integrity_ratio": round(
                len(clean) / len(self._reg) if self._reg else 0.0, 3
            ),
        }
