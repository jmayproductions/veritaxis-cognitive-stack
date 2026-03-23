"""
Test Suite for Cascade Ideology Metrics (LTM + ICM)

Tests for Phase 25-B Group 4: Cascade Models
"""

import pytest
import networkx as nx
import numpy as np
from layer_1_engines.cascade_ideology import (
    LTMBasedIdeologyMetrics,
    ICMBasedIdeologyMetrics
)


@pytest.fixture
def simple_graph():
    """Create a simple test graph."""
    G = nx.DiGraph()
    G.add_edges_from([
        (0, 1, {'weight': 0.5}),
        (1, 2, {'weight': 0.3}),
        (2, 3, {'weight': 0.4}),
        (3, 0, {'weight': 0.2}),
        (0, 2, {'weight': 0.6}),
    ])
    return G


@pytest.fixture
def small_network():
    """Create a small network for testing."""
    G = nx.DiGraph()
    for i in range(10):
        for j in range(i+1, min(i+3, 10)):
            G.add_edge(i, j, weight=np.random.uniform(0.1, 0.5))
    return G


class TestLTMBasedIdeologyMetrics:
    """Test Linear Threshold Model metrics."""
    
    def test_initialization(self, simple_graph):
        """Test LTM initialization."""
        ltm = LTMBasedIdeologyMetrics(simple_graph)
        assert ltm.graph == simple_graph
        assert ltm.tokenizer is not None
        assert ltm.bert_model is not None
    
    def test_run_ltm(self, simple_graph):
        """Test LTM simulation."""
        ltm = LTMBasedIdeologyMetrics(simple_graph)
        cascade_sizes, iterations = ltm.run_ltm(simple_graph)
        
        assert isinstance(cascade_sizes, dict)
        assert len(cascade_sizes) == len(simple_graph.nodes)
        assert len(iterations) > 0
        # All cascade counts should be non-negative
        assert all(count >= 0 for count in cascade_sizes.values())
    
    def test_run_ltm_with_thresholds(self, simple_graph):
        """Test LTM with custom thresholds."""
        ltm = LTMBasedIdeologyMetrics(simple_graph)
        thresholds = {node: 0.3 for node in simple_graph.nodes}
        cascade_sizes, iterations = ltm.run_ltm(simple_graph, thresholds=thresholds)
        
        assert isinstance(cascade_sizes, dict)
        assert len(cascade_sizes) == len(simple_graph.nodes)
    
    def test_coherence_score(self, simple_graph):
        """Test coherence score computation."""
        ltm = LTMBasedIdeologyMetrics(simple_graph)
        coherence = ltm.coherence_score()
        
        assert isinstance(coherence, float)
        assert coherence >= 0  # Should be non-negative
    
    def test_temporal_embedding_drift(self, small_network):
        """Test temporal embedding drift."""
        ltm = LTMBasedIdeologyMetrics(small_network)
        
        # Create 3 time steps
        dynamic_graphs = [small_network for _ in range(3)]
        text_data = {node: f"node {node} ideology" for node in small_network.nodes}
        
        embeddings, drift = ltm.temporal_embedding_drift(dynamic_graphs)
        
        assert len(embeddings) == 3
        assert isinstance(drift, list)
        assert len(drift) == 2  # n-1 drift measurements for n time steps
    
    def test_centrality_metrics(self, simple_graph):
        """Test centrality metrics computation."""
        ltm = LTMBasedIdeologyMetrics(simple_graph)
        centralities = ltm.centrality_metrics()
        
        assert 'ltm_centrality' in centralities
        assert 'pagerank' in centralities
        assert 'flow_centrality' in centralities
        assert all(len(c) == len(simple_graph.nodes) for c in centralities.values())
    
    def test_frame_salience(self, simple_graph):
        """Test frame salience computation."""
        ltm = LTMBasedIdeologyMetrics(simple_graph)
        discourse_graph = simple_graph.copy()
        
        salience = ltm.frame_salience(discourse_graph)
        
        assert 'salience' in salience
        assert 'flow_centrality' in salience
        assert 'polarization' in salience
    
    def test_polarization_index(self, simple_graph):
        """Test polarization index."""
        ltm = LTMBasedIdeologyMetrics(simple_graph)
        
        # Create random ideology vectors
        ideology_vectors = [np.random.rand(10) for _ in range(len(simple_graph.nodes))]
        
        polarization = ltm.polarization_index(ideology_vectors)
        
        assert isinstance(polarization, float)
        assert polarization >= 0


class TestICMBasedIdeologyMetrics:
    """Test Independent Cascade Model metrics."""
    
    def test_initialization(self, simple_graph):
        """Test ICM initialization."""
        icm = ICMBasedIdeologyMetrics(simple_graph)
        assert icm.graph == simple_graph
        assert icm.tokenizer is not None
        assert icm.bert_model is not None
    
    def test_run_icm(self, simple_graph):
        """Test ICM simulation."""
        icm = ICMBasedIdeologyMetrics(simple_graph)
        cascade_sizes, iterations = icm.run_icm(simple_graph)
        
        assert isinstance(cascade_sizes, dict)
        assert len(cascade_sizes) == len(simple_graph.nodes)
        assert len(iterations) > 0
        assert all(count >= 0 for count in cascade_sizes.values())
    
    def test_run_icm_with_probabilities(self, simple_graph):
        """Test ICM with custom probabilities."""
        icm = ICMBasedIdeologyMetrics(simple_graph)
        probabilities = {(u, v): 0.2 for u, v in simple_graph.edges}
        cascade_sizes, iterations = icm.run_icm(simple_graph, probabilities=probabilities)
        
        assert isinstance(cascade_sizes, dict)
        assert len(cascade_sizes) == len(simple_graph.nodes)
    
    def test_coherence_score(self, simple_graph):
        """Test coherence score computation."""
        icm = ICMBasedIdeologyMetrics(simple_graph)
        coherence = icm.coherence_score()
        
        assert isinstance(coherence, float)
        assert coherence >= 0
    
    def test_temporal_embedding_drift(self, small_network):
        """Test temporal embedding drift."""
        icm = ICMBasedIdeologyMetrics(small_network)
        
        dynamic_graphs = [small_network for _ in range(3)]
        text_data = {node: f"node {node} ideology" for node in small_network.nodes}
        
        embeddings, drift = icm.temporal_embedding_drift(dynamic_graphs)
        
        assert len(embeddings) == 3
        assert isinstance(drift, list)
        assert len(drift) == 2
    
    def test_centrality_metrics(self, simple_graph):
        """Test centrality metrics computation."""
        icm = ICMBasedIdeologyMetrics(simple_graph)
        centralities = icm.centrality_metrics()
        
        assert 'icm_centrality' in centralities
        assert 'pagerank' in centralities
        assert 'flow_centrality' in centralities
    
    def test_frame_salience(self, simple_graph):
        """Test frame salience computation."""
        icm = ICMBasedIdeologyMetrics(simple_graph)
        discourse_graph = simple_graph.copy()
        
        salience = icm.frame_salience(discourse_graph)
        
        assert 'salience' in salience
        assert 'flow_centrality' in salience
        assert 'polarization' in salience
    
    def test_polarization_index(self, simple_graph):
        """Test polarization index."""
        icm = ICMBasedIdeologyMetrics(simple_graph)
        
        ideology_vectors = [np.random.rand(10) for _ in range(len(simple_graph.nodes))]
        
        polarization = icm.polarization_index(ideology_vectors)
        
        assert isinstance(polarization, float)
        assert polarization >= 0


class TestLTMvsICM:
    """Compare LTM and ICM behaviors."""
    
    def test_deterministic_vs_probabilistic(self, simple_graph):
        """Test that LTM (deterministic) and ICM (probabilistic) produce different results."""
        ltm = LTMBasedIdeologyMetrics(simple_graph)
        icm = ICMBasedIdeologyMetrics(simple_graph)
        
        ltm_cascades, _ = ltm.run_ltm(simple_graph)
        icm_cascades, _ = icm.run_icm(simple_graph)
        
        # Both should produce valid cascades
        assert len(ltm_cascades) == len(icm_cascades)
        
        # Results may differ due to different mechanisms
        # (This is expected behavior, not asserting equality)
    
    def test_coherence_comparison(self, small_network):
        """Compare coherence scores between LTM and ICM."""
        ltm = LTMBasedIdeologyMetrics(small_network)
        icm = ICMBasedIdeologyMetrics(small_network)
        
        ltm_coherence = ltm.coherence_score()
        icm_coherence = icm.coherence_score()
        
        # Both should produce valid coherence scores
        assert isinstance(ltm_coherence, float)
        assert isinstance(icm_coherence, float)
        assert ltm_coherence >= 0
        assert icm_coherence >= 0


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-ra'])
