"""CDES agents package — builds and runs the 7-agent civilizational dynamics swarm."""
from __future__ import annotations
from typing import Any, Dict, List

from .state_agent               import StateAgent
from .trajectory_agent          import TrajectoryAgent
from .instability_agent         import InstabilityAgent
from .feedback_agent            import FeedbackAgent
from .culture_agent             import CultureAgent
from .narrative_evolution_agent import NarrativeEvolutionAgent
from .forecast_agent            import ForecastAgent


def build_agents(engine) -> Dict[str, Any]:
    return {
        "state":              StateAgent(engine),
        "trajectory":         TrajectoryAgent(engine),
        "instability":        InstabilityAgent(engine),
        "feedback":           FeedbackAgent(engine),
        "culture":            CultureAgent(engine),
        "narrative_evolution": NarrativeEvolutionAgent(engine),
        "forecast":           ForecastAgent(engine),
    }


def run_all_agents(engine) -> List[Dict[str, Any]]:
    results = []
    for name, agent in build_agents(engine).items():
        result = agent.run()
        result["agent"] = name
        results.append(result)
    return results
