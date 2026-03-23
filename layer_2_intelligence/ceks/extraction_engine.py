"""
CEKS Extraction Engine — core scoring and influence computation.
Implements CEI (CEKS-002), DRS (CEKS-004), control classification (CEKS-003),
and the influence map (CEKS-008).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .models import (
    CEKSRegistry, CEIScore, DRSScore, ControlAssessment,
    ExtractionSeverity, ControlType, ColonialEra,
)


# ── Result types ─────────────────────────────────────────────────────────────

@dataclass
class ControlClassification:
    colony_id:    str
    empire_id:    str
    year:         int
    primary:      ControlType
    secondary:    Optional[ControlType]
    control_score: float   # composite 0–100
    flags:        List[str]

    def label(self) -> str:
        s = self.primary.value.replace("_", " ").title()
        if self.secondary:
            s += f" + {self.secondary.value.replace('_', ' ').title()}"
        return s


@dataclass
class InfluenceMapEntry:
    source_id:          str
    target_id:          str
    flow_types:         List[str]
    total_magnitude_usd_b: float
    influence_score:    float   # 0–100 normalised
    era_span:           List[str]


@dataclass
class ExtractionReport:
    colony_id:   str
    cei:         float
    severity:    str
    drs:         float
    control:     Optional[ControlClassification]
    events:      List[str]
    total_extracted_usd_b: float
    flags:       List[str]

    def summary(self) -> Dict:
        return {
            "colony_id":              self.colony_id,
            "cei":                    self.cei,
            "cei_severity":           self.severity,
            "drs":                    self.drs,
            "total_extracted_usd_b":  self.total_extracted_usd_b,
            "control":                self.control.label() if self.control else None,
            "event_count":            len(self.events),
            "flags":                  self.flags,
        }


# ── Engine ────────────────────────────────────────────────────────────────────

class ExtractionEngine:
    """Core scoring engine for CEKS."""

    def __init__(self, registry: CEKSRegistry):
        self._r = registry

    # ── CEI ──────────────────────────────────────────────────────────────────

    def compute_cei(self, colony_id: str) -> CEIScore:
        if colony_id in self._r.cei_scores:
            return self._r.cei_scores[colony_id]
        events = self._r.get_events_by_colony(colony_id)
        if not events:
            raise KeyError(f"No CEI data for colony: {colony_id}")
        gdp_impacts = [e.gdp_impact_pct for e in events]
        avg = sum(gdp_impacts) / len(gdp_impacts)
        raw = min(avg, 100.0)
        if raw >= 81:
            sev = ExtractionSeverity.SEVERE
        elif raw >= 51:
            sev = ExtractionSeverity.HIGH
        elif raw >= 21:
            sev = ExtractionSeverity.MODERATE
        else:
            sev = ExtractionSeverity.MINIMAL
        score = CEIScore(
            colony_id=colony_id, resource_extraction=raw, labor_exploitation=raw,
            trade_imbalance=raw, industry_suppression=raw, wealth_transfer=raw,
            raw_cei=raw, severity=sev, era=events[0].era,
        )
        self._r.cei_scores[colony_id] = score
        return score

    def rank_by_cei(self, colony_ids: Optional[List[str]] = None) -> List[Tuple[str, float]]:
        ids = colony_ids or list(self._r.colonies.keys())
        results = []
        for cid in ids:
            try:
                score = self.compute_cei(cid)
                results.append((cid, score.cei))
            except KeyError:
                pass
        return sorted(results, key=lambda x: x[1], reverse=True)

    # ── DRS ──────────────────────────────────────────────────────────────────

    def compute_drs(self, colony_id: str) -> DRSScore:
        if colony_id in self._r.drs_scores:
            return self._r.drs_scores[colony_id]
        raise KeyError(f"No DRS data for colony: {colony_id}")

    def rank_by_drs(self, colony_ids: Optional[List[str]] = None) -> List[Tuple[str, float]]:
        ids = colony_ids or list(self._r.drs_scores.keys())
        return sorted(
            [(cid, self._r.drs_scores[cid].drs) for cid in ids if cid in self._r.drs_scores],
            key=lambda x: x[1], reverse=True,
        )

    # ── Control Classification (CEKS-003) ────────────────────────────────────

    def classify_control(self, colony_id: str, year: Optional[int] = None) -> Optional[ControlClassification]:
        assessments = [
            a for a in self._r.control_assessments.values()
            if a.colony_id == colony_id
        ]
        if not assessments:
            return None
        if year is not None:
            filtered = [a for a in assessments if a.year <= year]
            assessments = filtered if filtered else assessments
        latest = max(assessments, key=lambda a: a.year)

        # Composite control score
        control_score = (
            latest.military_presence_score * 0.4
            + latest.financial_dependency_score * 0.4
            + (100 - latest.policy_autonomy_score) * 0.2
        )
        flags: List[str] = []
        if latest.primary_control == ControlType.FINANCIAL_CONTROL:
            flags.append("NEO_COLONIAL_FINANCIAL_CONTROL")
        if latest.military_presence_score > 75:
            flags.append("HIGH_MILITARY_PRESENCE")
        if latest.financial_dependency_score > 75:
            flags.append("SEVERE_FINANCIAL_DEPENDENCY")
        if latest.policy_autonomy_score < 15:
            flags.append("NEAR_ZERO_POLICY_AUTONOMY")

        return ControlClassification(
            colony_id=colony_id, empire_id=latest.empire_id, year=latest.year,
            primary=latest.primary_control, secondary=latest.secondary_control,
            control_score=round(control_score, 2), flags=flags,
        )

    def all_control_classifications(self) -> List[ControlClassification]:
        seen: Dict[str, ControlClassification] = {}
        for a in self._r.control_assessments.values():
            cc = self.classify_control(a.colony_id)
            if cc:
                seen[a.colony_id] = cc
        return list(seen.values())

    # ── Influence Map (CEKS-008) ──────────────────────────────────────────────

    def compute_influence_map(self) -> List[InfluenceMapEntry]:
        pair_data: Dict[Tuple[str, str], Dict] = {}
        for flow in self._r.capital_flows:
            key = (flow.source_id, flow.target_id)
            if key not in pair_data:
                pair_data[key] = {"flow_types": set(), "total": 0.0, "eras": set()}
            pair_data[key]["flow_types"].add(flow.flow_type)
            pair_data[key]["total"] += flow.magnitude_usd_b
            pair_data[key]["eras"].add(flow.era.value)

        if not pair_data:
            return []
        max_mag = max(d["total"] for d in pair_data.values())

        entries = []
        for (src, tgt), d in pair_data.items():
            score = round((d["total"] / max_mag) * 100.0, 2) if max_mag > 0 else 0.0
            entries.append(InfluenceMapEntry(
                source_id=src, target_id=tgt,
                flow_types=sorted(d["flow_types"]),
                total_magnitude_usd_b=d["total"],
                influence_score=score,
                era_span=sorted(d["eras"]),
            ))
        return sorted(entries, key=lambda e: e.influence_score, reverse=True)

    # ── Full report ────────────────────────────────────────────────────────────

    def full_report(self, colony_id: str) -> ExtractionReport:
        cei = self.compute_cei(colony_id)
        drs_score = self._r.drs_scores.get(colony_id)
        control = self.classify_control(colony_id)
        events = self._r.get_events_by_colony(colony_id)
        total_ext = sum(e.magnitude_usd_b for e in events)

        flags: List[str] = []
        if cei.raw_cei >= 81:
            flags.append("SEVERE_EXTRACTION_REGIME")
        if drs_score and drs_score.drs >= 60:
            flags.append("HIGH_MODERN_DEPENDENCY")
        if drs_score and drs_score.drs >= 60 and cei.raw_cei >= 60:
            flags.append("HISTORICAL_CONTINUITY_OF_CONTROL")
        if control and "NEO_COLONIAL_FINANCIAL_CONTROL" in control.flags:
            flags.append("NEO_COLONIAL_TRANSITION")

        return ExtractionReport(
            colony_id=colony_id,
            cei=cei.cei,
            severity=cei.severity.value,
            drs=drs_score.drs if drs_score else 0.0,
            control=control,
            events=[e.event_id for e in events],
            total_extracted_usd_b=total_ext,
            flags=flags,
        )
