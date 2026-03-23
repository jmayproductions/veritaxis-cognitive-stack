"""
UNPS Smoke Test Suite
=====================
12 tests verifying every major component of UNPS v1.0.

Run from the thinking_types/ directory:
    python smoke_unps.py

All tests must pass (12/12) for UNPS to be considered production-ready.
"""

import sys
import traceback
from datetime import datetime


def _pass(name: str) -> None:
    print(f"  [PASS] {name}")


def _fail(name: str, err: Exception) -> None:
    print(f"  [FAIL] {name}")
    traceback.print_exc()


# ---------------------------------------------------------------------------
# T01 — Package import
# ---------------------------------------------------------------------------

def t01_package_import() -> None:
    """All public symbols are importable."""
    from layer_2_intelligence.geo_pol.unps import (
        # Layers
        TimelineEvent, IdentityLayer, HistoricalTimelineLayer,
        PowerStructureLayer, PerceptionFractureLayer, InstabilityPressureLayer,
        UNPS_LAYER_NAMES, UNPS_LAYER_MAP,
        # Metrics
        MasterMetrics, UNPSMetrics,
        compute_iai, compute_collapse_risk, compute_master_metrics,
        # Graph
        NodeType, EdgeType, GraphNode, GraphEdge, NationGraph, build_nation_graph,
        # Profile
        NationProfile, ProfileSnapshot,
        # Bridge
        dio_to_profile, sync_scips_scores, extract_dio_updates, SCIPSToUNPSBridge,
    )
    assert len(UNPS_LAYER_NAMES) == 5
    assert len(UNPS_LAYER_MAP) == 5


# ---------------------------------------------------------------------------
# T02 — All 5 new UNPS layers default-constructible and serialisable
# ---------------------------------------------------------------------------

def t02_layer_construction() -> None:
    """All 5 new layers can be default-constructed and serialised."""
    from layer_2_intelligence.geo_pol.unps.layers import (
        TimelineEvent, IdentityLayer, HistoricalTimelineLayer,
        PowerStructureLayer, PerceptionFractureLayer, InstabilityPressureLayer,
    )

    # TimelineEvent
    te = TimelineEvent(event_id="e001", event_type="war", severity_index=0.8)
    d = te.to_dict()
    assert d["event_id"] == "e001"
    assert d["severity_index"] == 0.8

    # IdentityLayer
    ident = IdentityLayer(country_name="Test Nation", civilizational_cluster="western")
    d = ident.to_dict()
    assert d["country_name"] == "Test Nation"

    # HistoricalTimelineLayer with an event
    ht = HistoricalTimelineLayer(
        regime_change_count=3,
        revolution_count=1,
        colonial_duration_years=80,
    )
    ht.timeline_events.append(te)
    d = ht.to_dict()
    assert len(d["timeline_events"]) == 1

    # PowerStructureLayer
    ps = PowerStructureLayer(
        corruption_index=0.7,
        judiciary_independence=0.3,
        elite_cohesion=0.4,
    )
    d = ps.to_dict()
    assert d["corruption_index"] == 0.7

    # PerceptionFractureLayer
    pf = PerceptionFractureLayer(
        ethnic_fracture_index=0.5,
        political_polarization=0.7,
        media_echo_chambers=0.6,
    )
    d = pf.to_dict()
    assert d["ethnic_fracture_index"] == 0.5

    # InstabilityPressureLayer
    inst = InstabilityPressureLayer(
        economic_stress_index=0.8,
        political_instability_index=0.65,
    )
    d = inst.to_dict()
    assert d["economic_stress_index"] == 0.8


# ---------------------------------------------------------------------------
# T03 — All domain metrics compute and return values in 0-100
# ---------------------------------------------------------------------------

def t03_all_metrics() -> None:
    """Every domain metric function returns a float in [0, 100]."""
    from layer_2_intelligence.geo_pol.unps.layers import (
        HistoricalTimelineLayer, PowerStructureLayer,
        PerceptionFractureLayer, InstabilityPressureLayer, TimelineEvent,
    )
    from layer_2_intelligence.geo_pol.scips.layers import (
        EconomicLayer, PopulationLayer, MediaLayer, MilitaryLayer,
        ForeignRelationsLayer, CurrentStateLayer, IdeologicalLayer,
        PoliticalLayer,
    )
    from layer_2_intelligence.geo_pol.unps.metrics import (
        compute_historical_stability, compute_conflict_frequency,
        compute_shadow_power, compute_institutional_integrity,
        compute_dependency_risk, compute_strategic_resource,
        compute_social_stability, compute_inequality_index,
        compute_demographic_pressure, compute_narrative_control,
        compute_information_openness, compute_propaganda_intensity,
        compute_asymmetric_capability, compute_defense_readiness,
        compute_global_influence, compute_alliance_stability,
        compute_geopolitical_risk, compute_narrative_volatility,
        compute_crisis_probability, compute_internal_fracture_index,
        compute_belief_divergence, compute_information_isolation,
        compute_iai, compute_collapse_risk,
    )

    ht = HistoricalTimelineLayer(regime_change_count=4, revolution_count=2,
                                  colonial_duration_years=100, formative_trauma_score=0.4)
    ht.timeline_events = [
        TimelineEvent(event_type="war", severity_index=0.8),
        TimelineEvent(event_type="coup", severity_index=0.5),
    ]
    ps = PowerStructureLayer(corruption_index=0.6, foreign_influence_index=0.3,
                              military_in_politics=0.4, judiciary_independence=0.3,
                              informal_power_networks=["oligarchs", "siloviki"],
                              elite_cohesion=0.3)
    pf = PerceptionFractureLayer(ethnic_fracture_index=0.4, political_polarization=0.7,
                                  media_echo_chambers=0.5, disinformation_saturation=0.4)
    inst = InstabilityPressureLayer(economic_stress_index=0.7,
                                    political_instability_index=0.65,
                                    narrative_collapse_risk=0.5,
                                    external_pressure_index=0.4)
    ec = EconomicLayer(gini_coefficient=0.45, inflation_rate=8.0, unemployment_rate=12.0,
                        debt_to_gdp=1.1, resource_dependency=0.5)
    pop = PopulationLayer(social_cohesion_score=0.4, protest_propensity=0.5,
                           youth_bulge_ratio=0.35, brain_drain_risk=0.3,
                           median_age=22.0, refugee_displacement_pct=0.05)
    med = MediaLayer(state_media_control_score=0.7, censorship_index=0.6,
                      press_freedom_index=0.2, disinformation_activity_score=0.5,
                      information_warfare_capability=0.4, bot_network_estimated_size=200_000)
    mil = MilitaryLayer(active_personnel=500_000, military_budget_usd=60e9,
                         nuclear_capability=True, cyber_offense_score=0.6,
                         cyber_defense_score=0.5, drone_capability="advanced")
    fr = ForeignRelationsLayer(alliances=["NATO"], adversaries=["Russia"],
                                un_security_council_permanent=False,
                                diplomatic_reach_score=0.7, treaty_obligation_score=0.6,
                                sanctions_under=["US sanctions"],
                                bilateral_trade_dependencies={"Germany": 0.2})
    cs = CurrentStateLayer(political_crisis_flag=False, coup_risk_12m=0.1,
                            humanitarian_crisis_level=1, mass_mobilization_risk_12m=0.2)
    ideo = IdeologicalLayer(nationalism_index=0.6, soft_power_score=0.4)
    pol  = PoliticalLayer(judicial_independence=0.4, electoral_integrity=0.5,
                           regime_stability_index=0.6, succession_certainty=0.55)

    scores = {
        "historical_stability":    compute_historical_stability(ht),
        "conflict_frequency":      compute_conflict_frequency(ht),
        "shadow_power":            compute_shadow_power(ps),
        "institutional_integrity": compute_institutional_integrity(ps, pol),
        "dependency_risk":         compute_dependency_risk(ec),
        "strategic_resource":      compute_strategic_resource(ec),
        "social_stability":        compute_social_stability(pop, ec),
        "inequality_index":        compute_inequality_index(ec, pop),
        "demographic_pressure":    compute_demographic_pressure(pop),
        "narrative_control":       compute_narrative_control(med),
        "information_openness":    compute_information_openness(med),
        "propaganda_intensity":    compute_propaganda_intensity(med, ideo),
        "asymmetric_capability":   compute_asymmetric_capability(mil),
        "defense_readiness":       compute_defense_readiness(mil),
        "global_influence":        compute_global_influence(fr, mil),
        "alliance_stability":      compute_alliance_stability(fr),
        "geopolitical_risk":       compute_geopolitical_risk(fr, cs),
        "narrative_volatility":    compute_narrative_volatility(med, cs),
        "crisis_probability":      compute_crisis_probability(cs, inst),
        "internal_fracture_index": compute_internal_fracture_index(pf),
        "belief_divergence":       compute_belief_divergence(pf),
        "information_isolation":   compute_information_isolation(pf),
        "iai":                     compute_iai(inst),
        "collapse_risk":           compute_collapse_risk(inst, pol, ec),
    }

    for name, val in scores.items():
        assert isinstance(val, float), f"{name} should be float, got {type(val)}"
        assert 0.0 <= val <= 100.0, f"{name} = {val:.2f} out of range"


# ---------------------------------------------------------------------------
# T04 — MasterMetrics compose correctly
# ---------------------------------------------------------------------------

def t04_master_metrics() -> None:
    """compute_master_metrics returns a MasterMetrics with all fields in range."""
    from layer_2_intelligence.geo_pol.unps.metrics import compute_master_metrics, MasterMetrics

    mm = compute_master_metrics(
        css=75.0, pci=45.0, irs=60.0, ifs=20.0, sis=65.0,
        shadow_power=30.0, institutional_integrity=65.0,
        global_influence=70.0, alliance_stability=75.0,
        geopolitical_risk=25.0, iai=20.0, collapse_risk=15.0,
        internal_fracture=25.0, belief_divergence=30.0,
        information_isolation=20.0, defense_readiness=70.0,
        asymmetric_capability=60.0, social_stability=65.0,
        narrative_control=35.0, propaganda_intensity=30.0,
        trajectory_confidence=0.7, collapse_probability_5yr=0.05,
        ascent_probability_5yr=0.15,
        stability_trend="stable", economic_trend="rising", power_trend="stable",
    )

    assert isinstance(mm, MasterMetrics)
    for attr in ("stability_score", "power_score", "influence_score",
                 "risk_score", "trajectory_score", "fracture_score"):
        val = getattr(mm, attr)
        assert 0.0 <= val <= 100.0, f"MasterMetrics.{attr} = {val:.2f} out of range"

    assert 0.0 <= mm.composite <= 100.0, f"composite = {mm.composite:.2f} out of range"
    d = mm.to_dict()
    assert "composite" in d and "stability_score" in d


# ---------------------------------------------------------------------------
# T05 — NationGraph full operations
# ---------------------------------------------------------------------------

def t05_nation_graph() -> None:
    """NationGraph nodes, edges, queries, serialisation, and Mermaid output."""
    from layer_2_intelligence.geo_pol.unps.graph import (
        NationGraph, NodeType, EdgeType, build_nation_graph,
    )
    from layer_2_intelligence.geo_pol.scips.layers import ForeignRelationsLayer

    g = NationGraph()
    us  = g.add_node("United States", NodeType.COUNTRY, node_id="country_us")
    nato = g.add_node("NATO",         NodeType.ORGANIZATION, node_id="org_nato")
    bibi = g.add_node("Leader A",     NodeType.LEADER,       node_id="leader_a")

    edge1 = g.add_edge(us.node_id, nato.node_id, EdgeType.ALLIED_WITH,
                       relationship_strength=0.95, dependency_type="military")
    edge2 = g.add_edge(bibi.node_id, us.node_id, EdgeType.LEADS,
                       relationship_strength=0.8)

    assert g.node_count == 3
    assert g.edge_count == 2

    neighbors = g.get_neighbors("country_us", direction="in")
    assert any(n.node_id == "leader_a" for n in neighbors)

    allied = g.edges_of_type(EdgeType.ALLIED_WITH)
    assert len(allied) == 1
    assert allied[0].relationship_strength == 0.95

    # Serialisation round-trip
    d = g.to_dict()
    g2 = NationGraph.from_dict(d)
    assert g2.node_count == 3
    assert g2.edge_count == 2

    mermaid = g.to_mermaid()
    assert "graph LR" in mermaid
    assert "allied_with" in mermaid

    # BFS reachability
    assert g.path_exists("leader_a", "org_nato")
    assert not g.path_exists("org_nato", "leader_a")

    # Auto-seeding from ForeignRelationsLayer
    fr = ForeignRelationsLayer(
        alliances=["EU", "NATO"],
        adversaries=["Russia"],
        bilateral_trade_dependencies={"China": 0.15},
        sanctions_imposing_on=["Iran"],
    )
    gr = build_nation_graph("france", fr)
    assert gr.node_count >= 5    # france + EU + NATO + Russia + China + Iran
    assert len(gr.edges_of_type(EdgeType.ALLIED_WITH)) == 2
    assert len(gr.edges_of_type(EdgeType.RIVALS)) == 1
    assert len(gr.edges_of_type(EdgeType.TRADES_WITH)) == 1
    assert len(gr.edges_of_type(EdgeType.SANCTIONS)) == 1


# ---------------------------------------------------------------------------
# T06 — NationProfile default construction
# ---------------------------------------------------------------------------

def t06_profile_default() -> None:
    """NationProfile can be default-constructed and has all 15 layers."""
    from layer_2_intelligence.geo_pol.unps.profile import NationProfile
    from layer_2_intelligence.geo_pol.scips.layers import (
        OriginLayer, PoliticalLayer, EconomicLayer, IdeologicalLayer,
        MilitaryLayer, MediaLayer, PopulationLayer, ForeignRelationsLayer,
        CurrentStateLayer, TrajectoryLayer,
    )
    from layer_2_intelligence.geo_pol.unps.layers import (
        IdentityLayer, HistoricalTimelineLayer, PowerStructureLayer,
        PerceptionFractureLayer, InstabilityPressureLayer,
    )

    p = NationProfile("Test Nation")

    # 10 SCIPS layers
    assert isinstance(p.origin, OriginLayer)
    assert isinstance(p.political, PoliticalLayer)
    assert isinstance(p.economic, EconomicLayer)
    assert isinstance(p.ideological, IdeologicalLayer)
    assert isinstance(p.military, MilitaryLayer)
    assert isinstance(p.media, MediaLayer)
    assert isinstance(p.population, PopulationLayer)
    assert isinstance(p.foreign_relations, ForeignRelationsLayer)
    assert isinstance(p.current_state, CurrentStateLayer)
    assert isinstance(p.trajectory, TrajectoryLayer)

    # 5 UNPS layers
    assert isinstance(p.identity, IdentityLayer)
    assert isinstance(p.historical_timeline, HistoricalTimelineLayer)
    assert isinstance(p.power_structure, PowerStructureLayer)
    assert isinstance(p.perception_fracture, PerceptionFractureLayer)
    assert isinstance(p.instability_pressure, InstabilityPressureLayer)

    # Recompute on defaults should not raise
    p.recompute_all()

    mm = p.master_metrics
    for attr in ("stability_score", "power_score", "influence_score",
                 "risk_score", "trajectory_score", "fracture_score"):
        assert 0.0 <= getattr(mm, attr) <= 100.0


# ---------------------------------------------------------------------------
# T07 — NationProfile.from_registry + recompute_all
# ---------------------------------------------------------------------------

def t07_profile_from_registry() -> None:
    """Build a NationProfile from the registry — US, China, Russia."""
    from layer_2_intelligence.geo_pol.unps.profile import NationProfile

    for nation in ("united states", "china", "russia"):
        p = NationProfile.from_registry(nation)
        assert p.nation_name.lower() == nation or p.nation_name != ""
        p.recompute_all()

        mm = p.master_metrics
        for attr in ("stability_score", "power_score", "influence_score",
                     "risk_score", "trajectory_score", "fracture_score"):
            val = getattr(mm, attr)
            assert 0.0 <= val <= 100.0, f"{nation} {attr} = {val:.2f} out of range"

        assert p.graph.node_count >= 1, f"{nation} graph should have at least 1 node"


# ---------------------------------------------------------------------------
# T08 — NationProfile summary and to_dict
# ---------------------------------------------------------------------------

def t08_summary_and_serialisation() -> None:
    """summary() produces formatted text; to_dict() is JSON-serialisable."""
    import json
    from layer_2_intelligence.geo_pol.unps.profile import NationProfile

    p = NationProfile.from_registry("china")
    p.recompute_all()

    summary = p.summary()
    assert "UNPS v1.0" in summary
    assert "MASTER METRICS" in summary
    assert "SCIPS SCORES" in summary
    assert "INSTABILITY PRESSURE" in summary
    assert "GRAPH" in summary

    d = p.to_dict()
    assert "layers" in d
    assert len(d["layers"]) == 15
    assert "master_metrics" in d
    assert "unps_metrics" in d

    # Should be JSON-serialisable
    serialised = json.dumps(d, default=str)
    assert len(serialised) > 500


# ---------------------------------------------------------------------------
# T09 — apply_update and snapshot history
# ---------------------------------------------------------------------------

def t09_apply_update_and_snapshot() -> None:
    """apply_update() with dotted paths mutates layers; snapshots are recorded."""
    from layer_2_intelligence.geo_pol.unps.profile import NationProfile

    p = NationProfile("update_test")
    p.recompute_all()

    initial_iai = p.unps_metrics.iai_score

    # Apply UNPS-layer update
    applied = p.apply_update({
        "instability_pressure.economic_stress_index": 0.85,
        "instability_pressure.political_instability_index": 0.75,
        "perception_fracture.political_polarization": 0.9,
        "power_structure.corruption_index": 0.8,
    })
    assert applied == 4

    p.recompute_all()

    # IAI should have increased
    assert p.unps_metrics.iai_score > initial_iai, (
        f"IAI should increase after stressing instability_pressure: "
        f"{initial_iai:.2f} → {p.unps_metrics.iai_score:.2f}"
    )

    # Snapshot was recorded before the update
    assert len(p.history) >= 1

    # Apply cross-layer update mixing SCIPS and UNPS layers
    p.apply_update({
        "political.regime_stability_index": 0.1,
        "current_state.political_crisis_flag": True,
        "instability_pressure.legitimacy_deficit": 0.9,
    })
    p.recompute_all()

    # Collapse risk should rise
    assert p.unps_metrics.collapse_risk_score > 0.0


# ---------------------------------------------------------------------------
# T10 — SCIPS DIO → UNPS bridge
# ---------------------------------------------------------------------------

def t10_dio_to_profile_bridge() -> None:
    """dio_to_profile and SCIPSToUNPSBridge work correctly."""
    from layer_2_intelligence.geo_pol.scips.engine import SCIPSEngine
    from layer_2_intelligence.geo_pol.unps.bridge import (
        dio_to_profile, SCIPSToUNPSBridge, extract_dio_updates,
    )

    engine = SCIPSEngine()
    dio = engine.build_dio("russia")

    # Direct conversion
    profile = dio_to_profile(dio, run_recompute=True)
    assert profile.nation_name != ""
    mm = profile.master_metrics
    for attr in ("stability_score", "power_score", "influence_score"):
        assert 0.0 <= getattr(mm, attr) <= 100.0

    # Bridge class
    bridge = SCIPSToUNPSBridge.from_dio(dio, recompute=True)
    bridge.recompute()
    assert bridge.profile.master_metrics.composite >= 0.0

    # extract_dio_updates returns non-empty dict
    updates = extract_dio_updates(bridge.profile)
    assert len(updates) > 10
    assert "political.regime_stability_index" in updates


# ---------------------------------------------------------------------------
# T11 — IAI trigger logic
# ---------------------------------------------------------------------------

def t11_iai_triggers() -> None:
    """IAI trigger flags fire at the correct thresholds."""
    from layer_2_intelligence.geo_pol.unps.layers import InstabilityPressureLayer
    from layer_2_intelligence.geo_pol.unps.metrics import compute_iai, compute_collapse_risk

    # All triggers should be clear at zero stress
    inst = InstabilityPressureLayer()
    compute_iai(inst)
    assert not inst.economic_trigger_breached
    assert not inst.political_trigger_breached
    assert inst.short_term_stability_forecast == "stable"

    # Push economic over 0.65
    inst.economic_stress_index = 0.70
    compute_iai(inst)
    assert inst.economic_trigger_breached
    assert not inst.political_trigger_breached

    # Push all triggers → should be critical or imminent_collapse
    inst.economic_stress_index       = 0.80
    inst.political_instability_index = 0.80
    inst.narrative_collapse_risk     = 0.70
    inst.external_pressure_index     = 0.80
    inst.humanitarian_stress         = 0.70
    inst.state_capacity_erosion      = 0.70
    inst.legitimacy_deficit          = 0.70
    iai = compute_iai(inst)
    assert iai > 60.0, f"All-stressed IAI should exceed 60, got {iai:.2f}"
    assert inst.short_term_stability_forecast in ("critical", "imminent_collapse")
    assert inst.economic_trigger_breached
    assert inst.political_trigger_breached


# ---------------------------------------------------------------------------
# T12 — score_delta between two profiles
# ---------------------------------------------------------------------------

def t12_score_delta() -> None:
    """score_delta() returns per-metric differences between two profiles."""
    from layer_2_intelligence.geo_pol.unps.profile import NationProfile

    p_stable = NationProfile("stable_nation")
    p_stable.recompute_all()

    p_fragile = NationProfile("fragile_nation")
    p_fragile.apply_update({
        "instability_pressure.economic_stress_index":      0.8,
        "instability_pressure.political_instability_index": 0.75,
        "perception_fracture.ethnic_fracture_index":       0.8,
        "perception_fracture.political_polarization":      0.9,
    })
    p_fragile.recompute_all()

    delta = p_stable.score_delta(p_fragile)
    assert "stability_score" in delta
    assert "composite" in delta
    # Stable nation should have better stability than fragile nation
    assert delta["stability_score"] > 0, (
        f"Stable should have higher stability than fragile: delta = {delta['stability_score']:.2f}"
    )


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

TESTS = [
    (t01_package_import,          "T01 — UNPS package import"),
    (t02_layer_construction,      "T02 — All 5 UNPS layers constructible"),
    (t03_all_metrics,             "T03 — All 24 domain metrics in 0-100"),
    (t04_master_metrics,          "T04 — MasterMetrics composite"),
    (t05_nation_graph,            "T05 — NationGraph operations"),
    (t06_profile_default,         "T06 — NationProfile default construction"),
    (t07_profile_from_registry,   "T07 — NationProfile from registry (US, China, Russia)"),
    (t08_summary_and_serialisation, "T08 — summary() and to_dict()"),
    (t09_apply_update_and_snapshot, "T09 — apply_update + snapshot history"),
    (t10_dio_to_profile_bridge,   "T10 — SCIPS DIO → UNPS bridge"),
    (t11_iai_triggers,            "T11 — IAI trigger logic"),
    (t12_score_delta,             "T12 — score_delta between profiles"),
]


def main() -> int:
    print()
    print("=" * 62)
    print("  UNPS v1.0 Smoke Test Suite")
    print("=" * 62)

    passed = failed = 0
    for fn, name in TESTS:
        try:
            fn()
            _pass(name)
            passed += 1
        except Exception as exc:
            _fail(name, exc)
            failed += 1

    print("=" * 62)
    print(f"  Results: {passed} passed, {failed} failed out of {len(TESTS)} tests")
    print("=" * 62)
    print()
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
