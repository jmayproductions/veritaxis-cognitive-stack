"""
Shannon Entropy-Based Ideology Metrics

Information-theoretic entropy measures for belief adoption diversity and system unpredictability.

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


class ShannonEntropyBasedIdeologyMetrics:
    """
    Shannon entropy for ideological belief propagation analysis.
    
    Core Formula:
        H(X) = -Σ p(x_i) log₂(p(x_i))
        
    Applications:
        - Belief adoption entropy (diversity of activation patterns)
        - Community entropy (intra-group vs cross-group diversity)
        - Entropy-weighted drift (emphasize chaotic shifts)
        - Entropy centrality (nodes that reduce system uncertainty)
        
    High entropy: Diverse, unpredictable belief patterns (fragmented system)
    Low entropy: Concentrated, predictable patterns (cohesive system)
    
    References:
        - Shannon (1948): "A Mathematical Theory of Communication"
        - polalgo.md lines 2309-2500
    """
    
    def __init__(self, belief_graph, text_data=None, time_steps=None):
        """
        Initialize Shannon entropy-based ideology metrics.
        
        Args:
            belief_graph: NetworkX DiGraph
            text_data: Optional text corpus for BERT embeddings
            time_steps: Optional temporal graph snapshots
        """
        self.graph = belief_graph
        self.text_data = text_data
        self.time_steps = time_steps or []
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        self.bert_model = BertModel.from_pretrained('bert-base-uncased')
    
    def compute_shannon_entropy(self, probabilities):
        """
        Compute Shannon entropy for a probability distribution.
        
        Args:
            probabilities: List of probabilities (must sum to 1)
        
        Returns:
            float: Shannon entropy in bits
        """
        probabilities = [p for p in probabilities if p > 0]
        if not probabilities:
            return 0.0
        return -sum(p * np.log2(p) for p in probabilities)
    
    def run_icm(self, graph, probabilities=None):
        """
        Simulate ICM and compute Shannon entropy metrics.
        
        Returns:
            node_cascades: Dict[node, activation_count]
            velocities: List[int] - new activations per step
            velocity_entropy: float - entropy of velocity distribution
            shannon_entropy: float - entropy of cascade state distribution
            iterations: List of simulation steps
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
        
        # Cascade sizes per time step
        cascade_sizes = [sum(1 for _, status in it['status'].items() if status == 1)
                        for it in iterations]
        
        # Velocities
        velocities = [cascade_sizes[i] - cascade_sizes[i-1] if i > 0 else cascade_sizes[0]
                     for i in range(len(cascade_sizes))]
        
        # Velocity entropy
        velocity_probs = [v / (sum(velocities) + 1e-5) for v in velocities if v > 0]
        velocity_entropy = self.compute_shannon_entropy(velocity_probs)
        
        # State entropy (activation probability across time steps)
        state_probs = [size / len(graph.nodes) for size in cascade_sizes]
        shannon_entropy = self.compute_shannon_entropy(state_probs)
        
        # Node-level cascades
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return node_cascades, velocities, velocity_entropy, shannon_entropy, iterations
    
    def run_ltm(self, graph, thresholds=None):
        """
        Simulate LTM and compute Shannon entropy metrics.
        
        Returns:
            node_cascades, velocities, velocity_entropy, shannon_entropy, iterations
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
        
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return node_cascades, velocities, velocity_entropy, shannon_entropy, iterations
    
    def coherence_score(self):
        """
        Compute coherence using Shannon entropy stability and structural balance.
        
        Coherence = 0.4×(1/shannon_entropy) + 0.3×(1/velocity_entropy) + 0.3×balance
        
        Returns:
            float: Coherence score (higher = more cohesive)
        """
        _, _, velocity_entropy, shannon_entropy, _ = self.run_icm(self.graph)
        
        # Structural balance
        triads = nx.triadic_census(self.graph)
        balance_ratio = (triads['300'] + triads['120D'] + triads['120U']) / sum(triads.values())
        
        coherence = (
            0.4 * (1 / (shannon_entropy + 1e-5)) +
            0.3 * (1 / (velocity_entropy + 1e-5)) +
            0.3 * balance_ratio
        )
        
        return coherence
    
    def temporal_embedding_drift(self, dynamic_graphs):
        """
        Track embedding drift weighted by Shannon entropy.
        
        Returns:
            embeddings: List[Tensor]
            drift: List[float] - cosine distances
        """
        embeddings = []
        
        for graph in dynamic_graphs:
            node_cascades, _, _, shannon_entropy, _ = self.run_icm(graph)
            pagerank = nx.pagerank(graph, weight='weight')
            
            node_features = torch.tensor([
                [pagerank[node], node_cascades.get(node, 0), shannon_entropy]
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
        
        drift = [
            cosine(embeddings[i].detach().numpy().flatten(),
                   embeddings[i+1].detach().numpy().flatten())
            for i in range(len(embeddings) - 1)
        ]
        
        return embeddings, drift
    
    def centrality_metrics(self):
        """
        Entropy centrality: nodes that reduce Shannon entropy.
        
        Returns:
            dict with entropy_centrality, pagerank, flow_centrality
        """
        node_cascades, _, _, shannon_entropy, _ = self.run_icm(self.graph)
        
        # Entropy centrality (nodes contributing to low entropy = high centrality)
        entropy_centrality = {node: count / (shannon_entropy + 1e-5) 
                             for node, count in node_cascades.items()}
        
        pagerank = nx.pagerank(self.graph, weight='weight')
        
        source, sink = list(self.graph.nodes)[0], list(self.graph.nodes)[-1]
        _, flow_dict = nx.maximum_flow(self.graph, source, sink, capacity='weight')
        flow_centrality = {node: sum(flow_dict[node].values()) for node in self.graph.nodes}
        
        return {
            'entropy_centrality': entropy_centrality,
            'pagerank': pagerank,
            'flow_centrality': flow_centrality
        }
    
    def frame_salience(self, discourse_graph):
        """
        Detect salient frames with low Shannon entropy (predictable adoption).
        
        Returns:
            dict with salience, flow_centrality, polarization
        """
        node_cascades, _, _, shannon_entropy, _ = self.run_icm(discourse_graph)
        
        source, sink = list(discourse_graph.nodes)[0], list(discourse_graph.nodes)[-1]
        _, flow_dict = nx.maximum_flow(discourse_graph, source, sink, capacity='weight')
        flow_centrality = {node: sum(flow_dict[node].values()) for node in discourse_graph.nodes}
        
        communities = community_louvain.best_partition(discourse_graph)
        rwc_scores = {}
        for node in discourse_graph.nodes:
            neighbors = list(discourse_graph.neighbors(node))
            if neighbors:
                cross_edges = sum(1 for n in neighbors if communities[node] != communities[n])
                rwc_scores[node] = cross_edges / len(neighbors)
            else:
                rwc_scores[node] = 0
        
        return {
            'salience': node_cascades,
            'flow_centrality': flow_centrality,
            'polarization': rwc_scores
        }
    
    def polarization_index(self, ideology_vectors):
        """
        Measure polarization via entropy gaps and embedding distances.
        
        Returns:
            float: Polarization index
        """
        source, sink = list(self.graph.nodes)[0], list(self.graph.nodes)[-1]
        cut_value, _ = nx.minimum_cut(self.graph, source, sink, capacity='weight')
        
        distances = [euclidean(v1, v2) for i, v1 in enumerate(ideology_vectors)
                    for v2 in ideology_vectors[i+1:]]
        mean_distance = sum(distances) / len(distances) if distances else 0
        
        return 0.5 * (1 / (cut_value + 1e-5)) + 0.5 * mean_distance
