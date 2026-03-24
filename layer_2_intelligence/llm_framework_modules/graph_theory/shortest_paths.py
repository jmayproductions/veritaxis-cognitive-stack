"""
Shortest Path Algorithms
=========================

Dijkstra, Bellman-Ford, Floyd-Warshall.
"""

from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field
import uuid
import heapq


@dataclass
class SingleSourceShortestPaths:
    """
    Single-source shortest paths
    
    Shortest paths from one source to all vertices
    """
    
    sssp_id: str
    
    # Distance from source
    distance: Dict = field(default_factory=dict)
    
    # Parent pointers
    parent: Dict = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.sssp_id:
            self.sssp_id = f"sssp_{uuid.uuid4().hex[:8]}"
    
    def initialize(self, graph, source):
        """
        Initialize distances to infinity
        """
        self.distance = {v: float('inf') for v in graph.vertices}
        self.distance[source] = 0
        self.parent = {v: None for v in graph.vertices}
    
    def relax(self, u, v, weight: float) -> bool:
        """
        Edge relaxation: d[v] = min(d[v], d[u] + w(u,v))
        """
        if self.distance[v] > self.distance[u] + weight:
            self.distance[v] = self.distance[u] + weight
            self.parent[v] = u
            return True
        return False
    
    def shortest_path(self, target) -> List:
        """
        Reconstruct shortest path
        """
        if self.distance.get(target) == float('inf'):
            return []
        
        path = []
        current = target
        while current is not None:
            path.append(current)
            current = self.parent.get(current)
        
        return list(reversed(path))


@dataclass
class DijkstraAlgorithm(SingleSourceShortestPaths):
    """
    Dijkstra's algorithm
    
    Shortest paths with non-negative weights
    """
    
    dijkstra_id: str = ""
    
    def __post_init__(self):
        super().__post_init__()
        if not self.dijkstra_id:
            self.dijkstra_id = f"dijkstra_{uuid.uuid4().hex[:8]}"
    
    def compute(self, graph, source):
        """
        Dijkstra's algorithm
        
        Greedy: always expand closest unvisited vertex
        """
        self.initialize(graph, source)
        
        # Priority queue: (distance, vertex)
        pq = [(0, source)]
        visited = set()
        
        while pq:
            dist, u = heapq.heappop(pq)
            
            if u in visited:
                continue
            
            visited.add(u)
            
            # Relax outgoing edges
            for v in graph.neighbors(u):
                # Find edge weight
                weight = self._get_edge_weight(graph, u, v)
                
                if self.relax(u, v, weight):
                    heapq.heappush(pq, (self.distance[v], v))
    
    def _get_edge_weight(self, graph, u, v) -> float:
        """Get weight of edge (u,v)"""
        for edge in graph.edges:
            if edge.source == u and edge.target == v:
                return edge.weight
        return 1.0
    
    def time_complexity(self) -> str:
        """
        O((|V| + |E|) log |V|) with binary heap
        O(|V|²) with array
        O(|V| log |V| + |E|) with Fibonacci heap
        """
        return "O((V + E) log V) with binary heap"
    
    def correctness(self) -> str:
        """
        Requires non-negative weights
        """
        return "Only works for non-negative weights"


@dataclass
class BellmanFord(SingleSourceShortestPaths):
    """
    Bellman-Ford algorithm
    
    Handles negative weights, detects negative cycles
    """
    
    bf_id: str = ""
    
    def __post_init__(self):
        super().__post_init__()
        if not self.bf_id:
            self.bf_id = f"bellman_ford_{uuid.uuid4().hex[:8]}"
    
    def compute(self, graph, source) -> bool:
        """
        Bellman-Ford algorithm
        
        Returns True if no negative cycles, False otherwise
        """
        self.initialize(graph, source)
        
        # Relax all edges |V|-1 times
        for _ in range(len(graph.vertices) - 1):
            for edge in graph.edges:
                self.relax(edge.source, edge.target, edge.weight)
        
        # Check for negative cycles
        for edge in graph.edges:
            if self.distance[edge.target] > self.distance[edge.source] + edge.weight:
                return False  # Negative cycle detected
        
        return True
    
    def time_complexity(self) -> str:
        """
        O(|V| × |E|)
        """
        return "O(VE)"
    
    def advantage(self) -> str:
        """
        Works with negative weights
        """
        return "Handles negative weights and detects negative cycles"


@dataclass
class AllPairsShortestPaths:
    """
    All-pairs shortest paths
    
    Shortest paths between all pairs of vertices
    """
    
    apsp_id: str
    
    # Distance matrix
    distance: Dict[Tuple, float] = field(default_factory=dict)
    
    # Next vertex on path
    next_vertex: Dict = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.apsp_id:
            self.apsp_id = f"apsp_{uuid.uuid4().hex[:8]}"


@dataclass
class FloydWarshall(AllPairsShortestPaths):
    """
    Floyd-Warshall algorithm
    
    All-pairs shortest paths via dynamic programming
    """
    
    fw_id: str = ""
    
    def __post_init__(self):
        super().__post_init__()
        if not self.fw_id:
            self.fw_id = f"floyd_warshall_{uuid.uuid4().hex[:8]}"
    
    def compute(self, graph):
        """
        Floyd-Warshall algorithm
        
        d[i,j,k] = shortest path from i to j using vertices 1..k
        """
        vertices = list(graph.vertices)
        n = len(vertices)
        
        # Initialize distances
        for i, u in enumerate(vertices):
            for j, v in enumerate(vertices):
                if u == v:
                    self.distance[(u, v)] = 0
                else:
                    self.distance[(u, v)] = float('inf')
        
        # Add edge weights
        for edge in graph.edges:
            self.distance[(edge.source, edge.target)] = edge.weight
        
        # Dynamic programming
        for k in vertices:
            for i in vertices:
                for j in vertices:
                    old_dist = self.distance[(i, j)]
                    new_dist = self.distance[(i, k)] + self.distance[(k, j)]
                    if new_dist < old_dist:
                        self.distance[(i, j)] = new_dist
                        self.next_vertex[(i, j)] = k
    
    def time_complexity(self) -> str:
        """
        O(|V|³)
        """
        return "Θ(V³)"
    
    def space_complexity(self) -> str:
        """
        O(|V|²)
        """
        return "Θ(V²)"


@dataclass
class NegativeCycleDetection:
    """
    Detect negative cycles in graph
    """
    
    ncd_id: str
    
    def __post_init__(self):
        if not self.ncd_id:
            self.ncd_id = f"neg_cycle_{uuid.uuid4().hex[:8]}"
    
    def has_negative_cycle(self, graph) -> bool:
        """
        Check for negative cycle using Bellman-Ford
        """
        if not graph.vertices:
            return False
        
        source = next(iter(graph.vertices))
        bf = BellmanFord(bf_id="")
        return not bf.compute(graph, source)
    
    def find_cycle(self, graph) -> List:
        """
        Find a negative cycle if one exists
        """
        return []  # Simplified


__all__ = [
    'DijkstraAlgorithm',
    'BellmanFord',
    'FloydWarshall',
    'AllPairsShortestPaths',
    'SingleSourceShortestPaths',
    'NegativeCycleDetection',
]
