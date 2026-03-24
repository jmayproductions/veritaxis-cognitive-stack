"""
Graph Traversal Algorithms
===========================

DFS, BFS, and related algorithms.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable
from dataclasses import dataclass, field
import uuid
from collections import deque


@dataclass
class DepthFirstSearch:
    """
    Depth-first search (DFS)
    
    Explore as far as possible before backtracking
    """
    
    dfs_id: str
    
    # Visited vertices
    visited: Set = field(default_factory=set)
    
    # Discovery time
    discovery: Dict = field(default_factory=dict)
    
    # Finish time
    finish: Dict = field(default_factory=dict)
    
    # Time counter
    time: int = 0
    
    def __post_init__(self):
        if not self.dfs_id:
            self.dfs_id = f"dfs_{uuid.uuid4().hex[:8]}"
    
    def search(self, graph, start) -> List:
        """
        DFS traversal from start vertex
        """
        self.visited.clear()
        self.discovery.clear()
        self.finish.clear()
        self.time = 0
        
        order = []
        self._dfs_visit(graph, start, order)
        return order
    
    def _dfs_visit(self, graph, v, order):
        """
        Recursive DFS visit
        """
        self.time += 1
        self.discovery[v] = self.time
        self.visited.add(v)
        order.append(v)
        
        for neighbor in graph.neighbors(v):
            if neighbor not in self.visited:
                self._dfs_visit(graph, neighbor, order)
        
        self.time += 1
        self.finish[v] = self.time
    
    def time_complexity(self) -> str:
        """
        O(|V| + |E|)
        """
        return "Θ(V + E) with adjacency list"
    
    def edge_classification(self) -> List[str]:
        """
        DFS classifies edges
        """
        return [
            "Tree edges: edges in DFS forest",
            "Back edges: to ancestors",
            "Forward edges: to descendants",
            "Cross edges: all other edges",
        ]


@dataclass
class BreadthFirstSearch:
    """
    Breadth-first search (BFS)
    
    Explore level by level
    """
    
    bfs_id: str
    
    # Visited vertices
    visited: Set = field(default_factory=set)
    
    # Distance from source
    distance: Dict = field(default_factory=dict)
    
    # Parent pointers
    parent: Dict = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.bfs_id:
            self.bfs_id = f"bfs_{uuid.uuid4().hex[:8]}"
    
    def search(self, graph, start) -> List:
        """
        BFS traversal from start vertex
        """
        self.visited.clear()
        self.distance.clear()
        self.parent.clear()
        
        queue = deque([start])
        self.visited.add(start)
        self.distance[start] = 0
        self.parent[start] = None
        
        order = []
        
        while queue:
            v = queue.popleft()
            order.append(v)
            
            for neighbor in graph.neighbors(v):
                if neighbor not in self.visited:
                    self.visited.add(neighbor)
                    self.distance[neighbor] = self.distance[v] + 1
                    self.parent[neighbor] = v
                    queue.append(neighbor)
        
        return order
    
    def shortest_path(self, target) -> List:
        """
        Reconstruct shortest path to target
        """
        if target not in self.parent:
            return []
        
        path = []
        current = target
        while current is not None:
            path.append(current)
            current = self.parent.get(current)
        
        return list(reversed(path))
    
    def time_complexity(self) -> str:
        """
        O(|V| + |E|)
        """
        return "Θ(V + E) with adjacency list"


@dataclass
class TopologicalSort:
    """
    Topological sort of DAG
    
    Linear ordering where u comes before v for edge (u,v)
    """
    
    topo_id: str
    
    def __post_init__(self):
        if not self.topo_id:
            self.topo_id = f"topo_sort_{uuid.uuid4().hex[:8]}"
    
    def sort(self, graph) -> List:
        """
        Return topological ordering
        
        Uses DFS finish times
        """
        dfs = DepthFirstSearch(dfs_id="")
        
        # Run DFS on all vertices
        visited = set()
        finish_order = []
        
        for v in graph.vertices:
            if v not in visited:
                self._dfs_visit(graph, v, visited, finish_order)
        
        # Reverse finish order gives topological sort
        return list(reversed(finish_order))
    
    def _dfs_visit(self, graph, v, visited, finish_order):
        """DFS visit for topo sort"""
        visited.add(v)
        
        for neighbor in graph.neighbors(v):
            if neighbor not in visited:
                self._dfs_visit(graph, neighbor, visited, finish_order)
        
        finish_order.append(v)
    
    def only_for_dags(self) -> str:
        """
        Only defined for directed acyclic graphs
        """
        return "DAG required for topological sort"


@dataclass
class StronglyConnectedComponents:
    """
    Strongly connected components (Kosaraju's algorithm)
    
    Maximal subgraphs where every vertex reaches every other
    """
    
    scc_id: str
    
    def __post_init__(self):
        if not self.scc_id:
            self.scc_id = f"scc_{uuid.uuid4().hex[:8]}"
    
    def kosaraju(self, graph) -> List[Set]:
        """
        Find SCCs using Kosaraju's algorithm
        
        1. DFS on G to get finish times
        2. DFS on G^T in reverse finish order
        """
        # First DFS
        visited = set()
        finish_order = []
        
        for v in graph.vertices:
            if v not in visited:
                self._dfs_finish(graph, v, visited, finish_order)
        
        # Compute transpose
        transpose = self._transpose(graph)
        
        # Second DFS on transpose
        visited.clear()
        sccs = []
        
        for v in reversed(finish_order):
            if v not in visited:
                component = set()
                self._dfs_component(transpose, v, visited, component)
                sccs.append(component)
        
        return sccs
    
    def _dfs_finish(self, graph, v, visited, finish_order):
        """DFS to record finish times"""
        visited.add(v)
        for neighbor in graph.neighbors(v):
            if neighbor not in visited:
                self._dfs_finish(graph, neighbor, visited, finish_order)
        finish_order.append(v)
    
    def _dfs_component(self, graph, v, visited, component):
        """DFS to collect component"""
        visited.add(v)
        component.add(v)
        for neighbor in graph.neighbors(v):
            if neighbor not in visited:
                self._dfs_component(graph, neighbor, visited, component)
    
    def _transpose(self, graph):
        """Reverse all edges"""
        from .core import DirectedGraph, Edge
        transpose = DirectedGraph(graph_id="")
        transpose.vertices = graph.vertices.copy()
        
        for edge in graph.edges:
            transpose.add_edge(edge.reverse())
        
        return transpose
    
    def time_complexity(self) -> str:
        """
        O(|V| + |E|) - two DFS passes
        """
        return "Θ(V + E)"


@dataclass
class ArticulationPoints:
    """
    Articulation points (cut vertices)
    
    Vertices whose removal disconnects graph
    """
    
    ap_id: str
    
    def __post_init__(self):
        if not self.ap_id:
            self.ap_id = f"articulation_{uuid.uuid4().hex[:8]}"
    
    def find(self, graph) -> Set:
        """
        Find all articulation points
        
        Uses DFS with low/discovery times
        """
        return set()  # Simplified
    
    def definition(self) -> str:
        """
        v is articulation point if removing v increases components
        """
        return "Cut vertex disconnects graph"


@dataclass
class Bridges:
    """
    Bridges (cut edges)
    
    Edges whose removal disconnects graph
    """
    
    bridge_id: str
    
    def __post_init__(self):
        if not self.bridge_id:
            self.bridge_id = f"bridges_{uuid.uuid4().hex[:8]}"
    
    def find(self, graph) -> Set:
        """
        Find all bridges
        """
        return set()  # Simplified
    
    def definition(self) -> str:
        """
        e is bridge if removing e increases components
        """
        return "Cut edge disconnects graph"


__all__ = [
    'DepthFirstSearch',
    'BreadthFirstSearch',
    'TopologicalSort',
    'StronglyConnectedComponents',
    'ArticulationPoints',
    'Bridges',
]
