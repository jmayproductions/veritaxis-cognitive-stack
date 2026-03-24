"""
Graph Theory Module
===================

Provides comprehensive graph theory foundations.

This module implements:
- Graph representations and properties
- Graph traversal algorithms (DFS, BFS)
- Shortest path algorithms
- Minimum spanning trees
- Maximum flow
- Graph connectivity
"""

from .core import (
    GraphTheoryModule,
    Graph,
    DirectedGraph,
    UndirectedGraph,
    Vertex,
    Edge,
    AdjacencyMatrix,
    AdjacencyList,
)

from .traversal import (
    DepthFirstSearch,
    BreadthFirstSearch,
    TopologicalSort,
    StronglyConnectedComponents,
    ArticulationPoints,
    Bridges,
)

from .shortest_paths import (
    DijkstraAlgorithm,
    BellmanFord,
    FloydWarshall,
    AllPairsShortestPaths,
    SingleSourceShortestPaths,
    NegativeCycleDetection,
)

from .spanning_trees import (
    MinimumSpanningTree,
    KruskalAlgorithm,
    PrimAlgorithm,
    BoruvkaAlgorithm,
    SpanningTreeProperties,
    MatroidTheory,
)

from .network_flow import (
    MaximumFlow,
    FordFulkerson,
    EdmondsKarp,
    MinCutMaxFlowTheorem,
    BipartiteMatching,
    MinCostFlow,
)

from .connectivity import (
    ConnectedComponents,
    BiconnectedComponents,
    KConnectivity,
    MengerTheorem,
    GraphColoring,
    PlanarGraphs,
)

__all__ = [
    # Core
    'GraphTheoryModule',
    'Graph',
    'DirectedGraph',
    'UndirectedGraph',
    'Vertex',
    'Edge',
    'AdjacencyMatrix',
    'AdjacencyList',
    
    # Traversal
    'DepthFirstSearch',
    'BreadthFirstSearch',
    'TopologicalSort',
    'StronglyConnectedComponents',
    'ArticulationPoints',
    'Bridges',
    
    # Shortest Paths
    'DijkstraAlgorithm',
    'BellmanFord',
    'FloydWarshall',
    'AllPairsShortestPaths',
    'SingleSourceShortestPaths',
    'NegativeCycleDetection',
    
    # Spanning Trees
    'MinimumSpanningTree',
    'KruskalAlgorithm',
    'PrimAlgorithm',
    'BoruvkaAlgorithm',
    'SpanningTreeProperties',
    'MatroidTheory',
    
    # Network Flow
    'MaximumFlow',
    'FordFulkerson',
    'EdmondsKarp',
    'MinCutMaxFlowTheorem',
    'BipartiteMatching',
    'MinCostFlow',
    
    # Connectivity
    'ConnectedComponents',
    'BiconnectedComponents',
    'KConnectivity',
    'MengerTheorem',
    'GraphColoring',
    'PlanarGraphs',
]
