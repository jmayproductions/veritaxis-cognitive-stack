"""
Independent Cascade Model (ICM) for Ideology Metrics

Probabilistic edge-based cascade model for viral belief propagation in social networks.
Node activates probabilistically when active neighbors attempt activation.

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


class ICMBasedIdeologyMetrics:
    """
    Independent Cascade Model (ICM) for ideological belief propagation.
    
    Core Algorithm:
        When node u activates, it attempts to activate neighbor v with probability p_u,v
        Independent attempts per edge (stochastic cascades)
        
    Parameters:
        - p_u,v: Edge probability (influence probability: retweet frequency, similarity)
        - Each activation attempt is independent
        - Process continues until no new activations
        
    Characteristics:
        - Probabilistic vs deterministic (LTM)
        - Viral, event-driven spread patterns
        - Captures rapid ideological shifts (e.g., viral X posts)
        - Suitable for sporadic, non-cumulative influence
        
    References:
        - Kempe et al. (2003): "Maximizing the Spread of Influence"
        - polalgo.md lines 1432-1720
    """
    
    def __init__(self, belief_graph, text_data=None, time_steps=None):
        """
        Initialize ICM-based ideology metrics.
        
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
    
    def run_icm(self, graph, probabilities=None):
        """
        Simulate Independent Cascade Model using NDlib.
        
        Args:
            graph: NetworkX graph for cascade simulation
            probabilities: Dict[(u,v), float] edge probabilities (0-1)
                          If None, random probabilities uniform(0.1, 0.3)
        
        Returns:
            cascade_sizes: Dict[node, int] - number of time steps node was active
            iterations: List of simulation steps with node states
        """
        # Initialize ICM model
        icm_model = ep.IndependentCascadesModel(graph)
        config = mc.Configuration()
        
        # Set edge probabilities (random or weight-based)
        if probabilities is None:
            probabilities = {(u, v): np.random.uniform(0.1, 0.3) for u, v in graph.edges}
        
        for u, v in graph.edges:
            config.add_edge_configuration("threshold", (u, v), probabilities.get((u, v), 0.1))
        
        # Seed 10% initial active nodes
        config.add_model_parameter('fraction_infected', 0.1)
        icm_model.set_initial_status(config)
        
        # Run 10-step simulation
        iterations = icm_model.iteration_bunch(10)
        
        # Calculate cascade sizes
        cascade_sizes = {
            node: sum(1 for it in iterations if it['status'].get(node, 0) == 1)
            for node in graph.nodes
        }
        
        return cascade_sizes, iterations
    
    def coherence_score(self):
        """
        Compute coherence using ICM cascade reach, cascade entropy, and structural balance.
        
        Coherence = 0.4×cascade_reach + 0.3×(1/cascade_entropy) + 0.3×balance_ratio
        
        Components:
            - Cascade reach: Average cascade size (larger = more cohesive)
            - Cascade entropy: Path diversity (lower = more coherent)
            - Balance ratio: Triadic structural balance (higher = more stable)
        
        Returns:
            float: Coherence score (higher = more cohesive belief system)
        """
        # ICM cascade reach
        cascade_sizes, _ = self.run_icm(self.graph)
        cascade_reach = sum(cascade_sizes.values()) / len(cascade_sizes)
        
        # Cascade entropy (diversity of cascade sizes)
        total_cascades = sum(cascade_sizes.values())
        cascade_probs = [size / total_cascades for size in cascade_sizes.values() if size > 0]
        cascade_entropy = -sum(p * np.log2(p) for p in cascade_probs if p > 0)
        
        # Structural balance (triadic census)
        triads = nx.triadic_census(self.graph)
        balanced_triads = triads['300'] + triads['120D'] + triads['120U']
        balance_ratio = balanced_triads / sum(triads.values())
        
        # Weighted coherence
        coherence = (
            0.4 * cascade_reach / (nx.number_of_nodes(self.graph) + 1e-5) +
            0.3 * (1 / (cascade_entropy + 1e-5)) +
            0.3 * balance_ratio
        )
        
        return coherence
    
    def temporal_embedding_drift(self, dynamic_graphs):
        """
        Compute temporal embeddings and drift driven by ICM cascades.
        
        Uses TGN with ICM cascade sizes as node features, combined with BERT text embeddings.
        
        Args:
            dynamic_graphs: List of NetworkX graphs (temporal snapshots)
        
        Returns:
            embeddings: List[Tensor] - temporal graph embeddings
            drift: List[float] - cosine distances between consecutive time steps
        """
        embeddings = []
        
        for graph in dynamic_graphs:
            # ICM cascade sizes as features
            cascade_sizes, _ = self.run_icm(graph)
            pagerank = nx.pagerank(graph, weight='weight')
            
            node_features = torch.tensor([
                [pagerank[node], cascade_sizes.get(node, 0)]
                for node in graph.nodes
            ], dtype=torch.float)
            
            # Textual features (if available)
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
                text_embeddings = torch.zeros((1, 768))
            
            # TGN for temporal embeddings
            edge_index = torch.tensor(list(graph.edges)).t().contiguous()
            tgn_conv = TGNConv(in_channels=node_features.shape[1], out_channels=128)
            graph_embeddings = tgn_conv(node_features, edge_index)
            
            combined_embeddings = torch.cat([graph_embeddings.mean(dim=0, keepdim=True), text_embeddings], dim=-1)
            embeddings.append(combined_embeddings)
        
        # Compute drift
        drift = [
            cosine(embeddings[i].detach().numpy().flatten(),
                   embeddings[i+1].detach().numpy().flatten())
            for i in range(len(embeddings) - 1)
        ]
        
        return embeddings, drift
    
    def centrality_metrics(self):
        """
        Compute centrality using ICM cascade sizes, PageRank, and flow centrality.
        
        Returns:
            dict with:
                - icm_centrality: Cascade initiation frequency
                - pagerank: Network prestige (weighted by influence)
                - flow_centrality: Information throughput
        """
        # ICM centrality
        cascade_sizes, _ = self.run_icm(self.graph)
        icm_centrality = {node: size for node, size in cascade_sizes.items()}
        
        # PageRank
        pagerank = nx.pagerank(self.graph, weight='weight')
        
        # Flow centrality
        source, sink = list(self.graph.nodes)[0], list(self.graph.nodes)[-1]
        flow_value, flow_dict = nx.maximum_flow(self.graph, source, sink, capacity='weight')
        flow_centrality = {node: sum(flow_dict[node].values()) for node in self.graph.nodes}
        
        return {
            'icm_centrality': icm_centrality,
            'pagerank': pagerank,
            'flow_centrality': flow_centrality
        }
    
    def frame_salience(self, discourse_graph):
        """
        Detect salient frames using ICM cascades and flow centrality.
        
        Args:
            discourse_graph: NetworkX graph with frames as nodes
        
        Returns:
            dict with:
                - salience: ICM cascade sizes (larger = more salient)
                - flow_centrality: Influence throughput
                - polarization: Random walk controversy scores
        """
        # ICM cascade sizes
        cascade_sizes, _ = self.run_icm(discourse_graph)
        
        # Flow centrality
        source, sink = list(discourse_graph.nodes)[0], list(discourse_graph.nodes)[-1]
        flow_value, flow_dict = nx.maximum_flow(discourse_graph, source, sink, capacity='weight')
        flow_centrality = {node: sum(flow_dict[node].values()) for node in discourse_graph.nodes}
        
        # Random walk controversy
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
        Compute polarization using ICM cascade resistance and embedding distances.
        
        Formula: 0.5×(1/cut_value) + 0.5×mean_distance
        
        Args:
            ideology_vectors: List of ideology embedding vectors
        
        Returns:
            float: Polarization index (higher = more polarized)
        """
        # ICM cascade resistance (minimum cut)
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
