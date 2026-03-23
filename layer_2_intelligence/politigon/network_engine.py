"""
Politigon Network Graph Engine
================================
Graph-based centrality and community analysis for political actor networks.

Fills the previously-zeroed fields in IdeologyNetworkMetrics:
    centrality_degree, centrality_betweenness, centrality_eigenvector, cluster_id

Also provides:
    - Shortest path traversal between actors
    - Community/cluster detection
    - Epstein knowledge-graph ingestion from JSON

No external dependencies — pure Python stdlib only.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple


# ── Core graph types ──────────────────────────────────────────────────────────

@dataclass
class Edge:
    source: str
    target: str
    weight: float = 1.0
    relationship_type: str = ""
    metadata: dict = field(default_factory=dict)


@dataclass
class ActorGraph:
    """
    Weighted undirected graph of political actors.
    Internally stored as adjacency dict: node_id → {neighbor_id: Edge}.
    """
    nodes: Dict[str, dict] = field(default_factory=dict)   # id → attributes
    adj: Dict[str, Dict[str, Edge]] = field(default_factory=lambda: defaultdict(dict))

    def add_node(self, node_id: str, **attrs) -> None:
        self.nodes[node_id] = attrs

    def add_edge(self, source: str, target: str, weight: float = 1.0,
                 relationship_type: str = "", metadata: dict = None) -> None:
        if source not in self.nodes:
            self.nodes[source] = {}
        if target not in self.nodes:
            self.nodes[target] = {}
        e = Edge(source, target, weight, relationship_type, metadata or {})
        self.adj[source][target] = e
        self.adj[target][source] = e   # undirected

    @property
    def node_count(self) -> int:
        return len(self.nodes)

    @property
    def edge_count(self) -> int:
        # Each undirected edge stored twice
        return sum(len(v) for v in self.adj.values()) // 2

    def neighbors(self, node_id: str) -> List[str]:
        return list(self.adj.get(node_id, {}).keys())

    def degree(self, node_id: str) -> int:
        return len(self.adj.get(node_id, {}))

    def weighted_degree(self, node_id: str) -> float:
        return sum(e.weight for e in self.adj.get(node_id, {}).values())


# ── Centrality algorithms ──────────────────────────────────────────────────────

class CentralityEngine:
    """
    Pure-Python graph centrality algorithms.
    All methods return a dict: node_id → normalized_score (0.0–1.0).
    """

    def degree_centrality(self, graph: ActorGraph) -> Dict[str, float]:
        """
        Degree centrality: d(v) / (n-1).
        Uses weighted degree normalized to the max weighted degree in the graph.
        """
        n = graph.node_count
        if n <= 1:
            return {nid: 0.0 for nid in graph.nodes}
        raw = {nid: graph.weighted_degree(nid) for nid in graph.nodes}
        max_val = max(raw.values()) if raw else 1.0
        if max_val == 0:
            return {nid: 0.0 for nid in graph.nodes}
        return {nid: round(v / max_val, 4) for nid, v in raw.items()}

    def betweenness_centrality(self, graph: ActorGraph) -> Dict[str, float]:
        """
        Brandes algorithm — exact betweenness, O(VE).
        Returns normalized scores (divided by (n-1)(n-2)/2).
        """
        nodes = list(graph.nodes.keys())
        n = len(nodes)
        betweenness: Dict[str, float] = {nid: 0.0 for nid in nodes}

        for s in nodes:
            # BFS from s
            stack: List[str] = []
            pred: Dict[str, List[str]] = {v: [] for v in nodes}
            sigma: Dict[str, float] = {v: 0.0 for v in nodes}
            dist: Dict[str, int] = {v: -1 for v in nodes}
            sigma[s] = 1.0
            dist[s] = 0
            queue: deque = deque([s])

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

            # Accumulate
            delta: Dict[str, float] = {v: 0.0 for v in nodes}
            while stack:
                w = stack.pop()
                for v in pred[w]:
                    if sigma[w] != 0:
                        delta[v] += (sigma[v] / sigma[w]) * (1.0 + delta[w])
                if w != s:
                    betweenness[w] += delta[w]

        # Normalize: divide by (n-1)(n-2)/2 for undirected
        norm = (n - 1) * (n - 2) / 2 if n > 2 else 1.0
        return {nid: round(v / norm, 4) for nid, v in betweenness.items()}

    def eigenvector_centrality(
        self, graph: ActorGraph, max_iter: int = 100, tol: float = 1e-6
    ) -> Dict[str, float]:
        """
        Power iteration eigenvector centrality.
        Converges to the principal eigenvector of the adjacency matrix.
        """
        nodes = list(graph.nodes.keys())
        n = len(nodes)
        if n == 0:
            return {}

        x: Dict[str, float] = {nid: 1.0 for nid in nodes}

        for _ in range(max_iter):
            x_new: Dict[str, float] = {}
            for nid in nodes:
                total = sum(
                    graph.adj[nid][nb].weight * x[nb]
                    for nb in graph.neighbors(nid)
                )
                x_new[nid] = total

            # Normalize by L2 norm
            norm = math.sqrt(sum(v ** 2 for v in x_new.values())) or 1.0
            x_new = {k: v / norm for k, v in x_new.items()}

            # Check convergence
            err = sum(abs(x_new[k] - x[k]) for k in nodes)
            x = x_new
            if err < tol:
                break

        # Normalize to [0,1]
        max_val = max(x.values()) if x else 1.0
        if max_val == 0:
            return {nid: 0.0 for nid in nodes}
        return {nid: round(v / max_val, 4) for nid, v in x.items()}

    def all_centralities(self, graph: ActorGraph) -> Dict[str, Dict[str, float]]:
        """Run all three and return combined dict: centrality_type → {node_id: score}."""
        return {
            "degree":      self.degree_centrality(graph),
            "betweenness": self.betweenness_centrality(graph),
            "eigenvector": self.eigenvector_centrality(graph),
        }


# ── Community detection ────────────────────────────────────────────────────────

class CommunityDetector:
    """
    Label propagation community detection.
    Fast, no dependencies, good enough for political actor networks (<10K nodes).
    Returns: node_id → community_id (str)
    """

    def detect(self, graph: ActorGraph, max_iter: int = 50) -> Dict[str, str]:
        nodes = list(graph.nodes.keys())
        if not nodes:
            return {}

        # Initialize each node with its own label
        labels: Dict[str, str] = {nid: nid for nid in nodes}

        for _ in range(max_iter):
            changed = False
            # Randomize order (deterministic: sort by current label)
            for nid in sorted(nodes, key=lambda n: labels[n]):
                neighbors = graph.neighbors(nid)
                if not neighbors:
                    continue

                # Count weighted votes per label
                votes: Dict[str, float] = defaultdict(float)
                for nb in neighbors:
                    edge_weight = graph.adj[nid][nb].weight
                    votes[labels[nb]] += edge_weight

                # Pick label with most votes; tie-break by label string (deterministic)
                best = max(votes, key=lambda l: (votes[l], l))
                if best != labels[nid]:
                    labels[nid] = best
                    changed = True

            if not changed:
                break

        # Normalize labels to sequential integers prefixed "C"
        unique = sorted(set(labels.values()))
        label_map = {old: f"C{i:03d}" for i, old in enumerate(unique)}
        return {nid: label_map[labels[nid]] for nid in nodes}


# ── Path finding ──────────────────────────────────────────────────────────────

class PathFinder:
    """Shortest path algorithms on ActorGraph."""

    def shortest_path(
        self, graph: ActorGraph, source: str, target: str, weighted: bool = True
    ) -> Tuple[Optional[List[str]], float]:
        """
        Dijkstra (weighted=True) or BFS (weighted=False).
        Returns (path, total_cost). path is None if unreachable.
        Cost for weighted = sum of inverse weights (high weight = short distance).
        """
        if source not in graph.nodes or target not in graph.nodes:
            return None, float("inf")
        if source == target:
            return [source], 0.0

        if weighted:
            return self._dijkstra(graph, source, target)
        else:
            return self._bfs(graph, source, target)

    def _dijkstra(self, graph: ActorGraph, source: str, target: str):
        import heapq
        # Distance = sum of (1/weight) so high-weight edges are "closer"
        dist: Dict[str, float] = {nid: float("inf") for nid in graph.nodes}
        dist[source] = 0.0
        prev: Dict[str, Optional[str]] = {nid: None for nid in graph.nodes}
        heap = [(0.0, source)]

        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            if u == target:
                break
            for nb, edge in graph.adj[u].items():
                w = 1.0 / max(edge.weight, 0.001)  # inverse weight
                nd = dist[u] + w
                if nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = u
                    heapq.heappush(heap, (nd, nb))

        if dist[target] == float("inf"):
            return None, float("inf")

        path = []
        cur: Optional[str] = target
        while cur is not None:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return path, round(dist[target], 4)

    def _bfs(self, graph: ActorGraph, source: str, target: str):
        queue = deque([(source, [source])])
        visited: Set[str] = {source}
        while queue:
            node, path = queue.popleft()
            for nb in graph.neighbors(node):
                if nb == target:
                    return path + [nb], float(len(path))
                if nb not in visited:
                    visited.add(nb)
                    queue.append((nb, path + [nb]))
        return None, float("inf")

    def all_paths_from(
        self, graph: ActorGraph, source: str, max_hops: int = 3
    ) -> Dict[str, Tuple[List[str], float]]:
        """Return shortest path to every reachable node within max_hops."""
        results = {}
        visited: Set[str] = {source}
        queue: deque = deque([(source, [source], 0.0)])

        while queue:
            node, path, cost = queue.popleft()
            if len(path) > max_hops + 1:
                continue
            for nb, edge in graph.adj[node].items():
                if nb not in visited:
                    visited.add(nb)
                    new_cost = cost + (1.0 / max(edge.weight, 0.001))
                    new_path = path + [nb]
                    results[nb] = (new_path, round(new_cost, 4))
                    queue.append((nb, new_path, new_cost))

        return results


# ── Epstein KG ingestion ──────────────────────────────────────────────────────

class EpsteinGraphLoader:
    """
    Load the Epstein EFTA knowledge graph JSON files into an ActorGraph.

    Expected files (from epstein_extract/Epstein-research-data-main/):
        knowledge_graph_entities.json
        knowledge_graph_relationships.json
    """

    def load(
        self,
        entities_path: str,
        relationships_path: str,
        min_weight: float = 1.0,
        evidence_filter: Optional[List[str]] = None,
    ) -> ActorGraph:
        """
        Build ActorGraph from Epstein EFTA knowledge graph JSON files.

        Args:
            entities_path: path to knowledge_graph_entities.json
            relationships_path: path to knowledge_graph_relationships.json
            min_weight: skip edges below this weight (default: 1.0)
            evidence_filter: if set, only include edges with matching evidence_type
                e.g. ["corroborated_testimony", "documentary_only"]
        """
        graph = ActorGraph()

        with open(entities_path, encoding="utf-8") as f:
            entities = json.load(f)

        for ent in entities:
            meta = {}
            if ent.get("metadata"):
                try:
                    meta = json.loads(ent["metadata"])
                except (json.JSONDecodeError, TypeError):
                    meta = {}
            graph.add_node(
                str(ent["id"]),
                name=ent.get("name", ""),
                entity_type=ent.get("entity_type", ""),
                **{k: v for k, v in meta.items()
                   if k in ("person_type", "occupation", "ds10_mention_count")},
            )

        with open(relationships_path, encoding="utf-8") as f:
            relationships = json.load(f)

        loaded = 0
        for rel in relationships:
            weight = float(rel.get("weight", 1.0))
            if weight < min_weight:
                continue

            meta = {}
            if rel.get("metadata"):
                try:
                    meta = json.loads(rel["metadata"])
                except (json.JSONDecodeError, TypeError):
                    meta = {}

            if evidence_filter and meta.get("evidence_type") not in evidence_filter:
                continue

            source = str(rel["source_entity_id"])
            target = str(rel["target_entity_id"])
            graph.add_edge(
                source=source,
                target=target,
                weight=weight,
                relationship_type=rel.get("relationship_type", ""),
                metadata={
                    "evidence_type": meta.get("evidence_type", ""),
                    "notes": meta.get("notes", ""),
                    "date_first": rel.get("date_first"),
                    "date_last": rel.get("date_last"),
                },
            )
            loaded += 1

        return graph


# ── Main NetworkEngine ─────────────────────────────────────────────────────────

@dataclass
class NetworkAnalysisResult:
    node_id: str
    name: str = ""
    degree_centrality: float = 0.0
    betweenness_centrality: float = 0.0
    eigenvector_centrality: float = 0.0
    cluster_id: str = ""
    connections: int = 0
    weighted_degree: float = 0.0


class NetworkEngine:
    """
    Full network analysis: centrality + communities.
    Primary integration point: call analyze_actor() with an actor_id to get
    scores ready to populate IdeologyNetworkMetrics.
    """

    def __init__(self):
        self._centrality = CentralityEngine()
        self._community = CommunityDetector()
        self._paths = PathFinder()
        self._cache: dict = {}

    def analyze_graph(self, graph: ActorGraph) -> Dict[str, NetworkAnalysisResult]:
        """
        Full analysis of every node in the graph.
        Results are cached — safe to call multiple times.
        """
        cache_key = id(graph)
        if cache_key in self._cache:
            return self._cache[cache_key]

        centralities = self._centrality.all_centralities(graph)
        communities = self._community.detect(graph)

        results = {}
        for nid, attrs in graph.nodes.items():
            results[nid] = NetworkAnalysisResult(
                node_id=nid,
                name=attrs.get("name", nid),
                degree_centrality=centralities["degree"].get(nid, 0.0),
                betweenness_centrality=centralities["betweenness"].get(nid, 0.0),
                eigenvector_centrality=centralities["eigenvector"].get(nid, 0.0),
                cluster_id=communities.get(nid, ""),
                connections=graph.degree(nid),
                weighted_degree=round(graph.weighted_degree(nid), 2),
            )

        self._cache[cache_key] = results
        return results

    def analyze_actor(
        self, graph: ActorGraph, actor_id: str
    ) -> Optional[NetworkAnalysisResult]:
        """Single-actor lookup — runs full graph analysis if not cached."""
        results = self.analyze_graph(graph)
        return results.get(actor_id)

    def path(
        self, graph: ActorGraph, source: str, target: str, weighted: bool = True
    ) -> Tuple[Optional[List[str]], float]:
        """Shortest path between two actor IDs. Returns (path, cost)."""
        return self._paths.shortest_path(graph, source, target, weighted)

    def reachable_within(
        self, graph: ActorGraph, source: str, max_hops: int = 3
    ) -> Dict[str, Tuple[List[str], float]]:
        """All actors reachable from source within max_hops."""
        return self._paths.all_paths_from(graph, source, max_hops)

    def top_n(
        self, graph: ActorGraph, n: int = 10,
        by: str = "eigenvector_centrality"
    ) -> List[NetworkAnalysisResult]:
        """Return top-N actors sorted by the given centrality metric."""
        results = self.analyze_graph(graph)
        return sorted(
            results.values(),
            key=lambda r: getattr(r, by, 0.0),
            reverse=True,
        )[:n]

    def cluster_members(
        self, graph: ActorGraph, cluster_id: str
    ) -> List[NetworkAnalysisResult]:
        """All actors in a given community cluster."""
        results = self.analyze_graph(graph)
        return [r for r in results.values() if r.cluster_id == cluster_id]
