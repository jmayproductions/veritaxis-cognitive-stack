"""CISS agents package — builds and runs the 7-agent stewardship swarm."""
from __future__ import annotations
from typing import Any, Dict, List

from .health_agent       import HealthAgent
from .risk_agent         import RiskAgent
from .evidence_agent     import EvidenceAgent
from .insight_agent      import InsightAgent
from .intervention_agent import InterventionAgent
from .outcome_agent      import OutcomeAgent
from .governance_agent   import GovernanceAgent


def build_agents(engine) -> Dict[str, Any]:
    return {
        "health":       HealthAgent(engine),
        "risk":         RiskAgent(engine),
        "evidence":     EvidenceAgent(engine),
        "insight":      InsightAgent(engine),
        "intervention": InterventionAgent(engine),
        "outcome":      OutcomeAgent(engine),
        "governance":   GovernanceAgent(engine),
    }


def run_all_agents(engine) -> List[Dict[str, Any]]:
    results = []
    for name, agent in build_agents(engine).items():
        result = agent.run()
        result["agent"] = name
        results.append(result)
    return results
