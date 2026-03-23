"""
Causal Discovery
================

Discover causal relationships from data.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class DiscoveryAlgorithm(Enum):
    """Causal discovery algorithms"""
    PC = "pc"  # Peter-Clark algorithm (constraint-based)
    GES = "ges"  # Greedy Equivalence Search (score-based)
    FCI = "fci"  # Fast Causal Inference
    LINGAM = "lingam"  # Linear Non-Gaussian Acyclic Model
    NOTEARS = "notears"  # Non-combinatorial optimization
    FAST_GREEDY = "fast_greedy"  # Fast greedy search


@dataclass
class IndependenceTest:
    """Statistical independence test result"""
    variable_x: str
    variable_y: str
    conditioning_set: Set[str] = field(default_factory=set)
    
    # Result
    independent: bool = False
    p_value: float = 0.5
    test_statistic: float = 0.0
    
    # Metadata
    test_method: str = "chi_square"
    sample_size: int = 0


@dataclass
class ConditionalIndependence:
    """Conditional independence statement"""
    x: str
    y: str
    z: Set[str]  # Conditioning set
    
    is_independent: bool = False
    confidence: float = 0.5
    
    def __str__(self) -> str:
        z_str = ', '.join(self.z) if self.z else 'Ø'
        symbol = '⊥' if self.is_independent else '⫫'
        return f"{self.x} {symbol} {self.y} | {z_str}"


class ConstraintBasedDiscovery:
    """
    Constraint-based causal discovery
    
    Uses conditional independence tests to build causal graph
    Example: PC algorithm
    """
    
    def __init__(self, significance_level: float = 0.05):
        self.significance_level = significance_level
        self.independence_tests: List[IndependenceTest] = []
    
    def discover(
        self,
        variables: List[str],
        data: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Discover causal structure
        
        Args:
            variables: List of variable names
            data: Optional observational data
        
        Returns:
            Dictionary with discovered structure
        """
        # Phase 1: Build complete undirected graph
        edges = set()
        
        for i, var1 in enumerate(variables):
            for var2 in variables[i+1:]:
                edges.add((var1, var2))
        
        # Phase 2: Test conditional independence and remove edges
        remaining_edges = self._test_independence(edges, variables, data)
        
        # Phase 3: Orient edges
        oriented_edges = self._orient_edges(remaining_edges, variables)
        
        return {
            'algorithm': 'constraint_based',
            'variables': variables,
            'edges': list(oriented_edges),
            'num_tests': len(self.independence_tests),
            'discovered_at': datetime.now()
        }
    
    def _test_independence(
        self,
        edges: Set[Tuple[str, str]],
        variables: List[str],
        data: Optional[List[Dict[str, Any]]]
    ) -> Set[Tuple[str, str]]:
        """Test conditional independence"""
        remaining = edges.copy()
        
        # Test with increasingly large conditioning sets
        for conditioning_size in range(len(variables)):
            edges_to_remove = set()
            
            for var1, var2 in remaining:
                # Get potential conditioning variables
                potential_cond = [
                    v for v in variables
                    if v != var1 and v != var2
                ]
                
                # Test independence with different conditioning sets
                if self._test_with_conditioning(
                    var1, var2, potential_cond[:conditioning_size], data
                ):
                    edges_to_remove.add((var1, var2))
            
            remaining -= edges_to_remove
        
        return remaining
    
    def _test_with_conditioning(
        self,
        var1: str,
        var2: str,
        conditioning_vars: List[str],
        data: Optional[List[Dict[str, Any]]]
    ) -> bool:
        """Test if var1 and var2 are independent given conditioning_vars"""
        # Simplified independence test
        # In real implementation, use chi-square, Fisher's z, etc.
        
        test = IndependenceTest(
            variable_x=var1,
            variable_y=var2,
            conditioning_set=set(conditioning_vars),
            independent=False,  # Default to dependent
            p_value=0.5,
            sample_size=len(data) if data else 0
        )
        
        if data:
            # Simplified: check correlation
            # Real implementation would use proper statistical test
            test.p_value = 0.3  # Placeholder
            test.independent = test.p_value > self.significance_level
        
        self.independence_tests.append(test)
        
        return test.independent
    
    def _orient_edges(
        self,
        edges: Set[Tuple[str, str]],
        variables: List[str]
    ) -> List[Tuple[str, str]]:
        """Orient edges to create DAG"""
        # Simplified orientation
        # Real implementation would use v-structures and orientation rules
        oriented = []
        
        for var1, var2 in edges:
            # Arbitrary orientation (alphabetical)
            if var1 < var2:
                oriented.append((var1, var2))
            else:
                oriented.append((var2, var1))
        
        return oriented


class ScoreBasedDiscovery:
    """
    Score-based causal discovery
    
    Searches for graph that maximizes score (e.g., BIC, AIC)
    Example: GES algorithm
    """
    
    def __init__(self, score_type: str = "bic"):
        self.score_type = score_type
        self.search_history: List[Dict[str, Any]] = []
    
    def discover(
        self,
        variables: List[str],
        data: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Discover causal structure by maximizing score
        
        Args:
            variables: List of variable names
            data: Optional observational data
        
        Returns:
            Dictionary with discovered structure
        """
        # Start with empty graph
        current_graph = []
        current_score = self._compute_score(current_graph, variables, data)
        
        # Greedy search
        max_iterations = 100
        
        for iteration in range(max_iterations):
            # Try adding edges
            best_addition = None
            best_score = current_score
            
            for i, var1 in enumerate(variables):
                for var2 in variables:
                    if var1 == var2:
                        continue
                    
                    # Try adding edge
                    candidate_graph = current_graph + [(var1, var2)]
                    
                    # Check if DAG
                    if not self._is_dag(candidate_graph, variables):
                        continue
                    
                    score = self._compute_score(candidate_graph, variables, data)
                    
                    if score > best_score:
                        best_score = score
                        best_addition = (var1, var2)
            
            # If no improvement, stop
            if best_addition is None:
                break
            
            # Add best edge
            current_graph.append(best_addition)
            current_score = best_score
            
            self.search_history.append({
                'iteration': iteration,
                'action': 'add_edge',
                'edge': best_addition,
                'score': current_score
            })
        
        return {
            'algorithm': 'score_based',
            'score_type': self.score_type,
            'variables': variables,
            'edges': current_graph,
            'final_score': current_score,
            'iterations': len(self.search_history),
            'discovered_at': datetime.now()
        }
    
    def _compute_score(
        self,
        graph: List[Tuple[str, str]],
        variables: List[str],
        data: Optional[List[Dict[str, Any]]]
    ) -> float:
        """
        Compute score for graph
        
        Higher score = better fit
        """
        if not data:
            # No data - penalize complex graphs
            return -len(graph) * 0.1
        
        # Simplified BIC score
        # Real implementation would fit model and compute likelihood
        
        # Penalize complexity
        complexity_penalty = len(graph) * 2
        
        # Reward fit (placeholder)
        fit_score = len(data) * 0.01
        
        return fit_score - complexity_penalty
    
    def _is_dag(
        self,
        edges: List[Tuple[str, str]],
        variables: List[str]
    ) -> bool:
        """Check if graph is a DAG (no cycles)"""
        # Build adjacency list
        adj = {v: [] for v in variables}
        
        for source, target in edges:
            adj[source].append(target)
        
        # DFS to detect cycle
        visited = set()
        rec_stack = set()
        
        def has_cycle(node):
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in adj[node]:
                if neighbor not in visited:
                    if has_cycle(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        for v in variables:
            if v not in visited:
                if has_cycle(v):
                    return False
        
        return True


class CausalDiscovery:
    """
    Causal Discovery Engine
    
    Combines:
    - Constraint-based methods (PC, FCI)
    - Score-based methods (GES)
    - Hybrid approaches
    """
    
    def __init__(self):
        self.constraint_based = ConstraintBasedDiscovery()
        self.score_based = ScoreBasedDiscovery()
        
        # Discovery history
        self.discoveries: List[Dict[str, Any]] = []
        
        # Statistics
        self.stats = {
            'total_discoveries': 0,
            'by_algorithm': {},
            'avg_edges': 0.0
        }
    
    def discover_structure(
        self,
        variables: List[str],
        algorithm: DiscoveryAlgorithm = DiscoveryAlgorithm.PC,
        data: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Discover causal structure from data
        
        Args:
            variables: List of variable names
            algorithm: Discovery algorithm to use
            data: Optional observational data
        
        Returns:
            Discovered causal structure
        """
        if algorithm == DiscoveryAlgorithm.PC:
            result = self.constraint_based.discover(variables, data)
        
        elif algorithm == DiscoveryAlgorithm.GES:
            result = self.score_based.discover(variables, data)
        
        else:
            # Default to constraint-based
            result = self.constraint_based.discover(variables, data)
        
        result['algorithm'] = algorithm.value
        
        self.discoveries.append(result)
        self._update_stats()
        
        return result
    
    def test_independence(
        self,
        x: str,
        y: str,
        z: Optional[Set[str]] = None,
        data: Optional[List[Dict[str, Any]]] = None
    ) -> ConditionalIndependence:
        """
        Test conditional independence
        
        Args:
            x: First variable
            y: Second variable
            z: Conditioning set
            data: Optional data
        
        Returns:
            ConditionalIndependence result
        """
        z = z or set()
        
        # Use constraint-based test
        is_independent = self.constraint_based._test_with_conditioning(
            x, y, list(z), data
        )
        
        return ConditionalIndependence(
            x=x,
            y=y,
            z=z,
            is_independent=is_independent,
            confidence=0.95 if is_independent else 0.05
        )
    
    def suggest_experiments(
        self,
        current_graph: List[Tuple[str, str]],
        variables: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Suggest experiments to disambiguate causal structure
        
        Args:
            current_graph: Current hypothesized graph
            variables: All variables
        
        Returns:
            List of suggested experiments
        """
        suggestions = []
        
        # Find ambiguous relationships
        for i, var1 in enumerate(variables):
            for var2 in variables[i+1:]:
                # Check if edge exists
                has_edge_12 = (var1, var2) in current_graph
                has_edge_21 = (var2, var1) in current_graph
                
                if not has_edge_12 and not has_edge_21:
                    # No edge - suggest testing
                    suggestions.append({
                        'type': 'independence_test',
                        'variables': [var1, var2],
                        'description': f"Test if {var1} and {var2} are independent"
                    })
                
                elif has_edge_12 and has_edge_21:
                    # Bidirectional - suggest intervention to determine direction
                    suggestions.append({
                        'type': 'intervention',
                        'variable': var1,
                        'measure': var2,
                        'description': f"Intervene on {var1} and measure effect on {var2}"
                    })
        
        return suggestions[:5]  # Top 5 suggestions
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get discovery statistics"""
        return self.stats.copy()
    
    def _update_stats(self):
        """Update internal statistics"""
        self.stats['total_discoveries'] = len(self.discoveries)
        
        # By algorithm
        by_alg = {}
        for disc in self.discoveries:
            alg = disc.get('algorithm', 'unknown')
            by_alg[alg] = by_alg.get(alg, 0) + 1
        self.stats['by_algorithm'] = by_alg
        
        # Average edges
        if self.discoveries:
            total_edges = sum(len(d.get('edges', [])) for d in self.discoveries)
            self.stats['avg_edges'] = total_edges / len(self.discoveries)
