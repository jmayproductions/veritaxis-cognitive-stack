"""
Exploration Strategies
======================

Strategies for exploration vs exploitation.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid
import random
import math


class ExplorationStrategy(Enum):
    """Exploration strategies"""
    EPSILON_GREEDY = "epsilon_greedy"
    UCB = "ucb"  # Upper Confidence Bound
    THOMPSON = "thompson"  # Thompson Sampling
    BOLTZMANN = "boltzmann"
    NOISE = "noise"  # Action noise


class EpsilonGreedy:
    """
    Epsilon-greedy exploration
    
    Explore with probability epsilon
    """
    
    def __init__(self, epsilon: float = 0.1, decay: float = 0.995):
        self.epsilon = epsilon
        self.initial_epsilon = epsilon
        self.decay = decay
        self.min_epsilon = 0.01
        
        # Statistics
        self.stats = {
            'total_selections': 0,
            'n_explorations': 0,
            'exploration_rate': 0.0
        }
    
    def should_explore(self) -> bool:
        """Decide whether to explore"""
        return random.random() < self.epsilon
    
    def select_action(
        self,
        greedy_action: Any,
        alternative_actions: List[Any]
    ) -> Any:
        """Select action"""
        if self.should_explore() and alternative_actions:
            # Explore
            action = random.choice(alternative_actions)
            self.stats['n_explorations'] += 1
        else:
            # Exploit
            action = greedy_action
        
        # Update statistics
        self.stats['total_selections'] += 1
        self.stats['exploration_rate'] = (
            self.stats['n_explorations'] / self.stats['total_selections']
        )
        
        return action
    
    def decay_epsilon(self):
        """Decay exploration rate"""
        self.epsilon = max(self.min_epsilon, self.epsilon * self.decay)
    
    def reset(self):
        """Reset epsilon"""
        self.epsilon = self.initial_epsilon
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return {**self.stats, 'current_epsilon': self.epsilon}


class UCB:
    """
    Upper Confidence Bound
    
    Select actions based on optimism
    """
    
    def __init__(self, c: float = 2.0):
        self.c = c  # Exploration parameter
        
        # Action statistics
        self.action_counts: Dict[str, int] = {}
        self.action_values: Dict[str, float] = {}
        self.total_count: int = 0
        
        # Statistics
        self.stats = {
            'total_selections': 0
        }
    
    def compute_ucb(self, action_id: str) -> float:
        """Compute UCB value"""
        if action_id not in self.action_counts or self.action_counts[action_id] == 0:
            return float('inf')  # Unvisited actions have infinite value
        
        n_action = self.action_counts[action_id]
        value = self.action_values.get(action_id, 0.0)
        
        # UCB formula
        exploration_bonus = self.c * math.sqrt(math.log(self.total_count) / n_action)
        
        return value + exploration_bonus
    
    def select_action(self, actions: List[str]) -> str:
        """Select action with highest UCB"""
        if not actions:
            raise ValueError("No actions provided")
        
        # Compute UCB for each action
        ucb_values = {a: self.compute_ucb(a) for a in actions}
        
        # Select action with highest UCB
        best_action = max(ucb_values, key=ucb_values.get)
        
        self.stats['total_selections'] += 1
        self.total_count += 1
        
        return best_action
    
    def update(self, action_id: str, reward: float):
        """Update action statistics"""
        # Update count
        self.action_counts[action_id] = self.action_counts.get(action_id, 0) + 1
        
        # Update value (running average)
        n = self.action_counts[action_id]
        old_value = self.action_values.get(action_id, 0.0)
        
        self.action_values[action_id] = old_value + (reward - old_value) / n
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return {
            **self.stats,
            'total_count': self.total_count,
            'n_actions': len(self.action_counts)
        }


class ThompsonSampling:
    """
    Thompson Sampling
    
    Bayesian exploration strategy
    """
    
    def __init__(self):
        # Beta distribution parameters for each action
        self.alpha: Dict[str, float] = {}  # Successes
        self.beta: Dict[str, float] = {}  # Failures
        
        # Statistics
        self.stats = {
            'total_selections': 0
        }
    
    def sample_action(self, actions: List[str]) -> str:
        """Sample action from posterior"""
        if not actions:
            raise ValueError("No actions provided")
        
        # Sample from Beta distribution for each action
        samples = {}
        
        for action_id in actions:
            alpha = self.alpha.get(action_id, 1.0)
            beta_param = self.beta.get(action_id, 1.0)
            
            # Sample from Beta(alpha, beta)
            sample = self._beta_sample(alpha, beta_param)
            samples[action_id] = sample
        
        # Select action with highest sample
        best_action = max(samples, key=samples.get)
        
        self.stats['total_selections'] += 1
        
        return best_action
    
    def _beta_sample(self, alpha: float, beta: float) -> float:
        """Sample from Beta distribution"""
        # Simple placeholder - would use numpy.random.beta
        # For now, return mean
        return alpha / (alpha + beta) + random.gauss(0, 0.1)
    
    def update(self, action_id: str, reward: float):
        """Update posterior distribution"""
        # Assuming binary rewards (0 or 1)
        if reward > 0.5:
            # Success
            self.alpha[action_id] = self.alpha.get(action_id, 1.0) + 1
        else:
            # Failure
            self.beta[action_id] = self.beta.get(action_id, 1.0) + 1
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return {
            **self.stats,
            'n_actions': len(self.alpha)
        }


class BoltzmannExploration:
    """
    Boltzmann/softmax exploration
    
    Sample actions based on temperature
    """
    
    def __init__(self, temperature: float = 1.0, decay: float = 0.995):
        self.temperature = temperature
        self.initial_temperature = temperature
        self.decay = decay
        self.min_temperature = 0.01
        
        # Action values
        self.action_values: Dict[str, float] = {}
        
        # Statistics
        self.stats = {
            'total_selections': 0
        }
    
    def compute_probabilities(self, actions: List[str]) -> Dict[str, float]:
        """Compute softmax probabilities"""
        if not actions:
            return {}
        
        # Get values
        values = [self.action_values.get(a, 0.0) for a in actions]
        
        # Compute softmax
        exp_values = [math.exp(v / self.temperature) for v in values]
        total = sum(exp_values)
        
        probs = {}
        for action, exp_val in zip(actions, exp_values):
            probs[action] = exp_val / total if total > 0 else 1.0 / len(actions)
        
        return probs
    
    def select_action(self, actions: List[str]) -> str:
        """Sample action from softmax distribution"""
        if not actions:
            raise ValueError("No actions provided")
        
        # Compute probabilities
        probs = self.compute_probabilities(actions)
        
        # Sample
        rand = random.random()
        cumulative = 0.0
        
        for action_id, prob in probs.items():
            cumulative += prob
            if rand <= cumulative:
                self.stats['total_selections'] += 1
                return action_id
        
        # Fallback
        return actions[0]
    
    def update(self, action_id: str, value: float):
        """Update action value"""
        self.action_values[action_id] = value
    
    def decay_temperature(self):
        """Decay temperature"""
        self.temperature = max(self.min_temperature, self.temperature * self.decay)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return {
            **self.stats,
            'current_temperature': self.temperature
        }


class NoiseInjection:
    """
    Action noise for exploration
    
    Add noise to actions
    """
    
    def __init__(self, noise_scale: float = 0.1, decay: float = 0.995):
        self.noise_scale = noise_scale
        self.initial_noise_scale = noise_scale
        self.decay = decay
        self.min_noise_scale = 0.01
        
        # Statistics
        self.stats = {
            'total_injections': 0,
            'avg_noise': 0.0
        }
    
    def add_noise(self, action_value: float) -> float:
        """Add Gaussian noise to action"""
        noise = random.gauss(0, self.noise_scale)
        noisy_value = action_value + noise
        
        # Update statistics
        self.stats['total_injections'] += 1
        
        n = self.stats['total_injections']
        prev_avg = self.stats['avg_noise']
        self.stats['avg_noise'] = (prev_avg * (n - 1) + abs(noise)) / n
        
        return noisy_value
    
    def decay_noise(self):
        """Decay noise scale"""
        self.noise_scale = max(self.min_noise_scale, self.noise_scale * self.decay)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return {
            **self.stats,
            'current_noise_scale': self.noise_scale
        }
