"""
UNPS — Ultimate Nation Profile Schema v1.0
==========================================
Public API surface for the UNPS package.

15-layer nation intelligence schema with:
  • 22 domain scoring functions
  • 6 Master Metrics (Stability, Power, Influence, Risk, Trajectory, Fracture)
  • NationGraph with typed nodes and edges
  • SCIPS DIO ↔ UNPS NationProfile bridge utilities

Quick start::

    from layer_2_intelligence.geo_pol.unps import NationProfile

    profile = NationProfile.from_registry("united states")
    profile.recompute_all()
    print(profile.summary())
    print(profile.master_metrics.to_dict())

For graph intelligence::

    from layer_2_intelligence.geo_pol.unps import NationGraph, NodeType, EdgeType

    g = profile.graph
    print(g.to_mermaid())
    allies = g.edges_of_type(EdgeType.ALLIED_WITH)

For SCIPS → UNPS migration::

    from layer_2_intelligence.geo_pol.unps import SCIPSToUNPSBridge
    from layer_2_intelligence.geo_pol.scips.engine import SCIPSEngine

    engine = SCIPSEngine()
    dio = engine.build_dio("china")
    bridge = SCIPSToUNPSBridge.from_dio(dio)
    print(bridge.profile.summary())
"""

__version__ = "1.0.0"
__all__ = [
    # --- Layers (5 new UNPS) ---
    "TimelineEvent",
    "IdentityLayer",
    "HistoricalTimelineLayer",
    "PowerStructureLayer",
    "PerceptionFractureLayer",
    "InstabilityPressureLayer",
    "UNPS_LAYER_NAMES",
    "UNPS_LAYER_MAP",

    # --- Metrics ---
    "MasterMetrics",
    "UNPSMetrics",
    "compute_historical_stability",
    "compute_conflict_frequency",
    "compute_shadow_power",
    "compute_institutional_integrity",
    "compute_dependency_risk",
    "compute_strategic_resource",
    "compute_social_stability",
    "compute_inequality_index",
    "compute_demographic_pressure",
    "compute_narrative_control",
    "compute_information_openness",
    "compute_propaganda_intensity",
    "compute_asymmetric_capability",
    "compute_defense_readiness",
    "compute_global_influence",
    "compute_alliance_stability",
    "compute_geopolitical_risk",
    "compute_narrative_volatility",
    "compute_crisis_probability",
    "compute_internal_fracture_index",
    "compute_belief_divergence",
    "compute_information_isolation",
    "compute_iai",
    "compute_collapse_risk",
    "compute_master_metrics",

    # --- Graph ---
    "NodeType",
    "EdgeType",
    "GraphNode",
    "GraphEdge",
    "NationGraph",
    "build_nation_graph",

    # --- Profile ---
    "ProfileSnapshot",
    "NationProfile",

    # --- Bridge ---
    "dio_to_profile",
    "sync_scips_scores",
    "extract_dio_updates",
    "SCIPSToUNPSBridge",
]

from .layers import (
    TimelineEvent,
    IdentityLayer,
    HistoricalTimelineLayer,
    PowerStructureLayer,
    PerceptionFractureLayer,
    InstabilityPressureLayer,
    UNPS_LAYER_NAMES,
    UNPS_LAYER_MAP,
)

from .metrics import (
    MasterMetrics,
    UNPSMetrics,
    compute_historical_stability,
    compute_conflict_frequency,
    compute_shadow_power,
    compute_institutional_integrity,
    compute_dependency_risk,
    compute_strategic_resource,
    compute_social_stability,
    compute_inequality_index,
    compute_demographic_pressure,
    compute_narrative_control,
    compute_information_openness,
    compute_propaganda_intensity,
    compute_asymmetric_capability,
    compute_defense_readiness,
    compute_global_influence,
    compute_alliance_stability,
    compute_geopolitical_risk,
    compute_narrative_volatility,
    compute_crisis_probability,
    compute_internal_fracture_index,
    compute_belief_divergence,
    compute_information_isolation,
    compute_iai,
    compute_collapse_risk,
    compute_master_metrics,
)

from .graph import (
    NodeType,
    EdgeType,
    GraphNode,
    GraphEdge,
    NationGraph,
    build_nation_graph,
)

from .profile import ProfileSnapshot, NationProfile

from .bridge import (
    dio_to_profile,
    sync_scips_scores,
    extract_dio_updates,
    SCIPSToUNPSBridge,
)
