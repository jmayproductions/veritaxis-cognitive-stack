"""
Politigon Multidimensional Metrics
====================================
Three interlocking metric sub-systems for political actor network analysis:

  1. SNAMetrics       — Social Network Analysis (centrality, clustering, betweenness)
  2. GraphMetrics     — Graph theory measures (density, diameter, clique detection)
  3. NetworkFlowMetrics — Network flow analysis (influence propagation, bottlenecks)

All three systems operate on a shared ActorGraph representation and produce
normalized scores (0–1) that feed downstream modules:
  - ZNIE STD axis   : high centrality actors boosted (influence = narrative control)
  - ESA             : network_dominance modifier for actors above centrality threshold
  - Politigon PVI   : network flow score feeds Performative Virtue Index
  - EntityLogic     : coalition structure from clique detection

Spec source: polalgo.md (Politigon multidimensional metrics section)
"""
from __future__ import annotations

import math
import statistics
from collections import defaultdict, deque
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, FrozenSet, List, Optional, Set, Tuple


# ── Shared graph representation ─────────────────────────────────────────────

@dataclass
class ActorNode:
    actor_id: str
    name: str
    entity_type: str    # "politician", "agency", "corporation", "NGO", etc.
    ideology_score: float = 0.5     # 0 (far-left) → 1 (far-right)
    corruption_score: float = 0.0   # CCHI equivalent, 0–1
    influence_weight: float = 1.0   # node weight for flow calculations


@dataclass
class ActorEdge:
    source_id: str
    target_id: str
    weight: float = 1.0     # relationship strength 0–1
    edge_type: str = "association"   # "funding", "voting", "communication", "social"
    directed: bool = False


class ActorGraph:
    """
    Lightweight directed/undirected actor graph.

    Adjacency stored as: adj[node_id] = {neighbor_id: weight}
    """

    def __init__(self):
        self._nodes: Dict[str, ActorNode] = {}
        self._adj:   Dict[str, Dict[str, float]] = defaultdict(dict)
        self._edges: List[ActorEdge] = []

    def add_node(self, node: ActorNode) -> None:
        self._nodes[node.actor_id] = node
        if node.actor_id not in self._adj:
            self._adj[node.actor_id] = {}

    def add_edge(self, edge: ActorEdge) -> None:
        self._edges.append(edge)
        self._adj[edge.source_id][edge.target_id] = edge.weight
        if not edge.directed:
            self._adj[edge.target_id][edge.source_id] = edge.weight
        # Ensure nodes exist
        if edge.source_id not in self._nodes:
            self._nodes[edge.source_id] = ActorNode(edge.source_id, edge.source_id, "unknown")
        if edge.target_id not in self._nodes:
            self._nodes[edge.target_id] = ActorNode(edge.target_id, edge.target_id, "unknown")

    @property
    def nodes(self) -> List[str]:
        return list(self._nodes.keys())

    @property
    def node_count(self) -> int:
        return len(self._nodes)

    @property
    def edge_count(self) -> int:
        return len(self._edges)

    def neighbors(self, node_id: str) -> Dict[str, float]:
        return self._adj.get(node_id, {})

    def get_node(self, node_id: str) -> Optional[ActorNode]:
        return self._nodes.get(node_id)

    def weight(self, u: str, v: str) -> float:
        return self._adj.get(u, {}).get(v, 0.0)

    def has_edge(self, u: str, v: str) -> bool:
        return v in self._adj.get(u, {})


# ── 1. Social Network Analysis ──────────────────────────────────────────────

@dataclass
class SNAResult:
    degree_centrality:       Dict[str, float]
    betweenness_centrality:  Dict[str, float]
    closeness_centrality:    Dict[str, float]
    clustering_coefficient:  Dict[str, float]
    eigenvector_centrality:  Dict[str, float]
    top_influencers:         List[Tuple[str, float]]   # (actor_id, score)
    network_cohesion:        float   # avg clustering, 0–1
    polarization_index:      float   # ideology std dev, 0–1
    znie_std_boost:          float
    esa_modifiers:           List[str]


class SNAMetrics:
    """
    Social Network Analysis metrics on ActorGraph.

    Usage::
        sna = SNAMetrics()
        result = sna.compute(graph)
        print(result.top_influencers[:3])
    """

    N_ITER_EIGEN = 50   # Power iteration steps for eigenvector centrality

    def compute(self, graph: ActorGraph) -> SNAResult:
        nodes = graph.nodes
        if not nodes:
            return self._empty()

        deg  = self._degree_centrality(graph)
        btw  = self._betweenness_centrality(graph)
        clo  = self._closeness_centrality(graph)
        clus = self._clustering_coefficient(graph)
        eig  = self._eigenvector_centrality(graph, deg)

        # Composite influence score per actor
        inf_scores = {
            n: (
                deg.get(n, 0) * 0.25
                + btw.get(n, 0) * 0.30
                + clo.get(n, 0) * 0.20
                + eig.get(n, 0) * 0.25
            )
            for n in nodes
        }
        top = sorted(inf_scores.items(), key=lambda x: -x[1])[:10]

        cohesion = statistics.mean(clus.values()) if clus else 0.0

        # Polarization: std dev of ideology scores
        ideologies = [
            graph.get_node(n).ideology_score
            for n in nodes
            if graph.get_node(n)
        ]
        polarization = (
            min(1.0, statistics.stdev(ideologies) / 0.5)
            if len(ideologies) >= 2 else 0.0
        )

        # ZNIE boost from top influencer centrality
        top_score = top[0][1] if top else 0.0
        znie_boost = round(top_score * 15.0, 2)

        esa = []
        if top_score > 0.70:
            esa.append("network_dominance")
        if polarization > 0.70:
            esa.append("political_polarization")

        return SNAResult(
            degree_centrality=deg,
            betweenness_centrality=btw,
            closeness_centrality=clo,
            clustering_coefficient=clus,
            eigenvector_centrality=eig,
            top_influencers=top,
            network_cohesion=round(cohesion, 4),
            polarization_index=round(polarization, 4),
            znie_std_boost=znie_boost,
            esa_modifiers=esa,
        )

    # ── Centrality implementations ──────────────────────────────────────────

    def _degree_centrality(self, graph: ActorGraph) -> Dict[str, float]:
        n = graph.node_count
        if n <= 1:
            return {node: 0.0 for node in graph.nodes}
        return {
            node: len(graph.neighbors(node)) / (n - 1)
            for node in graph.nodes
        }

    def _betweenness_centrality(self, graph: ActorGraph) -> Dict[str, float]:
        """Brandes algorithm O(V·E)."""
        nodes = graph.nodes
        btw = {n: 0.0 for n in nodes}

        for s in nodes:
            stack = []
            pred:  Dict[str, List[str]] = {n: [] for n in nodes}
            sigma: Dict[str, float]     = {n: 0.0 for n in nodes}
            dist:  Dict[str, int]       = {n: -1  for n in nodes}

            sigma[s] = 1.0
            dist[s]  = 0
            queue = deque([s])

            while queue:
                v = queue.popleft()
                stack.append(v)
                for w in graph.neighbors(v):
                    if dist[w] < 0:
                        queue.append(w)
                        dist[w] = dist[v] + 1
                    if dist[w] == dist[v] + 1:
                        sigma[w] += sigma[v]
                        pred[w].append(v)

            delta = {n: 0.0 for n in nodes}
            while stack:
                w = stack.pop()
                for v in pred[w]:
                    if sigma[w] != 0:
                        delta[v] += (sigma[v] / sigma[w]) * (1 + delta[w])
                if w != s:
                    btw[w] += delta[w]

        n = len(nodes)
        norm = (n - 1) * (n - 2) if n > 2 else 1
        return {k: v / norm for k, v in btw.items()}

    def _closeness_centrality(self, graph: ActorGraph) -> Dict[str, float]:
        nodes = graph.nodes
        result: Dict[str, float] = {}
        for s in nodes:
            dist = self._bfs_distances(graph, s)
            reachable = [d for d in dist.values() if d > 0]
            if not reachable:
                result[s] = 0.0
            else:
                result[s] = len(reachable) / sum(reachable)
        return result

    def _clustering_coefficient(self, graph: ActorGraph) -> Dict[str, float]:
        result: Dict[str, float] = {}
        for node in graph.nodes:
            nbrs = list(graph.neighbors(node).keys())
            k = len(nbrs)
            if k < 2:
                result[node] = 0.0
                continue
            triangles = sum(
                1 for i, u in enumerate(nbrs)
                for v in nbrs[i + 1:]
                if graph.has_edge(u, v) or graph.has_edge(v, u)
            )
            result[node] = 2 * triangles / (k * (k - 1))
        return result

    def _eigenvector_centrality(
        self, graph: ActorGraph, seed: Dict[str, float]
    ) -> Dict[str, float]:
        """Power iteration from degree centrality seed."""
        x = dict(seed)
        for _ in range(self.N_ITER_EIGEN):
            x_new = {n: 0.0 for n in graph.nodes}
            for n in graph.nodes:
                for nbr, w in graph.neighbors(n).items():
                    x_new[n] += w * x.get(nbr, 0.0)
            # Normalize
            norm = math.sqrt(sum(v ** 2 for v in x_new.values())) or 1.0
            x = {k: v / norm for k, v in x_new.items()}
        return x

    def _bfs_distances(self, graph: ActorGraph, start: str) -> Dict[str, int]:
        dist = {start: 0}
        queue = deque([start])
        while queue:
            node = queue.popleft()
            for nbr in graph.neighbors(node):
                if nbr not in dist:
                    dist[nbr] = dist[node] + 1
                    queue.append(nbr)
        return dist

    @staticmethod
    def _empty() -> SNAResult:
        return SNAResult(
            degree_centrality={}, betweenness_centrality={},
            closeness_centrality={}, clustering_coefficient={},
            eigenvector_centrality={}, top_influencers=[],
            network_cohesion=0.0, polarization_index=0.0,
            znie_std_boost=0.0, esa_modifiers=[],
        )


# ── 2. Graph Theory Metrics ──────────────────────────────────────────────────

@dataclass
class GraphMetricsResult:
    density:              float       # Edge count / max possible edges
    diameter:             int         # Longest shortest path
    radius:               int         # Min eccentricity
    cliques:              List[FrozenSet[str]]   # Maximal cliques (Bron-Kerbosch)
    clique_count:         int
    largest_clique_size:  int
    connected_components: int
    assortativity:        float       # Degree assortativity -1..1
    znie_std_boost:       float
    esa_modifiers:        List[str]


class GraphMetrics:
    """
    Graph theory measures on ActorGraph.

    Usage::
        gm = GraphMetrics()
        result = gm.compute(graph)
        print(result.density, result.cliques)
    """

    MAX_CLIQUE_NODES = 50   # Skip Bron-Kerbosch for very large graphs

    def compute(self, graph: ActorGraph) -> GraphMetricsResult:
        nodes = graph.nodes
        n = len(nodes)
        if n == 0:
            return self._empty()

        density = self._density(graph)
        ecc     = self._eccentricities(graph)
        diam    = max(ecc.values()) if ecc else 0
        radius  = min(ecc.values()) if ecc else 0

        cliques: List[FrozenSet[str]] = []
        if n <= self.MAX_CLIQUE_NODES:
            cliques = self._bron_kerbosch(graph)

        components = self._connected_components(graph)
        assort     = self._degree_assortativity(graph)

        largest = max((len(c) for c in cliques), default=0)

        znie_boost = round(density * 8.0 + (largest / max(n, 1)) * 7.0, 2)
        esa = []
        if len(cliques) >= 3 and largest >= 4:
            esa.append("coalition_structure")
        if assort > 0.5:
            esa.append("echo_chamber")

        return GraphMetricsResult(
            density=round(density, 4),
            diameter=diam,
            radius=radius,
            cliques=cliques,
            clique_count=len(cliques),
            largest_clique_size=largest,
            connected_components=components,
            assortativity=round(assort, 4),
            znie_std_boost=znie_boost,
            esa_modifiers=esa,
        )

    def _density(self, graph: ActorGraph) -> float:
        n = graph.node_count
        if n <= 1:
            return 0.0
        return graph.edge_count / (n * (n - 1) / 2)

    def _eccentricities(self, graph: ActorGraph) -> Dict[str, int]:
        sna = SNAMetrics()
        ecc: Dict[str, int] = {}
        for node in graph.nodes:
            dists = sna._bfs_distances(graph, node)
            reachable = [d for d in dists.values() if d > 0]
            ecc[node] = max(reachable) if reachable else 0
        return ecc

    def _bron_kerbosch(self, graph: ActorGraph) -> List[FrozenSet[str]]:
        """Bron-Kerbosch maximal clique enumeration."""
        cliques: List[FrozenSet[str]] = []
        nodes_set = set(graph.nodes)

        def _bk(R: Set[str], P: Set[str], X: Set[str]):
            if not P and not X:
                if R:
                    cliques.append(frozenset(R))
                return
            pivot = max(P | X, key=lambda v: len(set(graph.neighbors(v)) & P), default=None)
            if pivot is None:
                return
            pivot_nbrs = set(graph.neighbors(pivot))
            for v in list(P - pivot_nbrs):
                nbrs = set(graph.neighbors(v))
                _bk(R | {v}, P & nbrs, X & nbrs)
                P.discard(v)
                X.add(v)

        _bk(set(), set(nodes_set), set())
        return sorted(cliques, key=lambda c: -len(c))

    def _connected_components(self, graph: ActorGraph) -> int:
        visited: Set[str] = set()
        count = 0
        for node in graph.nodes:
            if node not in visited:
                count += 1
                queue = deque([node])
                while queue:
                    n = queue.popleft()
                    if n in visited:
                        continue
                    visited.add(n)
                    for nbr in graph.neighbors(n):
                        if nbr not in visited:
                            queue.append(nbr)
        return count

    def _degree_assortativity(self, graph: ActorGraph) -> float:
        """Pearson correlation of degrees at edge endpoints."""
        edges = [
            (len(graph.neighbors(u)), len(graph.neighbors(v)))
            for u, nbrs in graph._adj.items()
            for v in nbrs
        ]
        if len(edges) < 2:
            return 0.0
        xs = [e[0] for e in edges]
        ys = [e[1] for e in edges]
        try:
            return statistics.correlation(xs, ys)
        except Exception:
            return 0.0

    @staticmethod
    def _empty() -> GraphMetricsResult:
        return GraphMetricsResult(
            density=0.0, diameter=0, radius=0,
            cliques=[], clique_count=0, largest_clique_size=0,
            connected_components=0, assortativity=0.0,
            znie_std_boost=0.0, esa_modifiers=[],
        )


# ── 3. Network Flow Metrics ──────────────────────────────────────────────────

@dataclass
class NetworkFlowResult:
    max_flow_pairs:     Dict[Tuple[str, str], float]   # (source,sink) → flow
    bottleneck_nodes:   List[str]                      # Min-cut nodes
    influence_reach:    Dict[str, float]               # Weighted reachability 0–1
    cascade_potential:  float                          # Epidemic spread factor R0-equiv
    flow_concentration: float                          # Herfindahl index of flows
    znie_std_boost:     float
    esa_modifiers:      List[str]


class NetworkFlowMetrics:
    """
    Network flow analysis: influence propagation and bottleneck detection.

    Influence reach uses weighted BFS; max-flow uses greedy augmenting paths.

    Usage::
        nfm = NetworkFlowMetrics()
        result = nfm.compute(graph, sources=["AIPAC", "NRA"])
    """

    def compute(
        self,
        graph: ActorGraph,
        sources: Optional[List[str]] = None,
    ) -> NetworkFlowResult:
        nodes = graph.nodes
        if not nodes:
            return self._empty()

        sources = sources or nodes[:1]

        # Influence reach: weighted BFS from each source
        reach = {s: self._weighted_reach(graph, s) for s in sources}

        # Max flow between top source-pair
        flow_pairs: Dict[Tuple[str, str], float] = {}
        if len(sources) >= 2:
            for i, s in enumerate(sources):
                for t in sources[i + 1:]:
                    f = self._greedy_max_flow(graph, s, t)
                    flow_pairs[(s, t)] = f

        # Bottleneck nodes (high betweenness, simple proxy: low degree + high reach)
        sna = SNAMetrics()
        btw = sna._betweenness_centrality(graph)
        bottlenecks = [
            n for n, b in sorted(btw.items(), key=lambda x: -x[1])[:5]
            if b > 0.1
        ]

        # Cascade potential (SIR-model R0 approximation)
        avg_degree = sum(len(graph.neighbors(n)) for n in nodes) / max(len(nodes), 1)
        avg_weight = (
            statistics.mean(
                w for u in nodes for w in graph.neighbors(u).values()
            ) if nodes else 0.5
        )
        R0 = avg_degree * avg_weight
        cascade = min(1.0, R0 / 5.0)   # Normalize: R0=5 → full cascade

        # Herfindahl concentration index on reach scores
        all_reach = list(reach.values())
        if len(all_reach) >= 2 and sum(all_reach) > 0:
            shares = [r / sum(all_reach) for r in all_reach]
            hhi = sum(s ** 2 for s in shares)
        else:
            hhi = 1.0

        znie_boost = round(cascade * 10.0 + hhi * 5.0, 2)
        esa = []
        if hhi > 0.60:
            esa.append("information_monopoly")
        if cascade > 0.70:
            esa.append("narrative_cascade_risk")

        return NetworkFlowResult(
            max_flow_pairs=flow_pairs,
            bottleneck_nodes=bottlenecks,
            influence_reach=reach,
            cascade_potential=round(cascade, 4),
            flow_concentration=round(hhi, 4),
            znie_std_boost=znie_boost,
            esa_modifiers=esa,
        )

    def _weighted_reach(self, graph: ActorGraph, start: str) -> float:
        """Weighted BFS reach: sum of weights to all reachable nodes."""
        dist: Dict[str, float] = {start: 0.0}
        queue = deque([start])
        total_weight = 0.0
        while queue:
            node = queue.popleft()
            for nbr, w in graph.neighbors(node).items():
                if nbr not in dist:
                    dist[nbr] = dist[node] + w
                    total_weight += w
                    queue.append(nbr)
        n = graph.node_count
        return min(1.0, total_weight / max(n, 1))

    def _greedy_max_flow(self, graph: ActorGraph, s: str, t: str) -> float:
        """Greedy augmenting path max-flow approximation (not exact)."""
        capacity = {
            (u, v): w
            for u, nbrs in graph._adj.items()
            for v, w in nbrs.items()
        }
        flow = 0.0
        for _ in range(100):   # Max 100 augmenting paths
            path = self._bfs_path(graph, s, t, capacity)
            if not path:
                break
            bottleneck = min(capacity.get((path[i], path[i + 1]), 0.0)
                             for i in range(len(path) - 1))
            if bottleneck <= 0:
                break
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                capacity[(u, v)] = capacity.get((u, v), 0.0) - bottleneck
                capacity[(v, u)] = capacity.get((v, u), 0.0) + bottleneck
            flow += bottleneck
        return flow

    def _bfs_path(
        self,
        graph: ActorGraph,
        s: str, t: str,
        capacity: Dict[Tuple[str, str], float],
    ) -> Optional[List[str]]:
        parent: Dict[str, Optional[str]] = {s: None}
        queue = deque([s])
        while queue:
            node = queue.popleft()
            if node == t:
                path = []
                while node is not None:
                    path.append(node)
                    node = parent[node]
                return path[::-1]
            for nbr in graph.neighbors(node):
                if nbr not in parent and capacity.get((node, nbr), 0) > 0:
                    parent[nbr] = node
                    queue.append(nbr)
        return None

    @staticmethod
    def _empty() -> NetworkFlowResult:
        return NetworkFlowResult(
            max_flow_pairs={}, bottleneck_nodes=[],
            influence_reach={}, cascade_potential=0.0,
            flow_concentration=0.0, znie_std_boost=0.0, esa_modifiers=[],
        )


# ── Unified Multidimensional Analyzer ───────────────────────────────────────

@dataclass
class MultidimensionalResult:
    sna:   SNAResult
    graph: GraphMetricsResult
    flow:  NetworkFlowResult
    composite_influence: float   # Weighted aggregate 0–1
    znie_std_boost:      float   # Total boost for ZNIE STD axis
    esa_modifiers:       List[str]
    summary:             str


class MultidimensionalAnalyzer:
    """
    Run all three metric systems in one pass.

    Usage::
        analyzer = MultidimensionalAnalyzer()
        result = analyzer.analyze(graph, sources=["AIPAC", "NRA"])
    """

    def __init__(self):
        self._sna  = SNAMetrics()
        self._gm   = GraphMetrics()
        self._nfm  = NetworkFlowMetrics()

    def analyze(
        self,
        graph: ActorGraph,
        sources: Optional[List[str]] = None,
    ) -> MultidimensionalResult:
        sna_r  = self._sna.compute(graph)
        gm_r   = self._gm.compute(graph)
        flow_r = self._nfm.compute(graph, sources)

        # Composite influence = SNA cohesion + graph density + cascade
        composite = min(1.0, (
            sna_r.network_cohesion  * 0.30
            + gm_r.density          * 0.30
            + flow_r.cascade_potential * 0.40
        ))

        total_znie = min(30.0,
            sna_r.znie_std_boost + gm_r.znie_std_boost + flow_r.znie_std_boost
        )

        # Deduplicated ESA
        esa_seen: Set[str] = set()
        esa_dedup: List[str] = []
        for m in sna_r.esa_modifiers + gm_r.esa_modifiers + flow_r.esa_modifiers:
            if m not in esa_seen:
                esa_seen.add(m)
                esa_dedup.append(m)

        top_names = [
            graph.get_node(nid).name if graph.get_node(nid) else nid
            for nid, _ in sna_r.top_influencers[:3]
        ]

        return MultidimensionalResult(
            sna=sna_r,
            graph=gm_r,
            flow=flow_r,
            composite_influence=round(composite, 4),
            znie_std_boost=round(total_znie, 2),
            esa_modifiers=esa_dedup,
            summary=(
                f"Multidimensional: influence={composite:.1%}, "
                f"density={gm_r.density:.3f}, cascade_R0={flow_r.cascade_potential:.3f}, "
                f"cliques={gm_r.clique_count}, top actors={top_names}."
            ),
        )
