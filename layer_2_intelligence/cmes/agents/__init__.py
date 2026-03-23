"""CMES agents package."""
from __future__ import annotations
from typing import Dict, List
from ..models import CMESRegistry
from .attention_agent  import AttentionAgent
from .collision_agent  import CollisionAgent
from .distraction_agent import DistractionAgent
from .saturation_agent import SaturationAgent
from .priority_agent   import PriorityAgent
from .gap_agent        import GapAgent

__all__ = [
    "AttentionAgent", "CollisionAgent", "DistractionAgent",
    "SaturationAgent", "PriorityAgent", "GapAgent",
    "build_agents", "run_all_agents",
]

_AGENT_CLASSES = [
    AttentionAgent, CollisionAgent, DistractionAgent,
    SaturationAgent, PriorityAgent, GapAgent,
]


def build_agents(registry: CMESRegistry) -> Dict:
    return {cls.KEY: cls(registry) for cls in _AGENT_CLASSES}


def run_all_agents(registry: CMESRegistry) -> List[Dict]:
    agents = build_agents(registry)
    return [agent.run() for agent in agents.values()]
