"""
DonorFlowAgent (WFLS-008 / Agent 5)
=====================================
Tracks political donation and lobbying flows from financial institutions.

Maps how capital moves from financial institutions into:
  - Direct lobbying of Congress/regulators (FARA, LDA filings)
  - PAC/Super-PAC campaign contributions (FEC filings)
  - Think tank funding (indirect policy capture)
  - Revolving door personnel flows (regulatory capture)

Primary task:
  Compute "Political Capital Deployment" score — how effectively
  an institution converts financial capital into political influence.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..models import InstitutionProfile, WFLSRegistry


# Regulatory topics where financial sector lobbying is most active
FINANCIAL_LOBBYING_BATTLEGROUNDS = {
    "Banking regulation": ["Dodd-Frank", "Basel III/IV", "stress testing", "capital requirements"],
    "Tax policy": ["capital gains", "carried interest", "corporate tax rate", "estate tax"],
    "Trade": ["TPP", "NAFTA/USMCA", "sanctions", "CFIUS"],
    "Monetary policy": ["CBDC", "interest rates", "Fed mandate"],
    "Securities regulation": ["SEC enforcement", "short selling", "derivatives", "crypto"],
    "Antitrust": ["common ownership", "merger review", "BigTech"],
}


@dataclass
class DonorFlowResult:
    institution_id: str
    annual_lobbying_usd: float
    pac_contributions_usd: float
    think_tank_spend_estimate_usd: float   # rough estimate
    revolving_door_count: int
    political_capital_score: float         # 0–100
    key_policy_targets: List[str]          # regulatory battlegrounds
    dark_money_flag: bool                  # True if uses 501(c)(4) vehicles
    narrative: str

    @property
    def total_direct_spend(self) -> float:
        return self.annual_lobbying_usd + self.pac_contributions_usd

    @property
    def leverage_ratio(self) -> float:
        """Political spend as fraction of AUM — measures deployment efficiency."""
        return 0.0  # populated externally if AUM known


class DonorFlowAgent:
    """
    Political donation and lobbying flow tracker for WFLS institutions.

    Usage:
        agent = DonorFlowAgent(registry)
        result = agent.analyze("goldman_sachs")
        ranked = agent.rank_by_political_capital(["blackrock", "goldman_sachs", "jpmorgan_chase"])
    """

    name = "DonorFlowAgent"
    description = (
        "Tracks political donation and lobbying flows from WFLS financial institutions. "
        "Scores 'political capital deployment' and maps regulatory capture pathways."
    )
    data_sources = [
        "WFLSRegistry.institutions (annual_lobbying_usd, pac_contributions_usd, "
        "think_tank_funding, revolving_door_exits)",
        "OpenSecrets.org",
        "FEC campaign finance database",
        "FARA / LDA lobbying disclosures",
    ]

    def __init__(self, registry: WFLSRegistry) -> None:
        self.registry = registry

    # ── Public API ─────────────────────────────────────

    def analyze(self, institution_id: str) -> DonorFlowResult:
        """
        Full political capital analysis for one institution.
        """
        inst = self.registry.institutions.get(institution_id)
        if inst is None:
            raise ValueError(f"Institution '{institution_id}' not found.")

        lobbying = inst.annual_lobbying_usd or 0.0
        pac = inst.pac_contributions_usd or 0.0
        think_tank_est = self._estimate_think_tank_spend(inst)
        revolving_count = len(inst.revolving_door_exits or [])

        score = self._compute_political_capital_score(
            lobbying, pac, think_tank_est, revolving_count
        )

        key_targets = self._identify_policy_targets(inst)
        dark_money = self._detect_dark_money(inst)

        narrative = self._build_narrative(
            inst, score, lobbying, pac, think_tank_est, revolving_count, key_targets
        )

        return DonorFlowResult(
            institution_id=institution_id,
            annual_lobbying_usd=lobbying,
            pac_contributions_usd=pac,
            think_tank_spend_estimate_usd=think_tank_est,
            revolving_door_count=revolving_count,
            political_capital_score=score,
            key_policy_targets=key_targets,
            dark_money_flag=dark_money,
            narrative=narrative,
        )

    def analyze_cluster(
        self,
        institution_ids: List[str],
    ) -> Dict[str, DonorFlowResult]:
        """Analyze all institutions; return dict keyed by institution_id."""
        results: Dict[str, DonorFlowResult] = {}
        for iid in institution_ids:
            try:
                results[iid] = self.analyze(iid)
            except ValueError:
                continue
        return results

    def rank_by_political_capital(
        self,
        institution_ids: Optional[List[str]] = None,
        top_n: Optional[int] = None,
    ) -> List[Tuple[str, float]]:
        """
        Rank institutions by political capital score.
        Returns [(institution_id, score)] sorted descending.
        """
        ids = institution_ids or list(self.registry.institutions.keys())
        ranked = []
        for iid in ids:
            try:
                r = self.analyze(iid)
                ranked.append((iid, r.political_capital_score))
            except ValueError:
                continue
        ranked = sorted(ranked, key=lambda x: x[1], reverse=True)
        return ranked[:top_n] if top_n else ranked

    def total_sector_lobbying(self) -> float:
        """Sum all lobbying spend in registry (sector-wide total)."""
        return sum(
            (inst.annual_lobbying_usd or 0)
            for inst in self.registry.institutions.values()
        )

    def total_sector_pac(self) -> float:
        """Sum all PAC contributions in registry."""
        return sum(
            (inst.pac_contributions_usd or 0)
            for inst in self.registry.institutions.values()
        )

    def sector_revolving_door_count(self) -> int:
        """Total revolving door exits across all registered institutions."""
        return sum(
            len(inst.revolving_door_exits or [])
            for inst in self.registry.institutions.values()
        )

    # ── Veritaxis hook ─────────────────────────────────

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "wfls_donor_flow",
            "name": self.name,
            "description": self.description,
            "capabilities": [
                "political_capital_scoring", "lobbying_tracking",
                "revolving_door_mapping", "dark_money_detection"
            ],
            "output_types": ["DonorFlowResult"],
            "layer": "layer_2_intelligence.western_finance_lineage",
        }

    # ── Private helpers ────────────────────────────────

    @staticmethod
    def _estimate_think_tank_spend(inst: InstitutionProfile) -> float:
        """
        Rough estimate of think tank funding based on institution scale.
        Major asset managers typically spend $1–5M per funded institute.
        """
        tanks = inst.think_tank_funding or []
        # No reliable public data; use heuristic based on institution size
        per_tank = 2_000_000  # $2M/tank conservative estimate
        if inst.aum_usd and inst.aum_usd > 1_000_000_000_000:
            per_tank = 5_000_000
        return len(tanks) * per_tank

    @staticmethod
    def _compute_political_capital_score(
        lobbying: float,
        pac: float,
        think_tank: float,
        revolving: int,
    ) -> float:
        score = 0.0

        # Lobbying (max 35 pts)
        if lobbying >= 100_000_000:
            score += 35
        elif lobbying >= 50_000_000:
            score += 28
        elif lobbying >= 10_000_000:
            score += 20
        elif lobbying >= 1_000_000:
            score += 10
        elif lobbying > 0:
            score += 5

        # PAC (max 25 pts)
        if pac >= 20_000_000:
            score += 25
        elif pac >= 5_000_000:
            score += 18
        elif pac >= 1_000_000:
            score += 12
        elif pac > 0:
            score += 5

        # Think tank funding (max 25 pts)
        if think_tank >= 25_000_000:
            score += 25
        elif think_tank >= 10_000_000:
            score += 18
        elif think_tank >= 2_000_000:
            score += 12

        # Revolving door (max 15 pts)
        score += min(revolving * 3, 15)

        return min(round(score, 1), 100.0)

    @staticmethod
    def _identify_policy_targets(inst: InstitutionProfile) -> List[str]:
        """Infer regulatory battlegrounds based on institution type and holdings."""
        targets: List[str] = []
        entity_type_val = inst.entity_type.value

        if entity_type_val in ("INVESTMENT_BANK", "CENTRAL_BANK", "ASSET_MANAGER"):
            targets.append("Banking regulation")
            targets.append("Securities regulation")

        if entity_type_val == "ASSET_MANAGER":
            targets.append("Antitrust")  # common ownership concerns

        if inst.annual_lobbying_usd and inst.annual_lobbying_usd > 1_000_000:
            targets.append("Tax policy")

        if entity_type_val in ("INVESTMENT_BANK", "ASSET_MANAGER"):
            targets.append("Tax policy")

        return list(dict.fromkeys(targets))  # dedupe, preserve order

    @staticmethod
    def _detect_dark_money(inst: InstitutionProfile) -> bool:
        """
        Heuristic: major financial institutions almost certainly use
        501(c)(4) vehicles for dark money.  Flag if large enough.
        """
        return (
            (inst.annual_lobbying_usd or 0) > 1_000_000 or
            (inst.pac_contributions_usd or 0) > 500_000
        )

    @staticmethod
    def _build_narrative(
        inst: InstitutionProfile,
        score: float,
        lobbying: float,
        pac: float,
        think_tank: float,
        revolving: int,
        targets: List[str],
    ) -> str:
        label = (
            "Maximum political capital deployment"
            if score >= 80 else "High political capital"
            if score >= 60 else "Moderate political capital"
            if score >= 35 else "Limited political capital"
        )
        total = lobbying + pac + think_tank
        return (
            f"{inst.name}: Political Capital Score {score:.0f}/100 — {label}. "
            f"Est. total political spend: ${total / 1e6:.1f}M/yr "
            f"(Lobbying ${lobbying / 1e6:.1f}M | PAC ${pac / 1e6:.1f}M | "
            f"Think tanks ${think_tank / 1e6:.1f}M). "
            f"Revolving door exits: {revolving}. "
            f"Key policy targets: {', '.join(targets) or 'unknown'}."
        )
