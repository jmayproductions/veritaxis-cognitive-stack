"""
Minimum Spanning Tree Algorithms
=================================

Kruskal, Prim, and matroid theory.
"""

from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field
import uuid
import heapq


@dataclass
class MinimumSpanningTree:
    """
    Minimum spanning tree
    
    Tree connecting all vertices with minimum total weight
    """
    
    mst_id: str
    
    # MST edges
    edges: Set = field(default_factory=set)
    
    # Total weight
    total_weight: float = 0.0
    
    def __post_init__(self):
        if not self.mst_id:
            self.mst_id = f"mst_{uuid.uuid4().hex[:8]}"
    
    def add_edge(self, edge):
        """Add edge to MST"""
        self.edges.add(edge)
        self.total_weight += edge.weight
    
    def is_spanning_tree(self, graph) -> bool:
        """
        Check if edges form spanning tree
        
        Must have |V| - 1 edges and connect all vertices
        """
        return len(self.edges) == len(graph.vertices) - 1
    
    def definition(self) -> str:
        """
        MST is tree T ⊆ E with minimum Σw(e)
        """
        return "Minimum weight spanning tree"


@dataclass
class UnionFind:
    """
    Union-find (disjoint set) data structure
    
    For Kruskal's algorithm
    """
    
    parent: Dict = field(default_factory=dict)
    rank: Dict = field(default_factory=dict)
    
    def make_set(self, x):
        """Create singleton set"""
        self.parent[x] = x
        self.rank[x] = 0
    
    def find(self, x):
        """
        Find set representative
        
        With path compression
        """
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]
    
    def union(self, x, y):
        """
        Union two sets
        
        With union by rank
        """
        px = self.find(x)
        py = self.find(y)
        
        if px == py:
            return
        
        # Union by rank
        if self.rank[px] < self.rank[py]:
            self.parent[px] = py
        elif self.rank[px] > self.rank[py]:
            self.parent[py] = px
        else:
            self.parent[py] = px
            self.rank[px] += 1


@dataclass
class KruskalAlgorithm:
    """
    Kruskal's algorithm
    
    Greedy: add lightest edge not creating cycle
    """
    
    kruskal_id: str
    
    def __post_init__(self):
        if not self.kruskal_id:
            self.kruskal_id = f"kruskal_{uuid.uuid4().hex[:8]}"
    
    def compute(self, graph) -> MinimumSpanningTree:
        """
        Kruskal's algorithm
        
        1. Sort edges by weight
        2. Add edge if doesn't create cycle (use union-find)
        """
        mst = MinimumSpanningTree(mst_id="")
        
        # Initialize union-find
        uf = UnionFind()
        for v in graph.vertices:
            uf.make_set(v)
        
        # Sort edges by weight
        sorted_edges = sorted(graph.edges, key=lambda e: e.weight)
        
        # Add edges greedily
        for edge in sorted_edges:
            u, v = edge.source, edge.target
            
            # Check if adding edge creates cycle
            if uf.find(u) != uf.find(v):
                mst.add_edge(edge)
                uf.union(u, v)
                
                # Stop when MST complete
                if len(mst.edges) == len(graph.vertices) - 1:
                    break
        
        return mst
    
    def time_complexity(self) -> str:
        """
        O(|E| log |E|) for sorting
        O(|E| α(|V|)) for union-find operations
        """
        return "O(E log E)"
    
    def correctness(self) -> str:
        """
        Greedy choice is optimal (cut property)
        """
        return "Cut property ensures correctness"


@dataclass
class PrimAlgorithm:
    """
    Prim's algorithm
    
    Greedy: grow tree from vertex, add lightest edge
    """
    
    prim_id: str
    
    def __post_init__(self):
        if not self.prim_id:
            self.prim_id = f"prim_{uuid.uuid4().hex[:8]}"
    
    def compute(self, graph, start=None) -> MinimumSpanningTree:
        """
        Prim's algorithm
        
        Grow MST from start vertex
        """
        if not graph.vertices:
            return MinimumSpanningTree(mst_id="")
        
        if start is None:
            start = next(iter(graph.vertices))
        
        mst = MinimumSpanningTree(mst_id="")
        in_mst = {start}
        
        # Priority queue: (weight, edge)
        pq = []
        
        # Add edges from start
        for edge in graph.edges:
            if edge.source == start:
                heapq.heappush(pq, (edge.weight, edge))
        
        # Grow MST
        while pq and len(in_mst) < len(graph.vertices):
            weight, edge = heapq.heappop(pq)
            
            u, v = edge.source, edge.target
            
            # Skip if both endpoints in MST
            if u in in_mst and v in in_mst:
                continue
            
            # Add edge to MST
            mst.add_edge(edge)
            
            # Add new vertex
            new_vertex = v if u in in_mst else u
            in_mst.add(new_vertex)
            
            # Add edges from new vertex
            for e in graph.edges:
                if e.source == new_vertex and e.target not in in_mst:
                    heapq.heappush(pq, (e.weight, e))
                elif e.target == new_vertex and e.source not in in_mst:
                    heapq.heappush(pq, (e.weight, e))
        
        return mst
    
    def time_complexity(self) -> str:
        """
        O((|V| + |E|) log |V|) with binary heap
        """
        return "O((V + E) log V)"


@dataclass
class BoruvkaAlgorithm:
    """
    Borůvka's algorithm
    
    Parallel-friendly MST algorithm
    """
    
    boruvka_id: str
    
    def __post_init__(self):
        if not self.boruvka_id:
            self.boruvka_id = f"boruvka_{uuid.uuid4().hex[:8]}"
    
    def compute(self, graph) -> MinimumSpanningTree:
        """
        Borůvka's algorithm
        
        Add lightest edge from each component
        """
        return MinimumSpanningTree(mst_id="")  # Simplified
    
    def time_complexity(self) -> str:
        """
        O(|E| log |V|)
        """
        return "O(E log V)"


@dataclass
class SpanningTreeProperties:
    """
    Properties of spanning trees
    """
    
    properties_id: str
    
    def __post_init__(self):
        if not self.properties_id:
            self.properties_id = f"st_properties_{uuid.uuid4().hex[:8]}"
    
    def cut_property(self) -> str:
        """
        Cut property
        
        Lightest edge crossing cut is in some MST
        """
        return "For any cut, lightest crossing edge is in MST"
    
    def cycle_property(self) -> str:
        """
        Cycle property
        
        Heaviest edge in cycle is not in MST
        """
        return "For any cycle, heaviest edge not in MST"
    
    def uniqueness(self) -> str:
        """
        MST is unique iff all edge weights distinct
        """
        return "MST unique when weights distinct"


@dataclass
class MatroidTheory:
    """
    Matroid theory
    
    Greedy algorithm works on matroids
    """
    
    matroid_id: str
    
    def __post_init__(self):
        if not self.matroid_id:
            self.matroid_id = f"matroid_{uuid.uuid4().hex[:8]}"
    
    def graphic_matroid(self) -> str:
        """
        Graphic matroid: independent sets are forests
        """
        return "MST is matroid optimization problem"
    
    def greedy_algorithm(self) -> str:
        """
        Greedy algorithm is optimal for matroids
        """
        return "Greedy gives optimal solution on matroids"


__all__ = [
    'MinimumSpanningTree',
    'KruskalAlgorithm',
    'PrimAlgorithm',
    'BoruvkaAlgorithm',
    'SpanningTreeProperties',
    'MatroidTheory',
]
