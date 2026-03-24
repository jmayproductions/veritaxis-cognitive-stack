"""
Sequential Decision Theory
===========================

Multi-stage decisions and dynamic programming.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid
from .core import Alternative, State, Outcome


class NodeType(Enum):
    """Types of nodes in decision tree"""
    DECISION = "decision"
    CHANCE = "chance"
    TERMINAL = "terminal"


@dataclass
class DecisionNode:
    """
    Decision node
    
    Point where decision maker chooses action
    """
    
    node_id: str
    
    # Available actions
    actions: List[Alternative] = field(default_factory=list)
    
    # Children nodes
    children: Dict[Alternative, 'TreeNode'] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.node_id:
            self.node_id = f"decision_{uuid.uuid4().hex[:8]}"
    
    def add_action(self, action: Alternative, child: 'TreeNode'):
        """Add action leading to child node"""
        self.actions.append(action)
        self.children[action] = child


@dataclass
class ChanceNode:
    """
    Chance node
    
    Point where nature determines state
    """
    
    node_id: str
    
    # Possible outcomes with probabilities
    outcomes: Dict[State, float] = field(default_factory=dict)
    
    # Children nodes
    children: Dict[State, 'TreeNode'] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.node_id:
            self.node_id = f"chance_{uuid.uuid4().hex[:8]}"
    
    def add_outcome(self, state: State, probability: float, child: 'TreeNode'):
        """Add probabilistic outcome"""
        self.outcomes[state] = probability
        self.children[state] = child
    
    def expected_value(self, values: Dict['TreeNode', float]) -> float:
        """
        Expected value at chance node
        
        E[V] = Σ P(s) V(child[s])
        """
        ev = 0.0
        for state, prob in self.outcomes.items():
            child = self.children.get(state)
            if child and child in values:
                ev += prob * values[child]
        return ev


@dataclass
class TreeNode:
    """
    Generic tree node
    """
    
    node_id: str
    node_type: NodeType
    
    # Value (for terminal nodes)
    value: Optional[float] = None
    
    # Decision or chance node
    decision_node: Optional[DecisionNode] = None
    chance_node: Optional[ChanceNode] = None
    
    def __post_init__(self):
        if not self.node_id:
            self.node_id = f"node_{uuid.uuid4().hex[:8]}"
    
    def is_terminal(self) -> bool:
        """Check if terminal node"""
        return self.node_type == NodeType.TERMINAL


@dataclass
class DecisionTree:
    """
    Decision tree
    
    Tree representation of sequential decision
    """
    
    tree_id: str
    
    # Root node
    root: TreeNode = field(default_factory=lambda: TreeNode("root", NodeType.DECISION))
    
    # All nodes
    nodes: Dict[str, TreeNode] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.tree_id:
            self.tree_id = f"tree_{uuid.uuid4().hex[:8]}"
        self.nodes[self.root.node_id] = self.root
    
    def add_node(self, node: TreeNode):
        """Add node to tree"""
        self.nodes[node.node_id] = node
    
    def terminal_nodes(self) -> List[TreeNode]:
        """Get all terminal nodes"""
        return [node for node in self.nodes.values() if node.is_terminal()]


@dataclass
class BackwardInduction:
    """
    Backward induction
    
    Solve decision tree from leaves to root
    """
    
    bi_id: str
    
    def __post_init__(self):
        if not self.bi_id:
            self.bi_id = f"BI_{uuid.uuid4().hex[:8]}"
    
    def solve(self, tree: DecisionTree) -> Dict[TreeNode, float]:
        """
        Backward induction solution
        
        Work backwards from terminal nodes
        """
        values = {}
        
        # Initialize terminal nodes
        for node in tree.terminal_nodes():
            values[node] = node.value if node.value is not None else 0.0
        
        # Process non-terminal nodes (simplified)
        # Would need topological sort in practice
        return values
    
    def optimal_strategy(self, tree: DecisionTree) -> Dict[DecisionNode, Alternative]:
        """
        Optimal strategy
        
        Maps decision nodes to optimal actions
        """
        values = self.solve(tree)
        strategy = {}
        
        # For each decision node, choose best action
        for node in tree.nodes.values():
            if node.node_type == NodeType.DECISION and node.decision_node:
                best_action = None
                best_value = float('-inf')
                
                for action, child in node.decision_node.children.items():
                    if child in values and values[child] > best_value:
                        best_value = values[child]
                        best_action = action
                
                if best_action:
                    strategy[node.decision_node] = best_action
        
        return strategy


@dataclass
class SequentialDecision:
    """
    Sequential decision problem
    
    Multi-stage decision under uncertainty
    """
    
    seq_id: str
    
    # Number of stages
    stages: int = 1
    
    # Decision tree
    tree: Optional[DecisionTree] = None
    
    def __post_init__(self):
        if not self.seq_id:
            self.seq_id = f"sequential_{uuid.uuid4().hex[:8]}"


@dataclass
class DynamicProgramming:
    """
    Dynamic programming
    
    Bellman's principle of optimality
    """
    
    dp_id: str
    
    def __post_init__(self):
        if not self.dp_id:
            self.dp_id = f"DP_{uuid.uuid4().hex[:8]}"
    
    def bellman_equation(self) -> str:
        """
        Bellman equation
        
        V(s) = max_a [R(s,a) + γ Σ P(s'|s,a) V(s')]
        """
        return "V(s) = max_a [R(s,a) + γ·E[V(s')]]"
    
    def principle_of_optimality(self) -> str:
        """
        Bellman's principle
        
        Optimal policy has property that whatever initial state
        and decision, remaining decisions constitute optimal policy
        """
        return "Optimal substructure: optimal path through optimal subpaths"
    
    def value_iteration(self, states: Set[State], max_iterations: int = 100) -> Dict[State, float]:
        """
        Value iteration algorithm
        
        V_{k+1}(s) = max_a [R(s,a) + γ Σ P(s'|s,a) V_k(s')]
        """
        values = {s: 0.0 for s in states}
        
        for _ in range(max_iterations):
            # Would update values here
            pass
        
        return values
    
    def policy_iteration(self, states: Set[State]) -> Dict[State, Alternative]:
        """
        Policy iteration algorithm
        
        1. Policy evaluation
        2. Policy improvement
        """
        policy = {}
        
        # Simplified
        return policy


__all__ = [
    'SequentialDecision',
    'DecisionTree',
    'DecisionNode',
    'ChanceNode',
    'BackwardInduction',
    'DynamicProgramming',
    'TreeNode',
    'NodeType',
]
