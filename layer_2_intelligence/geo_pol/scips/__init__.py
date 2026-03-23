"""
SCIPS — Self-Learning Country Intelligence Profiling System
===========================================================

A living geopolitical brain built on top of the geo_pol nations registry.

Public API
----------
::

    from layer_2_intelligence.geo_pol.scips import SCIPSEngine, DynamicIntelligenceObject
    from layer_2_intelligence.geo_pol.scips import DataSignal
    from layer_2_intelligence.geo_pol.scips import compute_css, compute_pci, compute_irs, compute_ifs, compute_sis

    engine = SCIPSEngine()
    dio    = engine.build_dio("china")
    print(dio.summary())

    report = engine.compare_nations(["united_states", "china", "russia"])
    print(report)

Module structure
----------------
  layers.py       — 10 intelligence layer dataclasses
  algorithms.py   — 5 pure scoring functions (CSS, PCI, IRS, IFS, SIS)
  dio.py          — DynamicIntelligenceObject (the living country profile)
  agents.py       — 11-agent analysis stack + abstract base
  learning_loop.py— 5-phase learning cycle (Ingest→Validate→Update→Compare→Evolve)
  engine.py       — SCIPSEngine (single entry point for all SCIPS operations)
"""

from .engine import SCIPSEngine, ComparisonReport
from .dio import DynamicIntelligenceObject, SCIPSScores, DIOSnapshot
from .learning_loop import (
    SCIPSLearningLoop,
    SignalBus,
    DataSignal,
    DIOUpdate,
    MRSSResult,
    GTRVSResult,
    VALID_SIGNAL_TYPES,
)
from .algorithms import (
    compute_css,
    compute_pci,
    compute_irs,
    compute_ifs,
    compute_sis,
    compute_all_scores,
)
from .agents import (
    SCIPSAgent,
    AgentResult,
    HistoryAgent,
    PoliticalAgent,
    EconomicAgent,
    CultureAgent,
    MilitaryAgent,
    MediaAgent,
    CrowdAgent,
    RelationsAgent,
    StateAgent,
    ForecastAgent,
    LearningAgent,
    build_default_stack,
    DEFAULT_AGENT_STACK,
)
from .layers import (
    OriginLayer,
    PoliticalLayer,
    EconomicLayer,
    IdeologicalLayer,
    MilitaryLayer,
    MediaLayer,
    PopulationLayer,
    ForeignRelationsLayer,
    CurrentStateLayer,
    TrajectoryLayer,
    ALL_LAYERS,
    LAYER_NAMES,
    LAYER_MAP,
)

__version__ = "1.0.0"
__all__ = [
    # Engine
    "SCIPSEngine",
    "ComparisonReport",
    # DIO
    "DynamicIntelligenceObject",
    "SCIPSScores",
    "DIOSnapshot",
    # Learning loop
    "SCIPSLearningLoop",
    "SignalBus",
    "DataSignal",
    "DIOUpdate",
    "MRSSResult",
    "GTRVSResult",
    "VALID_SIGNAL_TYPES",
    # Algorithms
    "compute_css",
    "compute_pci",
    "compute_irs",
    "compute_ifs",
    "compute_sis",
    "compute_all_scores",
    # Agents
    "SCIPSAgent",
    "AgentResult",
    "HistoryAgent",
    "PoliticalAgent",
    "EconomicAgent",
    "CultureAgent",
    "MilitaryAgent",
    "MediaAgent",
    "CrowdAgent",
    "RelationsAgent",
    "StateAgent",
    "ForecastAgent",
    "LearningAgent",
    "build_default_stack",
    "DEFAULT_AGENT_STACK",
    # Layers
    "OriginLayer",
    "PoliticalLayer",
    "EconomicLayer",
    "IdeologicalLayer",
    "MilitaryLayer",
    "MediaLayer",
    "PopulationLayer",
    "ForeignRelationsLayer",
    "CurrentStateLayer",
    "TrajectoryLayer",
    "ALL_LAYERS",
    "LAYER_NAMES",
    "LAYER_MAP",
]
