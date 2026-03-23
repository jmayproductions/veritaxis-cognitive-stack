"""
InfluenceCorrelationAgent (WFLS-008 / Agent 3)
================================================
Correlates influence across finance, media, and political domains.

Maps multi-domain control patterns where the same entity exerts
influence simultaneously through:
  - Capital flows (finance domain)
  - Media ownership (narrative domain)
  - Political donations and lobbying (policy domain)

Primary task:
  Given an institution, score its cross-domain reach and identify
  structural conflicts where a single entity controls all three levers.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..models import (
    EntityType,
    InfluenceEdge,
    InfluenceNetwork,
    InfluenceType,
    InstitutionProfile,
    WFLSRegistry,
)


@dataclass
class DomainScore:
    """Score for a single influence domain."""
    domain: str              # 'finance' | 'media' | 'politics'
    raw_score: float         # 0–100
    evidence: List[str] = field(default_factory=list)

    @property
    def label(self) -> str:
        if self.raw_score >= 70:
            return "DOMINANT"
        elif self.raw_score >= 40:
            return "SIGNIFICANT"
        elif self.raw_score >= 15:
            return "MODERATE"
        return "MARGINAL"


@dataclass
class CrossDomainInfluenceResult:
    institution_id: str
    finance_score: DomainScore
    media_score: DomainScore
    politics_score: DomainScore
    multi_domain_index: float       # 0–1: product of 3 normalized scores
    structural_risk_flag: bool      # True if all 3 domains are SIGNIFICANT or higher
    narrative: str

    @property
    def domain_summary(self) -> Dict[str, str]:
        return {
            "finance": self.finance_score.label,
            "media": self.media_score.label,
            "politics": self.politics_score.label,
        }


class InfluenceCorrelationAgent:
    """
    Cross-domain influence scoring for WFLS-008.

    Computes how much of an institution's power comes from
    finance vs. media vs. politics, and flags entities that
    dominate all three simultaneously.

    Usage:
        agent = InfluenceCorrelationAgent(registry)
        result = agent.analyze("blackrock")
    """

    name = "InfluenceCorrelationAgent"
    description = (
        "Scores cross-domain influence (finance × media × politics) for WFLS institutions. "
        "Flags entities controlling multiple societal levers simultaneously."
    )
    data_sources = [
        "WFLSRegistry.institutions",
        "WFLSRegistry.networks (influence edges)",
    ]

    def __init__(self, registry: WFLSRegistry) -> None:
        self.registry = registry

    # ── Public API ─────────────────────────────────────

    def analyze(self, institution_id: str) -> CrossDomainInfluenceResult:
        """
        Full cross-domain influence analysis for one institution.

        Args:
            institution_id: ID of the institution to analyze.

        Returns:
            CrossDomainInfluenceResult with 3 domain scores + multi-domain index.
        """
        inst = self.registry.institutions.get(institution_id)
        if inst is None:
            raise ValueError(f"Institution '{institution_id}' not found in registry.")

        finance_score = self._score_finance_domain(inst)
        media_score = self._score_media_domain(inst)
        politics_score = self._score_politics_domain(inst)

        mdi = self._multi_domain_index(finance_score, media_score, politics_score)
        structural_risk = (
            finance_score.label in ("DOMINANT", "SIGNIFICANT") and
            media_score.label in ("DOMINANT", "SIGNIFICANT") and
            politics_score.label in ("DOMINANT", "SIGNIFICANT")
        )

        narrative = self._build_narrative(inst, finance_score, media_score, politics_score, mdi)

        return CrossDomainInfluenceResult(
            institution_id=institution_id,
            finance_score=finance_score,
            media_score=media_score,
            politics_score=politics_score,
            multi_domain_index=mdi,
            structural_risk_flag=structural_risk,
            narrative=narrative,
        )

    def rank_by_multi_domain(
        self,
        institution_ids: Optional[List[str]] = None,
    ) -> List[Tuple[str, float]]:
        """
        Rank institutions by multi-domain influence index.
        Returns [(institution_id, mdi)] sorted descending.
        """
        ids = institution_ids or list(self.registry.institutions.keys())
        results: List[Tuple[str, float]] = []
        for iid in ids:
            try:
                r = self.analyze(iid)
                results.append((iid, r.multi_domain_index))
            except ValueError:
                continue
        return sorted(results, key=lambda x: x[1], reverse=True)

    def find_structural_risks(
        self,
        institution_ids: Optional[List[str]] = None,
    ) -> List[CrossDomainInfluenceResult]:
        """Return all institutions with structural_risk_flag == True."""
        ids = institution_ids or list(self.registry.institutions.keys())
        risks = []
        for iid in ids:
            try:
                r = self.analyze(iid)
                if r.structural_risk_flag:
                    risks.append(r)
            except ValueError:
                continue
        return risks

    # ── Veritaxis hook ─────────────────────────────────

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "wfls_influence_correlation",
            "name": self.name,
            "description": self.description,
            "capabilities": [
                "cross_domain_scoring", "structural_risk_detection",
                "multi_domain_ranking"
            ],
            "output_types": ["CrossDomainInfluenceResult"],
            "layer": "layer_2_intelligence.western_finance_lineage",
        }

    # ── Domain scorers ─────────────────────────────────

    def _score_finance_domain(self, inst: InstitutionProfile) -> DomainScore:
        score = 0.0
        evidence: List[str] = []

        # AUM is the primary metric
        if inst.aum_usd:
            if inst.aum_usd >= 5_000_000_000_000:
                score += 50
                evidence.append(f"AUM ${inst.aum_usd / 1e12:.1f}T — systemic scale")
            elif inst.aum_usd >= 1_000_000_000_000:
                score += 30
                evidence.append(f"AUM ${inst.aum_usd / 1e9:.0f}B")

        # Cross-shareholding (own other financial institutions)
        financial_holdings = [
            h for h in (inst.significant_holdings or [])
            if any(kw in h[0].lower() for kw in
                   ["bank", "jpmorgan", "goldman", "citi", "morgan", "wells", "bofa", "capital"])
        ]
        if financial_holdings:
            score += min(len(financial_holdings) * 8, 30)
            evidence.append(f"Holdings in {len(financial_holdings)} financial institutions")

        # Revolving door with regulators (financial influence)
        if inst.revolving_door_exits:
            score += min(len(inst.revolving_door_exits) * 5, 20)
            evidence.append(f"{len(inst.revolving_door_exits)} revolving door exits from regulators")

        return DomainScore("finance", min(score, 100), evidence)

    def _score_media_domain(self, inst: InstitutionProfile) -> DomainScore:
        score = 0.0
        evidence: List[str] = []

        # Direct media ownership
        if inst.entity_type == EntityType.MEDIA_CONGLOMERATE:
            score += 60
            evidence.append("Primary identity is media conglomerate")

        # Media investments (holdings in media companies)
        media_holdings = [
            h for h in (inst.significant_holdings or [])
            if any(kw in h[0].lower() for kw in
                   ["media", "disney", "comcast", "news", "fox", "abc", "nbc",
                    "cbs", "viacom", "time warner", "alphabet", "meta", "youtube"])
        ]
        if media_holdings:
            score += min(len(media_holdings) * 10, 40)
            evidence.append(f"Holdings in {len(media_holdings)} media/tech companies")

        if inst.media_investments:
            score += min(len(inst.media_investments) * 8, 20)
            evidence.append(f"Direct media investments: {len(inst.media_investments)}")

        if not evidence:
            score = 5
            evidence.append("No direct media presence identified")

        return DomainScore("media", min(score, 100), evidence)

    def _score_politics_domain(self, inst: InstitutionProfile) -> DomainScore:
        score = 0.0
        evidence: List[str] = []

        # Lobbying
        if inst.annual_lobbying_usd:
            if inst.annual_lobbying_usd >= 50_000_000:
                score += 40
                evidence.append(f"Annual lobbying: ${inst.annual_lobbying_usd / 1e6:.0f}M")
            elif inst.annual_lobbying_usd >= 5_000_000:
                score += 25
                evidence.append(f"Annual lobbying: ${inst.annual_lobbying_usd / 1e6:.1f}M")
            elif inst.annual_lobbying_usd >= 1_000_000:
                score += 15

        # PAC contributions
        if inst.pac_contributions_usd:
            if inst.pac_contributions_usd >= 10_000_000:
                score += 30
                evidence.append(f"PAC contributions: ${inst.pac_contributions_usd / 1e6:.0f}M")
            elif inst.pac_contributions_usd >= 1_000_000:
                score += 15

        # Think tank funding (policy capture)
        if inst.think_tank_funding:
            score += min(len(inst.think_tank_funding) * 5, 20)
            evidence.append(f"Funds {len(inst.think_tank_funding)} policy institutes")

        # Government roles on board
        gov_roles = sum(
            len(m.government_roles) for m in (inst.board_members or [])
        )
        if gov_roles:
            score += min(gov_roles * 5, 15)
            evidence.append(f"Board members with {gov_roles} total government roles")

        if not evidence:
            score = 10
            evidence.append("Baseline political presence assumed for major institution")

        return DomainScore("politics", min(score, 100), evidence)

    @staticmethod
    def _multi_domain_index(
        finance: DomainScore,
        media: DomainScore,
        politics: DomainScore,
    ) -> float:
        """
        Geometric mean of normalized domain scores.
        Penalizes imbalanced influence (strong in 1 domain but weak in others).
        """
        f = finance.raw_score / 100
        m = media.raw_score / 100
        p = politics.raw_score / 100
        # Geometric mean preserves all-domain balance requirement
        import math
        if f > 0 and m > 0 and p > 0:
            return round((f * m * p) ** (1 / 3), 4)
        return round((f + m + p) / 3 * 0.5, 4)  # penalty if any domain is 0

    @staticmethod
    def _build_narrative(
        inst: InstitutionProfile,
        finance: DomainScore,
        media: DomainScore,
        politics: DomainScore,
        mdi: float,
    ) -> str:
        parts = [
            f"{inst.name} cross-domain influence:",
            f"Finance [{finance.label}: {finance.raw_score:.0f}/100]",
            f"Media [{media.label}: {media.raw_score:.0f}/100]",
            f"Politics [{politics.label}: {politics.raw_score:.0f}/100]",
            f"Multi-domain index: {mdi:.3f}",
        ]
        if all(d.label in ("DOMINANT", "SIGNIFICANT") for d in [finance, media, politics]):
            parts.append("⚠️ STRUCTURAL RISK: Controls finance, media, and political levers simultaneously.")
        return " | ".join(parts)
