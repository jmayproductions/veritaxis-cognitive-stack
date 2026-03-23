"""
Geopolitical Simulation Framework
==================================

Complete simulation system for modeling global interactions, conflicts,
trade flows, alliances, and emergent behavior.

Core Components:
- Relational models: Trade, alliances, conflicts, dependencies
- Event system: Actions and their consequences
- World state: Managing global state transitions
- Simulation engines: Scenario, Monte Carlo, Agent-Based
"""

from .models import (
    TradeRelationship,
    AllianceRelationship,
    DiplomaticRelationship,
    ConflictRelationship,
    DependencyRelationship,
    ChokePointRelationship,
    RelationshipType,
)

from .events import (
    GeopoliticalEvent,
    EventType,
    EventConsequence,
    EventProbability,
)

from .world_state import (
    WorldState,
    StateSnapshot,
)

from .engines import (
    ScenarioSimulation,
    MonteCarloSimulation,
    SimulationResult,
)

__version__ = "1.0.0"

__all__ = [
    # Models
    "TradeRelationship",
    "AllianceRelationship",
    "DiplomaticRelationship",
    "ConflictRelationship",
    "DependencyRelationship",
    "ChokePointRelationship",
    "RelationshipType",
    # Events
    "GeopoliticalEvent",
    "EventType",
    "EventConsequence",
    "EventProbability",
    # State
    "WorldState",
    "StateSnapshot",
    # Engines
    "ScenarioSimulation",
    "MonteCarloSimulation",
    "SimulationResult",
]
