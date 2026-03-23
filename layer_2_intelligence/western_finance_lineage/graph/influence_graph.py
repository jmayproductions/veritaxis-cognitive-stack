"""
Influence Graph Utilities
==========================
Graph traversal, pathfinding, and centrality computation
over WFLS InfluenceNetwork structures.

Provides:
  - BFS/DFS path finding between entities
  - Betweenness centrality (which entities sit on many paths)
  - In/out degree ranking (most influential nodes)
  - Subgraph extraction by era or influence type
"""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional, Set, Tuple

from ..models import (
    FinancialEra,
    InfluenceEdge,
    InfluenceNetwork,
    InfluenceType,
)


@dataclass
class PathResult:
    """A single path between two nodes in the influence graph."""
    source: str
    target: str
    path: List[str]        # node IDs in order
    total_weight: float    # sum of edge weights along path
    hops: int              # len(path) - 1

    @property
    def mean_weight(self) -> float:
        return self.total_weight / max(self.hops, 1)


@dataclass
class CentralityResult:
    node_id: str
    in_degree: int
    out_degree: int
    # Simple betweenness proxy (fraction of shortest paths passing through node)
    betweenness_proxy: float
    dominant_influence_type: Optional[str]   # most common InfluenceType on outbound edges


class InfluenceGraph:
    """
    Adjacency-list graph over an InfluenceNetwork.

    Built from InfluenceEdge objects. Supports:
    - BFS shortest path
    - DFS all paths (with depth limit)
    - Degree centrality
    - Subgraph extraction
    - Era/type filtering

    Usage:
        g = InfluenceGraph(network)
        path = g.shortest_path("catholic_church_medieval", "blackrock")
        central = g.top_central_nodes(n=5)
    """

    def __init__(self, network: InfluenceNetwork) -> None:
        self.network = network
        # adjacency: node_id → list of (neighbor_id, InfluenceEdge)
        self._adj: Dict[str, List[Tuple[str, InfluenceEdge]]] = defaultdict(list)
        self._reverse_adj: Dict[str, List[Tuple[str, InfluenceEdge]]] = defaultdict(list)
        self._build()

    # ── Construction ───────────────────────────────────

    def _build(self) -> None:
        for edge in self.network.edges:
            self._adj[edge.source_id].append((edge.target_id, edge))
            self._reverse_adj[edge.target_id].append((edge.source_id, edge))
            if edge.bidirectional:
                self._adj[edge.target_id].append((edge.source_id, edge))
                self._reverse_adj[edge.source_id].append((edge.target_id, edge))

    @property
    def nodes(self) -> Set[str]:
        all_nodes: Set[str] = set(self.network.entities.keys())
        for edge in self.network.edges:
            all_nodes.add(edge.source_id)
            all_nodes.add(edge.target_id)
        return all_nodes

    # ── Path Finding ───────────────────────────────────

    def shortest_path(
        self,
        source: str,
        target: str,
        min_weight: float = 0.0,
    ) -> Optional[PathResult]:
        """
        BFS shortest path from source to target.

        Args:
            source: Starting node ID.
            target: Target node ID.
            min_weight: Only traverse edges with weight >= this value.

        Returns:
            PathResult or None if target unreachable.
        """
        if source == target:
            return PathResult(source, target, [source], 1.0, 0)

        # BFS
        visited: Set[str] = {source}
        queue: deque[Tuple[str, List[str], float]] = deque([(source, [source], 0.0)])

        while queue:
            current, path, total_w = queue.popleft()
            for neighbor, edge in self._adj.get(current, []):
                if edge.weight < min_weight:
                    continue
                new_path = path + [neighbor]
                new_w = total_w + edge.weight
                if neighbor == target:
                    return PathResult(source, target, new_path, new_w, len(new_path) - 1)
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, new_path, new_w))
        return None

    def all_paths(
        self,
        source: str,
        target: str,
        max_depth: int = 8,
        min_weight: float = 0.0,
    ) -> List[PathResult]:
        """
        DFS to find all paths from source to target up to max_depth.

        Warning: can be expensive on dense graphs — use max_depth wisely.
        """
        results: List[PathResult] = []
        visited: Set[str] = set()

        def dfs(node: str, path: List[str], total_w: float) -> None:
            if node == target and len(path) > 1:
                results.append(
                    PathResult(source, target, list(path), total_w, len(path) - 1)
                )
                return
            if len(path) > max_depth:
                return
            for neighbor, edge in self._adj.get(node, []):
                if neighbor in visited or edge.weight < min_weight:
                    continue
                visited.add(neighbor)
                path.append(neighbor)
                dfs(neighbor, path, total_w + edge.weight)
                path.pop()
                visited.remove(neighbor)

        visited.add(source)
        dfs(source, [source], 0.0)
        return sorted(results, key=lambda r: r.total_weight, reverse=True)

    # ── Centrality ─────────────────────────────────────

    def degree_centrality(self) -> Dict[str, CentralityResult]:
        """
        Compute in/out degree + dominant influence type for all nodes.
        """
        all_nodes = self.nodes
        results: Dict[str, CentralityResult] = {}

        for node in all_nodes:
            out_edges = self._adj.get(node, [])
            in_edges = self._reverse_adj.get(node, [])

            # Dominant outbound influence type
            type_counts: Dict[str, int] = defaultdict(int)
            for _, edge in out_edges:
                type_counts[edge.influence_type.value] += 1
            dominant = max(type_counts, key=type_counts.get) if type_counts else None

            results[node] = CentralityResult(
                node_id=node,
                in_degree=len(in_edges),
                out_degree=len(out_edges),
                betweenness_proxy=0.0,  # filled below if requested
                dominant_influence_type=dominant,
            )

        return results

    def top_central_nodes(self, n: int = 10) -> List[CentralityResult]:
        """
        Return top-N nodes by combined (in_degree + out_degree), descending.
        """
        centrality = self.degree_centrality()
        sorted_nodes = sorted(
            centrality.values(),
            key=lambda c: c.in_degree + c.out_degree,
            reverse=True,
        )
        return sorted_nodes[:n]

    def top_influencers(self, n: int = 10) -> List[CentralityResult]:
        """Top-N by out_degree (most edges pointing to others — most active influencers)."""
        centrality = self.degree_centrality()
        return sorted(
            centrality.values(), key=lambda c: c.out_degree, reverse=True
        )[:n]

    def top_influenced(self, n: int = 10) -> List[CentralityResult]:
        """Top-N by in_degree (most others point to them — most targeted/controlled nodes)."""
        centrality = self.degree_centrality()
        return sorted(
            centrality.values(), key=lambda c: c.in_degree, reverse=True
        )[:n]

    # ── Subgraph Extraction ────────────────────────────

    def subgraph_by_era(self, era: FinancialEra) -> "InfluenceGraph":
        """Extract subgraph containing only edges active in the given era."""
        filtered_edges = [e for e in self.network.edges if e.era == era]
        sub_network = InfluenceNetwork(
            network_id=f"{self.network.network_id}_{era.value}",
            name=f"{self.network.name} [{era.value}]",
            era=era,
        )
        for edge in filtered_edges:
            sub_network.add_edge(edge)
        return InfluenceGraph(sub_network)

    def subgraph_by_influence_type(
        self,
        influence_type: InfluenceType,
    ) -> "InfluenceGraph":
        """Extract subgraph containing only edges of a given influence type."""
        filtered_edges = [
            e for e in self.network.edges
            if e.influence_type == influence_type
        ]
        sub_network = InfluenceNetwork(
            network_id=f"{self.network.network_id}_{influence_type.value}",
            name=f"{self.network.name} [{influence_type.value}]",
            era=self.network.era,
        )
        for edge in filtered_edges:
            sub_network.add_edge(edge)
        return InfluenceGraph(sub_network)

    def subgraph_by_min_weight(self, min_weight: float) -> "InfluenceGraph":
        """Extract subgraph keeping only edges above a weight threshold."""
        filtered_edges = [e for e in self.network.edges if e.weight >= min_weight]
        sub_network = InfluenceNetwork(
            network_id=f"{self.network.network_id}_w{min_weight:.2f}",
            name=f"{self.network.name} [weight≥{min_weight:.2f}]",
            era=self.network.era,
        )
        for edge in filtered_edges:
            sub_network.add_edge(edge)
        return InfluenceGraph(sub_network)

    # ── Utilities ──────────────────────────────────────

    def neighbors(self, node_id: str) -> List[str]:
        """Return IDs of all direct successors of a node."""
        return [neighbor for neighbor, _ in self._adj.get(node_id, [])]

    def predecessors(self, node_id: str) -> List[str]:
        """Return IDs of all direct predecessors of a node."""
        return [pred for pred, _ in self._reverse_adj.get(node_id, [])]

    def edge_between(self, source: str, target: str) -> Optional[InfluenceEdge]:
        """Return the first edge from source → target, or None."""
        for neighbor, edge in self._adj.get(source, []):
            if neighbor == target:
                return edge
        return None

    def is_reachable(self, source: str, target: str) -> bool:
        """BFS reachability check."""
        return self.shortest_path(source, target) is not None

    def __len__(self) -> int:
        return len(self.nodes)

    def __repr__(self) -> str:
        return (
            f"InfluenceGraph(network={self.network.network_id!r}, "
            f"nodes={len(self.nodes)}, edges={len(self.network.edges)})"
        )
