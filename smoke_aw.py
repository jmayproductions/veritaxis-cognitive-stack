"""
smoke_aw.py — Smoke tests for Stack AW (Social Graph Intelligence)
22 tests: SNI engine, POLNET actor graph, SGI aggregate, pipeline routing.
"""
import pytest


@pytest.fixture(scope="module")
def sna():
    from layer_2_intelligence.social_network import create_social_network_analyzer
    return create_social_network_analyzer()


@pytest.fixture(scope="module")
def sni_result(sna):
    nodes = [
        {"node_id": "state",   "label": "State",   "type": "political"},
        {"node_id": "media",   "label": "Media",   "type": "media"},
        {"node_id": "public",  "label": "Public",  "type": "public"},
        {"node_id": "finance", "label": "Finance", "type": "financial"},
    ]
    edges = [
        {"source": "state",   "target": "media",   "weight": 0.8},
        {"source": "state",   "target": "public",  "weight": 0.6},
        {"source": "media",   "target": "public",  "weight": 0.7},
        {"source": "media",   "target": "finance", "weight": 0.5},
        {"source": "public",  "target": "finance", "weight": 0.4},
    ]
    return sna.analyze(network_name="test_network", nodes=nodes, edges=edges)


# ---------------------------------------------------------------------------
# Lifecycle (2)
# ---------------------------------------------------------------------------

def test_analyzer_instantiates(sna):
    assert sna is not None

def test_analyzer_has_analyze(sna):
    assert callable(getattr(sna, "analyze", None))


# ---------------------------------------------------------------------------
# SNIResult — topology (5)
# ---------------------------------------------------------------------------

def test_sni_result_not_none(sni_result):
    assert sni_result is not None

def test_topology_node_count(sni_result):
    assert sni_result.topology.node_count == 4

def test_topology_edge_count(sni_result):
    assert sni_result.topology.edge_count == 5

def test_topology_density_in_range(sni_result):
    assert 0.0 <= sni_result.topology.density <= 1.0

def test_vulnerability_has_value(sni_result):
    assert hasattr(sni_result.topology.vulnerability, "value")


# ---------------------------------------------------------------------------
# SNIResult — communities (3)
# ---------------------------------------------------------------------------

def test_communities_list(sni_result):
    assert isinstance(sni_result.communities, list)

def test_echo_chamber_score_in_range(sni_result):
    assert 0.0 <= sni_result.echo_chamber_score <= 1.0

def test_polarization_index_in_range(sni_result):
    assert 0.0 <= sni_result.polarization_index <= 1.0


# ---------------------------------------------------------------------------
# SNIResult — influence (4)
# ---------------------------------------------------------------------------

def test_influence_map_not_none(sni_result):
    assert sni_result.influence_map is not None

def test_top_influencers_list(sni_result):
    assert isinstance(sni_result.influence_map.top_influencers, list)

def test_znie_entropy_boost_float(sni_result):
    assert isinstance(sni_result.znie_entropy_boost, float)
    assert 0.0 <= sni_result.znie_entropy_boost <= 0.4

def test_politigon_composite_float(sni_result):
    assert isinstance(sni_result.politigon_composite, float)


# ---------------------------------------------------------------------------
# POLNET actor graph (3)
# ---------------------------------------------------------------------------

def test_actor_graph_instantiates():
    from layer_2_intelligence.politigon.multidimensional_metrics import ActorGraph
    ag = ActorGraph()
    assert ag is not None

def test_actor_graph_add_node():
    from layer_2_intelligence.politigon.multidimensional_metrics import ActorGraph, ActorNode
    ag = ActorGraph()
    ag.add_node(ActorNode(actor_id="test_actor", name="Test", entity_type="political"))
    assert ag.node_count == 1

def test_actor_graph_add_edge():
    from layer_2_intelligence.politigon.multidimensional_metrics import ActorGraph, ActorNode, ActorEdge
    ag = ActorGraph()
    ag.add_node(ActorNode(actor_id="a", name="A", entity_type="political"))
    ag.add_node(ActorNode(actor_id="b", name="B", entity_type="political"))
    ag.add_edge(ActorEdge(source_id="a", target_id="b", weight=0.7))
    assert ag.edge_count == 1


# ---------------------------------------------------------------------------
# Pipeline stack AW (5)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def aw_result():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    return di._run_stack_aw("social network echo chamber bot detection polarization index")


def test_aw_stack_label(aw_result):
    assert aw_result["stack"] == "AW"

def test_aw_stages_include_sni(aw_result):
    assert "SNI" in aw_result["stages"]

def test_aw_sgi_present(aw_result):
    assert "social_graph_intelligence_index" in aw_result

def test_aw_sgi_score_in_range(aw_result):
    sgi = aw_result["social_graph_intelligence_index"]["sgi_score"]
    assert 0.0 <= sgi <= 1.0

def test_aw_routing():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    assert di._classify_domain("social network community detection echo chamber bot detection") == "AW"
