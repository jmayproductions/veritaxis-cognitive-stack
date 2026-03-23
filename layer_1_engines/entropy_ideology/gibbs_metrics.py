"""
Gibbs-Based Ideology Metrics (Statistical Mechanics)

Statistical mechanics approach to ideological belief propagation.
Models ideologies as thermodynamic systems with entropy, energy, and temperature.

Part of Phase 25-B Group 4: Cascade + Entropy Models
"""

import networkx as nx
import numpy as np
from scipy.spatial.distance import euclidean
import ndlib.models.epidemics as ep
import ndlib.models.ModelConfig as mc


class GibbsBasedIdeologyMetrics:
    """
    Gibbs entropy from statistical mechanics applied to ideological systems.
    
    Core Concept:
        S = -k Σ p_i ln(p_i) (Gibbs entropy, natural logarithm)
        
    Thermodynamic Analogies:
        - Beliefs = States
        - Activation probability = Boltzmann distribution
        - Temperature = System disorder (high T = chaotic, low T = ordered)
        - Free energy = System stability
        
    Applications:
        - Ideological "temperature" measurement
        - Equilibrium analysis (stable vs metastable ideologies)
        - Partition function (normalization for state probabilities)
        
    References:
        - Jaynes (1957): "Information Theory and Statistical Mechanics"
        - Statistical mechanics principles adapted to social networks
    """
    
    def __init__(self, belief_graph, temperature=1.0):
        """
        Initialize Gibbs-based ideology metrics.
        
        Args:
            belief_graph: NetworkX DiGraph
            temperature: float - system temperature parameter (default: 1.0)
                        High T: disordered/diverse beliefs
                        Low T: ordered/cohesive beliefs
        """
        self.graph = belief_graph
        self.temperature = temperature
        self.k_boltzmann = 1.0  # Boltzmann constant (normalize to 1)
    
    def compute_gibbs_entropy(self, probabilities):
        """
        Compute Gibbs entropy.
        
        S = -k Σ p_i ln(p_i)
        
        Args:
            probabilities: List of state probabilities
        
        Returns:
            float: Gibbs entropy (natural logarithm)
        """
        probabilities = [p for p in probabilities if p > 0]
        if not probabilities:
            return 0.0
        
        return -self.k_boltzmann * sum(p * np.log(p) for p in probabilities)
    
    def compute_free_energy(self, energies, temperature=None):
        """
        Compute Helmholtz free energy.
        
        F = -kT ln(Z) where Z = Σ exp(-E_i / kT) (partition function)
        
        Args:
            energies: List of state energies
            temperature: Optional override for system temperature
        
        Returns:
            float: Free energy
        """
        T = temperature or self.temperature
        
        # Partition function
        Z = sum(np.exp(-E / (self.k_boltzmann * T)) for E in energies)
        
        # Free energy
        F = -self.k_boltzmann * T * np.log(Z + 1e-10)
        
        return F
    
    def run_icm(self, graph, probabilities=None):
        """
        Simulate ICM and compute Gibbs entropy + thermodynamic metrics.
        
        Returns:
            node_cascades: Dict[node, activation_count]
            gibbs_entropy: float - thermodynamic entropy
            free_energy: float - system stability measure
            temperature: float - effective temperature
            iterations: List
        """
        icm_model = ep.IndependentCascadesModel(graph)
        config = mc.Configuration()
        
        if probabilities is None:
            probabilities = {(u, v): np.random.uniform(0.1, 0.3) for u, v in graph.edges}
        
        for u, v in graph.edges:
            config.add_edge_configuration("threshold", (u, v), probabilities.get((u, v), 0.1))
        
        config.add_model_parameter('fraction_infected', 0.1)
        icm_model.set_initial_status(config)
        
        iterations = icm_model.iteration_bunch(10)
        
        # State probabilities (fraction of nodes active per time step)
        cascade_sizes = [sum(1 for _, status in it['status'].items() if status == 1)
                        for it in iterations]
        
        state_probs = [size / len(graph.nodes) for size in cascade_sizes if size > 0]
        
        # Gibbs entropy
        gibbs_entropy = self.compute_gibbs_entropy(state_probs)
        
        # Energy model: higher activation = lower energy (stable states)
        energies = [-size for size in cascade_sizes]  # Negative for stability convention
        
        # Free energy
        free_energy = self.compute_free_energy(energies, self.temperature)
        
        # Node cascades
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return node_cascades, gibbs_entropy, free_energy, self.temperature, iterations
    
    def run_ltm(self, graph, thresholds=None):
        """
        Simulate LTM and compute Gibbs metrics.
        
        Returns:
            node_cascades, gibbs_entropy, free_energy, temperature, iterations
        """
        ltm_model = ep.ThresholdModel(graph)
        config = mc.Configuration()
        
        if thresholds is None:
            thresholds = {node: np.random.uniform(0.1, 0.5) for node in graph.nodes}
        
        for node in graph.nodes:
            config.add_node_configuration("threshold", node, thresholds[node])
        
        config.add_model_parameter('fraction_infected', 0.1)
        ltm_model.set_initial_status(config)
        
        iterations = ltm_model.iteration_bunch(10)
        
        cascade_sizes = [sum(1 for _, status in it['status'].items() if status == 1)
                        for it in iterations]
        
        state_probs = [size / len(graph.nodes) for size in cascade_sizes if size > 0]
        gibbs_entropy = self.compute_gibbs_entropy(state_probs)
        
        energies = [-size for size in cascade_sizes]
        free_energy = self.compute_free_energy(energies, self.temperature)
        
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return node_cascades, gibbs_entropy, free_energy, self.temperature, iterations
    
    def coherence_score(self):
        """
        Compute coherence using Gibbs entropy and free energy.
        
        Coherence = 0.4×(1/gibbs_entropy) + 0.3×(-free_energy) + 0.3×balance
        
        Low Gibbs entropy + negative free energy = high coherence (stable, ordered)
        
        Returns:
            float: Coherence score
        """
        _, gibbs_entropy, free_energy, _, _ = self.run_icm(self.graph)
        
        triads = nx.triadic_census(self.graph)
        balance_ratio = (triads['300'] + triads['120D'] + triads['120U']) / sum(triads.values())
        
        coherence = (
            0.4 * (1 / (gibbs_entropy + 1e-5)) +
            0.3 * (-free_energy / (abs(free_energy) + 1e-5)) +  # Normalize
            0.3 * balance_ratio
        )
        
        return coherence
    
    def equilibrium_analysis(self):
        """
        Analyze thermodynamic equilibrium of ideology.
        
        Returns:
            dict with:
                - gibbs_entropy: thermodynamic disorder
                - free_energy: stability measure
                - temperature: effective temperature
                - is_equilibrium: bool (low entropy + stable free energy)
        """
        _, gibbs_entropy, free_energy, temperature, _ = self.run_icm(self.graph)
        
        # Heuristic: equilibrium if entropy < 1 and free energy < 0
        is_equilibrium = (gibbs_entropy < 1.0) and (free_energy < 0)
        
        return {
            'gibbs_entropy': gibbs_entropy,
            'free_energy': free_energy,
            'temperature': temperature,
            'is_equilibrium': is_equilibrium
        }
    
    def polarization_index(self, ideology_vectors):
        """
        Measure polarization using Gibbs entropy + embedding distances.
        
        High entropy + large distances = high polarization
        
        Returns:
            float: Polarization index
        """
        _, gibbs_entropy, _, _, _ = self.run_icm(self.graph)
        
        distances = [euclidean(v1, v2) for i, v1 in enumerate(ideology_vectors)
                    for v2 in ideology_vectors[i+1:]]
        mean_distance = sum(distances) / len(distances) if distances else 0
        
        return 0.5 * gibbs_entropy + 0.5 * mean_distance
