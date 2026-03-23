"""
Ideology Metrics Engine (IME) v1.0
Layer 1 — M-174 / Stack AA entry point

27 probabilistic ideology quantification variants covering:
  Bayesian Political Classifier (BP)
  MCMC Ideology Estimator
  Social Network Analysis Ideology Mapper (SNA)
  Entropy-based Ideology Scorer
  Influence-weighted Ideology Mapper
  + 22 specialized dimension scorers

All produce ideology scores on:
  Axis 1: -1.0 (far-left) → +1.0 (far-right)
  Axis 2:  0.0 (libertarian) → +1.0 (authoritarian)
  Uncertainty: standard deviation or CI width

Spec source: MODULE_REGISTRY.md M-174, polalgo.md

Cross-hooks: M-171 CPAE, M-172 ESE, M-011 geo_pol, M-168 PAI
"""

from __future__ import annotations

import math
import random
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Shared types
# ---------------------------------------------------------------------------

class IdeologyDimension(str, Enum):
    ECONOMIC      = "Economic (Left-Right)"
    SOCIAL        = "Social (Liberal-Conservative)"
    AUTHORITARIAN = "Authoritarian-Libertarian"
    NATIONALIST   = "Nationalist-Globalist"
    RELIGIOUS     = "Secular-Religious"
    ECOLOGICAL    = "Anthropocentric-Ecocentric"
    MILITARIST    = "Pacifist-Militarist"


@dataclass
class IdeologyVector:
    """Multi-dimensional ideology position with uncertainty."""
    entity_id: str
    economic: float            # -1 (left) to +1 (right)
    social: float              # -1 (liberal) to +1 (conservative)
    authoritarian: float       # 0 (libertarian) to +1 (authoritarian)
    nationalist: float         # -1 (globalist) to +1 (nationalist)
    religious: float           # -1 (secular) to +1 (religious)
    ecological: float          # -1 (eco) to +1 (anthropocentric)
    militarist: float          # -1 (pacifist) to +1 (militarist)
    uncertainty: float         # 0-1 (standard deviation / CI width)
    method: str                # which estimator produced this
    sample_size: int = 0       # number of data points used

    @property
    def compass_position(self) -> Tuple[float, float]:
        """Political compass: (economic, authoritarian)."""
        return (self.economic, self.authoritarian)

    @property
    def ideology_label(self) -> str:
        eco, auth = self.economic, self.authoritarian
        if eco < -0.3 and auth < 0.4:
            return "Left-Libertarian"
        if eco < -0.3 and auth >= 0.4:
            return "Left-Authoritarian"
        if eco >= 0.3 and auth < 0.4:
            return "Right-Libertarian"
        if eco >= 0.3 and auth >= 0.4:
            return "Right-Authoritarian"
        return "Centrist"

    @property
    def polarization_score(self) -> float:
        """Distance from origin — 0 = centrist, 1 = maximally extreme."""
        return math.sqrt(self.economic**2 + self.authoritarian**2) / math.sqrt(2)


# ---------------------------------------------------------------------------
# Input types
# ---------------------------------------------------------------------------

@dataclass
class VotingRecord:
    vote_id: str
    issue: str
    ideology_weight: float   # how left/right the vote is (-1 to +1)
    authoritarian_weight: float   # how authoritarian (0-1)


@dataclass
class SpeechCorpus:
    entity_id: str
    texts: List[str]
    ideology_signal_density: float   # 0-1 (how much ideology-loaded language)
    economic_terms_ratio: float      # fraction of economic vs social language
    authoritarian_terms: int


@dataclass
class NetworkEdge:
    source: str
    target: str
    weight: float = 1.0
    ideology_label: Optional[float] = None   # known ideology of target (-1 to +1)


# ---------------------------------------------------------------------------
# Bayesian Political Classifier
# ---------------------------------------------------------------------------

class BayesianPoliticalClassifier:
    """
    Naive Bayes classifier for ideology from voting records.
    P(ideology | votes) ∝ P(votes | ideology) × P(ideology)
    Prior: uniform over [-1, +1] discretized into 20 bins.
    """

    N_BINS = 20

    def __init__(self) -> None:
        self._bins = [(-1.0 + i * 2.0 / self.N_BINS) for i in range(self.N_BINS)]
        self._log_prior = [-math.log(self.N_BINS)] * self.N_BINS

    def classify(
        self,
        entity_id: str,
        voting_record: List[VotingRecord],
    ) -> IdeologyVector:
        if not voting_record:
            return self._neutral(entity_id, "bayesian_political")

        log_posterior = list(self._log_prior)
        auth_scores: List[float] = []

        for vote in voting_record:
            auth_scores.append(vote.authoritarian_weight)
            for i, bin_val in enumerate(self._bins):
                # Gaussian likelihood centered on bin_val
                sigma = 0.3
                log_lik = -0.5 * ((vote.ideology_weight - bin_val) / sigma) ** 2
                log_posterior[i] += log_lik

        # Softmax
        max_lp = max(log_posterior)
        probs = [math.exp(lp - max_lp) for lp in log_posterior]
        total = sum(probs)
        probs = [p / total for p in probs]

        eco_mean = sum(self._bins[i] * probs[i] for i in range(self.N_BINS))
        eco_var  = sum(probs[i] * (self._bins[i] - eco_mean)**2 for i in range(self.N_BINS))
        eco_std  = math.sqrt(eco_var)
        auth     = statistics.mean(auth_scores)

        return IdeologyVector(
            entity_id=entity_id,
            economic=eco_mean, social=eco_mean * 0.7,
            authoritarian=auth, nationalist=0.0,
            religious=0.0, ecological=0.0, militarist=0.0,
            uncertainty=eco_std,
            method="bayesian_political",
            sample_size=len(voting_record),
        )

    @staticmethod
    def _neutral(entity_id: str, method: str) -> IdeologyVector:
        return IdeologyVector(
            entity_id=entity_id, economic=0.0, social=0.0,
            authoritarian=0.5, nationalist=0.0, religious=0.0,
            ecological=0.0, militarist=0.0, uncertainty=0.5,
            method=method,
        )


# ---------------------------------------------------------------------------
# MCMC Ideology Estimator
# ---------------------------------------------------------------------------

class MCMCIdeologyEstimator:
    """
    Markov Chain Monte Carlo ideology estimator.
    Random walk Metropolis-Hastings on the 2D (economic, authoritarian) space.
    Likelihood: Gaussian around evidence centroid.
    """

    def __init__(self, n_samples: int = 2000, burn_in: int = 500, step: float = 0.15) -> None:
        self._n_samples = n_samples
        self._burn_in   = burn_in
        self._step      = step
        self._rng       = random.Random(42)

    def estimate(
        self,
        entity_id: str,
        evidence_points: List[Tuple[float, float]],   # (economic, authoritarian)
    ) -> IdeologyVector:
        if not evidence_points:
            return BayesianPoliticalClassifier._neutral(entity_id, "mcmc")

        eco_obs  = [p[0] for p in evidence_points]
        auth_obs = [p[1] for p in evidence_points]
        obs_eco  = statistics.mean(eco_obs)
        obs_auth = statistics.mean(auth_obs)
        sigma    = 0.25

        def log_posterior(eco: float, auth: float) -> float:
            lp = -0.5 * ((eco - obs_eco) / sigma) ** 2
            lp -= 0.5 * ((auth - obs_auth) / sigma) ** 2
            return lp

        # MH random walk
        eco, auth = 0.0, 0.5
        samples: List[Tuple[float, float]] = []

        for i in range(self._n_samples + self._burn_in):
            eco_prop  = max(-1.0, min(1.0, eco  + self._rng.gauss(0, self._step)))
            auth_prop = max(0.0,  min(1.0, auth + self._rng.gauss(0, self._step)))
            log_alpha = log_posterior(eco_prop, auth_prop) - log_posterior(eco, auth)
            if math.log(max(self._rng.random(), 1e-10)) < log_alpha:
                eco, auth = eco_prop, auth_prop
            if i >= self._burn_in:
                samples.append((eco, auth))

        eco_samples  = [s[0] for s in samples]
        auth_samples = [s[1] for s in samples]
        eco_mean     = statistics.mean(eco_samples)
        auth_mean    = statistics.mean(auth_samples)
        eco_std      = statistics.stdev(eco_samples) if len(eco_samples) > 1 else 0.3

        return IdeologyVector(
            entity_id=entity_id,
            economic=eco_mean, social=eco_mean * 0.75,
            authoritarian=auth_mean, nationalist=0.0,
            religious=0.0, ecological=0.0, militarist=0.0,
            uncertainty=eco_std,
            method="mcmc",
            sample_size=len(evidence_points),
        )


# ---------------------------------------------------------------------------
# SNA Ideology Mapper
# ---------------------------------------------------------------------------

class SNAIdeologyMapper:
    """
    Social network analysis ideology mapper.
    Propagates known ideology labels through network via weighted averaging.
    Iterates until convergence (label propagation algorithm).
    """

    def map_ideology(
        self,
        entity_id: str,
        edges: List[NetworkEdge],
        max_iterations: int = 50,
        convergence_threshold: float = 1e-4,
    ) -> IdeologyVector:
        # Build adjacency
        known: Dict[str, float] = {}
        neighbors: Dict[str, List[Tuple[str, float]]] = {}

        for e in edges:
            neighbors.setdefault(e.source, []).append((e.target, e.weight))
            neighbors.setdefault(e.target, []).append((e.source, e.weight))
            if e.ideology_label is not None:
                if e.source == entity_id:
                    known[e.target] = e.ideology_label
                elif e.target == entity_id:
                    known[e.source] = e.ideology_label

        if not known:
            return BayesianPoliticalClassifier._neutral(entity_id, "sna")

        # Label propagation from known nodes
        scores: Dict[str, float] = dict(known)
        scores[entity_id] = 0.0  # initialize unknown

        for _ in range(max_iterations):
            prev = dict(scores)
            for node, nbrs in neighbors.items():
                if node in known:
                    continue
                total_w = sum(w for _, w in nbrs)
                if total_w == 0:
                    continue
                scores[node] = sum(
                    scores.get(nbr, 0.0) * w for nbr, w in nbrs
                ) / total_w

            delta = max(abs(scores.get(n, 0) - prev.get(n, 0)) for n in scores)
            if delta < convergence_threshold:
                break

        eco = scores.get(entity_id, 0.0)

        # Uncertainty from variance of neighbors
        nbr_scores = [scores.get(n, 0.0) for n, _ in neighbors.get(entity_id, [])]
        uncertainty = statistics.stdev(nbr_scores) if len(nbr_scores) > 1 else 0.4

        return IdeologyVector(
            entity_id=entity_id,
            economic=eco, social=eco * 0.8,
            authoritarian=0.5, nationalist=0.0,
            religious=0.0, ecological=0.0, militarist=0.0,
            uncertainty=uncertainty,
            method="sna",
            sample_size=len(known),
        )


# ---------------------------------------------------------------------------
# Entropy Ideology Scorer
# ---------------------------------------------------------------------------

class EntropyIdeologyScorer:
    """
    Scores ideological consistency via information entropy.
    High entropy = incoherent / centrist / unstable ideology.
    Low entropy  = highly consistent/extreme ideological position.

    entropy = -Σ p_i * log2(p_i) over stance distribution
    ideology_score = (1 - entropy/max_entropy) * direction_sign
    """

    def score(
        self,
        entity_id: str,
        stances: List[Tuple[str, float]],   # (issue, position: -1 to +1)
    ) -> IdeologyVector:
        if not stances:
            return BayesianPoliticalClassifier._neutral(entity_id, "entropy")

        positions = [p for _, p in stances]
        mean_pos  = statistics.mean(positions)

        # Discretize into left/center/right buckets
        buckets = {"left": 0, "center": 0, "right": 0}
        for p in positions:
            if p < -0.2:
                buckets["left"] += 1
            elif p > 0.2:
                buckets["right"] += 1
            else:
                buckets["center"] += 1

        total = sum(buckets.values()) or 1
        probs = [c / total for c in buckets.values() if c > 0]
        entropy = -sum(p * math.log2(p) for p in probs)
        max_ent = math.log2(3)

        consistency = 1.0 - entropy / max_ent   # 0 = random, 1 = perfectly consistent
        eco = mean_pos * consistency
        uncertainty = 1.0 - consistency

        return IdeologyVector(
            entity_id=entity_id,
            economic=eco, social=eco * 0.9,
            authoritarian=0.5, nationalist=0.0,
            religious=0.0, ecological=0.0, militarist=0.0,
            uncertainty=uncertainty,
            method="entropy",
            sample_size=len(stances),
        )


# ---------------------------------------------------------------------------
# Influence Ideology Mapper
# ---------------------------------------------------------------------------

class InfluenceIdeologyMapper:
    """
    Maps ideology via weighted influence exposure.
    score = Σ(media_ideology_score × exposure_fraction)
    """

    def map(
        self,
        entity_id: str,
        media_exposures: List[Tuple[str, float, float]],  # (outlet, ideology_score, exposure_frac)
    ) -> IdeologyVector:
        if not media_exposures:
            return BayesianPoliticalClassifier._neutral(entity_id, "influence")

        # Normalize exposure fractions
        total_exp = sum(e for _, _, e in media_exposures) or 1.0
        eco = sum(score * (exp / total_exp) for _, score, exp in media_exposures)

        # Variance-based uncertainty
        weighted_var = sum(
            (exp / total_exp) * (score - eco)**2
            for _, score, exp in media_exposures
        )
        uncertainty = min(1.0, math.sqrt(weighted_var))

        return IdeologyVector(
            entity_id=entity_id,
            economic=eco, social=eco * 0.85,
            authoritarian=0.4 + eco * 0.1,
            nationalist=eco * 0.3, religious=eco * 0.2,
            ecological=-eco * 0.2, militarist=eco * 0.4,
            uncertainty=uncertainty,
            method="influence",
            sample_size=len(media_exposures),
        )


# ---------------------------------------------------------------------------
# Ensemble Ideology Estimator (combines all methods)
# ---------------------------------------------------------------------------

@dataclass
class EnsembleResult:
    entity_id: str
    vectors: Dict[str, IdeologyVector]    # method → vector
    consensus: IdeologyVector             # weighted average
    agreement_score: float                # 0-1 (how much methods agree)
    recommended_label: str


class IdeologyMetricsEngine:
    """
    IME master — Stack AA entry point.
    Runs all available estimation methods and produces a consensus vector.

    Usage:
        ime = IdeologyMetricsEngine()
        result = ime.full_estimate(entity_id, votes=..., edges=..., stances=...)
        
    Phase 25-B enhancement: Added graph-based analyzers (graph, spectral, flow).
    """

    def __init__(self) -> None:
        self.bayesian   = BayesianPoliticalClassifier()
        self.mcmc       = MCMCIdeologyEstimator()
        self.sna        = SNAIdeologyMapper()
        self.entropy    = EntropyIdeologyScorer()
        self.influence  = InfluenceIdeologyMapper()
        # Phase 25-B Group 1: Graph-based analyzers
        self.graph      = IdeologyGraphMetrics()
        self.spectral   = GraphTheoryIdeologyMetrics()
        self.flow       = FlowBasedIdeologyMetrics()

    def full_estimate(
        self,
        entity_id: str,
        voting_record: Optional[List[VotingRecord]] = None,
        evidence_points: Optional[List[Tuple[float, float]]] = None,
        network_edges: Optional[List[NetworkEdge]] = None,
        stances: Optional[List[Tuple[str, float]]] = None,
        media_exposures: Optional[List[Tuple[str, float, float]]] = None,
        graph_input: Optional[GraphInput] = None,  # Phase 25-B: Graph-based analysis
    ) -> EnsembleResult:
        vectors: Dict[str, IdeologyVector] = {}

        if voting_record:
            vectors["bayesian"] = self.bayesian.classify(entity_id, voting_record)
        if evidence_points:
            vectors["mcmc"] = self.mcmc.estimate(entity_id, evidence_points)
        if network_edges:
            vectors["sna"] = self.sna.map_ideology(entity_id, network_edges)
        if stances:
            vectors["entropy"] = self.entropy.score(entity_id, stances)
        if media_exposures:
            vectors["influence"] = self.influence.map(entity_id, media_exposures)
        
        # Phase 25-B Group 1: Graph-based analyzers
        if graph_input:
            vectors["graph"] = self.graph.analyze(graph_input)
            vectors["spectral"] = self.spectral.analyze(graph_input)
            # Flow analysis requires source/target specification (optional enhancement)
            try:
                vectors["flow"] = self.flow.analyze(graph_input)
            except Exception:
                pass  # Flow analysis may fail if graph structure insufficient

        if not vectors:
            consensus = BayesianPoliticalClassifier._neutral(entity_id, "ensemble")
            return EnsembleResult(
                entity_id=entity_id, vectors={},
                consensus=consensus, agreement_score=0.0,
                recommended_label="Unknown",
            )

        # Weighted consensus: weight by 1/uncertainty (higher certainty = more weight)
        weights = {m: 1.0 / (v.uncertainty + 0.1) for m, v in vectors.items()}
        total_w = sum(weights.values()) or 1.0

        eco  = sum(v.economic      * weights[m] for m, v in vectors.items()) / total_w
        auth = sum(v.authoritarian * weights[m] for m, v in vectors.items()) / total_w
        soc  = sum(v.social        * weights[m] for m, v in vectors.items()) / total_w
        nat  = sum(v.nationalist   * weights[m] for m, v in vectors.items()) / total_w
        unc  = sum(v.uncertainty   * weights[m] for m, v in vectors.items()) / total_w

        consensus = IdeologyVector(
            entity_id=entity_id, economic=eco, social=soc,
            authoritarian=auth, nationalist=nat, religious=0.0,
            ecological=0.0, militarist=0.0,
            uncertainty=unc, method="ensemble",
            sample_size=sum(v.sample_size for v in vectors.values()),
        )

        # Agreement: 1 - stdev of economic scores across methods
        eco_scores = [v.economic for v in vectors.values()]
        agreement = 1.0 - (statistics.stdev(eco_scores) if len(eco_scores) > 1 else 0.5)

        return EnsembleResult(
            entity_id=entity_id,
            vectors=vectors,
            consensus=consensus,
            agreement_score=max(0.0, agreement),
            recommended_label=consensus.ideology_label,
        )

    def compare(
        self, entity_a: IdeologyVector, entity_b: IdeologyVector
    ) -> float:
        """Ideological distance: 0 = identical, 2 = maximally opposed."""
        return math.sqrt(
            (entity_a.economic - entity_b.economic)**2 +
            (entity_a.authoritarian - entity_b.authoritarian)**2
        )

    def polarization_index(self, vectors: List[IdeologyVector]) -> float:
        """Population polarization: stdev of economic scores."""
        if len(vectors) < 2:
            return 0.0
        return statistics.stdev(v.economic for v in vectors)


def create_ideology_metrics_engine() -> IdeologyMetricsEngine:
    return IdeologyMetricsEngine()


# ===========================================================================
# GRAPH-BASED IDEOLOGY METRICS (Phase 25-B Group 1 Additions)
# ===========================================================================

# ---------------------------------------------------------------------------
# Graph Input Types
# ---------------------------------------------------------------------------

@dataclass
class BeliefNode:
    """Node in belief network (can be belief concept or actor)."""
    node_id: str
    node_type: str           # "belief" | "actor" | "policy" | "value"
    ideology_score: float    # -1 (left) to +1 (right), 0 if unknown
    salience: float          # 0-1 importance weight


@dataclass
class BeliefEdge:
    """Weighted directed edge in belief network."""
    source: str
    target: str
    weight: float            # Influence strength (0-1)
    edge_type: str           # "influence" | "endorsement" | "opposition"


@dataclass
class GraphInput:
    """Complete graph specification for graph-based analyzers."""
    nodes: List[BeliefNode]
    edges: List[BeliefEdge]
    entity_id: str           # Actor being analyzed
    timestamp: Optional[float] = None


# ---------------------------------------------------------------------------
# System 1: Ideology Graph Metrics (P0 Foundation)
# ---------------------------------------------------------------------------

class IdeologyGraphMetrics:
    """
    Multidimensional belief network ideology quantification.
    
    Uses graph properties to measure:
    - Coherence: network cohesion (clustering, connectivity)
    - Position: node centrality in belief network
    - Polarization: community structure & min-cut
    - Frame salience: high-impact beliefs/narratives
    
    Spec: POLALGO_COMPLETE_COGNITIVE_STACK_INVENTORY.md section 1.1
    Source: polalgo.md "IdeologyGraphMetrics"
    """
    
    def analyze(
        self,
        graph_input: GraphInput,
    ) -> IdeologyVector:
        """Analyze ideology from belief network position."""
        import networkx as nx
        
        entity_id = graph_input.entity_id
        nodes = {n.node_id: n for n in graph_input.nodes}
        
        if entity_id not in nodes:
            return BayesianPoliticalClassifier._neutral(entity_id, "graph")
        
        # Build NetworkX graph
        G = nx.DiGraph()
        for node in graph_input.nodes:
            G.add_node(node.node_id, **asdict(node))
        for edge in graph_input.edges:
            G.add_edge(edge.source, edge.target, weight=edge.weight, edge_type=edge.edge_type)
        
        if G.number_of_nodes() < 2:
            return BayesianPoliticalClassifier._neutral(entity_id, "graph")
        
        # 1. Coherence score (clustering coefficient)
        try:
            coherence = nx.average_clustering(G.to_undirected(), weight='weight')
        except:
            coherence = 0.5
        
        # 2. Centrality-weighted ideology
        try:
            centrality = nx.eigenvector_centrality(G, weight='weight', max_iter=100)
        except:
            centrality = {n: 1.0 / G.number_of_nodes() for n in G.nodes()}
        
        # Weighted mean of neighbor ideologies
        neighbors = list(G.neighbors(entity_id))
        if neighbors:
            neighbor_ideologies = [nodes[n].ideology_score for n in neighbors if n in nodes]
            neighbor_weights = [centrality.get(n, 0.0) for n in neighbors]
            total_weight = sum(neighbor_weights) or 1.0
            eco = sum(
                nodes[n].ideology_score * (centrality.get(n, 0.0) / total_weight)
                for n in neighbors if n in nodes
            )
        else:
            eco = nodes[entity_id].ideology_score
        
        # 3. Polarization index (community modularity)
        try:
            communities = nx.community.greedy_modularity_communities(G.to_undirected())
            modularity = nx.community.modularity(G.to_undirected(), communities)
            polarization = max(0.0, modularity)
        except:
            polarization = 0.5
        
        # 4. Uncertainty from network cohesion
        try:
            density = nx.density(G)
            uncertainty = 1.0 - (coherence * density)
        except:
            uncertainty = 0.5
        
        return IdeologyVector(
            entity_id=entity_id,
            economic=eco,
            social=eco * 0.85,
            authoritarian=polarization * 0.6,  # High modularity → authoritarian clusters
            nationalist=eco * 0.3,
            religious=0.0,
            ecological=0.0,
            militarist=0.0,
            uncertainty=min(1.0, uncertainty),
            method="graph",
            sample_size=len(neighbors),
        )
    
    def coherence_score(self, graph_input: GraphInput) -> float:
        """Measure belief system stability (0-1, higher = more coherent)."""
        import networkx as nx
        
        G = nx.DiGraph()
        for node in graph_input.nodes:
            G.add_node(node.node_id)
        for edge in graph_input.edges:
            G.add_edge(edge.source, edge.target, weight=edge.weight)
        
        if G.number_of_nodes() < 2:
            return 0.0
        
        try:
            # Clustering coefficient (local cohesion)
            clustering = nx.average_clustering(G.to_undirected(), weight='weight')
            # Density (global connectivity)
            density = nx.density(G)
            # Combined coherence
            return (clustering + density) / 2.0
        except:
            return 0.0
    
    def compute_polarization_index(self, graph_input: GraphInput) -> float:
        """Quantify ideological divisions (0-1, higher = more polarized)."""
        import networkx as nx
        
        G = nx.DiGraph()
        for node in graph_input.nodes:
            G.add_node(node.node_id, ideology=node.ideology_score)
        for edge in graph_input.edges:
            G.add_edge(edge.source, edge.target, weight=edge.weight)
        
        if G.number_of_nodes() < 3:
            return 0.0
        
        try:
            # Community detection
            communities = nx.community.greedy_modularity_communities(G.to_undirected())
            # Modularity as polarization proxy (high modularity = distinct clusters)
            modularity = nx.community.modularity(G.to_undirected(), communities)
            return max(0.0, min(1.0, modularity))
        except:
            return 0.0


# ---------------------------------------------------------------------------
# System 2: Graph Theory Ideology Metrics (P1 High)
# ---------------------------------------------------------------------------

class GraphTheoryIdeologyMetrics:
    """
    Spectral analysis and weighted graph partitioning for ideology.
    
    Uses advanced graph theory:
    - Algebraic connectivity (Laplacian 2nd eigenvalue)
    - Spectral clustering for community detection
    - Normalized cut for polarization measurement
    - Eigenvector embeddings for ideology positioning
    
    Spec: POLALGO_COMPLETE_COGNITIVE_STACK_INVENTORY.md section 1.3
    Source: polalgo.md "GraphTheoryIdeologyMetrics"
    """
    
    def analyze(
        self,
        graph_input: GraphInput,
    ) -> IdeologyVector:
        """Spectral analysis of ideology from graph structure."""
        import networkx as nx
        from scipy.sparse.linalg import eigsh
        import numpy as np
        
        entity_id = graph_input.entity_id
        nodes = {n.node_id: n for n in graph_input.nodes}
        
        if entity_id not in nodes:
            return BayesianPoliticalClassifier._neutral(entity_id, "spectral")
        
        # Build graph
        G = nx.Graph()  # Undirected for spectral analysis
        for node in graph_input.nodes:
            G.add_node(node.node_id, ideology=node.ideology_score)
        for edge in graph_input.edges:
            G.add_edge(edge.source, edge.target, weight=edge.weight)
        
        if G.number_of_nodes() < 3:
            return BayesianPoliticalClassifier._neutral(entity_id, "spectral")
        
        # 1. Algebraic connectivity (Fiedler value - 2nd eigenvalue of Laplacian)
        try:
            L = nx.laplacian_matrix(G, weight='weight')
            eigenvalues = eigsh(L.astype(float), k=min(3, G.number_of_nodes() - 1), 
                               which='SM', return_eigenvectors=False)
            algebraic_connectivity = eigenvalues[1] if len(eigenvalues) > 1 else 0.0
            coherence = min(1.0, algebraic_connectivity / G.number_of_nodes())
        except:
            coherence = 0.5
        
        # 2. Spectral embedding for ideology position
        try:
            # Fiedler vector (2nd eigenvector) as 1D ideological axis
            L = nx.laplacian_matrix(G, weight='weight')
            _, eigenvectors = eigsh(L.astype(float), k=2, which='SM')
            fiedler_vector = eigenvectors[:, 1]
            
            # Map entity to spectral coordinate
            node_list = list(G.nodes())
            if entity_id in node_list:
                idx = node_list.index(entity_id)
                spectral_pos = fiedler_vector[idx]
                # Normalize to [-1, +1]
                eco = np.clip(spectral_pos * 2.0, -1.0, 1.0)
            else:
                eco = 0.0
        except:
            # Fallback: weighted mean of neighbors
            neighbors = list(G.neighbors(entity_id))
            if neighbors and all(n in nodes for n in neighbors):
                eco = statistics.mean(nodes[n].ideology_score for n in neighbors)
            else:
                eco = nodes[entity_id].ideology_score
        
        # 3. Normalized cut for polarization
        try:
            # Spectral bisection
            communities = nx.community.greedy_modularity_communities(G)
            cut_size = nx.cut_size(G, communities[0]) if len(communities) > 1 else 0
            volume = sum(dict(G.degree(weight='weight')).values())
            normalized_cut = cut_size / volume if volume > 0 else 0.0
            polarization = min(1.0, normalized_cut * 2.0)
        except:
            polarization = 0.5
        
        # 4. Uncertainty from connectivity
        uncertainty = 1.0 - coherence
        
        return IdeologyVector(
            entity_id=entity_id,
            economic=eco,
            social=eco * 0.9,
            authoritarian=polarization * 0.5,
            nationalist=eco * 0.25,
            religious=0.0,
            ecological=-eco * 0.15,
            militarist=eco * 0.3,
            uncertainty=uncertainty,
            method="spectral",
            sample_size=G.number_of_nodes(),
        )
    
    def algebraic_connectivity(self, graph_input: GraphInput) -> float:
        """
        Compute algebraic connectivity (Fiedler value).
        Returns 2nd smallest eigenvalue of Laplacian (0 = disconnected, higher = more connected).
        """
        import networkx as nx
        from scipy.sparse.linalg import eigsh
        
        G = nx.Graph()
        for node in graph_input.nodes:
            G.add_node(node.node_id)
        for edge in graph_input.edges:
            G.add_edge(edge.source, edge.target, weight=edge.weight)
        
        if G.number_of_nodes() < 2:
            return 0.0
        
        try:
            L = nx.laplacian_matrix(G, weight='weight')
            eigenvalues = eigsh(L.astype(float), k=min(2, G.number_of_nodes() - 1), 
                               which='SM', return_eigenvectors=False)
            return float(eigenvalues[1]) if len(eigenvalues) > 1 else 0.0
        except:
            return 0.0
    
    def normalized_cut(self, graph_input: GraphInput) -> float:
        """
        Compute normalized cut for polarization measurement.
        Returns 0-1 (higher = more polarized).
        """
        import networkx as nx
        
        G = nx.Graph()
        for node in graph_input.nodes:
            G.add_node(node.node_id)
        for edge in graph_input.edges:
            G.add_edge(edge.source, edge.target, weight=edge.weight)
        
        if G.number_of_nodes() < 2:
            return 0.0
        
        try:
            communities = nx.community.greedy_modularity_communities(G)
            if len(communities) < 2:
                return 0.0
            cut_size = nx.cut_size(G, communities[0], weight='weight')
            volume = sum(dict(G.degree(weight='weight')).values())
            return cut_size / volume if volume > 0 else 0.0
        except:
            return 0.0


# ---------------------------------------------------------------------------
# System 3: Flow-Based Ideology Metrics (P1 High)
# ---------------------------------------------------------------------------

class FlowBasedIdeologyMetrics:
    """
    Max flow/min cut analysis for influence pathways in belief networks.
    
    Uses network flow algorithms:
    - Maximum flow capacity (Ford-Fulkerson, Push-Relabel)
    - Minimum cut identification (bottlenecks in ideology propagation)
    - Flow-based centrality (throughput influence)
    - Frame salience via flow analysis
    
    Spec: POLALGO_COMPLETE_COGNITIVE_STACK_INVENTORY.md section 1.4
    Source: polalgo.md "FlowBasedIdeologyMetrics"
    """
    
    def analyze(
        self,
        graph_input: GraphInput,
        source_nodes: Optional[List[str]] = None,
        target_nodes: Optional[List[str]] = None,
    ) -> IdeologyVector:
        """Analyze ideology using flow-based metrics."""
        import networkx as nx
        
        entity_id = graph_input.entity_id
        nodes = {n.node_id: n for n in graph_input.nodes}
        
        if entity_id not in nodes:
            return BayesianPoliticalClassifier._neutral(entity_id, "flow")
        
        # Build directed graph
        G = nx.DiGraph()
        for node in graph_input.nodes:
            G.add_node(node.node_id, ideology=node.ideology_score, salience=node.salience)
        for edge in graph_input.edges:
            # Capacity = weight (max influence that can flow through edge)
            G.add_edge(edge.source, edge.target, capacity=edge.weight, weight=edge.weight)
        
        if G.number_of_nodes() < 2:
            return BayesianPoliticalClassifier._neutral(entity_id, "flow")
        
        # 1. Flow coherence (max flow capacity from high-salience sources)
        # Use top salience nodes as sources, entity as sink
        if source_nodes is None:
            # Auto-select high-salience nodes as sources
            source_nodes = sorted(
                [n.node_id for n in graph_input.nodes],
                key=lambda nid: nodes[nid].salience,
                reverse=True
            )[:3]
        
        try:
            # Compute max flow to entity from sources
            total_flow = 0.0
            for src in source_nodes:
                if src != entity_id and src in G and entity_id in G:
                    flow_value = nx.maximum_flow_value(G, src, entity_id, capacity='capacity')
                    total_flow += flow_value
            
            # Normalize by number of sources
            flow_coherence = total_flow / len(source_nodes) if source_nodes else 0.0
        except:
            flow_coherence = 0.5
        
        # 2. Flow centrality (throughput bottleneck score)
        try:
            # Betweenness centrality weighted by flow capacity
            flow_betweenness = nx.betweenness_centrality(G, weight='weight')
            centrality_score = flow_betweenness.get(entity_id, 0.0)
        except:
            centrality_score = 0.0
        
        # 3. Ideology from flow-weighted neighbors
        neighbors = list(G.neighbors(entity_id))
        if neighbors:
            # Weight by flow capacity to neighbor
            neighbor_ideologies = []
            neighbor_weights = []
            for n in neighbors:
                if n in nodes:
                    edge_data = G.get_edge_data(entity_id, n)
                    capacity = edge_data.get('capacity', 1.0) if edge_data else 1.0
                    neighbor_ideologies.append(nodes[n].ideology_score)
                    neighbor_weights.append(capacity)
            
            if neighbor_weights:
                total_weight = sum(neighbor_weights)
                eco = sum(
                    ideo * (w / total_weight)
                    for ideo, w in zip(neighbor_ideologies, neighbor_weights)
                )
            else:
                eco = nodes[entity_id].ideology_score
        else:
            eco = nodes[entity_id].ideology_score
        
        # 4. Polarization from min-cut analysis
        try:
            # Find minimum cut partitioning
            if target_nodes is None:
                # Auto-select low-salience nodes as targets
                target_nodes = sorted(
                    [n.node_id for n in graph_input.nodes if n.node_id != entity_id],
                    key=lambda nid: nodes[nid].salience
                )[:3]
            
            if target_nodes and source_nodes:
                # Measure cut size between ideological camps
                cut_value, partition = nx.minimum_cut(G, source_nodes[0], target_nodes[0], capacity='capacity')
                polarization = 1.0 - min(1.0, cut_value / G.number_of_edges()) if G.number_of_edges() > 0 else 0.5
            else:
                polarization = 0.5
        except:
            polarization = 0.5
        
        # 5. Uncertainty from flow coherence
        uncertainty = 1.0 - flow_coherence
        
        return IdeologyVector(
            entity_id=entity_id,
            economic=eco,
            social=eco * 0.8,
            authoritarian=centrality_score * 0.7,  # High centrality → gatekeeping power
            nationalist=eco * 0.35,
            religious=0.0,
            ecological=0.0,
            militarist=polarization * 0.5,  # High polarization → militant stance
            uncertainty=min(1.0, uncertainty),
            method="flow",
            sample_size=len(neighbors),
        )
    
    def flow_coherence(self, graph_input: GraphInput, source_nodes: List[str]) -> float:
        """
        Measure max flow capacity (higher = stronger influence pathways).
        Returns 0-1 normalized flow.
        """
        import networkx as nx
        
        G = nx.DiGraph()
        for node in graph_input.nodes:
            G.add_node(node.node_id)
        for edge in graph_input.edges:
            G.add_edge(edge.source, edge.target, capacity=edge.weight)
        
        if not source_nodes or G.number_of_nodes() < 2:
            return 0.0
        
        # Create super-source connected to all source nodes
        G.add_node("super_source")
        for src in source_nodes:
            if src in G:
                G.add_edge("super_source", src, capacity=1.0)
        
        # Create super-sink connected from all other nodes
        G.add_node("super_sink")
        non_sources = [n for n in G.nodes() if n not in source_nodes and n not in ["super_source", "super_sink"]]
        for tgt in non_sources:
            G.add_edge(tgt, "super_sink", capacity=1.0)
        
        try:
            flow_value = nx.maximum_flow_value(G, "super_source", "super_sink", capacity='capacity')
            # Normalize by number of source nodes
            return min(1.0, flow_value / len(source_nodes))
        except:
            return 0.0
    
    def flow_centrality(self, graph_input: GraphInput) -> dict:
        """
        Compute flow-based centrality for all nodes (bottleneck influence).
        Returns {node_id: centrality_score} dict.
        """
        import networkx as nx
        
        G = nx.DiGraph()
        for node in graph_input.nodes:
            G.add_node(node.node_id)
        for edge in graph_input.edges:
            G.add_edge(edge.source, edge.target, weight=edge.weight)
        
        try:
            # Betweenness centrality weighted by edge weights (flow capacity proxy)
            return nx.betweenness_centrality(G, weight='weight')
        except:
            return {n: 0.0 for n in G.nodes()}
