"""
Boltzmann Distribution Metrics (Energy-Based Ideology Propagation)

Energy-based modeling of belief adoption using Boltzmann distributions.
Models ideological cascades as energy minimization processes.

Part of Phase 25-B Group 4: Cascade + Entropy Models
"""

import networkx as nx
import numpy as np
from scipy.spatial.distance import euclidean
import ndlib.models.epidemics as ep
import ndlib.models.ModelConfig as mc


class BoltzmannDistributionMetrics:
    """
    Boltzmann distribution applied to ideological belief propagation.
    
    Core Formula:
        p_i ∝ exp(-E_i / kT)
        Normalized: p_i = exp(-E_i / kT) / Z where Z = Σ exp(-E_j / kT)
        
    Energy Interpretation:
        - E_i: Resistance to belief adoption (cognitive cost, social pressure)
        - Low energy states: Easy to adopt (aligned with existing beliefs)
        - High energy states: Hard to adopt (requires cognitive restructuring)
        
    Applications:
        - Belief adoption as energy minimization
        - Temperature controls behavior:
            High T: Exploration (diverse, viral cascades)
            Low T: Exploitation (cohesive, stable cascades)
        - Energy landscape analysis (stable vs metastable ideologies)
        
    References:
        - Statistical mechanics principles
        - Simulated annealing algorithms (Kirkpatrick et al. 1983)
    """
    
    def __init__(self, belief_graph, temperature=1.0):
        """
        Initialize Boltzmann distribution metrics.
        
        Args:
            belief_graph: NetworkX DiGraph
            temperature: float - controls exploration vs exploitation
                        High: diverse/chaotic cascades
                        Low: cohesive/stable cascades
        """
        self.graph = belief_graph
        self.temperature = temperature
        self.k_boltzmann = 1.0  # Boltzmann constant
    
    def compute_boltzmann_distribution(self, energies, temperature=None):
        """
        Compute Boltzmann distribution for given energy states.
        
        p_i = exp(-E_i / kT) / Z where Z = Σ exp(-E_j / kT)
        
        Args:
            energies: List of state energies
            temperature: Optional override
        
        Returns:
            np.array: Normalized probability distribution
        """
        T = temperature or self.temperature
        
        # Unnormalized probabilities
        exp_terms = np.array([np.exp(-E / (self.k_boltzmann * T)) for E in energies])
        
        # Partition function (normalization)
        Z = np.sum(exp_terms)
        
        # Normalized probabilities
        probabilities = exp_terms / (Z + 1e-10)
        
        return probabilities
    
    def energy_landscape(self, graph):
        """
        Compute energy landscape for belief adoption.
        
        Energy definition:
            E_i = -centrality_i + resistance_i
            
            where:
                centrality: PageRank (influence)
                resistance: Degree centrality inverse (harder to reach = higher energy)
        
        Returns:
            dict: {node: energy}
        """
        pagerank = nx.pagerank(graph, weight='weight')
        degree_centrality = nx.degree_centrality(graph)
        
        energies = {}
        for node in graph.nodes:
            # High centrality = low energy (easy to activate)
            # Low degree = high energy (isolated, resistant)
            energies[node] = -pagerank[node] + (1 - degree_centrality[node])
        
        return energies
    
    def run_icm(self, graph, probabilities=None):
        """
        Simulate ICM with Boltzmann-distributed activation probabilities.
        
        Returns:
            node_cascades: Dict[node, activation_count]
            energy_landscape: Dict[node, energy]
            boltzmann_probs: np.array - state probabilities
            mean_energy: float - average system energy
            iterations: List
        """
        icm_model = ep.IndependentCascadesModel(graph)
        config = mc.Configuration()
        
        # Compute energy landscape
        energies_dict = self.energy_landscape(graph)
        energies = list(energies_dict.values())
        
        # Boltzmann distribution for edge probabilities
        edge_energies = []
        for u, v in graph.edges:
            # Edge energy = average of endpoint energies
            edge_energy = (energies_dict[u] + energies_dict[v]) / 2
            edge_energies.append(edge_energy)
        
        boltzmann_probs = self.compute_boltzmann_distribution(edge_energies, self.temperature)
        
        # Configure ICM with Boltzmann probabilities
        for idx, (u, v) in enumerate(graph.edges):
            config.add_edge_configuration("threshold", (u, v), boltzmann_probs[idx])
        
        config.add_model_parameter('fraction_infected', 0.1)
        icm_model.set_initial_status(config)
        
        iterations = icm_model.iteration_bunch(10)
        
        # Node cascades
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        # Mean energy
        mean_energy = np.mean(energies)
        
        return node_cascades, energies_dict, boltzmann_probs, mean_energy, iterations
    
    def run_ltm(self, graph, thresholds=None):
        """
        Simulate LTM with Boltzmann-distributed thresholds.
        
        Returns:
            node_cascades, energy_landscape, boltzmann_probs, mean_energy, iterations
        """
        ltm_model = ep.ThresholdModel(graph)
        config = mc.Configuration()
        
        # Energy landscape
        energies_dict = self.energy_landscape(graph)
        node_energies = [energies_dict[node] for node in graph.nodes]
        
        # Boltzmann distribution for thresholds
        boltzmann_probs = self.compute_boltzmann_distribution(node_energies, self.temperature)
        
        # Thresholds inversely related to probabilities (low prob = high threshold)
        for idx, node in enumerate(graph.nodes):
            threshold = 1 - boltzmann_probs[idx]  # Invert
            config.add_node_configuration("threshold", node, threshold)
        
        config.add_model_parameter('fraction_infected', 0.1)
        ltm_model.set_initial_status(config)
        
        iterations = ltm_model.iteration_bunch(10)
        
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        mean_energy = np.mean(node_energies)
        
        return node_cascades, energies_dict, boltzmann_probs, mean_energy, iterations
    
    def coherence_score(self):
        """
        Compute coherence via energy stability.
        
        Coherence = 0.4×(1/energy_variance) + 0.3×prob_concentration + 0.3×balance
        
        Low energy variance + concentrated probs = high coherence
        
        Returns:
            float: Coherence score
        """
        _, energies_dict, boltzmann_probs, _, _ = self.run_icm(self.graph)
        
        energies = list(energies_dict.values())
        energy_variance = np.var(energies) if energies else 1.0
        
        # Probability concentration (inverse entropy)
        prob_entropy = -np.sum(boltzmann_probs * np.log(boltzmann_probs + 1e-10))
        prob_concentration = 1 / (prob_entropy + 1e-5)
        
        triads = nx.triadic_census(self.graph)
        balance_ratio = (triads['300'] + triads['120D'] + triads['120U']) / sum(triads.values())
        
        coherence = (
            0.4 * (1 / (energy_variance + 1e-5)) +
            0.3 * prob_concentration +
            0.3 * balance_ratio
        )
        
        return coherence
    
    def temperature_sweep(self, temperatures=None):
        """
        Analyze system behavior across temperature range.
        
        Args:
            temperatures: List of temperatures to test (default: [0.1, 0.5, 1.0, 2.0, 5.0])
        
        Returns:
            dict: {temperature: {mean_energy, cascade_size, entropy}}
        """
        if temperatures is None:
            temperatures = [0.1, 0.5, 1.0, 2.0, 5.0]
        
        results = {}
        
        for T in temperatures:
            self.temperature = T
            _, energies_dict, boltzmann_probs, mean_energy, iterations = self.run_icm(self.graph)
            
            # Cascade size
            cascade_sizes = [sum(1 for _, status in it['status'].items() if status == 1)
                            for it in iterations]
            avg_cascade_size = np.mean(cascade_sizes)
            
            # Entropy
            entropy = -np.sum(boltzmann_probs * np.log(boltzmann_probs + 1e-10))
            
            results[T] = {
                'mean_energy': mean_energy,
                'cascade_size': avg_cascade_size,
                'entropy': entropy
            }
        
        return results
    
    def polarization_index(self, ideology_vectors):
        """
        Measure polarization using energy gaps + distances.
        
        Returns:
            float: Polarization index
        """
        _, energies_dict, _, _, _ = self.run_icm(self.graph)
        
        energies = list(energies_dict.values())
        energy_range = max(energies) - min(energies) if energies else 0
        
        distances = [euclidean(v1, v2) for i, v1 in enumerate(ideology_vectors)
                    for v2 in ideology_vectors[i+1:]]
        mean_distance = sum(distances) / len(distances) if distances else 0
        
        return 0.5 * energy_range + 0.5 * mean_distance
