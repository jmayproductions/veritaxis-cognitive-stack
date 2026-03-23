"""
GEOFIN Extraction Engine — GEOFIN-008 core algorithms.

Implements:
- Historical Extraction Index (HEI)
- Dependency Ratio Score (DRS)
- Geopolitical Influence Map (capital flow aggregation)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .models import (
    GEOFINRegistry, TargetNation, ExtractionScore, DependencyScore,
    ExtractionSeverity, ImperialEra,
)


@dataclass
class ExtractionReport:
    """Full extraction analysis report for a target nation."""
    nation_id:          str
    nation_name:        str
    hei_score:          ExtractionScore
    drs_score:          Optional[DependencyScore]
    event_count:        int
    mechanisms_used:    List[str]
    playbook_instances: List[str]
    flags:              List[str] = field(default_factory=list)
    summary_text:       str       = ""

    def summary(self) -> str:
        hei = self.hei_score.hei
        sev = self.hei_score.severity.value.upper()
        drs_str = f"{self.drs_score.drs:.1f}" if self.drs_score else "N/A"
        lines = [
            f"Nation: {self.nation_name}",
            f"Historical Extraction Index (HEI): {hei:.1f}/100 [{sev}]",
            f"Dependency Ratio Score (DRS): {drs_str}/100",
            f"Extraction events on record: {self.event_count}",
            f"Mechanisms observed: {', '.join(self.mechanisms_used)}",
        ]
        if self.flags:
            lines.append("Flags: " + "; ".join(self.flags))
        return "\n".join(lines)


@dataclass
class InfluenceMapEntry:
    """One entry in the geopolitical capital flow influence map."""
    source_id:             str
    target_id:             str
    flow_types:            List[str]
    total_magnitude_usd_b: float
    influence_score:       float   # 0–100 (normalized by max flow in dataset)
    era_span:              List[str]


class ExtractionEngine:
    """
    GEOFIN-008 scoring algorithms.

    Algorithms:
      - Historical Extraction Index (HEI)
      - Dependency Ratio Score (DRS)
      - Influence Map (capital flow aggregation + normalization)
    """

    def __init__(self, registry: GEOFINRegistry) -> None:
        self.registry = registry

    # ── Historical Extraction Index ────────────────────────────────────────────

    def compute_hei(self, nation_id: str) -> ExtractionScore:
        """
        Compute HEI for a target nation.

        HEI = (gdp_loss_pct * 0.4) + (duration_norm * 0.3) + (mechanism_score * 0.3)
        Returns pre-computed value if already in registry.
        """
        if nation_id in self.registry.extraction_scores:
            return self.registry.extraction_scores[nation_id]

        nation = self.registry.target_nations.get(nation_id)
        if not nation:
            raise KeyError(f"Nation '{nation_id}' not found in registry.")

        # GDP loss component (0–100)
        gdp_component = 0.0
        if nation.gdp_share_before > 0:
            gdp_component = min(
                100.0,
                ((nation.gdp_share_before - nation.gdp_share_after) / nation.gdp_share_before) * 100,
            )

        # Duration component: normalized over 200 years
        duration = nation.subjugation_period[1] - nation.subjugation_period[0]
        duration_component = min(100.0, (duration / 200.0) * 100)

        # Mechanism component: 20 pts per mechanism, capped at 100
        mechanism_component = min(100.0, len(nation.mechanisms_experienced) * 20.0)

        raw_hei = round(
            gdp_component * 0.4 + duration_component * 0.3 + mechanism_component * 0.3,
            2,
        )

        score = ExtractionScore(
            nation_id=nation_id,
            gdp_loss_component=round(gdp_component, 2),
            duration_component=round(duration_component, 2),
            mechanism_component=round(mechanism_component, 2),
            raw_hei=raw_hei,
            severity=self._classify_severity(raw_hei),
        )
        self.registry.extraction_scores[nation_id] = score
        return score

    def full_report(self, nation_id: str) -> ExtractionReport:
        """Generate full extraction analysis report for a nation."""
        hei = self.compute_hei(nation_id)
        drs = self.registry.dependency_scores.get(nation_id)

        events = self.registry.get_events_by_target(nation_id)
        mechanisms = list({ev.mechanism.value for ev in events})

        nation = self.registry.target_nations.get(nation_id)
        name = nation.name if nation else nation_id

        playbook_ids = [
            pi.instance_id
            for pi in self.registry.playbook_instances.values()
            if pi.target_id == nation_id
        ]

        flags: List[str] = []
        if hei.severity == ExtractionSeverity.CRITICAL:
            flags.append(
                f"CRITICAL_HEI: Score {hei.hei:.1f} — severe historical extraction pattern."
            )
        if drs and drs.drs >= 50:
            flags.append(
                f"HIGH_DEPENDENCY: Modern DRS {drs.drs:.1f} — continued financial dependency."
            )
        if drs and drs.drs >= 50 and hei.severity in (
            ExtractionSeverity.HIGH, ExtractionSeverity.CRITICAL
        ):
            flags.append(
                "DEPENDENCY_CONTINUITY: Historical extraction has transitioned to modern financial dependency."
            )

        return ExtractionReport(
            nation_id=nation_id,
            nation_name=name,
            hei_score=hei,
            drs_score=drs,
            event_count=len(events),
            mechanisms_used=mechanisms,
            playbook_instances=playbook_ids,
            flags=flags,
            summary_text=f"{name}: HEI={hei.hei:.1f} [{hei.severity.value}] | Events={len(events)}",
        )

    def rank_by_hei(self, nation_ids: Optional[List[str]] = None) -> List[Tuple[str, float]]:
        """Rank nations by HEI, highest first."""
        ids = nation_ids or list(self.registry.target_nations.keys())
        scores: List[Tuple[str, float]] = []
        for nid in ids:
            try:
                scores.append((nid, self.compute_hei(nid).hei))
            except KeyError:
                pass
        return sorted(scores, key=lambda x: x[1], reverse=True)

    # ── Dependency Ratio Score ─────────────────────────────────────────────────

    def compute_drs(
        self,
        nation_id: str,
        debt_to_gdp_score: float,
        trade_concentration_score: float,
        foreign_ownership_score: float,
        primary_creditors: Optional[List[str]] = None,
    ) -> DependencyScore:
        """
        Compute DRS for a nation.

        DRS = (debt_to_gdp * 0.4) + (trade_concentration * 0.3) + (foreign_ownership * 0.3)
        """
        raw_drs = round(
            debt_to_gdp_score * 0.4
            + trade_concentration_score * 0.3
            + foreign_ownership_score * 0.3,
            2,
        )
        drs = DependencyScore(
            nation_id=nation_id,
            debt_to_gdp_score=debt_to_gdp_score,
            trade_concentration_score=trade_concentration_score,
            foreign_ownership_score=foreign_ownership_score,
            raw_drs=raw_drs,
            primary_creditors=primary_creditors or [],
        )
        self.registry.dependency_scores[nation_id] = drs
        return drs

    # ── Influence Map ──────────────────────────────────────────────────────────

    def compute_influence_map(self) -> List[InfluenceMapEntry]:
        """
        Build geopolitical influence map from all capital flow edges.
        Normalizes influence score 0–100 relative to highest flow pair.
        Returns list sorted by influence score descending.
        """
        pair_data: Dict[Tuple[str, str], Dict] = {}
        for flow in self.registry.capital_flows:
            key = (flow.source_id, flow.target_id)
            if key not in pair_data:
                pair_data[key] = {"flow_types": [], "total": 0.0, "eras": set()}
            pair_data[key]["flow_types"].append(flow.flow_type)
            pair_data[key]["total"] += flow.magnitude_usd_b
            pair_data[key]["eras"].add(flow.era.value)

        max_magnitude = max((d["total"] for d in pair_data.values()), default=1.0) or 1.0

        entries: List[InfluenceMapEntry] = [
            InfluenceMapEntry(
                source_id=src,
                target_id=tgt,
                flow_types=data["flow_types"],
                total_magnitude_usd_b=data["total"],
                influence_score=round(min(100.0, (data["total"] / max_magnitude) * 100), 2),
                era_span=list(data["eras"]),
            )
            for (src, tgt), data in pair_data.items()
        ]
        return sorted(entries, key=lambda e: e.influence_score, reverse=True)

    # ── Helpers ────────────────────────────────────────────────────────────────

    @staticmethod
    def _classify_severity(score: float) -> ExtractionSeverity:
        if score >= 76:
            return ExtractionSeverity.CRITICAL
        elif score >= 51:
            return ExtractionSeverity.HIGH
        elif score >= 26:
            return ExtractionSeverity.MODERATE
        return ExtractionSeverity.LOW
