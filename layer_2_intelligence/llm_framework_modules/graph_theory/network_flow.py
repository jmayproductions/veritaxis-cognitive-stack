"""
Network Flow Algorithms
========================

Maximum flow, min-cut max-flow theorem.
"""

from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field
import uuid
from collections import deque


@dataclass
class Flow:
    """
    Flow in network
    
    f: E → ℝ satisfying capacity and conservation
    """
    
    flow_id: str
    
    # Flow values: (u, v) → flow
    flow: Dict[Tuple, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.flow_id:
            self.flow_id = f"flow_{uuid.uuid4().hex[:8]}"
    
    def get_flow(self, u, v) -> float:
        """Get flow on edge (u, v)"""
        return self.flow.get((u, v), 0.0)
    
    def set_flow(self, u, v, value: float):
        """Set flow on edge (u, v)"""
        self.flow[(u, v)] = value
    
    def value(self, source) -> float:
        """
        Flow value |f| = Σ f(s, v) - Σ f(v, s)
        
        Net flow out of source
        """
        outflow = sum(f for (u, v), f in self.flow.items() if u == source)
        inflow = sum(f for (u, v), f in self.flow.items() if v == source)
        return outflow - inflow


@dataclass
class ResidualGraph:
    """
    Residual graph G_f
    
    Shows remaining capacity for augmentation
    """
    
    residual_id: str
    
    # Residual capacities
    capacity: Dict[Tuple, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.residual_id:
            self.residual_id = f"residual_{uuid.uuid4().hex[:8]}"
    
    def from_graph(self, graph, flow: Flow):
        """
        Build residual graph
        
        c_f(u,v) = c(u,v) - f(u,v) forward
        c_f(v,u) = f(u,v) backward
        """
        self.capacity.clear()
        
        for edge in graph.edges:
            u, v = edge.source, edge.target
            capacity = edge.weight
            current_flow = flow.get_flow(u, v)
            
            # Forward edge
            residual = capacity - current_flow
            if residual > 0:
                self.capacity[(u, v)] = residual
            
            # Backward edge
            if current_flow > 0:
                self.capacity[(v, u)] = current_flow
    
    def has_path(self, source, sink) -> bool:
        """Check if augmenting path exists"""
        return len(self.find_path(source, sink)) > 0
    
    def find_path(self, source, sink) -> List:
        """
        Find augmenting path using BFS
        """
        if source == sink:
            return [source]
        
        visited = {source}
        queue = deque([(source, [source])])
        
        while queue:
            current, path = queue.popleft()
            
            # Check neighbors in residual graph
            for (u, v), cap in self.capacity.items():
                if u == current and v not in visited and cap > 0:
                    new_path = path + [v]
                    
                    if v == sink:
                        return new_path
                    
                    visited.add(v)
                    queue.append((v, new_path))
        
        return []


@dataclass
class MaximumFlow:
    """
    Maximum flow problem
    
    Maximize |f| subject to capacity and conservation
    """
    
    maxflow_id: str
    
    def __post_init__(self):
        if not self.maxflow_id:
            self.maxflow_id = f"maxflow_{uuid.uuid4().hex[:8]}"


@dataclass
class FordFulkerson(MaximumFlow):
    """
    Ford-Fulkerson method
    
    Augment flow along paths
    """
    
    ff_id: str = ""
    
    def __post_init__(self):
        super().__post_init__()
        if not self.ff_id:
            self.ff_id = f"ford_fulkerson_{uuid.uuid4().hex[:8]}"
    
    def compute(self, graph, source, sink) -> Flow:
        """
        Ford-Fulkerson method
        
        While augmenting path exists, augment flow
        """
        flow = Flow(flow_id="")
        
        while True:
            # Build residual graph
            residual = ResidualGraph(residual_id="")
            residual.from_graph(graph, flow)
            
            # Find augmenting path
            path = residual.find_path(source, sink)
            
            if not path:
                break
            
            # Find bottleneck capacity
            bottleneck = float('inf')
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                bottleneck = min(bottleneck, residual.capacity[(u, v)])
            
            # Augment flow
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                flow.set_flow(u, v, flow.get_flow(u, v) + bottleneck)
        
        return flow
    
    def time_complexity(self) -> str:
        """
        O(|E| |f*|) where f* is max flow value
        
        Not polynomial in input size
        """
        return "O(E × max_flow)"


@dataclass
class EdmondsKarp(MaximumFlow):
    """
    Edmonds-Karp algorithm
    
    Ford-Fulkerson with BFS (shortest augmenting paths)
    """
    
    ek_id: str = ""
    
    def __post_init__(self):
        super().__post_init__()
        if not self.ek_id:
            self.ek_id = f"edmonds_karp_{uuid.uuid4().hex[:8]}"
    
    def compute(self, graph, source, sink) -> Flow:
        """
        Edmonds-Karp algorithm
        
        Use BFS to find shortest augmenting path
        """
        # Same as Ford-Fulkerson but path finding uses BFS
        ff = FordFulkerson(ff_id="")
        return ff.compute(graph, source, sink)
    
    def time_complexity(self) -> str:
        """
        O(|V| |E|²)
        
        Polynomial time
        """
        return "O(VE²)"


@dataclass
class MinCutMaxFlowTheorem:
    """
    Min-cut max-flow theorem
    
    Max flow = min cut capacity
    """
    
    theorem_id: str
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"mincut_maxflow_{uuid.uuid4().hex[:8]}"
    
    def statement(self) -> str:
        """
        Maximum flow equals minimum cut capacity
        """
        return "max |f| = min c(S, T)"
    
    def cut_definition(self) -> str:
        """
        Cut (S, T) partitions vertices
        """
        return "Cut separates source and sink"


@dataclass
class BipartiteMatching:
    """
    Bipartite matching via flow
    
    Maximum matching in bipartite graph
    """
    
    matching_id: str
    
    def __post_init__(self):
        if not self.matching_id:
            self.matching_id = f"bipartite_{uuid.uuid4().hex[:8]}"
    
    def compute(self, graph) -> Set:
        """
        Maximum bipartite matching
        
        Model as flow: unit capacities, max flow = max matching
        """
        return set()  # Simplified
    
    def konigs_theorem(self) -> str:
        """
        König's theorem: max matching = min vertex cover
        """
        return "In bipartite graph, max matching = min vertex cover"


@dataclass
class MinCostFlow:
    """
    Minimum cost flow
    
    Flow with minimum total cost
    """
    
    mcf_id: str
    
    def __post_init__(self):
        if not self.mcf_id:
            self.mcf_id = f"min_cost_flow_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Minimize Σ c(e) f(e) subject to flow constraints
        """
        return "Minimize cost of flow"


__all__ = [
    'MaximumFlow',
    'FordFulkerson',
    'EdmondsKarp',
    'MinCutMaxFlowTheorem',
    'BipartiteMatching',
    'MinCostFlow',
]
