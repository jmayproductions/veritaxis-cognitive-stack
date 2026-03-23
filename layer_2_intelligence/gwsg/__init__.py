"""
GWSG-1.0 — Global War Simulation Grid
======================================

A geopolitical simulation OS that models conflict trigger, escalation,
alliance cascade, and outcome probability across a NetworkX world graph.

5 Simulation Engines:
    1. ConflictTriggerEngine   — TS formula
    2. EscalationEngine        — ER formula
    3. OutcomeEngine           — VS formula
    4. AllianceCascadeEngine   — Alliance pull-in logic
    5. PressurePointEngine     — DI formula

Usage:
    from layer_2_intelligence.gwsg import quick_simulate, GWSGGrid, SimulationLoop
    from layer_2_intelligence.gwsg import NodeProfile, EdgeRelationship, RelationType
"""

__version__ = "1.0.0"
__module__ = "GWSG"

# ── Enums ──────────────────────────────────────────────────────────────────
from .models import (
    ConflictStage,
    RelationType,
    MilitaryPosture,
    StabilityStatus,
    HeatLevel,
)

# ── Data Models ────────────────────────────────────────────────────────────
from .models import (
    NodeProfile,
    EdgeRelationship,
    TriggerResult,
    EscalationResult,
    OutcomeProbability,
    CascadeEvent,
    DestabilizationResult,
    ActiveConflict,
    SimulationTick,
    SimulationState,
)

# ── Simulation Engines ─────────────────────────────────────────────────────
from .engine import (
    ConflictTriggerEngine,
    EscalationEngine,
    OutcomeEngine,
    AllianceCascadeEngine,
    PressurePointEngine,
    determine_initial_stage,
    label_conflict_type,
    STAGE_ORDER,
    STAGE_TO_LEVEL,
)

# ── Grid ───────────────────────────────────────────────────────────────────
from .grid import GWSGGrid, SimulationLoop

# ── Agents ─────────────────────────────────────────────────────────────────
from .agents import (
    TriggerAnalystAgent,
    EscalationMonitorAgent,
    StrategicInsightAgent,
    GWSGOrchestrator,
)

# ── Nation Adapter ─────────────────────────────────────────────────────────
from .nation_adapter import (
    get_node,
    get_all_nodes,
    list_nations,
    get_standard_world,
    get_standard_world_edges,
    get_node_with_veritaxis,
    load_veritaxis_module,
    NATION_PROFILES as _NATION_PROFILES,  # internal  — prefer get_node()
)


# ============================================================================
# CONVENIENCE HELPERS
# ============================================================================

def quick_simulate(
    nodes: list,
    edges: list,
    n_ticks: int = 5,
) -> list:
    """
    Fast simulation setup and run.

    Args:
        nodes: List of NodeProfile objects
        edges: List of EdgeRelationship objects
        n_ticks: Number of ticks to simulate

    Returns:
        List of SimulationTick snapshots
    """
    grid = GWSGGrid()
    for node in nodes:
        grid.add_nation(node)
    for edge in edges:
        grid.add_relationship(edge)
    loop = SimulationLoop(grid)
    return loop.run(n_ticks)


def version_info() -> dict:
    """Return GWSG module version information."""
    return {
        "module": __module__,
        "version": __version__,
        "engines": 5,
        "engine_names": [
            "ConflictTriggerEngine",
            "EscalationEngine",
            "OutcomeEngine",
            "AllianceCascadeEngine",
            "PressurePointEngine",
        ],
        "classes": {
            "enums": 5,
            "models": 10,
            "engines": 5,
            "grid": 2,
            "agents": 4,
        },
    }


def print_info() -> None:
    """Print GWSG module summary to stdout."""
    info = version_info()
    print(f"\n{'=' * 60}")
    print(f"  {info['module']} v{info['version']}")
    print(f"  Global War Simulation Grid")
    print(f"{'=' * 60}")
    print(f"  Engines: {info['engines']}")
    for name in info["engine_names"]:
        print(f"    • {name}")
    print(f"  Classes: {sum(info['classes'].values())} total")
    for category, count in info["classes"].items():
        print(f"    {category}: {count}")
    print(f"{'=' * 60}\n")
