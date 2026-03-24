"""
Policy Learning
===============

Learn policies for decision making.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import uuid


class PolicyType(Enum):
    """Types of policies"""
    DETERMINISTIC = "deterministic"  # Deterministic mapping
    STOCHASTIC = "stochastic"  # Probabilistic
    EPSILON_GREEDY = "epsilon_greedy"  # Epsilon-greedy
    SOFTMAX = "softmax"  # Softmax/Boltzmann
    GREEDY = "greedy"  # Greedy


@dataclass
class Policy:
    """
    Policy for action selection
    
    Maps states to actions
    """
    policy_id: str
    policy_type: PolicyType
    
    # Policy parameters
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Action probabilities
    action_probs: Dict[str, Dict[str, float]] = field(default_factory=dict)  # state -> {action -> prob}
    
    # Statistics
    n_selections: int = 0
    
    def select_action(self, state: Any) -> Any:
        """Select action given state"""
        # Placeholder - implemented by subclasses
        return None
    
    def update(self, state: Any, action: Any, reward: float):
        """Update policy based on experience"""
        # Placeholder - implemented by subclasses
        pass


class DeterministicPolicy(Policy):
    """Deterministic policy"""
    
    def __init__(self):
        super().__init__(
            policy_id=f"det_policy_{uuid.uuid4().hex[:8]}",
            policy_type=PolicyType.DETERMINISTIC
        )
        
        # State -> action mapping
        self.state_action_map: Dict[str, str] = {}
    
    def set_action(self, state_id: str, action_id: str):
        """Set action for state"""
        self.state_action_map[state_id] = action_id
    
    def select_action(self, state: Any) -> Any:
        """Select deterministic action"""
        state_id = getattr(state, 'state_id', str(state))
        
        action_id = self.state_action_map.get(state_id)
        
        self.n_selections += 1
        
        return action_id


class StochasticPolicy(Policy):
    """Stochastic policy"""
    
    def __init__(self):
        super().__init__(
            policy_id=f"stoch_policy_{uuid.uuid4().hex[:8]}",
            policy_type=PolicyType.STOCHASTIC
        )
    
    def set_probabilities(
        self,
        state_id: str,
        action_probs: Dict[str, float]
    ):
        """Set action probabilities for state"""
        # Normalize
        total = sum(action_probs.values())
        if total > 0:
            normalized = {a: p / total for a, p in action_probs.items()}
            self.action_probs[state_id] = normalized
    
    def select_action(self, state: Any) -> Any:
        """Sample action from distribution"""
        state_id = getattr(state, 'state_id', str(state))
        
        probs = self.action_probs.get(state_id, {})
        
        if not probs:
            return None
        
        # Sample from distribution
        import random
        rand = random.random()
        cumulative = 0.0
        
        for action_id, prob in probs.items():
            cumulative += prob
            if rand <= cumulative:
                self.n_selections += 1
                return action_id
        
        # Fallback
        return list(probs.keys())[0]


class EpsilonGreedyPolicy(Policy):
    """Epsilon-greedy policy"""
    
    def __init__(self, epsilon: float = 0.1):
        super().__init__(
            policy_id=f"eps_policy_{uuid.uuid4().hex[:8]}",
            policy_type=PolicyType.EPSILON_GREEDY
        )
        
        self.epsilon = epsilon
        self.parameters['epsilon'] = epsilon
        
        # Q-values (state, action) -> value
        self.q_values: Dict[Tuple[str, str], float] = {}
    
    def set_q_value(self, state_id: str, action_id: str, value: float):
        """Set Q-value"""
        self.q_values[(state_id, action_id)] = value
    
    def get_best_action(self, state_id: str, actions: List[str]) -> str:
        """Get action with highest Q-value"""
        best_action = actions[0] if actions else None
        best_value = float('-inf')
        
        for action_id in actions:
            value = self.q_values.get((state_id, action_id), 0.0)
            
            if value > best_value:
                best_value = value
                best_action = action_id
        
        return best_action
    
    def select_action(self, state: Any, actions: Optional[List[str]] = None) -> Any:
        """Select action with epsilon-greedy"""
        if actions is None:
            actions = []
        
        state_id = getattr(state, 'state_id', str(state))
        
        import random
        
        if random.random() < self.epsilon:
            # Explore: random action
            action = random.choice(actions) if actions else None
        else:
            # Exploit: best action
            action = self.get_best_action(state_id, actions)
        
        self.n_selections += 1
        
        return action


class SoftmaxPolicy(Policy):
    """Softmax/Boltzmann policy"""
    
    def __init__(self, temperature: float = 1.0):
        super().__init__(
            policy_id=f"softmax_policy_{uuid.uuid4().hex[:8]}",
            policy_type=PolicyType.SOFTMAX
        )
        
        self.temperature = temperature
        self.parameters['temperature'] = temperature
        
        # Q-values
        self.q_values: Dict[Tuple[str, str], float] = {}
    
    def set_q_value(self, state_id: str, action_id: str, value: float):
        """Set Q-value"""
        self.q_values[(state_id, action_id)] = value
    
    def compute_probabilities(
        self,
        state_id: str,
        actions: List[str]
    ) -> Dict[str, float]:
        """Compute softmax probabilities"""
        import math
        
        # Get Q-values
        q_vals = [self.q_values.get((state_id, a), 0.0) for a in actions]
        
        # Compute softmax
        exp_vals = [math.exp(q / self.temperature) for q in q_vals]
        total = sum(exp_vals)
        
        probs = {}
        for action, exp_val in zip(actions, exp_vals):
            probs[action] = exp_val / total if total > 0 else 1.0 / len(actions)
        
        return probs
    
    def select_action(self, state: Any, actions: Optional[List[str]] = None) -> Any:
        """Select action using softmax"""
        if actions is None:
            actions = []
        
        state_id = getattr(state, 'state_id', str(state))
        
        # Compute probabilities
        probs = self.compute_probabilities(state_id, actions)
        
        # Sample
        import random
        rand = random.random()
        cumulative = 0.0
        
        for action_id, prob in probs.items():
            cumulative += prob
            if rand <= cumulative:
                self.n_selections += 1
                return action_id
        
        # Fallback
        return actions[0] if actions else None


class PolicyGradient:
    """
    Policy gradient learning
    
    Learn policy parameters via gradient ascent
    """
    
    def __init__(self, learning_rate: float = 0.01):
        self.learning_rate = learning_rate
        
        # Policy parameters (placeholder)
        self.theta: Dict[str, float] = {}
        
        # Statistics
        self.stats = {
            'total_updates': 0,
            'avg_gradient_norm': 0.0
        }
    
    def compute_gradient(
        self,
        trajectory: Any
    ) -> Dict[str, float]:
        """
        Compute policy gradient from trajectory
        
        Placeholder - would compute actual gradients
        """
        gradient = {}
        
        # Placeholder gradient computation
        for key in self.theta.keys():
            gradient[key] = 0.0
        
        return gradient
    
    def update(self, trajectory: Any):
        """Update policy parameters"""
        # Compute gradient
        gradient = self.compute_gradient(trajectory)
        
        # Gradient ascent
        for key, grad in gradient.items():
            self.theta[key] = self.theta.get(key, 0.0) + self.learning_rate * grad
        
        # Update statistics
        self.stats['total_updates'] += 1
        
        # Compute gradient norm
        grad_norm = sum(g ** 2 for g in gradient.values()) ** 0.5
        
        n = self.stats['total_updates']
        prev_avg = self.stats['avg_gradient_norm']
        self.stats['avg_gradient_norm'] = (prev_avg * (n - 1) + grad_norm) / n
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
