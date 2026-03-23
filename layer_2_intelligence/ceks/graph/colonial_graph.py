"""
CEKS Colonial Graph — directed weighted capital flow graph.
BFS/DFS path tracing + degree centrality for the influence map (CEKS-008).
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..models import CEKSRegistry, CapitalFlowEdge


@dataclass
class PathResult:
    path:       List[str]
    edges:      List[CapitalFlowEdge]
    total_flow: float


@dataclass
class CentralityResult:
    node_id:   str
    in_degree: int
    out_degree: int
    in_flow:   float
    out_flow:  float

    @property
    def net_flow(self) -> float:
        return self.out_flow - self.in_flow

    @property
    def total_degree(self) -> int:
        return self.in_degree + self.out_degree


class ColonialGraph:
    """Directed capital flow graph over CEKS registry."""

    def __init__(self, registry: CEKSRegistry):
        self._r = registry
        self._out: Dict[str, List[CapitalFlowEdge]] = {}
        self._in:  Dict[str, List[CapitalFlowEdge]] = {}
        self._build()

    def _build(self) -> None:
        for flow in self._r.capital_flows:
            self._out.setdefault(flow.source_id, []).append(flow)
            self._in.setdefault(flow.target_id,  []).append(flow)

    def neighbors(self, node_id: str) -> List[str]:
        return [f.target_id for f in self._out.get(node_id, [])]

    def predecessors(self, node_id: str) -> List[str]:
        return [f.source_id for f in self._in.get(node_id, [])]

    def is_reachable(self, source: str, target: str) -> bool:
        visited = set()
        q = deque([source])
        while q:
            node = q.popleft()
            if node == target:
                return True
            if node in visited:
                continue
            visited.add(node)
            q.extend(self.neighbors(node))
        return False

    def shortest_path(self, source: str, target: str) -> Optional[PathResult]:
        """BFS shortest path by hop count."""
        if source == target:
            return PathResult(path=[source], edges=[], total_flow=0.0)
        visited = {source}
        queue: deque = deque([([source], [])])
        while queue:
            path, edges = queue.popleft()
            for flow in self._out.get(path[-1], []):
                if flow.target_id in visited:
                    continue
                new_path  = path  + [flow.target_id]
                new_edges = edges + [flow]
                if flow.target_id == target:
                    total = sum(e.magnitude_usd_b for e in new_edges)
                    return PathResult(path=new_path, edges=new_edges, total_flow=total)
                visited.add(flow.target_id)
                queue.append((new_path, new_edges))
        return None

    def all_paths(self, source: str, target: str, max_depth: int = 5) -> List[PathResult]:
        """DFS all simple paths (cycle-safe)."""
        results: List[PathResult] = []

        def dfs(node: str, path: List[str], edges: List[CapitalFlowEdge]) -> None:
            if len(path) > max_depth + 1:
                return
            if node == target and len(path) > 1:
                total = sum(e.magnitude_usd_b for e in edges)
                results.append(PathResult(path=list(path), edges=list(edges), total_flow=total))
                return
            for flow in self._out.get(node, []):
                if flow.target_id not in path:
                    path.append(flow.target_id)
                    edges.append(flow)
                    dfs(flow.target_id, path, edges)
                    path.pop()
                    edges.pop()

        dfs(source, [source], [])
        return results

    def degree_centrality(self) -> Dict[str, CentralityResult]:
        nodes: Dict[str, CentralityResult] = {}
        all_nodes = set(self._out) | set(self._in)
        for n in all_nodes:
            out_edges = self._out.get(n, [])
            in_edges  = self._in.get(n, [])
            nodes[n] = CentralityResult(
                node_id=n,
                in_degree=len(in_edges),
                out_degree=len(out_edges),
                in_flow=sum(e.magnitude_usd_b for e in in_edges),
                out_flow=sum(e.magnitude_usd_b for e in out_edges),
            )
        return nodes

    def top_by_outflow(self, n: int = 5) -> List[CentralityResult]:
        centrality = self.degree_centrality()
        return sorted(centrality.values(), key=lambda c: c.out_flow, reverse=True)[:n]

    def top_by_net_extraction(self, n: int = 5) -> List[CentralityResult]:
        """Nodes with highest in_flow (capital received = extractors)."""
        centrality = self.degree_centrality()
        return sorted(centrality.values(), key=lambda c: c.in_flow, reverse=True)[:n]
