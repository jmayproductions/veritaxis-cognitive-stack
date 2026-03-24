"""
Decision Making Under Uncertainty
==================================

Framework for decision making.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import uuid


class DecisionCriteria(Enum):
    """Decision making criteria"""
    EXPECTED_UTILITY = "expected_utility"  # Maximize expected utility
    MAXIMIN = "maximin"  # Maximize minimum outcome
    MAXIMAX = "maximax"  # Maximize maximum outcome
    MINIMAX_REGRET = "minimax_regret"  # Minimize maximum regret
    EXPECTED_VALUE = "expected_value"  # Maximize expected value


class RiskAttitude(Enum):
    """Risk attitudes"""
    RISK_AVERSE = "risk_averse"
    RISK_NEUTRAL = "risk_neutral"
    RISK_SEEKING = "risk_seeking"


@dataclass
class DecisionProblem:
    """Decision problem under uncertainty"""
    problem_id: str
    description: str
    
    # Alternatives
    alternatives: List[str] = field(default_factory=list)
    
    # States of nature
    states: List[str] = field(default_factory=list)
    
    # State probabilities
    state_probs: Dict[str, float] = field(default_factory=dict)
    
    # Outcomes (alternative, state) -> value
    outcomes: Dict[Tuple[str, str], float] = field(default_factory=dict)
    
    def add_alternative(self, alternative: str):
        """Add decision alternative"""
        if alternative not in self.alternatives:
            self.alternatives.append(alternative)
    
    def add_state(self, state: str, probability: float = None):
        """Add state of nature"""
        if state not in self.states:
            self.states.append(state)
        
        if probability is not None:
            self.state_probs[state] = probability
    
    def set_outcome(
        self,
        alternative: str,
        state: str,
        value: float
    ):
        """Set outcome value"""
        key = (alternative, state)
        self.outcomes[key] = value
    
    def get_outcome(self, alternative: str, state: str) -> float:
        """Get outcome value"""
        key = (alternative, state)
        return self.outcomes.get(key, 0.0)


@dataclass
class ExpectedUtility:
    """Expected utility calculation"""
    
    # Utility function parameters
    risk_attitude: RiskAttitude = RiskAttitude.RISK_NEUTRAL
    risk_coefficient: float = 1.0  # For risk aversion
    
    def utility(self, value: float) -> float:
        """Compute utility of value"""
        if self.risk_attitude == RiskAttitude.RISK_NEUTRAL:
            return value
        elif self.risk_attitude == RiskAttitude.RISK_AVERSE:
            # Concave utility (e.g., log or sqrt)
            import math
            return math.log(1 + value) if value > 0 else value
        else:  # RISK_SEEKING
            # Convex utility (e.g., square)
            return value ** 2
    
    def expected_utility(
        self,
        outcomes: List[float],
        probabilities: List[float]
    ) -> float:
        """Compute expected utility"""
        if len(outcomes) != len(probabilities):
            raise ValueError("Outcomes and probabilities must match")
        
        # Compute utilities
        utilities = [self.utility(v) for v in outcomes]
        
        # Expected utility
        return sum(u * p for u, p in zip(utilities, probabilities))


class RLDecisionTree:
    """
    Decision tree for sequential decisions
    
    Note: Named RLDecisionTree to avoid conflict with decision_trees module
    """
    
    def __init__(self, name: str = "tree"):
        self.tree_id = f"tree_{uuid.uuid4().hex[:8]}"
        self.name = name
        
        # Nodes
        self.nodes: Dict[str, Dict[str, Any]] = {}
        
        # Root node
        self.root: Optional[str] = None
        
        # Edges (parent -> children)
        self.edges: Dict[str, List[str]] = {}
    
    def add_decision_node(
        self,
        node_id: str,
        alternatives: List[str]
    ) -> str:
        """Add decision node"""
        self.nodes[node_id] = {
            'type': 'decision',
            'alternatives': alternatives
        }
        
        if not self.root:
            self.root = node_id
        
        return node_id
    
    def add_chance_node(
        self,
        node_id: str,
        outcomes: List[str],
        probabilities: List[float]
    ) -> str:
        """Add chance node"""
        self.nodes[node_id] = {
            'type': 'chance',
            'outcomes': outcomes,
            'probabilities': probabilities
        }
        
        if not self.root:
            self.root = node_id
        
        return node_id
    
    def add_terminal_node(
        self,
        node_id: str,
        value: float
    ) -> str:
        """Add terminal node"""
        self.nodes[node_id] = {
            'type': 'terminal',
            'value': value
        }
        
        return node_id
    
    def add_edge(self, parent: str, child: str):
        """Add edge between nodes"""
        if parent not in self.edges:
            self.edges[parent] = []
        
        self.edges[parent].append(child)
    
    def evaluate(self, node_id: Optional[str] = None) -> float:
        """Evaluate tree using backward induction"""
        if node_id is None:
            node_id = self.root
        
        if not node_id:
            return 0.0
        
        node = self.nodes.get(node_id)
        
        if not node:
            return 0.0
        
        if node['type'] == 'terminal':
            return node['value']
        
        # Get children
        children = self.edges.get(node_id, [])
        
        if not children:
            return 0.0
        
        # Recursively evaluate children
        child_values = [self.evaluate(child) for child in children]
        
        if node['type'] == 'decision':
            # Choose maximum
            return max(child_values)
        
        else:  # chance node
            # Expected value
            probs = node['probabilities']
            return sum(v * p for v, p in zip(child_values, probs))


class DecisionMaker:
    """
    Decision maker under uncertainty
    
    Evaluates and selects decisions
    """
    
    def __init__(
        self,
        criteria: DecisionCriteria = DecisionCriteria.EXPECTED_UTILITY
    ):
        self.criteria = criteria
        
        # Expected utility calculator
        self.utility_calc = ExpectedUtility()
        
        # Problems
        self.problems: Dict[str, DecisionProblem] = {}
        
        # Decisions
        self.decisions: Dict[str, str] = {}  # problem_id -> chosen alternative
        
        # Statistics
        self.stats = {
            'total_decisions': 0
        }
    
    def add_problem(self, problem: DecisionProblem) -> str:
        """Add decision problem"""
        self.problems[problem.problem_id] = problem
        
        return problem.problem_id
    
    def evaluate_alternative(
        self,
        problem: DecisionProblem,
        alternative: str
    ) -> float:
        """Evaluate single alternative"""
        if self.criteria == DecisionCriteria.EXPECTED_UTILITY:
            # Expected utility
            outcomes = []
            probs = []
            
            for state in problem.states:
                outcome = problem.get_outcome(alternative, state)
                prob = problem.state_probs.get(state, 1.0 / len(problem.states))
                
                outcomes.append(outcome)
                probs.append(prob)
            
            return self.utility_calc.expected_utility(outcomes, probs)
        
        elif self.criteria == DecisionCriteria.EXPECTED_VALUE:
            # Expected value
            total = 0.0
            
            for state in problem.states:
                outcome = problem.get_outcome(alternative, state)
                prob = problem.state_probs.get(state, 1.0 / len(problem.states))
                total += outcome * prob
            
            return total
        
        elif self.criteria == DecisionCriteria.MAXIMIN:
            # Maximize minimum outcome
            outcomes = [
                problem.get_outcome(alternative, state)
                for state in problem.states
            ]
            return min(outcomes) if outcomes else 0.0
        
        elif self.criteria == DecisionCriteria.MAXIMAX:
            # Maximize maximum outcome
            outcomes = [
                problem.get_outcome(alternative, state)
                for state in problem.states
            ]
            return max(outcomes) if outcomes else 0.0
        
        else:  # MINIMAX_REGRET
            # Minimize maximum regret
            max_regret = 0.0
            
            for state in problem.states:
                # Best outcome in this state
                best_outcome = max(
                    problem.get_outcome(alt, state)
                    for alt in problem.alternatives
                )
                
                # Regret for this alternative
                regret = best_outcome - problem.get_outcome(alternative, state)
                max_regret = max(max_regret, regret)
            
            return -max_regret  # Negative because we want to minimize
    
    def make_decision(self, problem_id: str) -> str:
        """Make decision for problem"""
        problem = self.problems.get(problem_id)
        
        if not problem:
            raise ValueError(f"Problem {problem_id} not found")
        
        # Evaluate all alternatives
        evaluations = {}
        
        for alternative in problem.alternatives:
            value = self.evaluate_alternative(problem, alternative)
            evaluations[alternative] = value
        
        # Select best alternative
        best_alternative = max(evaluations, key=evaluations.get)
        
        # Record decision
        self.decisions[problem_id] = best_alternative
        
        # Update statistics
        self.stats['total_decisions'] += 1
        
        return best_alternative
    
    def get_decision_value(
        self,
        problem_id: str,
        alternative: Optional[str] = None
    ) -> float:
        """Get value of decision"""
        problem = self.problems.get(problem_id)
        
        if not problem:
            return 0.0
        
        # Use chosen alternative if not specified
        if alternative is None:
            alternative = self.decisions.get(problem_id)
        
        if not alternative:
            return 0.0
        
        return self.evaluate_alternative(problem, alternative)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
