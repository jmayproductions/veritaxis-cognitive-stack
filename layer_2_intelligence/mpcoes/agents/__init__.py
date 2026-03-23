"""mpcoes/agents/__init__.py — MPCOES agent swarm exports."""
from .consolidation_agent import ConsolidationAgent
from .institution_agent import InstitutionAgent
from .narrative_lock_agent import NarrativeLockAgent
from .window_agent import WindowAgent
from .meta_score_agent import MetaScoreAgent

__all__ = [
    "ConsolidationAgent",
    "InstitutionAgent",
    "NarrativeLockAgent",
    "WindowAgent",
    "MetaScoreAgent",
]
