"""
Core Graph Theory
=================

Graph representations and basic structures.
"""

from typing import Dict, List, Set, Optional, Tuple, Any
from dataclasses import dataclass, field
import uuid


@dataclass
class Vertex:
    """
    Vertex (node) in a graph
    
    v ∈ V
    """
    
    vertex_id: str
    
    # Vertex label
    label: str = ""
    
    # Vertex data
    data: Any = None
    
    def __post_init__(self):
        if not self.vertex_id:
            self.vertex_id = f"v_{uuid.uuid4().hex[:8]}"
        if not self.label:
            self.label = self.vertex_id
    
    def __hash__(self):
        return hash(self.vertex_id)
    
    def __eq__(self, other):
        if isinstance(other, Vertex):
            return self.vertex_id == other.vertex_id
        return False


@dataclass
class Edge:
    """
    Edge in a graph
    
    e = (u,v) ∈ E
    """
    
    edge_id: str
    
    # Source vertex
    source: Vertex = None
    
    # Target vertex
    target: Vertex = None
    
    # Edge weight
    weight: float = 1.0
    
    # Directed flag
    directed: bool = False
    
    def __post_init__(self):
        if not self.edge_id:
            self.edge_id = f"e_{uuid.uuid4().hex[:8]}"
    
    def endpoints(self) -> Tuple[Vertex, Vertex]:
        """Get edge endpoints"""
        return (self.source, self.target)
    
    def reverse(self) -> 'Edge':
        """Reverse edge direction"""
        return Edge(
            edge_id="",
            source=self.target,
            target=self.source,
            weight=self.weight,
            directed=self.directed
        )


@dataclass
class Graph:
    """
    Graph G = (V, E)
    
    Base graph structure
    """
    
    graph_id: str
    
    # Vertices
    vertices: Set[Vertex] = field(default_factory=set)
    
    # Edges
    edges: Set[Edge] = field(default_factory=set)
    
    # Directed flag
    directed: bool = False
    
    def __post_init__(self):
        if not self.graph_id:
            self.graph_id = f"graph_{uuid.uuid4().hex[:8]}"
    
    def add_vertex(self, vertex: Vertex) -> None:
        """Add vertex to graph"""
        self.vertices.add(vertex)
    
    def add_edge(self, edge: Edge) -> None:
        """Add edge to graph"""
        self.edges.add(edge)
        # Ensure endpoints are in vertex set
        if edge.source:
            self.vertices.add(edge.source)
        if edge.target:
            self.vertices.add(edge.target)
    
    def neighbors(self, v: Vertex) -> Set[Vertex]:
        """
        N(v) = {u : (v,u) ∈ E}
        
        Neighbors of vertex v
        """
        neighbors = set()
        for edge in self.edges:
            if edge.source == v:
                neighbors.add(edge.target)
            elif not self.directed and edge.target == v:
                neighbors.add(edge.source)
        return neighbors
    
    def degree(self, v: Vertex) -> int:
        """
        deg(v) = |N(v)|
        
        Degree of vertex
        """
        return len(self.neighbors(v))
    
    def order(self) -> int:
        """
        |V| - number of vertices
        """
        return len(self.vertices)
    
    def size(self) -> int:
        """
        |E| - number of edges
        """
        return len(self.edges)


@dataclass
class DirectedGraph(Graph):
    """
    Directed graph (digraph)
    
    Edges have direction
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.directed = True
    
    def in_degree(self, v: Vertex) -> int:
        """
        deg⁻(v) - number of incoming edges
        """
        count = 0
        for edge in self.edges:
            if edge.target == v:
                count += 1
        return count
    
    def out_degree(self, v: Vertex) -> int:
        """
        deg⁺(v) - number of outgoing edges
        """
        count = 0
        for edge in self.edges:
            if edge.source == v:
                count += 1
        return count
    
    def predecessors(self, v: Vertex) -> Set[Vertex]:
        """
        Vertices with edges to v
        """
        preds = set()
        for edge in self.edges:
            if edge.target == v:
                preds.add(edge.source)
        return preds
    
    def successors(self, v: Vertex) -> Set[Vertex]:
        """
        Vertices with edges from v
        """
        return self.neighbors(v)


@dataclass
class UndirectedGraph(Graph):
    """
    Undirected graph
    
    Edges have no direction
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.directed = False
    
    def handshaking_lemma(self) -> bool:
        """
        Σ deg(v) = 2|E|
        
        Sum of degrees equals twice number of edges
        """
        sum_degrees = sum(self.degree(v) for v in self.vertices)
        return sum_degrees == 2 * len(self.edges)


@dataclass
class AdjacencyMatrix:
    """
    Adjacency matrix representation
    
    A[i,j] = 1 if (i,j) ∈ E, 0 otherwise
    """
    
    matrix_id: str
    
    # Matrix (as list of lists)
    matrix: List[List[float]] = field(default_factory=list)
    
    # Vertex index mapping
    vertex_to_index: Dict[Vertex, int] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.matrix_id:
            self.matrix_id = f"adj_matrix_{uuid.uuid4().hex[:8]}"
    
    def from_graph(self, graph: Graph) -> None:
        """
        Build adjacency matrix from graph
        """
        vertices = list(graph.vertices)
        n = len(vertices)
        
        # Initialize matrix
        self.matrix = [[0.0] * n for _ in range(n)]
        
        # Build vertex mapping
        self.vertex_to_index = {v: i for i, v in enumerate(vertices)}
        
        # Fill matrix
        for edge in graph.edges:
            i = self.vertex_to_index[edge.source]
            j = self.vertex_to_index[edge.target]
            self.matrix[i][j] = edge.weight
            if not graph.directed:
                self.matrix[j][i] = edge.weight
    
    def space_complexity(self) -> str:
        """
        O(|V|²) space
        """
        return "Θ(V²) space"


@dataclass
class AdjacencyList:
    """
    Adjacency list representation
    
    For each vertex, store list of neighbors
    """
    
    list_id: str
    
    # Adjacency lists
    adj: Dict[Vertex, List[Tuple[Vertex, float]]] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.list_id:
            self.list_id = f"adj_list_{uuid.uuid4().hex[:8]}"
    
    def from_graph(self, graph: Graph) -> None:
        """
        Build adjacency list from graph
        """
        # Initialize empty lists
        self.adj = {v: [] for v in graph.vertices}
        
        # Add edges
        for edge in graph.edges:
            self.adj[edge.source].append((edge.target, edge.weight))
            if not graph.directed:
                self.adj[edge.target].append((edge.source, edge.weight))
    
    def neighbors(self, v: Vertex) -> List[Tuple[Vertex, float]]:
        """
        Get neighbors of v with edge weights
        """
        return self.adj.get(v, [])
    
    def space_complexity(self) -> str:
        """
        O(|V| + |E|) space
        """
        return "Θ(V + E) space"


@dataclass
class GraphTheoryModule:
    """
    Main module for graph theory operations
    """
    
    module_id: str
    
    # Graphs
    graphs: Dict[str, Graph] = field(default_factory=dict)
    
    # Vertices
    vertices: Dict[str, Vertex] = field(default_factory=dict)
    
    # Edges
    edges: Dict[str, Edge] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"graph_theory_{uuid.uuid4().hex[:8]}"
    
    def create_graph(self, directed: bool = False) -> Graph:
        """Create new graph"""
        if directed:
            graph = DirectedGraph(graph_id="")
        else:
            graph = UndirectedGraph(graph_id="")
        self.graphs[graph.graph_id] = graph
        return graph
    
    def create_vertex(self, label: str = "") -> Vertex:
        """Create new vertex"""
        vertex = Vertex(vertex_id="", label=label)
        self.vertices[vertex.vertex_id] = vertex
        return vertex
    
    def create_edge(
        self,
        source: Vertex,
        target: Vertex,
        weight: float = 1.0,
        directed: bool = False
    ) -> Edge:
        """Create new edge"""
        edge = Edge(
            edge_id="",
            source=source,
            target=target,
            weight=weight,
            directed=directed
        )
        self.edges[edge.edge_id] = edge
        return edge
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'graphs': len(self.graphs),
            'vertices': len(self.vertices),
            'edges': len(self.edges),
        }


__all__ = [
    'GraphTheoryModule',
    'Graph',
    'DirectedGraph',
    'UndirectedGraph',
    'Vertex',
    'Edge',
    'AdjacencyMatrix',
    'AdjacencyList',
]
