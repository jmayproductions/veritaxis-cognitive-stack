"""
Causal Graph Builder
====================

Build and analyze causal graphs.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class EdgeStrength(Enum):
    """Strength of causal edge"""
    WEAK = "weak"  # < 0.3
    MODERATE = "moderate"  # 0.3 - 0.7
    STRONG = "strong"  # > 0.7
    DETERMINISTIC = "deterministic"  # 1.0


@dataclass
class GraphNode:
    """Node in causal graph"""
    node_id: str
    name: str
    
    # Properties
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Position (for visualization)
    x: Optional[float] = None
    y: Optional[float] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CausalEdge:
    """Directed edge in causal graph"""
    source: str
    target: str
    
    # Strength
    weight: float = 1.0
    strength: EdgeStrength = EdgeStrength.MODERATE
    
    # Confidence
    confidence: float = 0.5
    
    # Evidence
    evidence_count: int = 0
    statistical_significance: Optional[float] = None
    
    # Metadata
    label: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


class DirectedAcyclicGraph:
    """DAG (Directed Acyclic Graph) implementation"""
    
    def __init__(self):
        self.nodes: Dict[str, GraphNode] = {}
        self.edges: List[CausalEdge] = []
        
        # Adjacency lists
        self.outgoing: Dict[str, List[str]] = {}  # node -> children
        self.incoming: Dict[str, List[str]] = {}  # node -> parents
    
    def add_node(self, node: GraphNode):
        """Add node to graph"""
        self.nodes[node.node_id] = node
        
        if node.node_id not in self.outgoing:
            self.outgoing[node.node_id] = []
        if node.node_id not in self.incoming:
            self.incoming[node.node_id] = []
    
    def add_edge(self, edge: CausalEdge) -> bool:
        """
        Add edge to graph
        
        Returns False if edge would create cycle
        """
        # Check for cycle
        if self._would_create_cycle(edge.source, edge.target):
            return False
        
        self.edges.append(edge)
        
        # Update adjacency
        if edge.source not in self.outgoing:
            self.outgoing[edge.source] = []
        self.outgoing[edge.source].append(edge.target)
        
        if edge.target not in self.incoming:
            self.incoming[edge.target] = []
        self.incoming[edge.target].append(edge.source)
        
        return True
    
    def _would_create_cycle(self, source: str, target: str) -> bool:
        """Check if adding edge would create cycle"""
        # If target can reach source, adding edge creates cycle
        return self._can_reach(target, source)
    
    def _can_reach(self, start: str, end: str) -> bool:
        """Check if end is reachable from start"""
        if start == end:
            return True
        
        visited = set()
        queue = [start]
        
        while queue:
            current = queue.pop(0)
            
            if current in visited:
                continue
            
            visited.add(current)
            
            for child in self.outgoing.get(current, []):
                if child == end:
                    return True
                queue.append(child)
        
        return False
    
    def is_acyclic(self) -> bool:
        """Check if graph is acyclic"""
        # Topological sort - if possible, graph is acyclic
        try:
            self.topological_sort()
            return True
        except ValueError:
            return False
    
    def topological_sort(self) -> List[str]:
        """
        Topological sort using Kahn's algorithm
        
        Raises ValueError if graph has cycle
        """
        # Calculate in-degrees
        in_degree = {node_id: 0 for node_id in self.nodes}
        
        for node_id in self.nodes:
            in_degree[node_id] = len(self.incoming.get(node_id, []))
        
        # Queue of nodes with in-degree 0
        queue = [node_id for node_id, deg in in_degree.items() if deg == 0]
        result = []
        
        while queue:
            current = queue.pop(0)
            result.append(current)
            
            # Reduce in-degree of children
            for child in self.outgoing.get(current, []):
                in_degree[child] -= 1
                
                if in_degree[child] == 0:
                    queue.append(child)
        
        # If not all nodes processed, there's a cycle
        if len(result) != len(self.nodes):
            raise ValueError("Graph contains cycle")
        
        return result
    
    def get_roots(self) -> List[str]:
        """Get root nodes (no parents)"""
        return [
            node_id for node_id in self.nodes
            if len(self.incoming.get(node_id, [])) == 0
        ]
    
    def get_leaves(self) -> List[str]:
        """Get leaf nodes (no children)"""
        return [
            node_id for node_id in self.nodes
            if len(self.outgoing.get(node_id, [])) == 0
        ]


class PathFinder:
    """Find paths in causal graph"""
    
    def __init__(self, dag: DirectedAcyclicGraph):
        self.dag = dag
    
    def find_all_paths(
        self,
        source: str,
        target: str,
        max_length: int = 10
    ) -> List[List[str]]:
        """Find all directed paths from source to target"""
        if source not in self.dag.nodes or target not in self.dag.nodes:
            return []
        
        if source == target:
            return [[source]]
        
        paths = []
        self._dfs_paths(source, target, [source], set([source]), paths, max_length)
        
        return paths
    
    def _dfs_paths(
        self,
        current: str,
        target: str,
        path: List[str],
        visited: Set[str],
        paths: List[List[str]],
        max_length: int
    ):
        """DFS to find all paths"""
        if len(path) > max_length:
            return
        
        if current == target:
            paths.append(path.copy())
            return
        
        for child in self.dag.outgoing.get(current, []):
            if child not in visited:
                path.append(child)
                visited.add(child)
                
                self._dfs_paths(child, target, path, visited, paths, max_length)
                
                path.pop()
                visited.remove(child)
    
    def find_shortest_path(
        self,
        source: str,
        target: str
    ) -> Optional[List[str]]:
        """Find shortest directed path (BFS)"""
        if source not in self.dag.nodes or target not in self.dag.nodes:
            return None
        
        if source == target:
            return [source]
        
        visited = set()
        queue = [(source, [source])]
        
        while queue:
            current, path = queue.pop(0)
            
            if current in visited:
                continue
            
            visited.add(current)
            
            for child in self.dag.outgoing.get(current, []):
                if child == target:
                    return path + [child]
                
                if child not in visited:
                    queue.append((child, path + [child]))
        
        return None
    
    def find_mediators(
        self,
        source: str,
        target: str
    ) -> List[str]:
        """
        Find mediating variables on path from source to target
        
        Mediator M: source → M → target
        """
        paths = self.find_all_paths(source, target)
        
        mediators = set()
        
        for path in paths:
            # All intermediate nodes are mediators
            if len(path) > 2:
                mediators.update(path[1:-1])
        
        return list(mediators)
    
    def find_colliders(self) -> List[Tuple[str, str, str]]:
        """
        Find collider structures: X → Z ← Y
        
        Returns list of (X, Z, Y) tuples
        """
        colliders = []
        
        for node_id in self.dag.nodes:
            parents = self.dag.incoming.get(node_id, [])
            
            # If node has multiple parents, it's a collider
            if len(parents) >= 2:
                # Generate all pairs of parents
                for i, p1 in enumerate(parents):
                    for p2 in parents[i+1:]:
                        colliders.append((p1, node_id, p2))
        
        return colliders


class CausalGraph:
    """High-level causal graph representation"""
    
    def __init__(self, name: str = ""):
        self.name = name
        self.dag = DirectedAcyclicGraph()
        self.path_finder = PathFinder(self.dag)
        
        # Metadata
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def add_variable(
        self,
        variable_id: str,
        name: str,
        properties: Optional[Dict[str, Any]] = None
    ):
        """Add variable as node"""
        node = GraphNode(
            node_id=variable_id,
            name=name,
            properties=properties or {}
        )
        
        self.dag.add_node(node)
        self.updated_at = datetime.now()
    
    def add_causal_edge(
        self,
        source: str,
        target: str,
        weight: float = 1.0,
        confidence: float = 0.5
    ) -> bool:
        """Add causal edge"""
        # Determine strength
        if weight >= 0.7:
            strength = EdgeStrength.STRONG
        elif weight >= 0.3:
            strength = EdgeStrength.MODERATE
        else:
            strength = EdgeStrength.WEAK
        
        edge = CausalEdge(
            source=source,
            target=target,
            weight=weight,
            strength=strength,
            confidence=confidence
        )
        
        success = self.dag.add_edge(edge)
        
        if success:
            self.updated_at = datetime.now()
        
        return success
    
    def get_parents(self, variable_id: str) -> List[str]:
        """Get direct parents (causes)"""
        return self.dag.incoming.get(variable_id, []).copy()
    
    def get_children(self, variable_id: str) -> List[str]:
        """Get direct children (effects)"""
        return self.dag.outgoing.get(variable_id, []).copy()
    
    def find_paths(
        self,
        source: str,
        target: str
    ) -> List[List[str]]:
        """Find all causal paths"""
        return self.path_finder.find_all_paths(source, target)
    
    def find_mediators(
        self,
        source: str,
        target: str
    ) -> List[str]:
        """Find mediating variables"""
        return self.path_finder.find_mediators(source, target)
    
    def identify_colliders(self) -> List[Tuple[str, str, str]]:
        """Identify collider structures"""
        return self.path_finder.find_colliders()
    
    def get_markov_blanket(self, variable_id: str) -> Set[str]:
        """
        Get Markov blanket of variable
        
        Markov blanket = parents + children + children's parents
        """
        blanket = set()
        
        # Add parents
        blanket.update(self.get_parents(variable_id))
        
        # Add children
        children = self.get_children(variable_id)
        blanket.update(children)
        
        # Add children's parents (co-parents)
        for child in children:
            blanket.update(self.get_parents(child))
        
        # Remove self
        blanket.discard(variable_id)
        
        return blanket
    
    def is_d_separated(
        self,
        x: str,
        y: str,
        z: Set[str]
    ) -> bool:
        """
        Check if X and Y are d-separated given Z
        
        Simplified implementation
        """
        # Find all paths between X and Y
        paths = self.path_finder.find_all_paths(x, y)
        
        # Check if all paths are blocked by Z
        for path in paths:
            if not self._is_path_blocked(path, z):
                return False  # At least one unblocked path
        
        return True  # All paths blocked
    
    def _is_path_blocked(
        self,
        path: List[str],
        conditioning_set: Set[str]
    ) -> bool:
        """
        Check if path is blocked by conditioning set
        
        Simplified: path is blocked if any non-collider is in Z,
        or if a collider is not in Z
        """
        # Simple heuristic
        for i in range(1, len(path) - 1):
            node = path[i]
            
            # Check if it's a collider
            prev_node = path[i - 1]
            next_node = path[i + 1]
            
            is_collider = (
                next_node in self.get_parents(node) and
                prev_node in self.get_parents(node)
            )
            
            if is_collider:
                # Collider blocks unless in conditioning set
                if node not in conditioning_set:
                    return True
            else:
                # Non-collider blocks if in conditioning set
                if node in conditioning_set:
                    return True
        
        return False


class CausalGraphBuilder:
    """
    Build causal graphs from data or domain knowledge
    """
    
    def __init__(self):
        self.graphs: Dict[str, CausalGraph] = {}
    
    def create_graph(self, name: str = "") -> CausalGraph:
        """Create new causal graph"""
        graph = CausalGraph(name=name)
        self.graphs[name] = graph
        return graph
    
    def build_from_edges(
        self,
        name: str,
        variables: List[str],
        edges: List[Tuple[str, str, float]]
    ) -> CausalGraph:
        """
        Build graph from edge list
        
        Args:
            name: Graph name
            variables: List of variable names
            edges: List of (source, target, weight) tuples
        
        Returns:
            CausalGraph
        """
        graph = self.create_graph(name)
        
        # Add variables
        for var in variables:
            graph.add_variable(var, var)
        
        # Add edges
        for source, target, weight in edges:
            graph.add_causal_edge(source, target, weight)
        
        return graph
    
    def build_chain(
        self,
        name: str,
        variables: List[str]
    ) -> CausalGraph:
        """Build causal chain: X1 → X2 → X3 → ..."""
        graph = self.create_graph(name)
        
        for var in variables:
            graph.add_variable(var, var)
        
        for i in range(len(variables) - 1):
            graph.add_causal_edge(variables[i], variables[i + 1], weight=0.8)
        
        return graph
    
    def build_fork(
        self,
        name: str,
        common_cause: str,
        effects: List[str]
    ) -> CausalGraph:
        """Build fork structure: X ← Z → Y"""
        graph = self.create_graph(name)
        
        # Add common cause
        graph.add_variable(common_cause, common_cause)
        
        # Add effects
        for effect in effects:
            graph.add_variable(effect, effect)
            graph.add_causal_edge(common_cause, effect, weight=0.7)
        
        return graph
    
    def build_collider(
        self,
        name: str,
        causes: List[str],
        effect: str
    ) -> CausalGraph:
        """Build collider structure: X → Z ← Y"""
        graph = self.create_graph(name)
        
        # Add effect (collider)
        graph.add_variable(effect, effect)
        
        # Add causes
        for cause in causes:
            graph.add_variable(cause, cause)
            graph.add_causal_edge(cause, effect, weight=0.7)
        
        return graph
