"""dcds/agents/beneficiary_agent.py — BeneficiaryAgent: identifies and scores BGI."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from ..models import DCDSRegistry, BGILevel, BenefitChannel
from ..scoring_engine import BGIEngine


@dataclass
class BGIReport:
    event_id: str
    entity_name: str
    bgi_score: float
    bgi_level: BGILevel
    primary_channel: BenefitChannel
    gain_note: str


class BeneficiaryAgent:
    KEY = "beneficiary"
    DESCRIPTION = "Identifies primary beneficiaries and computes Beneficiary Gain Index (BGI)."

    def __init__(self, registry: DCDSRegistry) -> None:
        self._engine = BGIEngine(registry)
        self._reg = registry
        self._reports: Dict[str, BGIReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "formula": "BGI = (AssetGain + PolicyAdvantage + MarketPosition + CapitalFlows + NarrativeInfluence) / 5",
            "output": "BGIReport per event",
        }

    def run(self) -> Dict[str, BGIReport]:
        channel_map = {
            "asset_gain": BenefitChannel.ASSET_ACQUISITION,
            "policy_advantage": BenefitChannel.POLICY_CHANGE,
            "market_position": BenefitChannel.MARKET_CONSOLIDATION,
            "capital_flows": BenefitChannel.DEBT_EXPANSION,
            "narrative_influence": BenefitChannel.NARRATIVE_CONTROL,
        }
        for event_id in self._reg.bgi_records:
            r = self._engine.compute_bgi(event_id)
            components = {
                "asset_gain": r.asset_gain,
                "policy_advantage": r.policy_advantage,
                "market_position": r.market_position,
                "capital_flows": r.capital_flows,
                "narrative_influence": r.narrative_influence,
            }
            top_key = max(components, key=lambda k: components[k])
            primary_channel = channel_map[top_key]
            self._reports[event_id] = BGIReport(
                event_id=event_id,
                entity_name=r.entity_name,
                bgi_score=r.bgi_score,
                bgi_level=r.bgi_level,
                primary_channel=primary_channel,
                gain_note=f"{r.entity_name} — primary gain via {primary_channel.value} ({components[top_key]:.1f})",
            )
        return self._reports
