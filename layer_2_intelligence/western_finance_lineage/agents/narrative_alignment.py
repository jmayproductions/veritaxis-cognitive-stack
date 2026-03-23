"""
NarrativeAlignmentAgent (WFLS-008 / Agent 4)
==============================================
Detects alignment between media narratives and financial interests.

Maps how financial institutions' shareholdings in media companies
create structural incentives for narrative alignment without
requiring direct editorial interference.

Primary task:
  - Score narrative alignment between financial institutions and their media holdings
  - Identify think-tank → media → policy pipeline funding patterns
  - Flag media coverage gaps (topics underreported relative to financial interests)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..models import InstitutionProfile, WFLSRegistry


FINANCIAL_SECTOR_SENSITIVE_TOPICS = [
    "Glass-Steagall repeal",
    "Too-big-to-fail",
    "Central bank independence",
    "Common ownership antitrust",
    "Index fund concentration",
    "Federal Reserve private ownership",
    "BlackRock government contracts",
    "Revolving door Treasury-Goldman",
    "Carried interest tax loophole",
    "Dodd-Frank weakening 2018",
    "Panama Papers",
    "Pandora Papers",
    "1MDB scandal",
    "IMF structural adjustment programs",
]


@dataclass
class NarrativeRisk:
    """A single detected narrative alignment risk."""
    risk_type: str             # 'ownership_silence', 'think_tank_pipeline', 'media_capture'
    severity: str              # 'LOW' | 'MEDIUM' | 'HIGH'
    institution: str
    description: str
    evidence: List[str] = field(default_factory=list)


@dataclass
class NarrativeAlignmentResult:
    institution_id: str
    alignment_score: float             # 0–100 (100 = maximum alignment / capture risk)
    risks: List[NarrativeRisk]
    media_holdings_count: int
    think_tank_funding_count: int
    sensitive_topic_exposure: List[str]  # topics the institution has interest to suppress
    narrative: str

    @property
    def highest_risk(self) -> Optional[NarrativeRisk]:
        severity_order = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
        return max(self.risks, key=lambda r: severity_order.get(r.severity, 0), default=None)


class NarrativeAlignmentAgent:
    """
    Analyzes media narrative alignment for WFLS institutions.

    Scores the structural incentive that financial shareholders have
    to influence media narratives around financial sector topics.

    This is NOT about proving direct interference — it maps structural
    conditions that make narrative capture possible or likely.

    Usage:
        agent = NarrativeAlignmentAgent(registry)
        result = agent.analyze("blackrock")
    """

    name = "NarrativeAlignmentAgent"
    description = (
        "Detects structural narrative alignment between financial institutions "
        "and media holdings. Flags think tank-to-media pipelines and ownership-induced "
        "incentives to suppress financial sector scrutiny."
    )
    data_sources = [
        "WFLSRegistry.institutions (media_investments, think_tank_funding, significant_holdings)",
    ]

    def __init__(self, registry: WFLSRegistry) -> None:
        self.registry = registry

    # ── Public API ─────────────────────────────────────

    def analyze(self, institution_id: str) -> NarrativeAlignmentResult:
        """
        Full narrative alignment analysis for one institution.
        """
        inst = self.registry.institutions.get(institution_id)
        if inst is None:
            raise ValueError(f"Institution '{institution_id}' not found.")

        risks: List[NarrativeRisk] = []
        score = 0.0

        # Score 1: Media holdings (ownership-induced capture)
        mc = self._check_media_holdings(inst, risks)
        score += mc

        # Score 2: Think tank → policy pipeline
        tc = self._check_think_tank_pipeline(inst, risks)
        score += tc

        # Score 3: Common ownership of competing media (oligopoly)
        oc = self._check_oligopoly_media_ownership(inst, risks)
        score += oc

        # Score 4: Cross-domain financial interest in sensitive sectors
        sc = self._check_sensitive_sector_holdings(inst, risks)
        score += sc

        # Identify sensitive topics this institution would benefit from under-reporting
        sensitive = [
            topic for topic in FINANCIAL_SECTOR_SENSITIVE_TOPICS
            if self._is_sensitive_for(topic, inst)
        ]

        media_count = len(inst.media_investments or [])
        think_tank_count = len(inst.think_tank_funding or [])

        narrative = self._build_narrative(inst, min(score, 100), risks, sensitive)

        return NarrativeAlignmentResult(
            institution_id=institution_id,
            alignment_score=min(round(score, 1), 100.0),
            risks=risks,
            media_holdings_count=media_count,
            think_tank_funding_count=think_tank_count,
            sensitive_topic_exposure=sensitive,
            narrative=narrative,
        )

    def analyze_cluster(
        self,
        institution_ids: List[str],
    ) -> List[NarrativeAlignmentResult]:
        """Analyze all institutions in a cluster and return sorted by risk."""
        results = []
        for iid in institution_ids:
            try:
                results.append(self.analyze(iid))
            except ValueError:
                continue
        return sorted(results, key=lambda r: r.alignment_score, reverse=True)

    def highest_risk_topics(
        self,
        institution_ids: Optional[List[str]] = None,
    ) -> List[Tuple[str, int]]:
        """
        Return topics most frequently identified as sensitive across institutions.
        Returns [(topic, count)] sorted descending.
        """
        ids = institution_ids or list(self.registry.institutions.keys())
        topic_counts: Dict[str, int] = {}
        for iid in ids:
            try:
                r = self.analyze(iid)
                for t in r.sensitive_topic_exposure:
                    topic_counts[t] = topic_counts.get(t, 0) + 1
            except ValueError:
                continue
        return sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)

    # ── Veritaxis hook ─────────────────────────────────

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "wfls_narrative_alignment",
            "name": self.name,
            "description": self.description,
            "capabilities": [
                "media_capture_scoring", "think_tank_pipeline_detection",
                "sensitive_topic_mapping"
            ],
            "output_types": ["NarrativeAlignmentResult"],
            "layer": "layer_2_intelligence.western_finance_lineage",
        }

    # ── Private scorers ────────────────────────────────

    def _check_media_holdings(
        self,
        inst: InstitutionProfile,
        risks: List[NarrativeRisk],
    ) -> float:
        score = 0.0
        media_relevant_holdings = [
            h for h in (inst.significant_holdings or [])
            if any(kw in h[0].lower() for kw in
                   ["comcast", "disney", "fox", "news", "time warner",
                    "viacom", "abc", "nbc", "cbs", "alphabet", "meta",
                    "youtube", "twitter", "media"])
        ]
        if media_relevant_holdings:
            score += min(len(media_relevant_holdings) * 12, 40)
            risks.append(NarrativeRisk(
                risk_type="ownership_silence",
                severity="HIGH" if len(media_relevant_holdings) >= 3 else "MEDIUM",
                institution=inst.id,
                description=(
                    f"{inst.name} holds significant equity in {len(media_relevant_holdings)} "
                    "major media companies, creating structural incentive to avoid negative coverage."
                ),
                evidence=[f"{h[0]}: {h[1]:.1f}%" for h in media_relevant_holdings],
            ))

        if inst.media_investments:
            score += min(len(inst.media_investments) * 8, 20)

        return score

    def _check_think_tank_pipeline(
        self,
        inst: InstitutionProfile,
        risks: List[NarrativeRisk],
    ) -> float:
        score = 0.0
        tanks = inst.think_tank_funding or []
        # High-influence policy-to-media pipeline think tanks
        influential = [t for t in tanks if any(
            kw in t.lower() for kw in
            ["council on foreign", "brookings", "peterson", "american enterprise",
             "heritage", "cato", "aspen", "chatham", "rand", "trilateral"]
        )]
        if influential:
            score += min(len(influential) * 10, 30)
            risks.append(NarrativeRisk(
                risk_type="think_tank_pipeline",
                severity="HIGH" if len(influential) >= 3 else "MEDIUM",
                institution=inst.id,
                description=(
                    f"{inst.name} funds {len(influential)} high-influence think tanks that "
                    "produce academic/policy content amplified by major media."
                ),
                evidence=influential,
            ))
        return score

    def _check_oligopoly_media_ownership(
        self,
        inst: InstitutionProfile,
        risks: List[NarrativeRisk],
    ) -> float:
        """Cross-portfolio check: does this institution hold equity across COMPETING media?"""
        score = 0.0
        media_holdings = [
            h[0] for h in (inst.significant_holdings or [])
            if any(kw in h[0].lower() for kw in
                   ["comcast", "disney", "fox", "news", "alphabet", "meta"])
        ]
        # If holding 3+ competing media = oligopoly ownership = narrative homogenization risk
        if len(media_holdings) >= 3:
            score += 25
            risks.append(NarrativeRisk(
                risk_type="media_capture",
                severity="HIGH",
                institution=inst.id,
                description=(
                    f"{inst.name} holds significant stakes in {len(media_holdings)} "
                    "COMPETING media conglomerates simultaneously, creating conditions for "
                    "narrative homogenization across ostensibly independent outlets."
                ),
                evidence=media_holdings,
            ))
        return score

    def _check_sensitive_sector_holdings(
        self,
        inst: InstitutionProfile,
        risks: List[NarrativeRisk],
    ) -> float:
        """Does the institution profit from sectors that would face negative coverage?"""
        score = 0.0
        sensitive_sectors = {
            "fossil fuels": ["exxon", "chevron", "bp", "shell", "oil", "energy"],
            "defense": ["lockheed", "rtx", "northrop", "defense", "boeing"],
            "pharmaceuticals": ["pfizer", "merck", "abbvie", "pharma"],
            "surveillance tech": ["palantir", "clearview", "surveillance"],
        }
        detected: List[str] = []
        for sector, keywords in sensitive_sectors.items():
            holdings_in_sector = [
                h for h in (inst.significant_holdings or [])
                if any(kw in h[0].lower() for kw in keywords)
            ]
            if holdings_in_sector:
                detected.append(sector)
                score += 5

        if detected:
            risks.append(NarrativeRisk(
                risk_type="ownership_silence",
                severity="MEDIUM",
                institution=inst.id,
                description=(
                    f"{inst.name} holds significant equity in sensitive sectors "
                    f"({', '.join(detected)}) that frequently face critical media coverage."
                ),
                evidence=detected,
            ))

        return score

    @staticmethod
    def _is_sensitive_for(topic: str, inst: InstitutionProfile) -> bool:
        """Heuristic: would this institution benefit from under-reporting of this topic?"""
        topic_lower = topic.lower()
        if "glass-steagall" in topic_lower or "too-big-to-fail" in topic_lower:
            return inst.entity_type.value in ("INVESTMENT_BANK", "CENTRAL_BANK", "ASSET_MANAGER")
        if "index fund concentration" in topic_lower or "common ownership" in topic_lower:
            return inst.entity_type.value == "ASSET_MANAGER"
        if "revolving door treasury-goldman" in topic_lower:
            return inst.id in ("goldman_sachs", "federal_reserve")
        if "blackrock government" in topic_lower:
            return inst.id == "blackrock"
        if "federal reserve private" in topic_lower:
            return inst.entity_type.value == "CENTRAL_BANK"
        if "imf structural" in topic_lower:
            return inst.id == "imf"
        # Broad financial scandals: any major bank is sensitive
        if any(k in topic_lower for k in ["panama", "pandora", "1mdb", "carried interest"]):
            return inst.entity_type.value in ("INVESTMENT_BANK", "ASSET_MANAGER")
        return False

    @staticmethod
    def _build_narrative(
        inst: InstitutionProfile,
        score: float,
        risks: List[NarrativeRisk],
        sensitive: List[str],
    ) -> str:
        severity_label = (
            "SYSTEMIC NARRATIVE CAPTURE RISK"
            if score >= 70 else "HIGH ALIGNMENT RISK"
            if score >= 50 else "MODERATE ALIGNMENT"
            if score >= 25 else "LOW ALIGNMENT"
        )
        parts = [
            f"{inst.name}: Narrative Alignment Score {score:.0f}/100 — {severity_label}.",
            f"Risks detected: {len(risks)} ({sum(1 for r in risks if r.severity == 'HIGH')} HIGH).",
        ]
        if sensitive:
            parts.append(f"Sensitive topics for this institution: {'; '.join(sensitive[:4])}" +
                         ("..." if len(sensitive) > 4 else "."))
        return " ".join(parts)
