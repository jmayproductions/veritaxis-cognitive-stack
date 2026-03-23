"""
Velocity-Based Ideology Metrics

Cascade velocity measurement and velocity entropy for belief propagation analysis.
Tracks rate of new activations per time step and variability in propagation speeds.

Part of Phase 25-B Group 4: Cascade + Entropy Models
"""

import networkx as nx
import numpy as np
import torch
from torch_geometric_temporal.nn.recurrent import TGNConv
from transformers import BertTokenizer, BertModel
from scipy.spatial.distance import cosine
from community import community_louvain
import ndlib.models.epidemics as ep
import ndlib.models.ModelConfig as mc


class VelocityBasedIdeologyMetrics:
    """
    Cascade velocity and velocity entropy for ideological belief propagation.
    
    Core Metrics:
        - Cascade Velocity: v(t) = ΔS(t) / Δt (rate of new activations)
        - Velocity Entropy: H(V) = -Σ p_i log₂(p_i) where p_i = v_i / Σv_i
        
    Velocity measures propagation speed; velocity entropy measures speed variability.
    
    High velocity entropy: Diverse, unpredictable propagation speeds (chaotic)
    Low velocity entropy: Uniform, predictable propagation (stable)
    
    References:
        - polalgo.md lines 1960-2100
    """
    
    def __init__(self, belief_graph, text_data=None, time_steps=None):
        """
        Initialize velocity-based ideology metrics.
        
        Args:
            belief_graph: NetworkX DiGraph (actors/beliefs as nodes)
            text_data: Optional text corpus for BERT embeddings
            time_steps: Optional temporal graph snapshots
        """
        self.graph = belief_graph
        self.text_data = text_data
        self.time_steps = time_steps or []
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        self.bert_model = BertModel.from_pretrained('bert-base-uncased')
    
    def compute_velocity_entropy(self, velocities):
        """
        Compute Shannon entropy for velocity distribution.
        
        Args:
            velocities: List of cascade velocities (new activations per step)
        
        Returns:
            float: Velocity entropy in bits
        """
        # Normalize to probability distribution
        total = sum(velocities) + 1e-5
        probs = [v / total for v in velocities if v > 0]
        
        if not probs:
            return 0.0
        
        # Shannon entropy
        return -sum(p * np.log2(p) for p in probs if p > 0)
    
    def run_icm(self, graph, probabilities=None):
        """
        Simulate ICM and compute cascade velocity + velocity entropy.
        
        Returns:
            node_cascades: Dict[node, activation_count]
            velocities: List[int] - new activations per time step
            velocity_entropy: float - Shannon entropy of velocity distribution
            mean_velocity: float - average propagation speed
            peak_velocity: int - maximum activation rate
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
        
        # Compute cascade sizes per time step
        cascade_sizes = [sum(1 for _, status in it['status'].items() if status == 1) 
                        for it in iterations]
        
        # Compute velocities (new activations per step)
        velocities = [cascade_sizes[i] - cascade_sizes[i-1] if i > 0 else cascade_sizes[0]
                     for i in range(len(cascade_sizes))]
        
        # Velocity metrics
        velocity_entropy = self.compute_velocity_entropy(velocities)
        mean_velocity = np.mean(velocities)
        peak_velocity = max(velocities)
        
        # Node-level cascade counts
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return node_cascades, velocities, velocity_entropy, mean_velocity, peak_velocity, iterations
    
    def run_ltm(self, graph, thresholds=None):
        """
        Simulate LTM and compute cascade velocity + velocity entropy.
        
        Returns:
            node_cascades, velocities, velocity_entropy, mean_velocity, peak_velocity, iterations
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
        
        velocity_entropy = self.compute_velocity_entropy(velocities)
        mean_velocity = np.mean(velocities)
        peak_velocity = max(velocities)
        
        node_cascades = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return node_cascades, velocities, velocity_entropy, mean_velocity, peak_velocity, iterations
    
    def coherence_score(self):
        """
        Compute coherence using velocity stability and velocity entropy.
        
        Coherence = 0.4×velocity_stability + 0.3×(1/velocity_entropy) + 0.3×balance_ratio
        
        Returns:
            float: Coherence score (higher = more cohesive)
        """
        _, velocities, velocity_entropy, mean_velocity, _, _ = self.run_icm(self.graph)
        
        # Velocity stability (inverse of coefficient of variation)
        velocity_stability = mean_velocity / (np.std(velocities) + 1e-5)
        
        # Structural balance
        triads = nx.triadic_census(self.graph)
        balance_ratio = (triads['300'] + triads['120D'] + triads['120U']) / sum(triads.values())
        
        coherence = (
            0.4 * velocity_stability / (len(velocities) + 1e-5) +
            0.3 * (1 / (velocity_entropy + 1e-5)) +
            0.3 * balance_ratio
        )
        
        return coherence
    
    def temporal_embedding_drift(self, dynamic_graphs):
        """
        Compute temporal embeddings weighted by velocity entropy.
        
        Returns:
            embeddings: List[Tensor]
            drift: List[float] - cosine distances weighted by velocity entropy
        """
        embeddings = []
        velocity_entropies = []
        
        for graph in dynamic_graphs:
            node_cascades, velocities, velocity_entropy, _, _, _ = self.run_icm(graph)
            pagerank = nx.pagerank(graph, weight='weight')
            
            # Node features: PageRank + cascade size + velocity entropy
            node_features = torch.tensor([
                [pagerank[node], node_cascades.get(node, 0), velocity_entropy]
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
            velocity_entropies.append(velocity_entropy)
        
        # Weighted drift (emphasize high velocity entropy periods)
        drift = [
            cosine(embeddings[i].detach().numpy().flatten(),
                   embeddings[i+1].detach().numpy().flatten()) * velocity_entropies[i]
            for i in range(len(embeddings) - 1)
        ]
        
        return embeddings, drift
    
    def centrality_metrics(self):
        """
        Velocity-based centrality: nodes that drive high-velocity cascades.
        
        Returns:
            dict with velocity_centrality, pagerank, flow_centrality
        """
        node_cascades, velocities, _, _, _, _ = self.run_icm(self.graph)
        
        # Velocity centrality (nodes active during high-velocity periods)
        velocity_centrality = {node: count for node, count in node_cascades.items()}
        
        pagerank = nx.pagerank(self.graph, weight='weight')
        
        source, sink = list(self.graph.nodes)[0], list(self.graph.nodes)[-1]
        _, flow_dict = nx.maximum_flow(self.graph, source, sink, capacity='weight')
        flow_centrality = {node: sum(flow_dict[node].values()) for node in self.graph.nodes}
        
        return {
            'velocity_centrality': velocity_centrality,
            'pagerank': pagerank,
            'flow_centrality': flow_centrality
        }
