"""
Bank Cohesion Index Engine (WFLS-007)
======================================
Computes BCI scores between institutions or institution clusters.

BCI Formula (WFLS-007 specification):
    BCI = (EquityOverlap + BoardInterlocks + CapitalFlows +
           NarrativeAlignment + PoliticalDonations) / 5

Each component scored 0–100.
Final BCI range: 0–100.

Interpretation bands:
    0–20:   Low cohesion
    21–50:  Moderate cohesion
    51–80:  High cohesion
    81–100: Systemic unity
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .models import (
    BCIComponent,
    BCIInterpretation,
    BCIScore,
    InfluenceEdge,
    InfluenceNetwork,
    InfluenceType,
    InstitutionProfile,
    WFLSRegistry,
)


# ─────────────────────────────────────────────────────────
# Component calculation helpers
# ─────────────────────────────────────────────────────────

def _equity_overlap_score(
    a: InstitutionProfile,
    b: InstitutionProfile,
) -> Tuple[float, List[str]]:
    """
    Compute equity overlap between two institutions.

    Overlap arises when:
      - A holds equity in B
      - B holds equity in A
      - Both hold significant equity in the same third parties

    Returns (raw_score 0–100, evidence_list).
    """
    a_holdings = {h[0].lower(): h[1] for h in (a.significant_holdings or [])}
    b_holdings = {h[0].lower(): h[1] for h in (b.significant_holdings or [])}
    a_shareholders = {s.lower() for s in (a.major_shareholders or [])}
    b_shareholders = {s.lower() for s in (b.major_shareholders or [])}

    evidence: List[str] = []
    score = 0.0

    # Cross-ownership (A owns B or B owns A)
    a_name_lower = a.name.lower()
    b_name_lower = b.name.lower()

    cross_ab = any(b_name_lower in k for k in a_holdings)
    cross_ba = any(a_name_lower in k for k in b_holdings)
    shareholder_a_in_b = any(a_name_lower in s for s in b_shareholders)
    shareholder_b_in_a = any(b_name_lower in s for s in a_shareholders)

    if cross_ab:
        pct = next((v for k, v in a_holdings.items() if b_name_lower in k), 0)
        score += min(pct * 5, 40)  # cap at 40 pts
        evidence.append(f"{a.name} holds ~{pct:.1f}% in {b.name}")

    if cross_ba:
        pct = next((v for k, v in b_holdings.items() if a_name_lower in k), 0)
        score += min(pct * 5, 40)
        evidence.append(f"{b.name} holds ~{pct:.1f}% in {a.name}")

    if shareholder_a_in_b:
        score += 30
        evidence.append(f"{a.name} listed as major shareholder of {b.name}")

    if shareholder_b_in_a:
        score += 30
        evidence.append(f"{b.name} listed as major shareholder of {a.name}")

    # Common portfolio overlap
    if a_holdings and b_holdings:
        common_holdings = set(a_holdings.keys()) & set(b_holdings.keys())
        if common_holdings:
            overlap_pct = len(common_holdings) / max(len(a_holdings), len(b_holdings)) * 100
            score += overlap_pct * 0.3
            if common_holdings:
                evidence.append(
                    f"Common portfolio overlap: {len(common_holdings)} shared holdings "
                    f"({', '.join(list(common_holdings)[:3])}{'...' if len(common_holdings) > 3 else ''})"
                )

    return min(round(score, 1), 100.0), evidence


def _board_interlock_score(
    a: InstitutionProfile,
    b: InstitutionProfile,
) -> Tuple[float, List[str]]:
    """
    Compute board interlock score.

    Interlocks exist when same individual sits on boards of both institutions,
    or board members share government roles / affiliations.
    """
    evidence: List[str] = []
    score = 0.0

    a_members = {m.name.lower(): m for m in (a.board_members or [])}
    b_members = {m.name.lower(): m for m in (b.board_members or [])}

    # Direct board overlap
    shared = set(a_members.keys()) & set(b_members.keys())
    if shared:
        score += len(shared) * 20
        for name in shared:
            evidence.append(f"Shared board member: {a_members[name].name}")

    # Government / revolving door overlap
    a_gov = {r.lower() for m in (a.board_members or []) for r in m.government_roles}
    b_gov = {r.lower() for m in (b.board_members or []) for r in m.government_roles}
    shared_gov = a_gov & b_gov
    if shared_gov:
        score += min(len(shared_gov) * 10, 30)
        evidence.append(f"Shared government role alumni: {len(shared_gov)} roles")

    # Revolving door exits listed
    a_rev = {r.lower() for r in (a.revolving_door_exits or [])}
    b_rev = {r.lower() for r in (b.revolving_door_exits or [])}
    if a_rev and b_rev:
        rev_words = {w for r in a_rev | b_rev for w in r.split()}
        institution_overlap = any(
            any(w in r for w in b.name.lower().split())
            for r in a_rev
        ) or any(
            any(w in r for w in a.name.lower().split())
            for r in b_rev
        )
        if institution_overlap:
            score += 25
            evidence.append("Revolving door cross-flow detected between institutions")

    if not evidence:
        score = 10  # baseline — large institutions always have some indirect overlap
        evidence.append("Large institutions presumed indirect board network overlap")

    return min(round(score, 1), 100.0), evidence


def _capital_flows_score(
    a: InstitutionProfile,
    b: InstitutionProfile,
    network: Optional[InfluenceNetwork] = None,
) -> Tuple[float, List[str]]:
    """
    Estimate capital flow intensity between two institutions.

    Sources:
    - Direct equity holdings (equity_overlap already counted — here focus on flow)
    - Lending relationships
    - AUM management mandates
    - Influence network edges with EQUITY_STAKE / LENDING_RELATIONSHIP types
    """
    evidence: List[str] = []
    score = 0.0

    # If we have a network, check for directed edges
    if network:
        a_id = a.id
        b_id = b.id
        relevant_types = {
            InfluenceType.EQUITY_STAKE,
            InfluenceType.LENDING_RELATIONSHIP,
            InfluenceType.FINANCIAL_CONTROL,
        }
        edges_ab = [
            e for e in network.edges
            if e.source_id == a_id and e.target_id == b_id and e.influence_type in relevant_types
        ]
        edges_ba = [
            e for e in network.edges
            if e.source_id == b_id and e.target_id == a_id and e.influence_type in relevant_types
        ]
        for e in edges_ab + edges_ba:
            score += e.weight * 40
            evidence.append(f"Network edge ({e.source_id} → {e.target_id}): {e.influence_type.value} w={e.weight:.2f}")

    # AUM heuristic — both very large institutions likely have capital relationships
    total_aum = (a.aum_usd or 0) + (b.aum_usd or 0)
    if total_aum > 5_000_000_000_000:  # > $5T combined
        score += 20
        evidence.append(f"Combined AUM > $5T implies systemic capital flow dependency")

    if not evidence:
        score = 15
        evidence.append("Baseline: large institutional capital flows assumed")

    return min(round(score, 1), 100.0), evidence


def _narrative_alignment_score(
    a: InstitutionProfile,
    b: InstitutionProfile,
) -> Tuple[float, List[str]]:
    """
    Estimate narrative alignment based on:
    - Shared think tank / policy institute funding
    - Similar political affiliation lean
    - Cross-media ownership (one owns media that covers the other)
    """
    evidence: List[str] = []
    score = 0.0

    a_tanks = {t.lower() for t in (a.think_tank_funding or [])}
    b_tanks = {t.lower() for t in (b.think_tank_funding or [])}

    # Shared think tank funding
    shared_tanks = a_tanks & b_tanks
    if shared_tanks:
        score += len(shared_tanks) * 12
        evidence.append(f"Shared think tank funding: {', '.join(t.capitalize() for t in list(shared_tanks)[:4])}")

    # Shared political affiliation
    if (a.political_affiliation_lean and b.political_affiliation_lean and
            a.political_affiliation_lean.lower() == b.political_affiliation_lean.lower()):
        score += 20
        evidence.append(f"Matching political lean: {a.political_affiliation_lean}")

    # Media cross-investment
    a_media = {m.lower() for m in (a.media_investments or [])}
    b_media = {m.lower() for m in (b.media_investments or [])}
    shared_media = a_media & b_media
    if shared_media:
        score += len(shared_media) * 10
        evidence.append(f"Shared media investment overlap: {len(shared_media)} outlets")

    # One holds significant equity in media that covers the other
    if a.entity_type.value in ("MEDIA_CONGLOMERATE",) or b.entity_type.value in ("MEDIA_CONGLOMERATE",):
        score += 25
        evidence.append("One party is media conglomerate — structural narrative alignment risk")

    if not evidence:
        score = 20  # baseline: major institutions have ambient messaging alignment
        evidence.append("Baseline: large institutions share ambient market/financial orthodoxy narratives")

    return min(round(score, 1), 100.0), evidence


def _political_donations_score(
    a: InstitutionProfile,
    b: InstitutionProfile,
) -> Tuple[float, List[str]]:
    """
    Estimate political donation alignment.

    High score = both donate similarly (same parties, same think tanks, same amounts).
    """
    evidence: List[str] = []
    score = 0.0

    a_lobby = a.annual_lobbying_usd or 0
    b_lobby = b.annual_lobbying_usd or 0
    a_pac = a.pac_contributions_usd or 0
    b_pac = b.pac_contributions_usd or 0

    # Joint lobbying power (absolute + relative)
    joint_lobby = a_lobby + b_lobby
    if joint_lobby > 10_000_000:  # > $10M combined
        score += 40
        evidence.append(f"Joint lobbying power: ${joint_lobby / 1e6:.1f}M")
    elif joint_lobby > 1_000_000:
        score += 20

    joint_pac = a_pac + b_pac
    if joint_pac > 5_000_000:
        score += 20
        evidence.append(f"Joint PAC contributions: ${joint_pac / 1e6:.1f}M")

    # Shared think tank funding as proxy for shared political agenda
    shared_tanks = (
        set(t.lower() for t in (a.think_tank_funding or []))
        & set(t.lower() for t in (b.think_tank_funding or []))
    )
    if shared_tanks:
        score += min(len(shared_tanks) * 8, 30)
        evidence.append(f"Shared policy institute funding: {len(shared_tanks)} organizations")

    if not evidence:
        score = 15
        evidence.append("Baseline: major financial institutions have overlapping donor networks")

    return min(round(score, 1), 100.0), evidence


# ─────────────────────────────────────────────────────────
# BCI Engine
# ─────────────────────────────────────────────────────────

@dataclass
class BCIReport:
    """Full BCI analysis report between two institutions."""
    entity_a: str
    entity_b: str
    score: BCIScore
    summary_text: str
    recommendations: List[str] = field(default_factory=list)
    flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "entity_a": self.entity_a,
            "entity_b": self.entity_b,
            "bci": self.score.bci,
            "interpretation": self.score.interpretation.value,
            "highest_component": self.score.highest_component.name,
            "summary": self.summary_text,
            "recommendations": self.recommendations,
            "flags": self.flags,
        }


class BCIEngine:
    """
    Bank Cohesion Index Engine.

    Computes BCI between pairs of institutions using the WFLS-007 formula:
        BCI = (EquityOverlap + BoardInterlocks + CapitalFlows +
               NarrativeAlignment + PoliticalDonations) / 5

    Supports:
    - Pairwise scoring
    - Cluster scoring (all pairs in a set)
    - Ranking by BCI
    - Pre-computed score lookup via WFLSRegistry
    """

    def __init__(
        self,
        registry: WFLSRegistry,
        primary_network_id: Optional[str] = None,
    ) -> None:
        self.registry = registry
        # Optionally prime the engine with a specific influence network for edge data
        self._network: Optional[InfluenceNetwork] = (
            registry.networks.get(primary_network_id)
            if primary_network_id else None
        )

    # ── Core pair scoring ──────────────────────────────

    def score(
        self,
        entity_a_id: str,
        entity_b_id: str,
        year: int = 2024,
    ) -> BCIScore:
        """
        Compute BCIScore for a pair of institutions.

        Looks up the registry for InstitutionProfile data.
        Falls back to pre-computed scores if raw data is missing.

        Args:
            entity_a_id: Registry ID for institution A.
            entity_b_id: Registry ID for institution B.
            year: Reference year for the computation.

        Returns:
            BCIScore with all 5 components computed.
        """
        # Check pre-computed scores first
        existing = self.registry.get_bci_for_pair(entity_a_id, entity_b_id)
        if existing:
            return existing

        a = self.registry.institutions.get(entity_a_id)
        b = self.registry.institutions.get(entity_b_id)

        if a is None or b is None:
            missing = entity_a_id if a is None else entity_b_id
            raise ValueError(
                f"InstitutionProfile not found for '{missing}'. "
                "Ensure it is loaded in registry.institutions."
            )

        eq_score, eq_ev = _equity_overlap_score(a, b)
        bi_score, bi_ev = _board_interlock_score(a, b)
        cf_score, cf_ev = _capital_flows_score(a, b, self._network)
        na_score, na_ev = _narrative_alignment_score(a, b)
        pd_score, pd_ev = _political_donations_score(a, b)

        result = BCIScore(
            entity_a=entity_a_id,
            entity_b=entity_b_id,
            equity_overlap=BCIComponent("EquityOverlap", eq_score, evidence=eq_ev),
            board_interlocks=BCIComponent("BoardInterlocks", bi_score, evidence=bi_ev),
            capital_flows=BCIComponent("CapitalFlows", cf_score, evidence=cf_ev),
            narrative_alignment=BCIComponent("NarrativeAlignment", na_score, evidence=na_ev),
            political_donations=BCIComponent("PoliticalDonations", pd_score, evidence=pd_ev),
            computed_year=year,
        )

        return result

    def full_report(
        self,
        entity_a_id: str,
        entity_b_id: str,
        year: int = 2024,
    ) -> BCIReport:
        """Compute BCI + produce narrative report with recommendations."""
        bci_score = self.score(entity_a_id, entity_b_id, year)
        bci = bci_score.bci
        interp = bci_score.interpretation
        highest_name = bci_score.highest_component  # str

        # look up the raw score for the highest component
        _comp_map = {
            "EquityOverlap":      bci_score.equity_overlap,
            "BoardInterlocks":    bci_score.board_interlocks,
            "CapitalFlows":       bci_score.capital_flows,
            "NarrativeAlignment": bci_score.narrative_alignment,
            "PoliticalDonations": bci_score.political_donations,
        }
        highest_comp = _comp_map.get(highest_name, bci_score.equity_overlap)

        a = self.registry.institutions.get(entity_a_id, None)
        b = self.registry.institutions.get(entity_b_id, None)
        name_a = a.name if a else entity_a_id
        name_b = b.name if b else entity_b_id

        summary = (
            f"{name_a} and {name_b} have a BCI of {bci:.1f} ({interp.value}). "
            f"The dominant cohesion driver is {highest_name} ({highest_comp.raw_score:.0f}/100)."
        )

        flags: List[str] = []
        recommendations: List[str] = []

        if bci >= 81:
            flags.append("SYSTEMIC_UNITY: These institutions function as a coordinated financial bloc.")
            recommendations.append(
                "Antitrust review warranted — common ownership at this level reduces market competition."
            )
            recommendations.append(
                "Regulatory disclosure: Both entities should file conflict-of-interest disclosures."
            )
        elif bci >= 51:
            flags.append("HIGH_COHESION: Significant structural alignment across multiple domains.")
            recommendations.append("Monitor for coordinated governance outcomes (proxy voting).")
        elif bci >= 21:
            flags.append("MODERATE_COHESION: Partial alignment — monitor specific drivers.")
        else:
            flags.append("LOW_COHESION: Entities appear structurally independent.")
            recommendations.append("No immediate concerns; continue standard monitoring.")

        if bci_score.board_interlocks.raw_score >= 70:
            flags.append("HIGH_BOARD_INTERLOCK: Shared board members may create fiduciary conflicts.")
            recommendations.append("Board independence review recommended.")

        if bci_score.narrative_alignment.raw_score >= 70:
            flags.append("MEDIA_CAPTURE_RISK: Shared media ownership creates narrative alignment risk.")

        return BCIReport(
            entity_a=entity_a_id,
            entity_b=entity_b_id,
            score=bci_score,
            summary_text=summary,
            recommendations=recommendations,
            flags=flags,
        )

    # ── Cluster scoring ────────────────────────────────

    def score_cluster(
        self,
        entity_ids: List[str],
        year: int = 2024,
    ) -> List[BCIScore]:
        """
        Score all pairs in a cluster.

        Args:
            entity_ids: List of institution IDs.
            year: Reference year.

        Returns:
            List of BCIScore for every unique pair.
        """
        results: List[BCIScore] = []
        ids = list(entity_ids)
        for i, a_id in enumerate(ids):
            for b_id in ids[i + 1:]:
                try:
                    results.append(self.score(a_id, b_id, year))
                except ValueError:
                    pass  # skip pairs where data is missing
        return results

    def mean_cluster_bci(self, entity_ids: List[str], year: int = 2024) -> float:
        """
        Compute mean BCI across all pairs in a cluster.
        Useful for assessing cohesion of an institution group as a whole.
        """
        scores = self.score_cluster(entity_ids, year)
        if not scores:
            return 0.0
        return round(sum(s.bci for s in scores) / len(scores), 2)

    # ── Ranking ────────────────────────────────────────

    def rank_by_bci(
        self,
        entity_ids: List[str],
        year: int = 2024,
        top_n: Optional[int] = None,
    ) -> List[Tuple[str, str, float]]:
        """
        Rank all institution pairs by BCI (descending).

        Returns:
            List of (entity_a_id, entity_b_id, bci) tuples, sorted highest first.
        """
        scores = self.score_cluster(entity_ids, year)
        ranked = sorted(scores, key=lambda s: s.bci, reverse=True)
        result = [(s.entity_a, s.entity_b, s.bci) for s in ranked]
        if top_n:
            result = result[:top_n]
        return result

    # ── Historical BCI (pre-indexed) ──────────────────

    def top_bci_pairs(self, n: int = 10) -> List[BCIScore]:
        """Return top-N pre-computed BCI scores from registry."""
        return self.registry.get_top_bci_scores(n)

    # ── Interpretation helpers ─────────────────────────

    @staticmethod
    def interpret(raw_bci: float) -> BCIInterpretation:
        if raw_bci <= 20:
            return BCIInterpretation.LOW_COHESION
        elif raw_bci <= 50:
            return BCIInterpretation.MODERATE
        elif raw_bci <= 80:
            return BCIInterpretation.HIGH_COHESION
        return BCIInterpretation.SYSTEMIC_UNITY

    @staticmethod
    def component_summary(score: BCIScore) -> Dict[str, float]:
        """Return dict of component name → weighted score."""
        return {
            "EquityOverlap": score.equity_overlap.weighted_score,
            "BoardInterlocks": score.board_interlocks.weighted_score,
            "CapitalFlows": score.capital_flows.weighted_score,
            "NarrativeAlignment": score.narrative_alignment.weighted_score,
            "PoliticalDonations": score.political_donations.weighted_score,
            "BCI_TOTAL": score.bci,
        }
