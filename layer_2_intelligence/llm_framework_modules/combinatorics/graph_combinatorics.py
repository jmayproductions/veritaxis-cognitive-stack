"""
Graph Combinatorics Module

This module provides graph-theoretic combinatorial structures and algorithms.
"""

from typing import List, Set, Dict, Tuple, Optional
from collections import defaultdict, deque


class GraphColoring:
    """
    Graph coloring: assign colors to vertices so adjacent vertices have different colors.
    """
    
    def __init__(self, vertices: int, edges: List[Tuple[int, int]]):
        self.vertices = vertices
        self.edges = edges
        self.adj_list = defaultdict(list)
        for u, v in edges:
            self.adj_list[u].append(v)
            self.adj_list[v].append(u)
            
    def chromatic_number_upper_bound(self) -> int:
        """Upper bound using greedy coloring."""
        colors = {}
        for v in range(self.vertices):
            used_colors = {colors[u] for u in self.adj_list[v] if u in colors}
            color = 0
            while color in used_colors:
                color += 1
            colors[v] = color
        return max(colors.values()) + 1 if colors else 1
        
    def greedy_coloring(self) -> Dict[int, int]:
        """Greedy coloring algorithm."""
        colors = {}
        for v in range(self.vertices):
            used_colors = {colors[u] for u in self.adj_list[v] if u in colors}
            color = 0
            while color in used_colors:
                color += 1
            colors[v] = color
        return colors
        
    def is_bipartite(self) -> bool:
        """Check if graph is 2-colorable (bipartite)."""
        colors = {}
        
        def bfs(start):
            queue = deque([start])
            colors[start] = 0
            while queue:
                u = queue.popleft()
                for v in self.adj_list[u]:
                    if v not in colors:
                        colors[v] = 1 - colors[u]
                        queue.append(v)
                    elif colors[v] == colors[u]:
                        return False
            return True
            
        for v in range(self.vertices):
            if v not in colors:
                if not bfs(v):
                    return False
        return True


class MatchingTheory:
    """
    Matching: set of edges without common vertices.
    Maximum matching, perfect matching, Hall's marriage theorem.
    """
    
    def __init__(self, vertices: int, edges: List[Tuple[int, int]]):
        self.vertices = vertices
        self.edges = edges
        self.adj_list = defaultdict(list)
        for u, v in edges:
            self.adj_list[u].append(v)
            self.adj_list[v].append(u)
            
    def is_matching(self, edge_set: List[Tuple[int, int]]) -> bool:
        """Check if edge set is a valid matching."""
        vertices_used = set()
        for u, v in edge_set:
            if u in vertices_used or v in vertices_used:
                return False
            vertices_used.add(u)
            vertices_used.add(v)
        return True
        
    def is_perfect_matching(self, edge_set: List[Tuple[int, int]]) -> bool:
        """Check if matching is perfect (covers all vertices)."""
        if not self.is_matching(edge_set):
            return False
        vertices_used = set()
        for u, v in edge_set:
            vertices_used.add(u)
            vertices_used.add(v)
        return len(vertices_used) == self.vertices
        
    def maximal_matching_greedy(self) -> List[Tuple[int, int]]:
        """Find maximal matching using greedy algorithm."""
        matching = []
        used = set()
        for u, v in self.edges:
            if u not in used and v not in used:
                matching.append((u, v))
                used.add(u)
                used.add(v)
        return matching


class PlanarGraph:
    """
    Planar graph: can be drawn in plane without edge crossings.
    Euler's formula: V - E + F = 2 for connected planar graphs.
    """
    
    def __init__(self, vertices: int, edges: List[Tuple[int, int]]):
        self.vertices = vertices
        self.edges = edges
        self.num_edges = len(edges)
        
    def euler_characteristic(self, faces: int) -> int:
        """Compute V - E + F."""
        return self.vertices - self.num_edges + faces
        
    def is_planar_euler_bound(self) -> bool:
        """
        Check planar bound: E ≤ 3V - 6 for V ≥ 3.
        Necessary but not sufficient condition.
        """
        if self.vertices < 3:
            return True
        return self.num_edges <= 3 * self.vertices - 6
        
    def is_bipartite_planar_bound(self) -> bool:
        """
        For bipartite planar graphs: E ≤ 2V - 4.
        """
        if self.vertices < 3:
            return True
        return self.num_edges <= 2 * self.vertices - 4
        
    def kuratowski_check_simple(self) -> bool:
        """
        Simple check: graph is not planar if it contains K₅ or K₃,₃.
        This is a simplified check.
        """
        # K₅ has 5 vertices and 10 edges
        if self.vertices == 5 and self.num_edges == 10:
            return False
        # K₃,₃ has 6 vertices and 9 edges
        if self.vertices == 6 and self.num_edges == 9:
            return False
        return True


class EulerianPath:
    """
    Eulerian path: path visiting every edge exactly once.
    Eulerian circuit: Eulerian path that starts and ends at same vertex.
    """
    
    def __init__(self, vertices: int, edges: List[Tuple[int, int]]):
        self.vertices = vertices
        self.edges = edges
        self.adj_list = defaultdict(list)
        self.degree = defaultdict(int)
        
        for u, v in edges:
            self.adj_list[u].append(v)
            self.adj_list[v].append(u)
            self.degree[u] += 1
            self.degree[v] += 1
            
    def has_eulerian_circuit(self) -> bool:
        """Check if graph has Eulerian circuit (all vertices have even degree)."""
        if not self.is_connected():
            return False
        for v in range(self.vertices):
            if self.degree[v] % 2 != 0:
                return False
        return True
        
    def has_eulerian_path(self) -> bool:
        """Check if graph has Eulerian path (exactly 0 or 2 vertices with odd degree)."""
        if not self.is_connected():
            return False
        odd_degree_count = sum(1 for v in range(self.vertices) if self.degree[v] % 2 != 0)
        return odd_degree_count == 0 or odd_degree_count == 2
        
    def is_connected(self) -> bool:
        """Check if graph is connected using BFS."""
        if self.vertices == 0:
            return True
        visited = set()
        queue = deque([0])
        visited.add(0)
        
        while queue:
            u = queue.popleft()
            for v in self.adj_list[u]:
                if v not in visited:
                    visited.add(v)
                    queue.append(v)
                    
        return len(visited) == self.vertices


class HamiltonianCycle:
    """
    Hamiltonian cycle: cycle visiting every vertex exactly once.
    NP-complete problem - no known polynomial algorithm.
    """
    
    def __init__(self, vertices: int, edges: List[Tuple[int, int]]):
        self.vertices = vertices
        self.edges = edges
        self.adj_list = defaultdict(set)
        
        for u, v in edges:
            self.adj_list[u].add(v)
            self.adj_list[v].add(u)
            
    def dirac_condition(self) -> bool:
        """
        Dirac's theorem: If deg(v) ≥ n/2 for all v, then Hamiltonian cycle exists.
        Sufficient but not necessary.
        """
        if self.vertices < 3:
            return False
        min_degree = min(len(self.adj_list[v]) for v in range(self.vertices))
        return min_degree >= self.vertices / 2
        
    def ore_condition(self) -> bool:
        """
        Ore's theorem: If deg(u) + deg(v) ≥ n for all non-adjacent u,v,
        then Hamiltonian cycle exists.
        """
        if self.vertices < 3:
            return False
        for u in range(self.vertices):
            for v in range(u + 1, self.vertices):
                if v not in self.adj_list[u]:
                    if len(self.adj_list[u]) + len(self.adj_list[v]) < self.vertices:
                        return False
        return True


class ChromaticNumber:
    """
    Chromatic number: minimum number of colors needed for proper vertex coloring.
    """
    
    def __init__(self, vertices: int, edges: List[Tuple[int, int]]):
        self.vertices = vertices
        self.edges = edges
        self.adj_list = defaultdict(list)
        
        for u, v in edges:
            self.adj_list[u].append(v)
            self.adj_list[v].append(u)
            
    def lower_bound_clique(self) -> int:
        """Lower bound: size of maximum clique."""
        # Simplified: just check triangles
        max_clique = 1
        for u in range(self.vertices):
            for v in self.adj_list[u]:
                for w in self.adj_list[v]:
                    if w in self.adj_list[u]:
                        max_clique = max(max_clique, 3)
        return max_clique
        
    def upper_bound_degree(self) -> int:
        """Upper bound: max degree + 1 (Brooks' theorem bound)."""
        if self.vertices == 0:
            return 0
        max_degree = max(len(self.adj_list[v]) for v in range(self.vertices))
        return max_degree + 1


class IndependenceNumber:
    """
    Independence number α(G): size of maximum independent set.
    Independent set: vertices with no edges between them.
    """
    
    def __init__(self, vertices: int, edges: List[Tuple[int, int]]):
        self.vertices = vertices
        self.edges = edges
        self.adj_list = defaultdict(set)
        
        for u, v in edges:
            self.adj_list[u].add(v)
            self.adj_list[v].add(u)
            
    def is_independent_set(self, vertex_set: Set[int]) -> bool:
        """Check if vertex set is independent."""
        for u in vertex_set:
            for v in vertex_set:
                if u != v and v in self.adj_list[u]:
                    return False
        return True
        
    def greedy_independent_set(self) -> Set[int]:
        """Find independent set using greedy algorithm."""
        independent = set()
        available = set(range(self.vertices))
        
        while available:
            # Pick vertex with minimum degree in remaining graph
            v = min(available, key=lambda x: len(self.adj_list[x] & available))
            independent.add(v)
            available.remove(v)
            available -= self.adj_list[v]
            
        return independent
        
    def complement_clique_cover(self) -> int:
        """
        In complement graph, independence number = clique cover number.
        """
        # Simplified bound
        return self.vertices
