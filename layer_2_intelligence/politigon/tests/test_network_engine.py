"""
Tests for Politigon Network Engine.
Run: py -3.11 -m pytest layer_2_intelligence/politigon/tests/test_network_engine.py -v
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from layer_2_intelligence.politigon.network_engine import (
    ActorGraph, Edge, CentralityEngine, CommunityDetector,
    PathFinder, NetworkEngine, NetworkAnalysisResult,
)
from layer_2_intelligence.politigon.ideology_engine import (
    IdeologyEngine, ActorNode, ActorPosition,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

def make_triangle() -> ActorGraph:
    """A—B—C—A with equal weights."""
    g = ActorGraph()
    for n in ["A", "B", "C"]:
        g.add_node(n, name=n)
    g.add_edge("A", "B", weight=1.0)
    g.add_edge("B", "C", weight=1.0)
    g.add_edge("C", "A", weight=1.0)
    return g


def make_star(center="hub", leaves=None) -> ActorGraph:
    """Hub connected to N leaves, no leaf-leaf edges."""
    leaves = leaves or ["L1", "L2", "L3", "L4"]
    g = ActorGraph()
    g.add_node(center, name=center)
    for leaf in leaves:
        g.add_node(leaf, name=leaf)
        g.add_edge(center, leaf, weight=1.0)
    return g


def make_weighted_path() -> ActorGraph:
    """A=100=B=1=C. A→B is very strong, B→C is very weak."""
    g = ActorGraph()
    for n in ["A", "B", "C"]:
        g.add_node(n, name=n)
    g.add_edge("A", "B", weight=100.0)
    g.add_edge("B", "C", weight=1.0)
    return g


# ── ActorGraph ────────────────────────────────────────────────────────────────

class TestActorGraph:
    def test_node_count(self):
        g = make_triangle()
        assert g.node_count == 3

    def test_edge_count(self):
        g = make_triangle()
        assert g.edge_count == 3

    def test_undirected(self):
        g = ActorGraph()
        g.add_node("X")
        g.add_node("Y")
        g.add_edge("X", "Y", weight=5.0)
        assert "Y" in g.adj["X"]
        assert "X" in g.adj["Y"]

    def test_degree(self):
        g = make_star()
        assert g.degree("hub") == 4
        assert g.degree("L1") == 1

    def test_weighted_degree(self):
        g = make_weighted_path()
        assert g.weighted_degree("A") == 100.0
        assert g.weighted_degree("C") == 1.0
        assert g.weighted_degree("B") == 101.0

    def test_add_edge_creates_nodes(self):
        g = ActorGraph()
        g.add_edge("P", "Q", weight=2.0)
        assert "P" in g.nodes
        assert "Q" in g.nodes

    def test_neighbors(self):
        g = make_triangle()
        assert set(g.neighbors("A")) == {"B", "C"}


# ── Centrality ────────────────────────────────────────────────────────────────

class TestDegreeCentrality:
    def test_star_hub_highest(self):
        g = make_star()
        cent = CentralityEngine().degree_centrality(g)
        assert cent["hub"] == max(cent.values())

    def test_triangle_equal(self):
        g = make_triangle()
        cent = CentralityEngine().degree_centrality(g)
        vals = list(cent.values())
        assert max(vals) == min(vals)

    def test_range_0_to_1(self):
        g = make_star()
        for v in CentralityEngine().degree_centrality(g).values():
            assert 0.0 <= v <= 1.0


class TestBetweennessCentrality:
    def test_hub_highest_in_star(self):
        g = make_star()
        cent = CentralityEngine().betweenness_centrality(g)
        assert cent["hub"] == max(cent.values())

    def test_leaves_zero_in_star(self):
        g = make_star()
        cent = CentralityEngine().betweenness_centrality(g)
        for leaf in ["L1", "L2", "L3", "L4"]:
            assert cent[leaf] == 0.0

    def test_middle_node_highest_in_path(self):
        g = ActorGraph()
        for n in ["X", "Y", "Z"]:
            g.add_node(n)
        g.add_edge("X", "Y")
        g.add_edge("Y", "Z")
        cent = CentralityEngine().betweenness_centrality(g)
        assert cent["Y"] >= cent["X"]
        assert cent["Y"] >= cent["Z"]


class TestEigenvectorCentrality:
    def test_hub_highest_in_star(self):
        g = make_star()
        cent = CentralityEngine().eigenvector_centrality(g)
        assert cent["hub"] == max(cent.values())

    def test_range_0_to_1(self):
        g = make_triangle()
        cent = CentralityEngine().eigenvector_centrality(g)
        for v in cent.values():
            assert 0.0 <= v <= 1.0

    def test_high_weight_edge_boosts_eigenvector(self):
        g = ActorGraph()
        g.add_node("A")
        g.add_node("B")
        g.add_node("C")
        g.add_edge("A", "B", weight=100.0)
        g.add_edge("A", "C", weight=1.0)
        cent = CentralityEngine().eigenvector_centrality(g)
        # B should score higher than C (more weight connecting to A)
        assert cent["B"] > cent["C"]

    def test_isolated_node(self):
        g = ActorGraph()
        g.add_node("solo")
        cent = CentralityEngine().eigenvector_centrality(g)
        assert cent["solo"] == 0.0


# ── Community Detection ───────────────────────────────────────────────────────

class TestCommunityDetector:
    def test_two_cliques_separate_communities(self):
        """Two cliques connected by a single bridge edge."""
        g = ActorGraph()
        for n in ["A1", "A2", "A3", "B1", "B2", "B3"]:
            g.add_node(n)
        # Clique A
        g.add_edge("A1", "A2", weight=10.0)
        g.add_edge("A2", "A3", weight=10.0)
        g.add_edge("A1", "A3", weight=10.0)
        # Clique B
        g.add_edge("B1", "B2", weight=10.0)
        g.add_edge("B2", "B3", weight=10.0)
        g.add_edge("B1", "B3", weight=10.0)
        # Weak bridge
        g.add_edge("A1", "B1", weight=0.1)

        communities = CommunityDetector().detect(g)
        a_labels = {communities[n] for n in ["A1", "A2", "A3"]}
        b_labels = {communities[n] for n in ["B1", "B2", "B3"]}
        # Each clique should be internally consistent
        assert len(a_labels) == 1
        assert len(b_labels) == 1

    def test_single_node(self):
        g = ActorGraph()
        g.add_node("solo")
        labels = CommunityDetector().detect(g)
        assert "solo" in labels

    def test_labels_are_strings(self):
        g = make_triangle()
        labels = CommunityDetector().detect(g)
        for v in labels.values():
            assert isinstance(v, str)

    def test_all_nodes_labeled(self):
        g = make_star()
        labels = CommunityDetector().detect(g)
        assert set(labels.keys()) == set(g.nodes.keys())


# ── Path Finding ──────────────────────────────────────────────────────────────

class TestPathFinder:
    def test_direct_path(self):
        g = make_triangle()
        path, cost = PathFinder().shortest_path(g, "A", "B")
        assert path == ["A", "B"]
        assert cost < float("inf")

    def test_no_path_unreachable(self):
        g = ActorGraph()
        g.add_node("X")
        g.add_node("Y")
        path, cost = PathFinder().shortest_path(g, "X", "Y")
        assert path is None
        assert cost == float("inf")

    def test_self_path(self):
        g = make_triangle()
        path, cost = PathFinder().shortest_path(g, "A", "A")
        assert path == ["A"]
        assert cost == 0.0

    def test_weighted_prefers_high_weight_edge(self):
        """In A=100=B=1=C, path A→B is cheaper than A→C (via B)."""
        g = make_weighted_path()
        _, cost_ab = PathFinder().shortest_path(g, "A", "B", weighted=True)
        _, cost_ac = PathFinder().shortest_path(g, "A", "C", weighted=True)
        assert cost_ab < cost_ac

    def test_bfs_path(self):
        g = make_weighted_path()
        path, _ = PathFinder().shortest_path(g, "A", "C", weighted=False)
        assert path == ["A", "B", "C"]

    def test_all_paths_from(self):
        g = make_star()
        paths = PathFinder().all_paths_from(g, "hub", max_hops=1)
        assert set(paths.keys()) == {"L1", "L2", "L3", "L4"}


# ── NetworkEngine ─────────────────────────────────────────────────────────────

class TestNetworkEngine:
    def test_analyze_graph_returns_all_nodes(self):
        g = make_star()
        results = NetworkEngine().analyze_graph(g)
        assert set(results.keys()) == set(g.nodes.keys())

    def test_analyze_actor(self):
        g = make_star()
        result = NetworkEngine().analyze_actor(g, "hub")
        assert isinstance(result, NetworkAnalysisResult)
        assert result.node_id == "hub"

    def test_missing_actor_returns_none(self):
        g = make_star()
        assert NetworkEngine().analyze_actor(g, "nonexistent") is None

    def test_hub_top_centrality(self):
        g = make_star()
        ne = NetworkEngine()
        top = ne.top_n(g, n=1, by="degree_centrality")
        assert top[0].node_id == "hub"

    def test_cluster_members(self):
        g = make_star()
        ne = NetworkEngine()
        results = ne.analyze_graph(g)
        cluster = results["hub"].cluster_id
        members = ne.cluster_members(g, cluster)
        assert any(m.node_id == "hub" for m in members)

    def test_path(self):
        g = make_weighted_path()
        path, _ = NetworkEngine().path(g, "A", "C")
        assert path == ["A", "B", "C"]

    def test_reachable_within(self):
        g = make_star()
        reachable = NetworkEngine().reachable_within(g, "hub", max_hops=1)
        assert set(reachable.keys()) == {"L1", "L2", "L3", "L4"}

    def test_results_cached(self):
        g = make_star()
        ne = NetworkEngine()
        r1 = ne.analyze_graph(g)
        r2 = ne.analyze_graph(g)
        assert r1 is r2  # Same object from cache


# ── IdeologyEngine + NetworkEngine integration ────────────────────────────────

class TestIdeologyNetworkIntegration:
    def test_centrality_fields_populated(self):
        """When graph_result is supplied, centrality fields should not be 0."""
        g = make_star()
        ne = NetworkEngine()
        graph_result = ne.analyze_actor(g, "hub")

        actor = ActorNode(actor_id="hub", name="Hub Actor")
        metrics = IdeologyEngine().analyze(actor, graph_result=graph_result)

        assert metrics.centrality_degree > 0.0
        assert metrics.cluster_id != ""

    def test_centrality_fields_zero_without_graph(self):
        """Without graph_result, centrality fields stay at default 0.0."""
        actor = ActorNode(actor_id="solo", name="Solo Actor")
        metrics = IdeologyEngine().analyze(actor)
        assert metrics.centrality_degree == 0.0
        assert metrics.centrality_betweenness == 0.0
        assert metrics.centrality_eigenvector == 0.0
        assert metrics.cluster_id is None


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
