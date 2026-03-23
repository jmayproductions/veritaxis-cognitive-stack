"""
AffiliationAgent — MSIS-011 Agent 7

Responsibilities:
  - Build FAM (Financial Affiliation Map) subgraphs per outlet
  - Compute derived risk scores: ownership_concentration (HHI), ad_dependency, donor_exposure
  - Detect conflicts of interest between outlet ownership and reporting topics
  - Flag high-risk affiliation patterns

FAM metrics (MSIS-008):
  ownership_concentration — 0–100, higher = more concentrated (HHI-style)
  ad_dependency           — 0–100, higher = more reliant on advertising revenue
  donor_exposure          — 0–100, higher = more exposed to ideologically-aligned donors
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..models import MSISRegistry, FAMAffiliation


@dataclass
class AffiliationReport:
    outlet_id: str
    ownership_concentration: float
    ad_dependency: float
    donor_exposure: float
    conflict_topics: List[str]   # topics where affiliation may bias coverage
    flags: List[str] = field(default_factory=list)


class AffiliationAgent:
    """
    Agent 7 — FAM financial affiliation subgraph builder.

    Usage::
        agent = AffiliationAgent(registry)
        reports = agent.run()
    """

    HIGH_CONCENTRATION_THRESHOLD = 75.0   # HHI-equivalent; flag monopoly risk
    HIGH_AD_DEPENDENCY_THRESHOLD = 75.0   # flag advertising capture risk
    HIGH_DONOR_EXPOSURE_THRESHOLD= 40.0   # flag ideological funding risk

    # Known topic-ownership conflict pairs: (owner_substring, topic_slug)
    CONFLICT_MAP: List[Tuple[str, str]] = [
        ("fox_corp",              "immigration_enforcement"),
        ("fox_corp",              "climate_science"),
        ("mercer",                "immigration_enforcement"),
        ("warner",                "imf_austerity"),
        ("uk_government",         "imf_austerity"),
    ]

    def __init__(self, registry: MSISRegistry) -> None:
        self.registry = registry

    # ── Public API ──────────────────────────────────────────────────────────

    def run(self) -> List[AffiliationReport]:
        """
        Evaluate all outlet affiliations in registry.
        Returns one AffiliationReport per outlet.
        """
        reports: List[AffiliationReport] = []

        for outlet_id, aff in self.registry.affiliations.items():
            flags: List[str] = []

            if aff.ownership_concentration >= self.HIGH_CONCENTRATION_THRESHOLD:
                flags.append(f"HIGH_OWNERSHIP_CONCENTRATION:{outlet_id}:{aff.ownership_concentration:.0f}")

            if aff.ad_dependency >= self.HIGH_AD_DEPENDENCY_THRESHOLD:
                flags.append(f"HIGH_AD_DEPENDENCY:{outlet_id}:{aff.ad_dependency:.0f}")

            if aff.donor_exposure >= self.HIGH_DONOR_EXPOSURE_THRESHOLD:
                flags.append(f"HIGH_DONOR_EXPOSURE:{outlet_id}:{aff.donor_exposure:.0f}")

            conflict_topics = self._detect_conflicts(outlet_id, aff)
            if conflict_topics:
                flags.append(
                    f"POTENTIAL_CONFLICT_OF_INTEREST:{outlet_id}:{','.join(conflict_topics)}"
                )

            # Combined risk: concentrated + high ad + donor
            risk_score = self._composite_risk(aff)
            if risk_score >= 70.0:
                flags.append(f"HIGH_COMPOSITE_AFFILIATION_RISK:{outlet_id}:{risk_score:.1f}")

            reports.append(AffiliationReport(
                outlet_id               = outlet_id,
                ownership_concentration = aff.ownership_concentration,
                ad_dependency           = aff.ad_dependency,
                donor_exposure          = aff.donor_exposure,
                conflict_topics         = conflict_topics,
                flags                   = flags,
            ))

        return reports

    def ownership_graph(self) -> Dict[str, List[str]]:
        """Return {owner → [outlet_ids]} inverted ownership map."""
        graph: Dict[str, List[str]] = {}
        for outlet_id, aff in self.registry.affiliations.items():
            for owner in aff.owned_by:
                graph.setdefault(owner, []).append(outlet_id)
        return graph

    def funder_graph(self) -> Dict[str, List[str]]:
        """Return {funder → [outlet_ids]} inverted funding map."""
        graph: Dict[str, List[str]] = {}
        for outlet_id, aff in self.registry.affiliations.items():
            for funder in aff.funded_by:
                graph.setdefault(funder, []).append(outlet_id)
        return graph

    def rank_by_composite_risk(self) -> List[Tuple[str, float]]:
        """(outlet_id, risk_score) sorted descending."""
        return sorted(
            [(oid, self._composite_risk(aff)) for oid, aff in self.registry.affiliations.items()],
            key=lambda x: x[1], reverse=True,
        )

    def describe(self) -> dict:
        return {
            "agent": "AffiliationAgent",
            "role": "MSIS-011 Agent 7 — FAM ownership/funding subgraph builder",
            "affiliations_in_registry": len(self.registry.affiliations),
            "ownership_graph_entries": len(self.ownership_graph()),
        }

    # ── Internals ───────────────────────────────────────────────────────────

    def _detect_conflicts(self, outlet_id: str, aff: FAMAffiliation) -> List[str]:
        """Check known conflict pairs against outlet's ownership and funding chains."""
        all_affiliates = " ".join(aff.owned_by + aff.funded_by).lower()
        conflicts: List[str] = []
        for owner_keyword, topic in self.CONFLICT_MAP:
            if owner_keyword in all_affiliates:
                conflicts.append(topic)
        return list(dict.fromkeys(conflicts))   # dedupe, preserve order

    @staticmethod
    def _composite_risk(aff: FAMAffiliation) -> float:
        """Weighted composite: concentration*0.40 + ad*0.35 + donor*0.25."""
        return round(
            aff.ownership_concentration * 0.40
            + aff.ad_dependency         * 0.35
            + aff.donor_exposure        * 0.25,
            2,
        )
