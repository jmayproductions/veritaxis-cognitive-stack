"""
GEOFIN Capital Graph — BFS/DFS traversal of capital flow networks.

Supports:
- Shortest path (BFS by hop count)
- All paths (DFS up to max_depth)
- Degree centrality + flow centrality
- Top extractors by outflow or net extraction
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from ..models import CapitalFlowEdge, GEOFINRegistry


@dataclass
class PathResult:
    """A path through the capital flow graph."""
    path:       List[str]           # Node IDs from source to target
    edges:      List[CapitalFlowEdge]
    total_flow: float               # Total magnitude along path (B USD)

    def __len__(self) -> int:
        return len(self.path)


@dataclass
class CentralityResult:
    """Degree and flow centrality for a graph node."""
    node_id:    str
    in_degree:  int
    out_degree: int
    in_flow:    float   # Total USD B received
    out_flow:   float   # Total USD B sent

    @property
    def total_degree(self) -> int:
        return self.in_degree + self.out_degree

    @property
    def net_flow(self) -> float:
        """Positive = net recipient. Negative = net extractor."""
        return self.in_flow - self.out_flow


class CapitalGraph:
    """
    Directed graph over CapitalFlowEdge objects from GEOFINRegistry.

    Builds adjacency list on construction; lightweight re-build via _build().
    """

    def __init__(self, registry: GEOFINRegistry) -> None:
        self.registry = registry
        self._adj: Dict[str, List[CapitalFlowEdge]] = {}
        self._rev: Dict[str, List[CapitalFlowEdge]] = {}
        self._build()

    def _build(self) -> None:
        self._adj.clear()
        self._rev.clear()
        for flow in self.registry.capital_flows:
            self._adj.setdefault(flow.source_id, []).append(flow)
            self._rev.setdefault(flow.target_id, []).append(flow)
            # Ensure target appears in _adj even if it has no outflows
            self._adj.setdefault(flow.target_id, [])
            self._rev.setdefault(flow.source_id, [])

    def nodes(self) -> Set[str]:
        return set(self._adj) | set(self._rev)

    # ── Path Finding ──────────────────────────────────────────────────────────

    def shortest_path(self, source: str, target: str) -> Optional[PathResult]:
        """BFS shortest path by hop count."""
        if source not in self._adj and source not in self._rev:
            return None
        visited: Set[str] = {source}
        queue: deque = deque([(source, [source], [])])
        while queue:
            node, path, edges = queue.popleft()
            if node == target:
                return PathResult(path=path, edges=edges, total_flow=sum(e.magnitude_usd_b for e in edges))
            for edge in self._adj.get(node, []):
                nxt = edge.target_id
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, path + [nxt], edges + [edge]))
        return None

    def all_paths(self, source: str, target: str, max_depth: int = 5) -> List[PathResult]:
        """DFS all paths up to max_depth hops."""
        results: List[PathResult] = []
        self._dfs(source, target, [source], [], max_depth, results)
        return results

    def _dfs(
        self, current: str, target: str,
        path: List[str], edges: List[CapitalFlowEdge],
        remaining: int, results: List[PathResult],
    ) -> None:
        if current == target and len(path) > 1:
            results.append(
                PathResult(path=list(path), edges=list(edges),
                           total_flow=sum(e.magnitude_usd_b for e in edges))
            )
            return
        if remaining <= 0:
            return
        for edge in self._adj.get(current, []):
            nxt = edge.target_id
            if nxt not in path:
                path.append(nxt)
                edges.append(edge)
                self._dfs(nxt, target, path, edges, remaining - 1, results)
                path.pop()
                edges.pop()

    # ── Centrality ────────────────────────────────────────────────────────────

    def degree_centrality(self) -> Dict[str, CentralityResult]:
        result: Dict[str, CentralityResult] = {}
        for node in self.nodes():
            out_edges = self._adj.get(node, [])
            in_edges  = self._rev.get(node, [])
            result[node] = CentralityResult(
                node_id=node,
                in_degree=len(in_edges),
                out_degree=len(out_edges),
                in_flow=sum(e.magnitude_usd_b for e in in_edges),
                out_flow=sum(e.magnitude_usd_b for e in out_edges),
            )
        return result

    def top_by_outflow(self, n: int = 5) -> List[CentralityResult]:
        """Nodes with highest total outflow (top capital extractors)."""
        centrality = self.degree_centrality()
        return sorted(centrality.values(), key=lambda c: c.out_flow, reverse=True)[:n]

    def top_by_net_extraction(self, n: int = 5) -> List[CentralityResult]:
        """
        Nodes with highest net outflow minus inflow — true net extractors.
        Negative net_flow = net resource producer (historical victim nation).
        """
        centrality = self.degree_centrality()
        return sorted(
            centrality.values(),
            key=lambda c: c.out_flow - c.in_flow,
            reverse=True,
        )[:n]

    # ── Navigation ────────────────────────────────────────────────────────────

    def neighbors(self, node_id: str) -> List[str]:
        return [e.target_id for e in self._adj.get(node_id, [])]

    def predecessors(self, node_id: str) -> List[str]:
        return [e.source_id for e in self._rev.get(node_id, [])]

    def is_reachable(self, source: str, target: str) -> bool:
        return self.shortest_path(source, target) is not None
