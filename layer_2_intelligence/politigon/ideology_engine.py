"""
Politigon Ideology Engine
=========================
Multidimensional political actor ideology mapping.
Goes beyond left-right spectrum using network science + GNN embeddings.

Source: polalgo.md
"""

from __future__ import annotations
import math
import statistics
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


# ── Ideological axes ──────────────────────────────────────────────────────────

IDEOLOGICAL_AXES = [
    "economic",        # socialist ↔ laissez-faire
    "cultural",        # progressive ↔ traditionalist
    "foreign_policy",  # isolationist ↔ interventionist
    "authority",       # libertarian ↔ authoritarian
    "identity",        # universalist ↔ nationalist
    "institutional",   # anti-establishment ↔ establishment
]


@dataclass
class ActorPosition:
    """An actor's position on each ideological axis (0.0 = left/low, 1.0 = right/high)."""
    economic: float = 0.5
    cultural: float = 0.5
    foreign_policy: float = 0.5
    authority: float = 0.5
    identity: float = 0.5
    institutional: float = 0.5
    confidence: float = 0.7
    timestamp: Optional[str] = None

    def to_vector(self) -> List[float]:
        return [self.economic, self.cultural, self.foreign_policy,
                self.authority, self.identity, self.institutional]


@dataclass
class ActorNode:
    """A political actor in the ideology network."""
    actor_id: str
    name: str
    party: str = ""
    role: str = ""          # senator, representative, lobbyist, media, etc.
    position: ActorPosition = field(default_factory=ActorPosition)
    connections: List[str] = field(default_factory=list)  # other actor_ids
    position_history: List[ActorPosition] = field(default_factory=list)


@dataclass
class IdeologyNetworkMetrics:
    """Network-level metrics for a political actor."""
    actor_id: str
    coherence_score: float = 0.0         # 0-1: how consistent/stable the ideology is
    centrality_degree: float = 0.0       # how connected within their network
    centrality_betweenness: float = 0.0  # bridging role across factions
    centrality_eigenvector: float = 0.0  # influence within their cluster
    polarization_index: float = 0.0      # distance from median ideological position
    temporal_drift: float = 0.0          # magnitude of position shift over time
    cluster_id: Optional[str] = None     # which ideological community they belong to
    frame_salience: Dict[str, float] = field(default_factory=dict)  # which frames they amplify


class IdeologyEngine:
    """
    Multidimensional political ideology analyzer.

    Implements:
    - Multipolar polarization index (Euclidean distance across axes)
    - Belief system coherence scoring
    - Temporal ideology drift tracking
    - Frame salience detection
    - Network centrality estimation
    """

    def multipolar_polarization_index(
        self,
        actor: ActorNode,
        reference_actors: List[ActorNode],
    ) -> float:
        """
        Compute actor's ideological distance from the median position
        across all reference actors. Returns 0-1.
        """
        if not reference_actors:
            return 0.0

        actor_vec = actor.position.to_vector()

        # Compute median position across reference actors
        n = len(reference_actors)
        median_vec = [
            sorted(a.position.to_vector()[i] for a in reference_actors)[n // 2]
            for i in range(len(IDEOLOGICAL_AXES))
        ]

        # Euclidean distance normalized to max possible (sqrt(6) for 6 unit axes)
        dist = math.sqrt(sum((a - b) ** 2 for a, b in zip(actor_vec, median_vec)))
        return min(dist / math.sqrt(len(IDEOLOGICAL_AXES)), 1.0)

    def coherence_score(self, actor: ActorNode) -> float:
        """
        Coherence = inverse variance across ideological axes.
        High coherence: consistent ideology. Low: fragmented / contradictory.
        """
        vec = actor.position.to_vector()
        mean = sum(vec) / len(vec)
        variance = sum((x - mean) ** 2 for x in vec) / len(vec)
        # Variance range: 0 (perfectly consistent) to 0.25 (max spread)
        return max(0.0, 1.0 - (variance / 0.25))

    def temporal_drift(self, actor: ActorNode) -> float:
        """
        Measures magnitude of ideological shift over recorded history.
        Returns 0-1 (0 = no drift, 1 = complete reversal).
        """
        if len(actor.position_history) < 2:
            return 0.0
        earliest = actor.position_history[0].to_vector()
        latest = actor.position_history[-1].to_vector()
        dist = math.sqrt(sum((a - b) ** 2 for a, b in zip(earliest, latest)))
        return min(dist / math.sqrt(len(IDEOLOGICAL_AXES)), 1.0)

    def frame_salience(self, actor: ActorNode, discourse_frames: Dict[str, float]) -> Dict[str, float]:
        """
        Score how much an actor amplifies each discourse frame.
        discourse_frames: {frame_name: base_salience_score}
        Returns adjusted salience per frame weighted by actor's axis positions.
        """
        # Example: "immigration" frame weighted by cultural + identity axes
        FRAME_AXIS_MAP = {
            "immigration":    ["cultural", "identity"],
            "fiscal_policy":  ["economic"],
            "foreign_wars":   ["foreign_policy"],
            "civil_liberties":["authority"],
            "nationalism":    ["identity", "cultural"],
            "antisemitism":   ["identity"],
            "trade":          ["economic", "foreign_policy"],
        }

        pos_dict = {
            "economic":       actor.position.economic,
            "cultural":       actor.position.cultural,
            "foreign_policy": actor.position.foreign_policy,
            "authority":      actor.position.authority,
            "identity":       actor.position.identity,
            "institutional":  actor.position.institutional,
        }

        result = {}
        for frame, base_score in discourse_frames.items():
            axes = FRAME_AXIS_MAP.get(frame, [])
            if not axes:
                result[frame] = base_score
            else:
                axis_scores = [pos_dict.get(a, 0.5) for a in axes]
                amplification = sum(axis_scores) / len(axis_scores)
                # Amplification: >0.5 pushes salience up, <0.5 dampens
                result[frame] = round(base_score * (0.5 + amplification), 3)
        return result

    def analyze(
        self,
        actor: ActorNode,
        network: Optional[List[ActorNode]] = None,
        discourse_frames: Optional[Dict[str, float]] = None,
        graph_result=None,  # Optional[NetworkAnalysisResult] from NetworkEngine
    ) -> IdeologyNetworkMetrics:
        """
        Full ideology analysis for a single actor.

        Args:
            actor: The actor to analyze.
            network: Reference actors for polarization index computation.
            discourse_frames: Frame names → base salience scores.
            graph_result: Optional NetworkAnalysisResult from NetworkEngine.analyze_actor().
                          When supplied, centrality fields are populated instead of 0.0.
        """
        network = network or []
        discourse_frames = discourse_frames or {}

        pol_index = self.multipolar_polarization_index(actor, network) if network else 0.0
        coherence = self.coherence_score(actor)
        drift = self.temporal_drift(actor)
        salience = self.frame_salience(actor, discourse_frames)

        metrics = IdeologyNetworkMetrics(
            actor_id=actor.actor_id,
            coherence_score=round(coherence, 3),
            polarization_index=round(pol_index, 3),
            temporal_drift=round(drift, 3),
            frame_salience=salience,
        )

        if graph_result is not None:
            metrics.centrality_degree = graph_result.degree_centrality
            metrics.centrality_betweenness = graph_result.betweenness_centrality
            metrics.centrality_eigenvector = graph_result.eigenvector_centrality
            metrics.cluster_id = graph_result.cluster_id

        return metrics


# ---------------------------------------------------------------------------
# IdeologyGraphMetrics — polalgo.md SNA / nodal / multidimensional layer
# ---------------------------------------------------------------------------

@dataclass
class GraphCoherenceReport:
    """Full network-level ideological coherence output."""
    network_id: str
    coherence_score: float          # 0-1
    edge_density: float             # 0-1
    modularity_estimate: float      # 0-1 (higher = more community structure)
    fragmentation_risk: float       # 0-1 (high = isolated subgraphs / low cohesion)
    community_count: int
    communities: List[List[str]]    # actor_id groups
    constraint_score: float         # 0-1 belief system constraint (structural balance proxy)
    polarization_index: float       # mean pairwise Euclidean distance between actors
    bridging_actors: List[str]      # high-betweenness actors that cross factions
    hotpoint_frames: List[str]      # frames with highest polarization amplification
    temporal_drift_mean: float      # mean drift across all actors


class IdeologyGraphMetrics:
    """
    Graph-level ideology analysis for a network of political actors.
    Implements polalgo.md multi-axis, SNA-enhanced Politigon upgrades.

    Uses pure Python + NetworkX (no BERT/PyTorch required).
    GNN embedding paths are stubbed with centroid-based math equivalents.

    Key outputs:
      coherence_score        — graph density + centrality consistency
      modularity_estimate    — community fragmentation (Louvain approximation)
      polarization_index     — mean pairwise Euclidean distance across actors
      bridging_actors        — highest betweenness nodes
      hotpoint_frames        — most polarizing discourse frames
      constraint_score       — belief system structural balance

    Usage::
        igm = IdeologyGraphMetrics()
        engine = IdeologyEngine()
        report = igm.analyze_network(
            actors=[actor1, actor2, actor3],
            discourse_frames={"immigration": 0.8, "fiscal_policy": 0.6},
        )
        print(report.coherence_score, report.polarization_index)
    """

    def __init__(self) -> None:
        self._ie = IdeologyEngine()

    # ── 1. Coherence Score ─────────────────────────────────────────────────────

    def _actor_graph(self, actors: List[ActorNode]):
        """Build networkx DiGraph from actor connection lists."""
        try:
            import networkx as nx
            G = nx.DiGraph()
            for actor in actors:
                G.add_node(actor.actor_id, pos=actor.position.to_vector())
                for conn in actor.connections:
                    G.add_edge(actor.actor_id, conn)
            return G
        except ImportError:
            return None

    def network_coherence(self, actors: List[ActorNode]) -> Tuple[float, float, float]:
        """
        Returns (coherence_score, edge_density, modularity_estimate).
        coherence = 0.4×mean_actor_coherence + 0.35×edge_density + 0.25×(1-modularity)
        """
        if not actors:
            return 0.0, 0.0, 0.0

        # Per-actor coherence (variance-based)
        actor_coherences = [self._ie.coherence_score(a) for a in actors]
        mean_coherence = sum(actor_coherences) / len(actor_coherences)

        G = self._actor_graph(actors)
        if G is not None:
            try:
                import networkx as nx
                n = G.number_of_nodes()
                e = G.number_of_edges()
                max_edges = n * (n - 1) if n > 1 else 1
                density = e / max_edges
                # Louvain-style: estimate modularity as clustering coefficient proxy
                undirected = G.to_undirected()
                clustering = nx.average_clustering(undirected) if n > 1 else 0.0
                modularity_est = clustering  # proxy: high clustering ≈ high modularity/fragmentation
            except Exception:
                density = 0.5
                modularity_est = 0.5
        else:
            density = 0.5
            modularity_est = 0.5

        coherence = (
            mean_coherence  * 0.40 +
            density         * 0.35 +
            (1 - modularity_est) * 0.25
        )
        return round(coherence, 4), round(density, 4), round(modularity_est, 4)

    # ── 2. Community Detection (greedy approximation) ─────────────────────────

    def detect_communities(self, actors: List[ActorNode]) -> List[List[str]]:
        """
        Greedy community detection using ideological proximity clustering.
        Falls back to networkx greedy_modularity_communities when available.
        """
        if not actors:
            return []

        G = self._actor_graph(actors)
        if G is not None:
            try:
                import networkx as nx
                undirected = G.to_undirected()
                if undirected.number_of_edges() == 0:
                    raise ValueError("no edges")
                communities = nx.algorithms.community.greedy_modularity_communities(undirected)
                return [list(c) for c in communities]
            except Exception:
                pass

        # Fallback: k-means style on ideology vectors (k=2 or k=3)
        id_map = {a.actor_id: a.position.to_vector() for a in actors}
        if len(actors) <= 2:
            return [[a.actor_id for a in actors]]

        # Split on economic axis as primary separator
        left  = [a.actor_id for a in actors if a.position.economic < 0.5]
        right = [a.actor_id for a in actors if a.position.economic >= 0.5]
        return [c for c in [left, right] if c]

    # ── 3. Polarization Index ─────────────────────────────────────────────────

    def compute_polarization_index(self, actors: List[ActorNode]) -> float:
        """Mean pairwise Euclidean distance across all actor ideology vectors."""
        if len(actors) < 2:
            return 0.0
        vecs = [a.position.to_vector() for a in actors]
        distances = []
        for i, v1 in enumerate(vecs):
            for v2 in vecs[i+1:]:
                d = math.sqrt(sum((a - b) ** 2 for a, b in zip(v1, v2)))
                distances.append(d)
        max_dist = math.sqrt(len(IDEOLOGICAL_AXES))
        raw = sum(distances) / len(distances)
        return round(min(raw / max_dist, 1.0), 4)

    # ── 4. Bridging Actors (betweenness proxy) ────────────────────────────────

    def bridging_actors(self, actors: List[ActorNode], top_n: int = 3) -> List[str]:
        """
        Identify actors that bridge ideological clusters.
        Uses networkx betweenness_centrality when available,
        falls back to position-centrist proximity.
        """
        if not actors:
            return []

        G = self._actor_graph(actors)
        if G is not None:
            try:
                import networkx as nx
                bc = nx.betweenness_centrality(G.to_undirected())
                ranked = sorted(bc, key=bc.__getitem__, reverse=True)
                return ranked[:top_n]
            except Exception:
                pass

        # Fallback: actors closest to median position are "bridgers"
        vecs = {a.actor_id: a.position.to_vector() for a in actors}
        n = len(actors)
        median_vec = [
            statistics.median(v[i] for v in vecs.values())
            for i in range(len(IDEOLOGICAL_AXES))
        ]
        dists = {
            aid: math.sqrt(sum((a - b) ** 2 for a, b in zip(v, median_vec)))
            for aid, v in vecs.items()
        }
        return sorted(dists, key=dists.__getitem__)[:top_n]

    # ── 5. Hotpoint Frame Detection ───────────────────────────────────────────

    def hotpoint_frames(
        self,
        actors: List[ActorNode],
        discourse_frames: Dict[str, float],
        top_n: int = 3,
    ) -> List[str]:
        """
        Frames with highest variance across actors → most polarizing.
        """
        if not actors or not discourse_frames:
            return []
        frame_scores: Dict[str, List[float]] = {f: [] for f in discourse_frames}
        for actor in actors:
            salience = self._ie.frame_salience(actor, discourse_frames)
            for frame, score in salience.items():
                if frame in frame_scores:
                    frame_scores[frame].append(score)
        variance = {
            f: (statistics.variance(scores) if len(scores) > 1 else 0.0)
            for f, scores in frame_scores.items()
        }
        return sorted(variance, key=variance.__getitem__, reverse=True)[:top_n]

    # ── 6. Belief Constraint Score ────────────────────────────────────────────

    def constraint_score(self, actors: List[ActorNode]) -> float:
        """
        Structural balance proxy: fraction of actor triads that are 'balanced'
        (coherent belief alignment within triplets).
        Falls back to standard deviation of coherence scores.
        """
        if len(actors) < 3:
            coherences = [self._ie.coherence_score(a) for a in actors]
            return round(sum(coherences) / max(len(coherences), 1), 4)

        G = self._actor_graph(actors)
        if G is not None:
            try:
                import networkx as nx
                undirected = G.to_undirected()
                tc = nx.transitivity(undirected)  # global clustering coefficient
                return round(tc, 4)
            except Exception:
                pass

        # Fallback: mean coherence as constraint proxy
        coherences = [self._ie.coherence_score(a) for a in actors]
        return round(sum(coherences) / len(coherences), 4)

    # ── 7. Master Analyze ─────────────────────────────────────────────────────

    def analyze_network(
        self,
        actors: List[ActorNode],
        discourse_frames: Optional[Dict[str, float]] = None,
        network_id: str = "default",
    ) -> GraphCoherenceReport:
        """
        Full SNA-enhanced ideology analysis for a network of actors.
        Returns a GraphCoherenceReport with all polalgo.md metrics.
        """
        discourse_frames = discourse_frames or {}

        coherence, density, modularity = self.network_coherence(actors)
        communities = self.detect_communities(actors)
        pol_index = self.compute_polarization_index(actors)
        bridgers = self.bridging_actors(actors)
        hotpoints = self.hotpoint_frames(actors, discourse_frames)
        constraint = self.constraint_score(actors)

        # Fragmentation risk = high modularity + low density
        fragmentation = round((modularity * 0.6 + (1 - density) * 0.4), 4)

        # Mean temporal drift
        drifts = [self._ie.temporal_drift(a) for a in actors]
        mean_drift = round(sum(drifts) / max(len(drifts), 1), 4)

        return GraphCoherenceReport(
            network_id=network_id,
            coherence_score=coherence,
            edge_density=density,
            modularity_estimate=modularity,
            fragmentation_risk=fragmentation,
            community_count=len(communities),
            communities=communities,
            constraint_score=constraint,
            polarization_index=pol_index,
            bridging_actors=bridgers,
            hotpoint_frames=hotpoints,
            temporal_drift_mean=mean_drift,
        )
