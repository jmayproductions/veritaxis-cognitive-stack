"""
Complexity-Based Ideology Metrics (Kolmogorov Complexity)

Algorithmic complexity measures via compression-based approximation.
Quantifies minimal description length of belief patterns.

Part of Phase 25-B Group 4: Cascade + Entropy Models
"""

import networkx as nx
import numpy as np
import torch
from torch_geometric_temporal.nn.recurrent import TGNConv
from transformers import BertTokenizer, BertModel
from scipy.spatial.distance import cosine, euclidean
from community import community_louvain
import ndlib.models.epidemics as ep
import ndlib.models.ModelConfig as mc
import zlib
import json


class ComplexityBasedIdeologyMetrics:
    """
    Kolmogorov complexity (algorithmic complexity) for belief propagation.
    
    Core Concept:
        K(s) = min{|p| : U(p) = s} (length of shortest program generating s)
        
    Approximation (incomputable in general):
        K(s) ≈ len(zlib.compress(s)) (compression-based proxy)
        
    Applications:
        - Belief adoption complexity (low = regular patterns, high = irregular)
        - Temporal complexity drift (track state complexity changes)
        - Complexity centrality (nodes that simplify network descriptions)
        
    Low complexity: Simple, cohesive belief patterns (e.g., uniform adoption)
    High complexity: Diverse, irregular patterns (e.g., fragmented system)
    
    References:
        - Kolmogorov (1965): "Three Approaches to Information"
        - polalgo.md lines 2616-2850
    """
    
    def __init__(self, belief_graph, text_data=None, time_steps=None):
        """
        Initialize complexity-based ideology metrics.
        
        Args:
            belief_graph: NetworkX DiGraph
            text_data: Optional text corpus
            time_steps: Optional temporal snapshots
        """
        self.graph = belief_graph
        self.text_data = text_data
        self.time_steps = time_steps or []
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        self.bert_model = BertModel.from_pretrained('bert-base-uncased')
    
    def compute_shannon_entropy(self, probabilities):
        """Compute Shannon entropy for comparison."""
        probabilities = [p for p in probabilities if p > 0]
        if not probabilities:
            return 0.0
        return -sum(p * np.log2(p) for p in probabilities)
    
    def compute_kolmogorov_complexity(self, data):
        """
        Approximate Kolmogorov complexity using zlib compression.
        
        Args:
            data: Dict, list, or string to compress
        
        Returns:
            int: Compressed length in bytes (proxy for K(s))
        """
        if isinstance(data, (dict, list)):
            data = json.dumps(data, sort_keys=True)
        
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        compressed = zlib.compress(data)
        return len(compressed)
    
    def run_icm(self, graph, probabilities=None):
        """
        Simulate ICM and compute Kolmogorov complexity metrics.
        
        Returns:
            node_cascades: Dict[node, activation_count]
            velocities: List[int]
            velocity_entropy: float
            shannon_entropy: float
            kolmogorov_complexity: int - compressed cascade state length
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
        
        # Cascade sizes
        cascade_sizes = [sum(1 for _, status in it['status'].items() if status == 1)
                        for it in iterations]
        
        # Velocities
        velocities = [cascade_sizes[i] - cascade_sizes[i-1] if i > 0 else cascade_sizes[0]
                     for i in range(len(cascade_sizes))]
        
        # Velocity entropy
        velocity_probs = [v / (sum(velocities) + 1e-5) for v in velocities if v > 0]
        velocity_entropy = self.compute_shannon_entropy(velocity_probs)
        
        # Shannon entropy
        state_probs = [size / len(graph.nodes) for size in cascade_sizes]
        shannon_entropy = self.compute_shannon_entropy(state_probs)
        
        # Kolmogorov complexity (compressed cascade states)
        cascade_states = [it['status'] for it in iterations]
        kolmogorov_complexity = self.compute_kolmogorov_complexity(cascade_states)
        
        # Node cascades
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return node_cascades, velocities, velocity_entropy, shannon_entropy, kolmogorov_complexity, iterations
    
    def run_ltm(self, graph, thresholds=None):
        """
        Simulate LTM and compute complexity metrics.
        
        Returns:
            node_cascades, velocities, velocity_entropy, shannon_entropy, kolmogorov_complexity, iterations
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
        
        velocities = [cascade_sizes[i] - cascade_sizes[i-1] if i > 0 else cascade_sizes[0]
                     for i in range(len(cascade_sizes))]
        
        velocity_probs = [v / (sum(velocities) + 1e-5) for v in velocities if v > 0]
        velocity_entropy = self.compute_shannon_entropy(velocity_probs)
        
        state_probs = [size / len(graph.nodes) for size in cascade_sizes]
        shannon_entropy = self.compute_shannon_entropy(state_probs)
        
        cascade_states = [it['status'] for it in iterations]
        kolmogorov_complexity = self.compute_kolmogorov_complexity(cascade_states)
        
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return node_cascades, velocities, velocity_entropy, shannon_entropy, kolmogorov_complexity, iterations
    
    def coherence_score(self):
        """
        Compute coherence using complexity stability and Shannon entropy.
        
        Coherence = 0.4×complexity_stability + 0.3×(1/shannon_entropy) + 0.3×balance
        
        Complexity stability = 1 / kolmogorov_complexity (lower = more cohesive)
        
        Returns:
            float: Coherence score
        """
        _, _, _, shannon_entropy, kolmogorov_complexity, _ = self.run_icm(self.graph)
        
        complexity_stability = 1 / (kolmogorov_complexity + 1e-5)
        
        triads = nx.triadic_census(self.graph)
        balance_ratio = (triads['300'] + triads['120D'] + triads['120U']) / sum(triads.values())
        
        coherence = (
            0.4 * complexity_stability +
            0.3 * (1 / (shannon_entropy + 1e-5)) +
            0.3 * balance_ratio
        )
        
        return coherence
    
    def temporal_embedding_drift(self, dynamic_graphs):
        """
        Track embedding drift weighted by Kolmogorov complexity.
        
        Returns:
            embeddings: List[Tensor]
            drift: List[float]
            complexity: List[int] - complexity progression over time
        """
        embeddings = []
        complexities = []
        
        for graph in dynamic_graphs:
            node_cascades, _, _, shannon_entropy, kolmogorov_complexity, _ = self.run_icm(graph)
            pagerank = nx.pagerank(graph, weight='weight')
            
            node_features = torch.tensor([
                [pagerank[node], node_cascades.get(node, 0), 
                 shannon_entropy, kolmogorov_complexity]
                for node in graph.nodes
            ], dtype=torch.float)
            
            if self.text_data:
                inputs = self.tokenizer(self.text_data, return_tensors='pt', padding=True, truncation=True)
                with torch.no_grad():
                    text_embeddings = self.bert_model(**inputs).last_hidden_state.mean(dim=1)
            else:
                text_embeddings = torch.zeros((1, 768))
            
            edge_index = torch.tensor(list(graph.edges)).t().contiguous()
            tgn_conv = TGNConv(in_channels=node_features.shape[1], out_channels=128)
            graph_embeddings = tgn_conv(node_features, edge_index)
            
            combined = torch.cat([graph_embeddings.mean(dim=0, keepdim=True), text_embeddings], dim=-1)
            embeddings.append(combined)
            complexities.append(kolmogorov_complexity)
        
        # Complexity-weighted drift
        drift = [
            cosine(embeddings[i].detach().numpy().flatten(),
                   embeddings[i+1].detach().numpy().flatten()) * complexities[i]
            for i in range(len(embeddings) - 1)
        ]
        
        return embeddings, drift, complexities
    
    def centrality_metrics(self):
        """
        Complexity centrality: nodes that reduce algorithmic complexity.
        
        Returns:
            dict with complexity_centrality, pagerank, flow_centrality
        """
        node_cascades, _, _, _, kolmogorov_complexity, _ = self.run_icm(self.graph)
        
        # Complexity centrality (inverse complexity = simplifying influence)
        complexity_centrality = {node: count / (kolmogorov_complexity + 1e-5)
                                for node, count in node_cascades.items()}
        
        pagerank = nx.pagerank(self.graph, weight='weight')
        
        source, sink = list(self.graph.nodes)[0], list(self.graph.nodes)[-1]
        _, flow_dict = nx.maximum_flow(self.graph, source, sink, capacity='weight')
        flow_centrality = {node: sum(flow_dict[node].values()) for node in self.graph.nodes}
        
        return {
            'complexity_centrality': complexity_centrality,
            'pagerank': pagerank,
            'flow_centrality': flow_centrality
        }
