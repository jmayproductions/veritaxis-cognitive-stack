"""ipmsis/agents/__init__.py — Agent registry and runner."""
from __future__ import annotations

from typing import Dict

from ..models import IPMSISRegistry
from .independent_tracker_agent import IndependentTrackerAgent
from .mainstream_tracker_agent import MainstreamTrackerAgent
from .divergence_agent import DivergenceAgent
from .osint_agent import OSINTAgent
from .incentive_agent import IncentiveAgent
from .balance_agent import BalanceAgent

__all__ = [
    "IndependentTrackerAgent",
    "MainstreamTrackerAgent",
    "DivergenceAgent",
    "OSINTAgent",
    "IncentiveAgent",
    "BalanceAgent",
    "build_agents",
    "run_all_agents",
]


def build_agents(registry: IPMSISRegistry) -> Dict:
    return {
        IndependentTrackerAgent.KEY: IndependentTrackerAgent(registry),
        MainstreamTrackerAgent.KEY:  MainstreamTrackerAgent(registry),
        DivergenceAgent.KEY:         DivergenceAgent(registry),
        OSINTAgent.KEY:              OSINTAgent(registry),
        IncentiveAgent.KEY:          IncentiveAgent(registry),
        BalanceAgent.KEY:            BalanceAgent(registry),
    }


def run_all_agents(registry: IPMSISRegistry) -> Dict:
    agents = build_agents(registry)
    return {key: agent.run() for key, agent in agents.items()}
