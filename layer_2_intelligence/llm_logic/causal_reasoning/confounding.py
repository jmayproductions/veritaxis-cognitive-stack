"""
Confounding Analysis
====================

Identify and handle confounding variables.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class ConfounderType(Enum):
    """Types of confounders"""
    COMMON_CAUSE = "common_cause"  # Z → X and Z → Y
    SELECTION_BIAS = "selection_bias"  # Selection on collider
    MEASUREMENT_ERROR = "measurement_error"  # Error in measurement
    TIME_VARYING = "time_varying"  # Changes over time
    UNMEASURED = "unmeasured"  # Unobserved confounder


@dataclass
class Confounder:
    """Confounding variable"""
    variable_id: str
    name: str
    confounder_type: ConfounderType
    
    # Relationships
    affects_treatment: bool = False
    affects_outcome: bool = False
    
    # Strength
    confounding_strength: float = 0.5  # 0.0 to 1.0
    
    # Observed
    is_observed: bool = True
    is_measurable: bool = True
    
    # Metadata
    description: str = ""
    discovered_at: datetime = field(default_factory=datetime.now)


@dataclass
class AdjustmentSet:
    """Set of variables to adjust for"""
    variables: Set[str]
    
    # Validity
    is_valid: bool = False
    is_minimal: bool = False  # No subset is sufficient
    
    # Criterion used
    criterion: str = ""  # backdoor, frontdoor, etc.
    
    # Explanation
    explanation: str = ""
    
    def __str__(self) -> str:
        return f"{{{', '.join(sorted(self.variables))}}}"


class BackdoorCriterion:
    """
    Backdoor criterion for identifying confounders
    
    A set Z satisfies backdoor criterion for (X, Y) if:
    1. No node in Z is a descendant of X
    2. Z blocks all backdoor paths from X to Y
    """
    
    def __init__(self):
        self.tested_sets: List[Dict[str, Any]] = []
    
    def find_adjustment_set(
        self,
        treatment: str,
        outcome: str,
        graph: Any,
        candidate_variables: List[str]
    ) -> Optional[AdjustmentSet]:
        """
        Find valid adjustment set using backdoor criterion
        
        Args:
            treatment: Treatment variable
            outcome: Outcome variable
            graph: Causal graph
            candidate_variables: Potential confounders
        
        Returns:
            Valid adjustment set or None
        """
        # Find all backdoor paths
        backdoor_paths = self._find_backdoor_paths(treatment, outcome, graph)
        
        if not backdoor_paths:
            # No backdoor paths - no adjustment needed
            return AdjustmentSet(
                variables=set(),
                is_valid=True,
                is_minimal=True,
                criterion="backdoor",
                explanation="No backdoor paths exist"
            )
        
        # Try to find minimal set that blocks all backdoor paths
        for size in range(1, len(candidate_variables) + 1):
            # Try combinations of given size
            from itertools import combinations
            
            for combo in combinations(candidate_variables, size):
                z_set = set(combo)
                
                # Check criterion
                if self._satisfies_backdoor(treatment, outcome, z_set, graph, backdoor_paths):
                    return AdjustmentSet(
                        variables=z_set,
                        is_valid=True,
                        is_minimal=True,  # First found is minimal
                        criterion="backdoor",
                        explanation=f"Blocks all {len(backdoor_paths)} backdoor paths"
                    )
        
        # No valid set found
        return None
    
    def _find_backdoor_paths(
        self,
        treatment: str,
        outcome: str,
        graph: Any
    ) -> List[List[str]]:
        """Find all backdoor paths from treatment to outcome"""
        # Backdoor path: begins with arrow into treatment
        backdoor_paths = []
        
        if not hasattr(graph, 'get_parents'):
            return backdoor_paths
        
        # Get parents of treatment (sources of backdoor paths)
        parents = graph.get_parents(treatment)
        
        for parent in parents:
            # Find paths from parent to outcome (not through treatment)
            paths = self._find_paths_avoiding(parent, outcome, treatment, graph)
            
            for path in paths:
                # Add treatment at beginning
                backdoor_path = [treatment] + path
                backdoor_paths.append(backdoor_path)
        
        return backdoor_paths
    
    def _find_paths_avoiding(
        self,
        start: str,
        end: str,
        avoid: str,
        graph: Any
    ) -> List[List[str]]:
        """Find paths from start to end, avoiding node"""
        if start == avoid or end == avoid:
            return []
        
        paths = []
        queue = [([start], set([start]))]
        
        while queue:
            path, visited = queue.pop(0)
            current = path[-1]
            
            if len(path) > 10:  # Prevent infinite loops
                continue
            
            if current == end:
                paths.append(path)
                continue
            
            # Get neighbors (children and parents)
            neighbors = []
            if hasattr(graph, 'get_children'):
                neighbors.extend(graph.get_children(current))
            if hasattr(graph, 'get_parents'):
                neighbors.extend(graph.get_parents(current))
            
            for neighbor in neighbors:
                if neighbor == avoid or neighbor in visited:
                    continue
                
                queue.append((path + [neighbor], visited | {neighbor}))
        
        return paths
    
    def _satisfies_backdoor(
        self,
        treatment: str,
        outcome: str,
        z_set: Set[str],
        graph: Any,
        backdoor_paths: List[List[str]]
    ) -> bool:
        """Check if Z satisfies backdoor criterion"""
        # Check 1: No descendant of treatment in Z
        if hasattr(graph, 'get_descendants'):
            descendants = graph.get_descendants(treatment)
            if z_set & descendants:
                return False  # Z contains descendant of treatment
        
        # Check 2: Z blocks all backdoor paths
        for path in backdoor_paths:
            if not self._blocks_path(path, z_set):
                return False  # Path not blocked
        
        return True
    
    def _blocks_path(
        self,
        path: List[str],
        z_set: Set[str]
    ) -> bool:
        """Check if Z blocks path"""
        # Simplified: path is blocked if any non-endpoint node is in Z
        for node in path[1:-1]:
            if node in z_set:
                return True
        
        return False


class FrontdoorCriterion:
    """
    Frontdoor criterion for causal identification
    
    M satisfies frontdoor criterion for (X, Y) if:
    1. M intercepts all directed paths from X to Y
    2. No backdoor path from X to M
    3. All backdoor paths from M to Y are blocked by X
    """
    
    def __init__(self):
        self.tested_mediators: List[str] = []
    
    def find_frontdoor_adjustment(
        self,
        treatment: str,
        outcome: str,
        graph: Any,
        candidate_mediators: List[str]
    ) -> Optional[AdjustmentSet]:
        """Find valid frontdoor adjustment set"""
        for mediator in candidate_mediators:
            if self._satisfies_frontdoor(treatment, outcome, mediator, graph):
                return AdjustmentSet(
                    variables={mediator},
                    is_valid=True,
                    is_minimal=True,
                    criterion="frontdoor",
                    explanation=f"{mediator} is valid mediator"
                )
        
        return None
    
    def _satisfies_frontdoor(
        self,
        treatment: str,
        outcome: str,
        mediator: str,
        graph: Any
    ) -> bool:
        """Check if mediator satisfies frontdoor criterion"""
        # Simplified check
        # Real implementation would verify all three conditions
        
        # Check if mediator is on path from treatment to outcome
        if hasattr(graph, 'find_paths'):
            paths = graph.find_paths(treatment, outcome)
            
            for path in paths:
                if mediator in path:
                    return True
        
        return False


class ConfoundingAnalyzer:
    """
    Confounding Analysis Engine
    
    Identifies and handles confounding variables
    """
    
    def __init__(self):
        self.backdoor_criterion = BackdoorCriterion()
        self.frontdoor_criterion = FrontdoorCriterion()
        
        # Identified confounders
        self.confounders: Dict[str, Confounder] = {}
        
        # Adjustment sets
        self.adjustment_sets: List[AdjustmentSet] = []
        
        # Statistics
        self.stats = {
            'total_confounders': 0,
            'by_type': {},
            'valid_adjustments': 0
        }
    
    def identify_confounders(
        self,
        treatment: str,
        outcome: str,
        graph: Any,
        variables: List[str]
    ) -> List[Confounder]:
        """
        Identify confounding variables
        
        Args:
            treatment: Treatment variable
            outcome: Outcome variable  
            graph: Causal graph
            variables: All variables
        
        Returns:
            List of confounders
        """
        confounders = []
        
        for var in variables:
            if var == treatment or var == outcome:
                continue
            
            # Check if it's a common cause
            if hasattr(graph, 'get_children'):
                children = graph.get_children(var)
                
                if treatment in children and outcome in children:
                    # Common cause confounder
                    confounder = Confounder(
                        variable_id=var,
                        name=var,
                        confounder_type=ConfounderType.COMMON_CAUSE,
                        affects_treatment=True,
                        affects_outcome=True,
                        confounding_strength=0.7
                    )
                    
                    confounders.append(confounder)
                    self.confounders[var] = confounder
        
        self._update_stats()
        
        return confounders
    
    def find_valid_adjustment(
        self,
        treatment: str,
        outcome: str,
        graph: Any,
        variables: List[str],
        use_backdoor: bool = True,
        use_frontdoor: bool = False
    ) -> Optional[AdjustmentSet]:
        """
        Find valid adjustment set
        
        Args:
            treatment: Treatment variable
            outcome: Outcome variable
            graph: Causal graph
            variables: Candidate variables
            use_backdoor: Try backdoor criterion
            use_frontdoor: Try frontdoor criterion
        
        Returns:
            Valid adjustment set or None
        """
        if use_backdoor:
            adj_set = self.backdoor_criterion.find_adjustment_set(
                treatment, outcome, graph, variables
            )
            
            if adj_set:
                self.adjustment_sets.append(adj_set)
                self.stats['valid_adjustments'] += 1
                return adj_set
        
        if use_frontdoor:
            adj_set = self.frontdoor_criterion.find_frontdoor_adjustment(
                treatment, outcome, graph, variables
            )
            
            if adj_set:
                self.adjustment_sets.append(adj_set)
                self.stats['valid_adjustments'] += 1
                return adj_set
        
        return None
    
    def assess_confounding_bias(
        self,
        treatment: str,
        outcome: str,
        observed_effect: float,
        true_effect: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Assess confounding bias
        
        Args:
            treatment: Treatment variable
            outcome: Outcome variable
            observed_effect: Observed association
            true_effect: True causal effect (if known)
        
        Returns:
            Bias assessment
        """
        # Count confounders
        treatment_confounders = [
            c for c in self.confounders.values()
            if c.affects_treatment and c.affects_outcome
        ]
        
        bias_estimate = 0.0
        
        if true_effect is not None:
            bias_estimate = observed_effect - true_effect
        else:
            # Estimate bias from confounder strength
            bias_estimate = sum(c.confounding_strength for c in treatment_confounders) * 0.1
        
        return {
            'treatment': treatment,
            'outcome': outcome,
            'observed_effect': observed_effect,
            'true_effect': true_effect,
            'bias_estimate': bias_estimate,
            'num_confounders': len(treatment_confounders),
            'confounders': [c.name for c in treatment_confounders],
            'bias_direction': 'upward' if bias_estimate > 0 else 'downward'
        }
    
    def suggest_sensitivity_analysis(
        self,
        treatment: str,
        outcome: str
    ) -> List[Dict[str, Any]]:
        """Suggest sensitivity analyses for unmeasured confounding"""
        suggestions = []
        
        # E-value analysis
        suggestions.append({
            'method': 'e_value',
            'description': 'Compute minimum strength of unmeasured confounder needed to explain away effect',
            'applies_to': 'unmeasured confounding'
        })
        
        # Rosenbaum bounds
        suggestions.append({
            'method': 'rosenbaum_bounds',
            'description': 'Sensitivity analysis for matched observational studies',
            'applies_to': 'hidden bias'
        })
        
        # Negative control outcomes
        suggestions.append({
            'method': 'negative_control',
            'description': 'Use outcomes that should not be affected by treatment',
            'applies_to': 'validation of assumptions'
        })
        
        return suggestions
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get confounding analysis statistics"""
        return self.stats.copy()
    
    def _update_stats(self):
        """Update internal statistics"""
        self.stats['total_confounders'] = len(self.confounders)
        
        # By type
        by_type = {}
        for conf in self.confounders.values():
            ctype = conf.confounder_type.value
            by_type[ctype] = by_type.get(ctype, 0) + 1
        self.stats['by_type'] = by_type
