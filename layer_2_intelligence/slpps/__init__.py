"""
SLPPS v1.0 — Strategic Leverage & Pressure Point System
=========================================================
Identifies and ranks the smallest inputs that create the largest
system-wide impact across networks (TPINS), cascades (GECSP),
trajectories (CDES), and scenarios (MRSS).

Version: 1.0.0
"""

from .models import (
    PerturbationType,
    LeverageTarget,
    LeverageScenario,
    LeverageResult,
)

from .engine import LeverageEngine

from .agents import (
    CandidateAgent,
    ScenarioAgent,
    SimulationAgent,
    ImpactAgent,
    ScoringAgent,
    RankingAgent,
    InsightAgent,
)

__version__ = "1.0.0"

__all__ = [
    # Models
    "PerturbationType",
    "LeverageTarget",
    "LeverageScenario",
    "LeverageResult",
    # Engine
    "LeverageEngine",
    # Agents
    "CandidateAgent",
    "ScenarioAgent",
    "SimulationAgent",
    "ImpactAgent",
    "ScoringAgent",
    "RankingAgent",
    "InsightAgent",
]
