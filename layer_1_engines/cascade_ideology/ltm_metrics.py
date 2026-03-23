"""
Linear Threshold Model (LTM) for Ideology Metrics

Deterministic threshold-based cascade model for belief propagation in social networks.
Node activates when cumulative weighted influence from active neighbors exceeds threshold.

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


class LTMBasedIdeologyMetrics:
    """
    Linear Threshold Model (LTM) for ideological belief propagation.
    
    Core Algorithm:
        Node v activates when: Σ(u∈N(v), u active) w(u,v) ≥ θ_v
        
    Parameters:
        - w(u,v): Edge weight (influence strength from X interactions, co-endorsements)
        - θ_v: Activation threshold (ideological rigidity, stance consistency)
        - N(v): Neighbors of node v in belief network
        
    Characteristics:
        - Deterministic cascades (cumulative influence)
        - Network topology drives propagation
        - Multi-step evolution tracking
        - Community reinforcement vs cross-cluster barriers
        
    References:
        - Granovetter (1978): "Threshold Models of Collective Behavior"
        - polalgo.md lines 1190-1420
    """
    
    def __init__(self, belief_graph, text_data=None, time_steps=None):
        """
        Initialize LTM-based ideology metrics.
        
        Args:
            belief_graph: NetworkX DiGraph (actors/beliefs as nodes, influence as edges)
            text_data: Optional text corpus for BERT embeddings
            time_steps: Optional temporal graph snapshots for drift analysis
        """
        self.graph = belief_graph
        self.text_data = text_data
        self.time_steps = time_steps or []
        
        # Initialize BERT for text embeddings
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        self.bert_model = BertModel.from_pretrained('bert-base-uncased')
    
    def run_ltm(self, graph, thresholds=None):
        """
        Simulate Linear Threshold Model cascade using NDlib.
        
        Args:
            graph: NetworkX graph for cascade simulation
            thresholds: Dict[node, float] activation thresholds (0-1)
                       If None, random thresholds uniform(0.1, 0.5)
        
        Returns:
            cascade_sizes: Dict[node, int] - number of time steps node was active
            iterations: List of simulation steps with node states
        """
        # Initialize LTM model
        ltm_model = ep.ThresholdModel(graph)
        config = mc.Configuration()
        
        # Set node thresholds (random or property-based)
        if thresholds is None:
            thresholds = {node: np.random.uniform(0.1, 0.5) for node in graph.nodes}
        
        for node in graph.nodes:
            config.add_node_configuration("threshold", node, thresholds[node])
        
        # Seed 10% initial active nodes
        config.add_model_parameter('fraction_infected', 0.1)
        ltm_model.set_initial_status(config)
        
        # Run 10-step simulation
        iterations = ltm_model.iteration_bunch(10)
        
        # Calculate cascade sizes (number of time steps each node was active)
        cascade_sizes = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return cascade_sizes, iterations
    
    def coherence_score(self):
        """
        Compute coherence using LTM cascade stability, influence entropy, and structural balance.
        
        Coherence = 0.4×cascade_stability + 0.3×(1/influence_entropy) + 0.3×balance_ratio
        
        Components:
            - Cascade stability: Avg cascade size (larger = more cohesive)
            - Influence entropy: Path diversity via flow (lower = more coherent)
            - Balance ratio: Triadic structural balance (higher = more stable)
        
        Returns:
            float: Coherence score (higher = more cohesive belief system)
        """
        # Cascade stability
        cascade_sizes, _ = self.run_ltm(self.graph)
        cascade_stability = sum(cascade_sizes.values()) / len(cascade_sizes)
        
        # Influence entropy (flow-based path diversity)
        source, sink = list(self.graph.nodes)[0], list(self.graph.nodes)[-1]
        flow_value, flow_dict = nx.maximum_flow(self.graph, source, sink, capacity='weight')
        
        influence_paths = [sum(flow_dict[node].values()) for node in self.graph.nodes]
        probs = [x / sum(influence_paths) for x in influence_paths if x > 0]
        influence_entropy = -sum(p * np.log2(p) for p in probs if p > 0)
        
        # Structural balance (triadic census)
        triads = nx.triadic_census(self.graph)
        balanced_triads = triads['300'] + triads['120D'] + triads['120U']
        balance_ratio = balanced_triads / sum(triads.values())
        
        # Weighted coherence
        coherence = (
            0.4 * cascade_stability / (nx.number_of_nodes(self.graph) + 1e-5) +
            0.3 * (1 / (influence_entropy + 1e-5)) +
            0.3 * balance_ratio
        )
        
        return coherence
    
    def temporal_embedding_drift(self, dynamic_graphs):
        """
        Track ideology shifts via embedding drift driven by LTM cascades.
        
        Uses Temporal Graph Neural Networks (TGN) with LTM cascade sizes as node features,
        combined with BERT text embeddings. Computes cosine distance between consecutive
        time steps to measure ideological drift.
        
        Args:
            dynamic_graphs: List of NetworkX graphs (temporal snapshots)
        
        Returns:
            embeddings: List[Tensor] - temporal graph embeddings
            drift: List[float] - cosine distances between consecutive time steps
        """
        embeddings = []
        
        for graph in dynamic_graphs:
            # LTM cascade sizes as node features
            cascade_sizes, _ = self.run_ltm(graph)
            pagerank = nx.pagerank(graph, weight='weight')
            
            node_features = torch.tensor([
                [pagerank[node], cascade_sizes.get(node, 0)]
                for node in graph.nodes
            ], dtype=torch.float)
            
            # BERT text embeddings (if available)
            if self.text_data:
                inputs = self.tokenizer(
                    self.text_data,
                    return_tensors='pt',
                    padding=True,
                    truncation=True
                )
                with torch.no_grad():
                    text_embeddings = self.bert_model(**inputs).last_hidden_state.mean(dim=1)
            else:
                text_embeddings = torch.zeros((1, 768))  # Default BERT embedding size
            
            # Temporal Graph Neural Network
            edge_index = torch.tensor(list(graph.edges)).t().contiguous()
            tgn_conv = TGNConv(in_channels=node_features.shape[1], out_channels=128)
            graph_embeddings = tgn_conv(node_features, edge_index)
            
            # Combine graph + text embeddings
            combined_embeddings = torch.cat([graph_embeddings.mean(dim=0, keepdim=True), text_embeddings], dim=-1)
            embeddings.append(combined_embeddings)
        
        # Compute drift (cosine distance between time steps)
        drift = [
            cosine(embeddings[i].detach().numpy().flatten(), 
                   embeddings[i+1].detach().numpy().flatten())
            for i in range(len(embeddings) - 1)
        ]
        
        return embeddings, drift
    
    def centrality_metrics(self):
        """
        Multi-metric centrality: LTM cascade influence, PageRank, flow centrality.
        
        Returns:
            dict with:
                - ltm_centrality: Cascade initiation/sustaining power
                - pagerank: Network prestige (weighted by influence)
                - flow_centrality: Information throughput
        """
        # LTM centrality (cascade sizes)
        cascade_sizes, _ = self.run_ltm(self.graph)
        ltm_centrality = {node: size for node, size in cascade_sizes.items()}
        
        # PageRank (weighted by influence)
        pagerank = nx.pagerank(self.graph, weight='weight')
        
        # Flow centrality (max flow throughput)
        source, sink = list(self.graph.nodes)[0], list(self.graph.nodes)[-1]
        flow_value, flow_dict = nx.maximum_flow(self.graph, source, sink, capacity='weight')
        flow_centrality = {node: sum(flow_dict[node].values()) for node in self.graph.nodes}
        
        return {
            'ltm_centrality': ltm_centrality,
            'pagerank': pagerank,
            'flow_centrality': flow_centrality
        }
    
    def frame_salience(self, discourse_graph):
        """
        Detect salient frames via LTM cascades in discourse network.
        
        Args:
            discourse_graph: NetworkX graph with frames as nodes
        
        Returns:
            dict with:
                - salience: Cascade sizes (larger = more salient)
                - flow_centrality: Influence throughput
                - polarization: Random walk controversy scores
        """
        # LTM cascade sizes
        cascade_sizes, _ = self.run_ltm(discourse_graph)
        
        # Flow centrality
        source, sink = list(discourse_graph.nodes)[0], list(discourse_graph.nodes)[-1]
        flow_value, flow_dict = nx.maximum_flow(discourse_graph, source, sink, capacity='weight')
        flow_centrality = {node: sum(flow_dict[node].values()) for node in discourse_graph.nodes}
        
        # Random walk controversy (cross-community edges)
        rwc_scores = {}
        communities = community_louvain.best_partition(discourse_graph)
        
        for node in discourse_graph.nodes:
            neighbors = list(discourse_graph.neighbors(node))
            if neighbors:
                cross_community_edges = sum(
                    1 for neighbor in neighbors
                    if communities[node] != communities[neighbor]
                )
                rwc_scores[node] = cross_community_edges / len(neighbors)
            else:
                rwc_scores[node] = 0
        
        return {
            'salience': cascade_sizes,
            'flow_centrality': flow_centrality,
            'polarization': rwc_scores
        }
    
    def polarization_index(self, ideology_vectors):
        """
        Measure polarization via cascade resistance + embedding distances.
        
        Formula: 0.5×(1/cut_value) + 0.5×mean_distance
        
        Components:
            - Minimum cut: Cascade resistance (smaller cut = more polarized)
            - Mean distance: Embedding separation (larger = more polarized)
        
        Args:
            ideology_vectors: List of ideology embedding vectors
        
        Returns:
            float: Polarization index (higher = more polarized)
        """
        # LTM cascade resistance (minimum cut)
        source, sink = list(self.graph.nodes)[0], list(self.graph.nodes)[-1]
        cut_value, _ = nx.minimum_cut(self.graph, source, sink, capacity='weight')
        
        # Embedding distances
        distances = [
            euclidean(v1, v2)
            for i, v1 in enumerate(ideology_vectors)
            for v2 in ideology_vectors[i+1:]
        ]
        mean_distance = sum(distances) / len(distances) if distances else 0
        
        return 0.5 * (1 / (cut_value + 1e-5)) + 0.5 * mean_distance
