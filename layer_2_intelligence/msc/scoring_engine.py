"""
MSC Scoring Engine — SCIS computation, ranking, and influence mapping.

SCIS = (DebtDependency + LaborConstraint + ContractControl +
        PlatformDependency + NarrativeAlignment + SupplyChainPressure) / 6
Range: 0–100  |  Severity: LOW(0-20) MODERATE(21-50) HIGH(51-80) ENTRENCHED(81-100)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .models import (
    MSCRegistry, SCISScore, SCISSeverity, Sector, ControlAxis,
)


# ── Report dataclasses ────────────────────────────────────────────────────────

@dataclass
class InfluenceMapEntry:
    source_id:       str
    target_id:       str
    axis:            ControlAxis
    influence_score: float          # 0–100
    mechanism:       str
    notes:           str = ""


@dataclass
class SCISReport:
    case_id:           str
    subject_id:        str
    sector:            Sector
    scis:              float
    severity:          SCISSeverity
    components:        Dict[str, float]   # axis → score
    dominant_axis:     str
    risk_flags:        List[str]
    confidence:        float
    year:              int
    notes:             str = ""

    def summary(self) -> Dict:
        return {
            "case_id":      self.case_id,
            "subject_id":   self.subject_id,
            "sector":       self.sector.value,
            "scis":         self.scis,
            "severity":     self.severity.value,
            "dominant_axis": self.dominant_axis,
            "risk_flags":   self.risk_flags,
            "confidence":   self.confidence,
        }


# ── SCIS Engine ───────────────────────────────────────────────────────────────

class SCISEngine:
    """Computes and ranks SCIS scores from MSCRegistry data."""

    _THRESHOLDS = {
        SCISSeverity.LOW:        (0.0, 20.0),
        SCISSeverity.MODERATE:   (20.01, 50.0),
        SCISSeverity.HIGH:       (50.01, 80.0),
        SCISSeverity.ENTRENCHED: (80.01, 100.0),
    }

    _AXIS_KEYS = [
        ("debt_dependency",      "ECONOMIC/DEBT"),
        ("labor_constraint",     "INSTITUTIONAL/LABOR"),
        ("contract_control",     "LEGAL/CONTRACT"),
        ("platform_dependency",  "TECHNOLOGICAL/PLATFORM"),
        ("narrative_alignment",  "CULTURAL/NARRATIVE"),
        ("supply_chain_pressure","ECONOMIC/SUPPLY_CHAIN"),
    ]

    def __init__(self, registry: MSCRegistry):
        self.registry = registry

    # ── Core scoring ──────────────────────────────────────────────────────────

    def compute_scis(self, case_id: str) -> Optional[SCISScore]:
        """Return the pre-computed SCISScore (seeded by data_loader)."""
        return self.registry.scis_scores.get(case_id)

    def recalculate_scis(self, case_id: str) -> Optional[SCISScore]:
        """Recompute SCIS from component values and update registry."""
        score = self.registry.scis_scores.get(case_id)
        if score is None:
            return None
        raw = (
            score.debt_dependency
            + score.labor_constraint
            + score.contract_control
            + score.platform_dependency
            + score.narrative_alignment
            + score.supply_chain_pressure
        ) / 6.0
        score.raw_scis = round(raw, 2)
        score.severity = self._severity_for(raw)
        return score

    @staticmethod
    def _severity_for(scis: float) -> SCISSeverity:
        if scis <= 20:
            return SCISSeverity.LOW
        elif scis <= 50:
            return SCISSeverity.MODERATE
        elif scis <= 80:
            return SCISSeverity.HIGH
        return SCISSeverity.ENTRENCHED

    # ── Full report ───────────────────────────────────────────────────────────

    def full_report(self, case_id: str) -> Optional[SCISReport]:
        score = self.registry.scis_scores.get(case_id)
        if score is None:
            return None

        components = {
            "debt_dependency":      score.debt_dependency,
            "labor_constraint":     score.labor_constraint,
            "contract_control":     score.contract_control,
            "platform_dependency":  score.platform_dependency,
            "narrative_alignment":  score.narrative_alignment,
            "supply_chain_pressure": score.supply_chain_pressure,
        }

        dominant = max(components, key=lambda k: components[k])
        flags = self._build_flags(score)

        return SCISReport(
            case_id=case_id,
            subject_id=score.subject_id,
            sector=score.sector,
            scis=score.scis,
            severity=score.severity,
            components=components,
            dominant_axis=dominant,
            risk_flags=flags,
            confidence=score.confidence,
            year=score.year,
            notes=score.notes,
        )

    def _build_flags(self, score: SCISScore) -> List[str]:
        flags: List[str] = []
        if score.debt_dependency >= 80:
            flags.append("DEBT_TRAP_RISK")
        if score.labor_constraint >= 70:
            flags.append("LABOR_EXPLOITATION_CRITICAL")
        if score.contract_control >= 80:
            flags.append("CONTRACT_CAPTURE")
        if score.platform_dependency >= 70:
            flags.append("PLATFORM_LOCK_IN")
        if score.narrative_alignment >= 75:
            flags.append("NARRATIVE_CAPTURE")
        if score.supply_chain_pressure >= 80:
            flags.append("SUPPLY_CHAIN_DOMINANCE")
        if score.raw_scis >= 81:
            flags.append("ENTRENCHED_SOFT_COLONIALISM")
        if score.raw_scis >= 60 and score.confidence < 0.75:
            flags.append("HIGH_SCIS_LOW_CONFIDENCE")
        return flags

    # ── Ranking ───────────────────────────────────────────────────────────────

    def rank_by_scis(self) -> List[Tuple[str, float]]:
        """Return all case IDs sorted by SCIS descending."""
        return sorted(
            [(cid, s.scis) for cid, s in self.registry.scis_scores.items()],
            key=lambda x: x[1],
            reverse=True,
        )

    def entrenched_cases(self) -> List[SCISScore]:
        return [
            s for s in self.registry.scis_scores.values()
            if s.severity == SCISSeverity.ENTRENCHED
        ]

    def high_or_above(self) -> List[SCISScore]:
        return [
            s for s in self.registry.scis_scores.values()
            if s.raw_scis > 50
        ]

    def cases_by_sector(self, sector: Sector) -> List[SCISScore]:
        return [
            s for s in self.registry.scis_scores.values()
            if s.sector == sector
        ]

    def dominant_axis_distribution(self) -> Dict[str, int]:
        """Count how often each axis is dominant across all cases."""
        dist: Dict[str, int] = {}
        for cid in self.registry.scis_scores:
            report = self.full_report(cid)
            if report:
                dist[report.dominant_axis] = dist.get(report.dominant_axis, 0) + 1
        return dict(sorted(dist.items(), key=lambda x: x[1], reverse=True))

    # ── Influence map ─────────────────────────────────────────────────────────

    def compute_influence_map(self) -> List[InfluenceMapEntry]:
        """Build cross-entity influence map from seeded systems."""
        entries: List[InfluenceMapEntry] = []

        # Debt → financial subjugation
        for did, ds in self.registry.debt_systems.items():
            for creditor in ds.creditor_ids:
                entries.append(InfluenceMapEntry(
                    source_id=creditor,
                    target_id=ds.debtor_id,
                    axis=ControlAxis.ECONOMIC,
                    influence_score=min(100.0, ds.conditionality_index),
                    mechanism=ds.mechanism.value,
                    notes=f"debt_system:{did}",
                ))

        # Labor systems → institutional control
        for lid, ls in self.registry.labor_systems.items():
            score = min(100.0, ls.incarceration_rate_per_100k / 10.0)
            entries.append(InfluenceMapEntry(
                source_id=ls.jurisdiction,
                target_id=ls.constraint_type.value,
                axis=ControlAxis.INSTITUTIONAL,
                influence_score=score,
                mechanism=ls.constraint_type.value,
                notes=f"labor_system:{lid}",
            ))

        # Contract systems → legal control
        for cid, cs in self.registry.contract_systems.items():
            score = min(100.0, 100 - cs.artist_share_pct + cs.recoupment_multiple * 5)
            entries.append(InfluenceMapEntry(
                source_id=cs.entity_id,
                target_id=cs.sector.value,
                axis=ControlAxis.LEGAL,
                influence_score=min(100.0, score),
                mechanism=cs.mechanism.value,
                notes=f"contract_system:{cid}",
            ))

        # Platform systems → technological control
        for pid, ps in self.registry.platform_systems.items():
            score = (ps.concentration_index + (100 - ps.data_portability_score)) / 2
            entries.append(InfluenceMapEntry(
                source_id=ps.platform_id,
                target_id="creators",
                axis=ControlAxis.TECHNOLOGICAL,
                influence_score=round(score, 2),
                mechanism=ps.mechanism.value,
                notes=f"platform_system:{pid}",
            ))

        # Narrative systems → cultural control
        for nid, ns in self.registry.narrative_systems.items():
            score = (ns.ownership_concentration + ns.frame_alignment_score) / 2
            entries.append(InfluenceMapEntry(
                source_id=ns.entity_id,
                target_id="public_discourse",
                axis=ControlAxis.CULTURAL,
                influence_score=round(score, 2),
                mechanism=ns.mechanism.value,
                notes=f"narrative_system:{nid}",
            ))

        # Supply chains → economic pressure
        for sid, sc in self.registry.supply_chains.items():
            score = (sc.buyer_concentration + (100 - sc.wage_index)) / 2
            entries.append(InfluenceMapEntry(
                source_id=sc.buyer_id,
                target_id=sc.supplier_region,
                axis=ControlAxis.ECONOMIC,
                influence_score=round(score, 2),
                mechanism=sc.mechanism.value,
                notes=f"supply_chain:{sid}",
            ))

        return sorted(entries, key=lambda e: e.influence_score, reverse=True)

    # ── Cross-module integration ───────────────────────────────────────────────

    def cross_module_flags(self) -> Dict[str, List[str]]:
        """Cases whose patterns map to CEKS/GEOFIN/WFLS analogues."""
        mapping: Dict[str, List[str]] = {}
        for cid, score in self.registry.scis_scores.items():
            refs = []
            if score.debt_dependency >= 70:
                refs.append("ceks:financial_extraction")
            if score.supply_chain_pressure >= 70:
                refs.append("geofin:trade_dependency")
            if score.narrative_alignment >= 75:
                refs.append("ceks:narrative_obfuscation")
            if score.debt_dependency >= 85:
                refs.append("wfls:capital_flow_asymmetry")
            if refs:
                mapping[cid] = refs
        return mapping
