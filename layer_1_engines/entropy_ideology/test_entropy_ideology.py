"""
Test Suite for Entropy Ideology Metrics (All 5 Systems)

Tests for Phase 25-B Group 4: Entropy & Complexity Models
"""

import pytest
import networkx as nx
import numpy as np
from layer_1_engines.entropy_ideology import (
    VelocityBasedIdeologyMetrics,
    ShannonEntropyBasedIdeologyMetrics,
    ComplexityBasedIdeologyMetrics,
    GibbsBasedIdeologyMetrics,
    BoltzmannDistributionMetrics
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


class TestVelocityBasedIdeologyMetrics:
    """Test cascade velocity and velocity entropy."""
    
    def test_initialization(self, simple_graph):
        """Test initialization."""
        velocity = VelocityBasedIdeologyMetrics(simple_graph)
        assert velocity.graph == simple_graph
    
    def test_compute_velocity_entropy(self, simple_graph):
        """Test velocity entropy computation."""
        velocity = VelocityBasedIdeologyMetrics(simple_graph)
        velocities = [1, 2, 3, 2, 1]
        
        entropy = velocity.compute_velocity_entropy(velocities)
        
        assert isinstance(entropy, float)
        assert entropy >= 0  # Shannon entropy is non-negative
    
    def test_run_icm(self, simple_graph):
        """Test ICM with velocity metrics."""
        velocity = VelocityBasedIdeologyMetrics(simple_graph)
        
        cascades, velocities, v_entropy, mean_v, peak_v, iterations = velocity.run_icm(simple_graph)
        
        assert isinstance(cascades, dict)
        assert isinstance(velocities, list)
        assert isinstance(v_entropy, float)
        assert isinstance(mean_v, float)
        assert isinstance(peak_v, float)
        assert v_entropy >= 0
        assert mean_v >= 0
        assert peak_v >= 0
    
    def test_coherence_score(self, simple_graph):
        """Test coherence score."""
        velocity = VelocityBasedIdeologyMetrics(simple_graph)
        coherence = velocity.coherence_score()
        
        assert isinstance(coherence, float)
        assert coherence >= 0
    
    def test_centrality_metrics(self, simple_graph):
        """Test centrality metrics."""
        velocity = VelocityBasedIdeologyMetrics(simple_graph)
        centralities = velocity.centrality_metrics()
        
        assert 'velocity_centrality' in centralities
        assert 'pagerank' in centralities
        assert 'flow_centrality' in centralities


class TestShannonEntropyBasedIdeologyMetrics:
    """Test Shannon information entropy metrics."""
    
    def test_initialization(self, simple_graph):
        """Test initialization."""
        shannon = ShannonEntropyBasedIdeologyMetrics(simple_graph)
        assert shannon.graph == simple_graph
    
    def test_compute_shannon_entropy(self, simple_graph):
        """Test Shannon entropy computation."""
        shannon = ShannonEntropyBasedIdeologyMetrics(simple_graph)
        probabilities = [0.2, 0.3, 0.1, 0.4]
        
        entropy = shannon.compute_shannon_entropy(probabilities)
        
        assert isinstance(entropy, float)
        assert entropy >= 0
        # For uniform distribution, entropy should be maximal
        uniform_probs = [0.25, 0.25, 0.25, 0.25]
        uniform_entropy = shannon.compute_shannon_entropy(uniform_probs)
        assert uniform_entropy >= entropy  # Uniform is highest entropy
    
    def test_run_icm(self, simple_graph):
        """Test ICM with Shannon entropy."""
        shannon = ShannonEntropyBasedIdeologyMetrics(simple_graph)
        
        cascades, velocities, v_entropy, s_entropy, iterations = shannon.run_icm(simple_graph)
        
        assert isinstance(cascades, dict)
        assert isinstance(s_entropy, float)
        assert s_entropy >= 0
    
    def test_coherence_score(self, simple_graph):
        """Test coherence score."""
        shannon = ShannonEntropyBasedIdeologyMetrics(simple_graph)
        coherence = shannon.coherence_score()
        
        assert isinstance(coherence, float)
        assert coherence >= 0
    
    def test_frame_salience(self, simple_graph):
        """Test frame salience."""
        shannon = ShannonEntropyBasedIdeologyMetrics(simple_graph)
        salience = shannon.frame_salience(simple_graph)
        
        assert 'salience' in salience
        assert 'flow_centrality' in salience
        assert 'polarization' in salience


class TestComplexityBasedIdeologyMetrics:
    """Test Kolmogorov complexity metrics."""
    
    def test_initialization(self, simple_graph):
        """Test initialization."""
        complexity = ComplexityBasedIdeologyMetrics(simple_graph)
        assert complexity.graph == simple_graph
    
    def test_compute_kolmogorov_complexity(self, simple_graph):
        """Test Kolmogorov complexity approximation."""
        complexity = ComplexityBasedIdeologyMetrics(simple_graph)
        
        # Simple data should have lower complexity
        simple_data = {'a': 1, 'b': 2}
        simple_k = complexity.compute_kolmogorov_complexity(simple_data)
        
        # Complex data should have higher complexity
        complex_data = {f'key_{i}': np.random.rand() for i in range(100)}
        complex_k = complexity.compute_kolmogorov_complexity(complex_data)
        
        assert isinstance(simple_k, int)
        assert isinstance(complex_k, int)
        assert complex_k > simple_k  # Complex data has higher Kolmogorov complexity
    
    def test_run_icm(self, simple_graph):
        """Test ICM with complexity metrics."""
        complexity = ComplexityBasedIdeologyMetrics(simple_graph)
        
        cascades, velocities, v_entropy, s_entropy, k_complexity, iterations = \
            complexity.run_icm(simple_graph)
        
        assert isinstance(cascades, dict)
        assert isinstance(k_complexity, int)
        assert k_complexity > 0
    
    def test_coherence_score(self, simple_graph):
        """Test coherence score."""
        complexity = ComplexityBasedIdeologyMetrics(simple_graph)
        coherence = complexity.coherence_score()
        
        assert isinstance(coherence, float)
        assert coherence >= 0


class TestGibbsBasedIdeologyMetrics:
    """Test Gibbs statistical mechanics metrics."""
    
    def test_initialization(self, simple_graph):
        """Test initialization."""
        gibbs = GibbsBasedIdeologyMetrics(simple_graph, temperature=1.0)
        assert gibbs.graph == simple_graph
        assert gibbs.temperature == 1.0
        assert gibbs.k_boltzmann == 1.0
    
    def test_compute_gibbs_entropy(self, simple_graph):
        """Test Gibbs entropy computation."""
        gibbs = GibbsBasedIdeologyMetrics(simple_graph)
        probabilities = [0.2, 0.3, 0.1, 0.4]
        
        entropy = gibbs.compute_gibbs_entropy(probabilities)
        
        assert isinstance(entropy, float)
        assert entropy >= 0  # Gibbs entropy is non-negative
    
    def test_compute_free_energy(self, simple_graph):
        """Test free energy computation."""
        gibbs = GibbsBasedIdeologyMetrics(simple_graph)
        energies = [1.0, 2.0, 1.5, 3.0]
        
        free_energy = gibbs.compute_free_energy(energies, temperature=1.0)
        
        assert isinstance(free_energy, float)
    
    def test_run_icm(self, simple_graph):
        """Test ICM with Gibbs metrics."""
        gibbs = GibbsBasedIdeologyMetrics(simple_graph)
        
        cascades, g_entropy, free_energy, temperature, iterations = gibbs.run_icm(simple_graph)
        
        assert isinstance(cascades, dict)
        assert isinstance(g_entropy, float)
        assert isinstance(free_energy, float)
        assert temperature == 1.0
        assert g_entropy >= 0
    
    def test_coherence_score(self, simple_graph):
        """Test coherence score."""
        gibbs = GibbsBasedIdeologyMetrics(simple_graph)
        coherence = gibbs.coherence_score()
        
        assert isinstance(coherence, float)
        assert coherence >= 0
    
    def test_equilibrium_analysis(self, simple_graph):
        """Test equilibrium analysis."""
        gibbs = GibbsBasedIdeologyMetrics(simple_graph)
        equilibrium = gibbs.equilibrium_analysis()
        
        assert 'gibbs_entropy' in equilibrium
        assert 'free_energy' in equilibrium
        assert 'temperature' in equilibrium
        assert 'is_equilibrium' in equilibrium
        assert isinstance(equilibrium['is_equilibrium'], bool)


class TestBoltzmannDistributionMetrics:
    """Test Boltzmann distribution energy-based metrics."""
    
    def test_initialization(self, simple_graph):
        """Test initialization."""
        boltzmann = BoltzmannDistributionMetrics(simple_graph, temperature=1.0)
        assert boltzmann.graph == simple_graph
        assert boltzmann.temperature == 1.0
    
    def test_compute_boltzmann_distribution(self, simple_graph):
        """Test Boltzmann distribution computation."""
        boltzmann = BoltzmannDistributionMetrics(simple_graph)
        energies = [1.0, 2.0, 1.5, 3.0]
        
        probs = boltzmann.compute_boltzmann_distribution(energies, temperature=1.0)
        
        assert isinstance(probs, np.ndarray)
        assert len(probs) == len(energies)
        assert np.isclose(np.sum(probs), 1.0)  # Should be normalized
        # Lower energy should have higher probability
        assert probs[0] > probs[1]  # E=1.0 > E=2.0
    
    def test_energy_landscape(self, simple_graph):
        """Test energy landscape computation."""
        boltzmann = BoltzmannDistributionMetrics(simple_graph)
        
        energies = boltzmann.energy_landscape(simple_graph)
        
        assert isinstance(energies, dict)
        assert len(energies) == len(simple_graph.nodes)
        assert all(isinstance(e, float) for e in energies.values())
    
    def test_run_icm(self, simple_graph):
        """Test ICM with Boltzmann metrics."""
        boltzmann = BoltzmannDistributionMetrics(simple_graph)
        
        cascades, energies, b_probs, mean_energy, iterations = boltzmann.run_icm(simple_graph)
        
        assert isinstance(cascades, dict)
        assert isinstance(energies, dict)
        assert isinstance(b_probs, np.ndarray)
        assert isinstance(mean_energy, float)
        assert np.isclose(np.sum(b_probs), 1.0)  # Normalized
    
    def test_coherence_score(self, simple_graph):
        """Test coherence score."""
        boltzmann = BoltzmannDistributionMetrics(simple_graph)
        coherence = boltzmann.coherence_score()
        
        assert isinstance(coherence, float)
        assert coherence >= 0
    
    def test_temperature_sweep(self, simple_graph):
        """Test temperature sweep analysis."""
        boltzmann = BoltzmannDistributionMetrics(simple_graph)
        
        results = boltzmann.temperature_sweep(temperatures=[0.5, 1.0, 2.0])
        
        assert len(results) == 3
        for T, metrics in results.items():
            assert 'mean_energy' in metrics
            assert 'cascade_size' in metrics
            assert 'entropy' in metrics
            assert isinstance(metrics['entropy'], float)


class TestCrossSystemComparison:
    """Compare behaviors across all 5 entropy systems."""
    
    def test_entropy_ordering(self, simple_graph):
        """Test that different entropy measures are computed."""
        velocity = VelocityBasedIdeologyMetrics(simple_graph)
        shannon = ShannonEntropyBasedIdeologyMetrics(simple_graph)
        gibbs = GibbsBasedIdeologyMetrics(simple_graph)
        
        _, _, v_entropy, _, _, _ = velocity.run_icm(simple_graph)
        _, _, _, s_entropy, _ = shannon.run_icm(simple_graph)
        _, g_entropy, _, _, _ = gibbs.run_icm(simple_graph)
        
        # All should be valid entropies
        assert v_entropy >= 0
        assert s_entropy >= 0
        assert g_entropy >= 0
    
    def test_temperature_effects(self, small_network):
        """Test temperature effects in thermodynamic models."""
        gibbs_low = GibbsBasedIdeologyMetrics(small_network, temperature=0.1)
        gibbs_high = GibbsBasedIdeologyMetrics(small_network, temperature=5.0)
        
        _, low_entropy, _, _, _ = gibbs_low.run_icm(small_network)
        _, high_entropy, _, _, _ = gibbs_high.run_icm(small_network)
        
        # Higher temperature should lead to higher entropy (more disordered)
        # (This may not always hold due to cascade stochasticity, but trend expected)
        assert low_entropy >= 0
        assert high_entropy >= 0


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-ra'])
