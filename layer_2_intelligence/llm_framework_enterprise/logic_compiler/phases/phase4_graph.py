"""
Phase 4: System Graph Assembly
Define execution order, detect cycles, enforce priority rules
"""

from typing import Dict, List, Any, Set, Tuple
from datetime import datetime
from ..core.compiler import CompilationResult, CompilationPhase


class GraphAssemblyPhase:
    """
    Phase 4: System Graph Assembly
    
    Builds execution graph:
    - Dependency analysis
    - Topological sorting
    - Cycle detection
    - Priority enforcement
    - Parallel execution identification
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def execute(self, compilation_artifacts: Dict[str, Any]) -> CompilationResult:
        """
        Execute graph assembly phase
        
        Args:
            compilation_artifacts: Output from Phase 2
            
        Returns:
            Compilation result with execution graph
        """
        logic_nodes = compilation_artifacts.get("logic_nodes", [])
        rules = compilation_artifacts.get("rules", [])
        
        # Build execution graph
        edges = self._build_edges(logic_nodes, rules)
        execution_order = self._topological_sort(logic_nodes, edges)
        cycles = self._detect_cycles(logic_nodes, edges)
        parallel_groups = self._identify_parallel_execution(logic_nodes, edges)
        
        execution_graph = {
            "nodes": logic_nodes,
            "edges": edges,
            "execution_order": execution_order,
            "cycle_detection": {
                "has_cycles": len(cycles) > 0,
                "cycles": cycles
            },
            "parallel_groups": parallel_groups,
            "total_nodes": len(logic_nodes),
            "total_edges": len(edges)
        }
        
        # Detect gaps
        gaps = []
        if cycles:
            gaps.append({
                "type": "circular_dependency",
                "severity": "critical",
                "description": f"Detected {len(cycles)} circular dependencies",
                "cycles": cycles,
                "recommendation": "Break cycles by reordering dependencies or adding conditional execution"
            })
        
        return CompilationResult(
            phase=CompilationPhase.GRAPH,
            status="complete",
            artifacts={
                "execution_graph": execution_graph,
                "has_cycles": len(cycles) > 0,
                "parallel_optimization_possible": len(parallel_groups) > 0
            },
            gaps_detected=gaps,
            warnings=[f"Found {len(cycles)} cycles"] if cycles else [],
            errors=[],
            timestamp=datetime.utcnow().isoformat()
        )
    
    def _build_edges(
        self, 
        logic_nodes: List[Dict[str, Any]], 
        rules: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Build directed edges between nodes based on data flow"""
        edges = []
        
        # Create edges based on input/output matching
        for i, node_from in enumerate(logic_nodes):
            outputs = node_from.get("outputs", [])
            node_from_id = node_from.get("id")
            
            for j, node_to in enumerate(logic_nodes):
                if i == j:
                    continue
                    
                inputs = node_to.get("inputs", [])
                node_to_id = node_to.get("id")
                
                # Check if any output matches any input
                for output in outputs:
                    for input_spec in inputs:
                        if output.get("name") == input_spec.get("name") or \
                           output.get("type") == input_spec.get("type"):
                            edges.append({
                                "from": node_from_id,
                                "to": node_to_id,
                                "type": "data",
                                "port": output.get("name"),
                                "required": input_spec.get("required", True)
                            })
        
        # Add control flow edges based on rules
        for rule in rules:
            rule_id = rule.get("id")
            # Rules with higher priority execute first
            edges.append({
                "from": "start",
                "to": rule_id,
                "type": "control",
                "priority": rule.get("priority", 0)
            })
        
        return edges
    
    def _topological_sort(
        self, 
        logic_nodes: List[Dict[str, Any]], 
        edges: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Perform topological sort to determine execution order
        
        Algorithm: Kahn's algorithm
        1. Find nodes with no incoming edges
        2. Remove node and its edges
        3. Repeat until all nodes processed
        """
        # Build adjacency list
        graph: Dict[str, List[str]] = {}
        in_degree: Dict[str, int] = {}
        
        # Initialize
        for node in logic_nodes:
            node_id = node.get("id")
            graph[node_id] = []
            in_degree[node_id] = 0
        
        # Build graph
        for edge in edges:
            from_node = edge.get("from")
            to_node = edge.get("to")
            if from_node != "start" and to_node in graph:
                graph[from_node].append(to_node)
                in_degree[to_node] += 1
        
        # Find nodes with no incoming edges
        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        execution_order = []
        
        while queue:
            # Sort by priority if available
            queue.sort()
            node_id = queue.pop(0)
            execution_order.append(node_id)
            
            # Remove edges
            for neighbor in graph.get(node_id, []):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return execution_order
    
    def _detect_cycles(
        self, 
        logic_nodes: List[Dict[str, Any]], 
        edges: List[Dict[str, Any]]
    ) -> List[List[str]]:
        """
        Detect cycles using DFS
        
        Algorithm: 
        1. DFS with three colors (white, gray, black)
        2. Gray nodes are in current path
        3. If we reach a gray node, we have a cycle
        """
        # Build adjacency list
        graph: Dict[str, List[str]] = {}
        for node in logic_nodes:
            graph[node.get("id")] = []
        
        for edge in edges:
            from_node = edge.get("from")
            to_node = edge.get("to")
            if from_node != "start" and from_node in graph:
                graph[from_node].append(to_node)
        
        # Colors: white = 0, gray = 1, black = 2
        colors: Dict[str, int] = {node.get("id"): 0 for node in logic_nodes}
        cycles: List[List[str]] = []
        current_path: List[str] = []
        
        def dfs(node_id: str) -> bool:
            """Returns True if cycle detected"""
            if colors[node_id] == 1:  # Gray - cycle found
                # Extract cycle from current_path
                cycle_start = current_path.index(node_id)
                cycles.append(current_path[cycle_start:] + [node_id])
                return True
            
            if colors[node_id] == 2:  # Black - already processed
                return False
            
            # Mark as gray
            colors[node_id] = 1
            current_path.append(node_id)
            
            # Visit neighbors
            for neighbor in graph.get(node_id, []):
                if dfs(neighbor):
                    return True
            
            # Mark as black
            colors[node_id] = 2
            current_path.pop()
            return False
        
        # Run DFS from each node
        for node in logic_nodes:
            if colors[node.get("id")] == 0:
                dfs(node.get("id"))
        
        return cycles
    
    def _identify_parallel_execution(
        self, 
        logic_nodes: List[Dict[str, Any]], 
        edges: List[Dict[str, Any]]
    ) -> List[List[str]]:
        """Identify nodes that can execute in parallel"""
        # Build adjacency list
        graph: Dict[str, Set[str]] = {}
        reverse_graph: Dict[str, Set[str]] = {}
        
        for node in logic_nodes:
            node_id = node.get("id")
            graph[node_id] = set()
            reverse_graph[node_id] = set()
        
        for edge in edges:
            from_node = edge.get("from")
            to_node = edge.get("to")
            if from_node != "start" and from_node in graph:
                graph[from_node].add(to_node)
                reverse_graph[to_node].add(from_node)
        
        # Nodes with no dependencies can run in parallel
        parallel_groups = []
        processed = set()
        
        while len(processed) < len(logic_nodes):
            # Find nodes with no unprocessed dependencies
            current_group = []
            for node in logic_nodes:
                node_id = node.get("id")
                if node_id not in processed:
                    dependencies = reverse_graph[node_id]
                    if dependencies.issubset(processed):
                        current_group.append(node_id)
            
            if current_group:
                if len(current_group) > 1:
                    parallel_groups.append(current_group)
                processed.update(current_group)
            else:
                # Break if no progress (shouldn't happen with valid graph)
                break
        
        return parallel_groups
