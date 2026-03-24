"""
Phase 5: Algorithmic Definition
For every rule or score:
- Provide formulas
- Provide thresholds
- Provide confidence math
"""

from typing import Dict, List, Any
from datetime import datetime
import math
from ..core.compiler import CompilationResult, CompilationPhase


class AlgorithmDefinitionPhase:
    """
    Phase 5: Algorithmic Definition
    
    Defines explicit algorithms for:
    - Scoring systems (weighted sums, decay functions)
    - Confidence calculations
    - Threshold determination
    - Normalization methods
    - Conflict resolution algorithms
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def execute(self, graph_artifacts: Dict[str, Any]) -> CompilationResult:
        """
        Execute algorithm definition phase
        
        Args:
            graph_artifacts: Output from Phase 4
            
        Returns:
            Compilation result with formulas and algorithms
        """
        execution_graph = graph_artifacts.get("execution_graph", {})
        nodes = execution_graph.get("nodes", [])
        
        # Define algorithms for each node type
        formulas = self._define_formulas(nodes)
        algorithms = self._define_algorithms(nodes)
        thresholds = self._calculate_thresholds(nodes)
        
        return CompilationResult(
            phase=CompilationPhase.ALGORITHMS,
            status="complete",
            artifacts={
                "formulas": formulas,
                "algorithms": algorithms,
                "thresholds": thresholds,
                "total_algorithms": len(algorithms)
            },
            gaps_detected=[],
            warnings=[],
            errors=[],
            timestamp=datetime.utcnow().isoformat()
        )
    
    def _define_formulas(self, nodes: List[Dict[str, Any]]) -> Dict[str, str]:
        """Define mathematical formulas for each operation"""
        formulas = {}
        
        # Weighted scoring formula
        formulas["weighted_score"] = "score = Σ(w_i * v_i * d_i) / Σ(w_i)"
        formulas["weighted_score_explanation"] = (
            "where w_i = weight of component i, "
            "v_i = value of component i, "
            "d_i = decay factor for component i"
        )
        
        # Confidence calculation
        formulas["confidence"] = "C = sqrt(Σ(c_i² * w_i) / Σ(w_i))"
        formulas["confidence_explanation"] = (
            "Root mean square of component confidences weighted by importance"
        )
        
        # Exponential decay
        formulas["exponential_decay"] = "d(t) = e^(-λt)"
        formulas["exponential_decay_explanation"] = (
            "where λ = decay rate, t = time elapsed"
        )
        
        # Linear decay
        formulas["linear_decay"] = "d(t) = max(0, 1 - kt)"
        formulas["linear_decay_explanation"] = (
            "where k = decay rate, t = time elapsed"
        )
        
        # Sigmoid normalization
        formulas["sigmoid"] = "σ(x) = 1 / (1 + e^(-k(x-x₀)))"
        formulas["sigmoid_explanation"] = (
            "where k = steepness, x₀ = midpoint"
        )
        
        # Min-max normalization
        formulas["min_max_norm"] = "x_norm = (x - x_min) / (x_max - x_min)"
        formulas["min_max_norm_explanation"] = (
            "Scales values to [0, 1] range"
        )
        
        # Threshold calculation (adaptive)
        formulas["adaptive_threshold"] = "T = μ + k*σ"
        formulas["adaptive_threshold_explanation"] = (
            "where μ = mean, σ = standard deviation, k = sensitivity factor"
        )
        
        # Priority-based conflict resolution
        formulas["conflict_resolution"] = "winner = argmax(priority_i * confidence_i)"
        formulas["conflict_resolution_explanation"] = (
            "Select rule with highest priority-confidence product"
        )
        
        return formulas
    
    def _define_algorithms(self, nodes: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """Define step-by-step algorithms"""
        algorithms = {}
        
        # Algorithm 1: Weighted Score Calculation
        algorithms["weighted_score_calculation"] = {
            "name": "Weighted Score Calculation",
            "complexity": "O(n)",
            "inputs": ["components: List[Component]", "weights: Dict[str, float]"],
            "output": "score: float",
            "steps": [
                {
                    "step": 1,
                    "action": "Initialize total_weighted_sum = 0, total_weight = 0"
                },
                {
                    "step": 2,
                    "action": "For each component in components:"
                },
                {
                    "step": 3,
                    "action": "  Get weight w_i from weights dictionary"
                },
                {
                    "step": 4,
                    "action": "  Get value v_i from component"
                },
                {
                    "step": 5,
                    "action": "  Calculate decay factor d_i (if time-based)"
                },
                {
                    "step": 6,
                    "action": "  Add w_i * v_i * d_i to total_weighted_sum"
                },
                {
                    "step": 7,
                    "action": "  Add w_i to total_weight"
                },
                {
                    "step": 8,
                    "action": "If total_weight == 0, return default_score (0.5)"
                },
                {
                    "step": 9,
                    "action": "Return total_weighted_sum / total_weight"
                }
            ],
            "pseudocode": """
def weighted_score(components, weights, decay_fn=None):
    total_weighted_sum = 0.0
    total_weight = 0.0
    
    for component in components:
        weight = weights.get(component.name, 0.0)
        value = component.value
        decay = decay_fn(component) if decay_fn else 1.0
        
        total_weighted_sum += weight * value * decay
        total_weight += weight
    
    if total_weight == 0:
        return 0.5  # neutral default
    
    return total_weighted_sum / total_weight
            """,
            "error_handling": [
                "If weights missing for component: use default weight 0.0",
                "If component value is None: skip component",
                "If total_weight is 0: return neutral default (0.5)"
            ]
        }
        
        # Algorithm 2: Confidence Propagation
        algorithms["confidence_propagation"] = {
            "name": "Confidence Propagation",
            "complexity": "O(n)",
            "inputs": ["component_confidences: List[float]", "weights: List[float]"],
            "output": "aggregate_confidence: float",
            "steps": [
                {
                    "step": 1,
                    "action": "Validate all confidences in range [0, 1]"
                },
                {
                    "step": 2,
                    "action": "Initialize weighted_conf_squared_sum = 0, total_weight = 0"
                },
                {
                    "step": 3,
                    "action": "For each confidence c_i and weight w_i:"
                },
                {
                    "step": 4,
                    "action": "  Add (c_i² * w_i) to weighted_conf_squared_sum"
                },
                {
                    "step": 5,
                    "action": "  Add w_i to total_weight"
                },
                {
                    "step": 6,
                    "action": "Calculate RMS: sqrt(weighted_conf_squared_sum / total_weight)"
                },
                {
                    "step": 7,
                    "action": "Return clamped result in [0, 1]"
                }
            ],
            "pseudocode": """
def confidence_propagation(confidences, weights):
    if not confidences:
        return 0.0
    
    weighted_sum = 0.0
    total_weight = 0.0
    
    for conf, weight in zip(confidences, weights):
        if not (0 <= conf <= 1):
            raise ValueError(f"Confidence {conf} out of range")
        weighted_sum += (conf ** 2) * weight
        total_weight += weight
    
    if total_weight == 0:
        return 0.0
    
    rms = math.sqrt(weighted_sum / total_weight)
    return min(1.0, max(0.0, rms))
            """,
            "error_handling": [
                "If confidence out of range: raise ValueError",
                "If no confidences: return 0.0",
                "If total_weight is 0: return 0.0"
            ]
        }
        
        # Algorithm 3: Conflict Resolution
        algorithms["priority_based_conflict_resolution"] = {
            "name": "Priority-Based Conflict Resolution",
            "complexity": "O(n log n)",
            "inputs": ["matching_rules: List[Rule]"],
            "output": "winning_rule: Rule",
            "steps": [
                {
                    "step": 1,
                    "action": "Filter rules where condition evaluates to True"
                },
                {
                    "step": 2,
                    "action": "If no rules match, return None or default rule"
                },
                {
                    "step": 3,
                    "action": "Calculate score for each rule: priority * confidence"
                },
                {
                    "step": 4,
                    "action": "Sort rules by score (descending)"
                },
                {
                    "step": 5,
                    "action": "Return highest scoring rule"
                },
                {
                    "step": 6,
                    "action": "Log conflict if multiple rules matched"
                }
            ],
            "pseudocode": """
def resolve_conflict(matching_rules):
    if not matching_rules:
        return None
    
    if len(matching_rules) == 1:
        return matching_rules[0]
    
    # Calculate scores
    scored_rules = [
        (rule, rule.priority * rule.confidence)
        for rule in matching_rules
    ]
    
    # Sort by score descending
    scored_rules.sort(key=lambda x: x[1], reverse=True)
    
    winner = scored_rules[0][0]
    
    # Log conflict
    log_conflict({
        "matched": len(matching_rules),
        "winner": winner.id,
        "scores": [(r.id, s) for r, s in scored_rules]
    })
    
    return winner
            """,
            "error_handling": [
                "If no rules match: return None or execute default action",
                "If tie in scores: use rule defined first (stable sort)",
                "Always log conflicts for audit trail"
            ]
        }
        
        # Algorithm 4: Exponential Decay
        algorithms["exponential_decay"] = {
            "name": "Exponential Decay Function",
            "complexity": "O(1)",
            "inputs": ["time_elapsed: float", "decay_rate: float"],
            "output": "decay_factor: float",
            "steps": [
                {
                    "step": 1,
                    "action": "Validate decay_rate >= 0"
                },
                {
                    "step": 2,
                    "action": "Calculate decay_factor = e^(-decay_rate * time_elapsed)"
                },
                {
                    "step": 3,
                    "action": "Return decay_factor"
                }
            ],
            "pseudocode": """
def exponential_decay(time_elapsed, decay_rate=0.1):
    if decay_rate < 0:
        raise ValueError("Decay rate must be non-negative")
    
    return math.exp(-decay_rate * time_elapsed)
            """,
            "error_handling": [
                "If decay_rate < 0: raise ValueError",
                "If time_elapsed < 0: return 1.0 (no decay)"
            ]
        }
        
        return algorithms
    
    def _calculate_thresholds(self, nodes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate adaptive thresholds"""
        thresholds = {
            "scoring": {
                "high": 0.8,
                "medium": 0.5,
                "low": 0.2,
                "calculation_method": "Fixed percentiles",
                "adaptive": False
            },
            "confidence": {
                "high": 0.9,
                "acceptable": 0.7,
                "low": 0.5,
                "reject_below": 0.3,
                "calculation_method": "Industry standard",
                "adaptive": False
            },
            "priority": {
                "critical": 100,
                "high": 75,
                "medium": 50,
                "low": 25,
                "calculation_method": "Linear scale",
                "adaptive": False
            }
        }
        
        return thresholds
