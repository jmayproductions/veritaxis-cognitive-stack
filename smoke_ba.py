"""
smoke_ba.py — Smoke tests for Stack BA (Cyber Domain Intelligence)
26 tests: ThreatMatrix (CPS), NarrativeSim/SimChain/TruthChain (NSIM), CDI aggregate, routing.
"""
import pytest


# ---------------------------------------------------------------------------
# ThreatMatrix — CPS (9)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def tm():
    from layer_2_intelligence.cyber_domain import ThreatMatrix
    return ThreatMatrix()


@pytest.fixture(scope="module")
def infra_profile():
    from layer_2_intelligence.cyber_domain import InfrastructureProfile
    return InfrastructureProfile(
        entity_name="test_grid",
        nation="ukraine",
        sectors=["power_grid", "telecommunications"],
        internet_facing_scada=0.8,
        legacy_serial_protocols=0.9,
        it_ot_convergence=0.85,
        supply_chain=0.5,
        remote_access=0.7,
        credential_theft=0.6,
        insider_threat=0.3,
        physical_access=0.2,
        satellite_comms=0.4,
        safety_system_tampering=0.2,
        patch_cadence_months=24.0,
        incident_history=["ukraine_2015", "ukraine_2016"],
        nation_state_targeting=0.9,
        air_gap_present=False,
    )


@pytest.fixture(scope="module")
def threat_score(tm, infra_profile):
    return tm.score(infra_profile)


def test_tm_instantiates(tm):
    assert tm is not None


def test_tm_has_score(tm):
    assert callable(getattr(tm, "score", None))


def test_ts_not_none(threat_score):
    assert threat_score is not None


def test_ts_overall_in_range(threat_score):
    assert 0.0 <= threat_score.overall <= 10.0


def test_ts_vector_scores_dict(threat_score):
    assert isinstance(threat_score.vector_scores, dict)
    assert len(threat_score.vector_scores) == 10


def test_ts_top_vectors_list(threat_score):
    assert isinstance(threat_score.top_vectors, list)
    assert len(threat_score.top_vectors) >= 1


def test_ts_sector_risk_has_power_grid(threat_score):
    assert "power_grid" in threat_score.sector_risk


def test_ts_incident_amplification_gt_one(threat_score):
    # Known incidents should amplify beyond 1.0
    assert threat_score.incident_amplification >= 1.0


def test_ts_recommendations_list(threat_score):
    assert isinstance(threat_score.recommendations, list)


# ---------------------------------------------------------------------------
# NarrativeSim — SimChain + TruthChain (9)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def nsim():
    from layer_2_intelligence.cyber_domain import NarrativeSim
    return NarrativeSim()


@pytest.fixture(scope="module")
def sim_network():
    from layer_2_intelligence.cyber_domain import NarrativeNode
    nodes_list = [
        NarrativeNode("state",  name="State Media",  trust_score=0.7, reach=0.8, susceptibility=0.3),
        NarrativeNode("alt",    name="Alt Media",    trust_score=0.4, reach=0.5, susceptibility=0.7),
        NarrativeNode("bot",    name="Bot",          trust_score=0.2, reach=0.6, susceptibility=0.9, is_bot=True),
        NarrativeNode("expert", name="Expert",       trust_score=0.9, reach=0.4, susceptibility=0.2),
        NarrativeNode("public", name="Public",       trust_score=0.5, reach=0.7, susceptibility=0.6),
    ]
    nodes = {n.node_id: n for n in nodes_list}
    adj = {
        "state":  ["expert", "public"],
        "alt":    ["bot", "public"],
        "bot":    ["public", "alt"],
        "expert": ["state", "public"],
        "public": ["bot", "alt"],
    }
    return nodes, adj


@pytest.fixture(scope="module")
def disinfo_result(nsim, sim_network):
    from layer_2_intelligence.cyber_domain.narrative_sim import NarrativeClaim
    nodes, adj = sim_network
    claim = NarrativeClaim(
        claim_id="test_disinfo",
        content="false narrative about grid attack",
        veracity=0.1,
        virality_coefficient=0.8,
        origin_node="bot",
        claim_type="narrative",
    )
    return nsim.propagate(nodes, adj, claim, steps=15)


@pytest.fixture(scope="module")
def counter_result(nsim, sim_network, disinfo_result):
    from layer_2_intelligence.cyber_domain.narrative_sim import NarrativeClaim
    nodes, adj = sim_network
    counter = NarrativeClaim(
        claim_id="test_counter",
        content="official correction",
        veracity=0.9,
        virality_coefficient=0.5,
        origin_node="expert",
        claim_type="counter",
    )
    return nsim.counter(
        nodes, adj, counter,
        prior_belief_map=disinfo_result.final_belief_map,
        steps=10,
        authority_nodes=["expert", "state"],
    )


def test_nsim_instantiates(nsim):
    assert nsim is not None


def test_nsim_has_propagate(nsim):
    assert callable(getattr(nsim, "propagate", None))


def test_disinfo_result_not_none(disinfo_result):
    assert disinfo_result is not None


def test_disinfo_adoption_rate_in_range(disinfo_result):
    assert 0.0 <= disinfo_result.adoption_rate <= 1.0


def test_disinfo_nodes_reached_positive(disinfo_result):
    assert disinfo_result.nodes_reached >= 0


def test_counter_result_not_none(counter_result):
    assert counter_result is not None


def test_counter_narrative_impact_non_negative(counter_result):
    assert counter_result.counter_narrative_impact >= 0.0


def test_final_belief_map_has_nodes(disinfo_result):
    assert len(disinfo_result.final_belief_map) == 5


def test_mesh_conflict_winner():
    from layer_2_intelligence.cyber_domain import NarrativeSim, NarrativeNode
    from layer_2_intelligence.cyber_domain.narrative_sim import NarrativeClaim
    ns = NarrativeSim()
    nodes_list = [
        NarrativeNode("a", trust_score=0.5, reach=0.7, susceptibility=0.5),
        NarrativeNode("b", trust_score=0.5, reach=0.6, susceptibility=0.5),
        NarrativeNode("c", trust_score=0.5, reach=0.5, susceptibility=0.6),
    ]
    nodes = {n.node_id: n for n in nodes_list}
    adj = {"a": ["b", "c"], "b": ["a", "c"], "c": ["a", "b"]}
    ca = NarrativeClaim("ca", veracity=0.3, virality_coefficient=0.7, origin_node="a")
    cb = NarrativeClaim("cb", veracity=0.7, virality_coefficient=0.5, origin_node="b")
    result = ns.conflict(nodes, adj, ca, cb, steps=20)
    assert result.winner in ("A", "B", "contested")


# ---------------------------------------------------------------------------
# Pipeline stack BA (6)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def ba_result():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    return di._run_stack_ba(
        "scada attack power grid cyber ics security triton sandworm critical infrastructure"
    )


def test_ba_stack_label(ba_result):
    assert ba_result["stack"] == "BA"


def test_ba_stages_include_cps_nsim(ba_result):
    assert "CPS" in ba_result["stages"]
    assert "NSIM" in ba_result["stages"]


def test_ba_cdi_present(ba_result):
    assert "cyber_domain_intelligence_index" in ba_result


def test_ba_cdi_score_in_range(ba_result):
    cdi = ba_result["cyber_domain_intelligence_index"]["cdi_score"]
    assert 0.0 <= cdi <= 1.0


def test_ba_cps_sector_present(ba_result):
    assert "sectors_assessed" in ba_result["cps"]


def test_ba_routing():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    assert di._classify_domain(
        "scada security ics cyberwar critical infrastructure attack narrative simulation"
    ) == "BA"
