"""
TPINS v1.0 — Transnational Power & Influence Network System
============================================================
Model the world as a graph of power, not borders.

Everything becomes:
  Nodes  (entities)       + Edges (relationships) + Flows (influence over time)

Public API:
  Models    — NodeType, EdgeType, FlowType, EdgeDirection, Entity, Relationship, Flow
  Graph     — TPINSGraph
  Algorithms— compute_gis, compute_pds, compute_dri, compute_has, compute_ifv,
               run_all_algorithms, AlgorithmResults
  Agents    — EntityIngestAgent, RelationshipAgent, FlowAgent,
               CentralityAgent, AlignmentAgent, DependencyAgent, GraphFusionAgent
"""

from .models import (
    NodeType,
    EdgeType,
    FlowType,
    EdgeDirection,
    Entity,
    Relationship,
    Flow,
)

from .graph import TPINSGraph

from .algorithms import (
    compute_gis,
    compute_pds,
    compute_dri,
    compute_has,
    compute_ifv,
    run_all_algorithms,
    AlgorithmResults,
)

from .agents import (
    EntityIngestAgent,
    RelationshipAgent,
    FlowAgent,
    CentralityAgent,
    AlignmentAgent,
    DependencyAgent,
    GraphFusionAgent,
)

__version__ = "1.0.0"
__author__  = "TPINS Build Agent"

__all__ = [
    # Models
    "NodeType", "EdgeType", "FlowType", "EdgeDirection",
    "Entity", "Relationship", "Flow",

    # Graph engine
    "TPINSGraph",

    # Algorithms
    "compute_gis", "compute_pds", "compute_dri", "compute_has", "compute_ifv",
    "run_all_algorithms", "AlgorithmResults",

    # Agent swarm
    "EntityIngestAgent", "RelationshipAgent", "FlowAgent",
    "CentralityAgent", "AlignmentAgent", "DependencyAgent", "GraphFusionAgent",
]
