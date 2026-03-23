"""
Multi-Armed Bandit
==================

Bandit algorithms for decision making.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid
import random
import math


@dataclass
class Arm:
    """Bandit arm"""
    arm_id: str
    name: str
    
    # True reward distribution (unknown to agent)
    true_mean: float = 0.5
    true_variance: float = 0.1
    
    # Observed statistics
    n_pulls: int = 0
    observed_mean: float = 0.0
    observed_rewards: List[float] = field(default_factory=list)
    
    def pull(self) -> float:
        """Pull arm and get reward"""
        # Sample from true distribution
        reward = random.gauss(self.true_mean, math.sqrt(self.true_variance))
        
        # Update statistics
        self.n_pulls += 1
        self.observed_rewards.append(reward)
        
        # Update mean (running average)
        self.observed_mean = (
            (self.observed_mean * (self.n_pulls - 1) + reward) / self.n_pulls
        )
        
        return reward


class BanditAlgorithm:
    """Base bandit algorithm"""
    
    def __init__(self, name: str):
        self.name = name
        
        # Statistics
        self.stats = {
            'total_pulls': 0,
            'total_reward': 0.0,
            'avg_reward': 0.0,
            'regret': 0.0
        }
    
    def select_arm(self, arms: List[Arm]) -> Arm:
        """Select arm to pull"""
        # Placeholder - implemented by subclasses
        return arms[0] if arms else None
    
    def update(self, arm: Arm, reward: float):
        """Update algorithm after pull"""
        # Update statistics
        self.stats['total_pulls'] += 1
        self.stats['total_reward'] += reward
        self.stats['avg_reward'] = self.stats['total_reward'] / self.stats['total_pulls']
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class EpsilonGreedyBandit(BanditAlgorithm):
    """Epsilon-greedy bandit algorithm"""
    
    def __init__(self, epsilon: float = 0.1):
        super().__init__(name="epsilon_greedy")
        
        self.epsilon = epsilon
        
        # Track explorations
        self.n_explorations = 0
    
    def select_arm(self, arms: List[Arm]) -> Arm:
        """Select arm using epsilon-greedy"""
        if not arms:
            raise ValueError("No arms provided")
        
        if random.random() < self.epsilon:
            # Explore: random arm
            arm = random.choice(arms)
            self.n_explorations += 1
        else:
            # Exploit: best observed arm
            arm = max(arms, key=lambda a: a.observed_mean)
        
        return arm
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        stats = super().get_statistics()
        stats['n_explorations'] = self.n_explorations
        stats['exploration_rate'] = (
            self.n_explorations / self.stats['total_pulls']
            if self.stats['total_pulls'] > 0 else 0.0
        )
        
        return stats


class UCBBandit(BanditAlgorithm):
    """Upper Confidence Bound bandit"""
    
    def __init__(self, c: float = 2.0):
        super().__init__(name="ucb")
        
        self.c = c  # Exploration parameter
    
    def compute_ucb(self, arm: Arm, total_pulls: int) -> float:
        """Compute UCB value for arm"""
        if arm.n_pulls == 0:
            return float('inf')  # Unvisited arms have infinite value
        
        # UCB formula
        exploration_bonus = self.c * math.sqrt(
            math.log(total_pulls) / arm.n_pulls
        )
        
        return arm.observed_mean + exploration_bonus
    
    def select_arm(self, arms: List[Arm]) -> Arm:
        """Select arm with highest UCB"""
        if not arms:
            raise ValueError("No arms provided")
        
        # Compute UCB for each arm
        total_pulls = self.stats['total_pulls']
        
        if total_pulls == 0:
            # Pull each arm once first
            unvisited = [a for a in arms if a.n_pulls == 0]
            return unvisited[0] if unvisited else arms[0]
        
        ucb_values = {arm: self.compute_ucb(arm, total_pulls) for arm in arms}
        
        # Select arm with highest UCB
        return max(ucb_values, key=ucb_values.get)


class ThompsonSamplingBandit(BanditAlgorithm):
    """Thompson Sampling bandit"""
    
    def __init__(self):
        super().__init__(name="thompson_sampling")
        
        # Beta distribution parameters for each arm
        self.alpha: Dict[str, float] = {}  # Successes
        self.beta: Dict[str, float] = {}  # Failures
    
    def select_arm(self, arms: List[Arm]) -> Arm:
        """Select arm using Thompson Sampling"""
        if not arms:
            raise ValueError("No arms provided")
        
        # Sample from Beta distribution for each arm
        samples = {}
        
        for arm in arms:
            alpha = self.alpha.get(arm.arm_id, 1.0)
            beta = self.beta.get(arm.arm_id, 1.0)
            
            # Sample from Beta(alpha, beta)
            sample = self._beta_sample(alpha, beta)
            samples[arm] = sample
        
        # Select arm with highest sample
        return max(samples, key=samples.get)
    
    def _beta_sample(self, alpha: float, beta: float) -> float:
        """Sample from Beta distribution"""
        # Placeholder - would use numpy.random.beta
        # For now, return mean with noise
        mean = alpha / (alpha + beta)
        noise = random.gauss(0, 0.1)
        return mean + noise
    
    def update(self, arm: Arm, reward: float):
        """Update posterior distribution"""
        super().update(arm, reward)
        
        # Update Beta parameters (assuming binary rewards)
        if reward > 0.5:
            # Success
            self.alpha[arm.arm_id] = self.alpha.get(arm.arm_id, 1.0) + 1
        else:
            # Failure
            self.beta[arm.arm_id] = self.beta.get(arm.arm_id, 1.0) + 1


class Bandit:
    """
    Single multi-armed bandit
    
    Collection of arms with reward distributions
    """
    
    def __init__(self, name: str):
        self.bandit_id = f"bandit_{uuid.uuid4().hex[:8]}"
        self.name = name
        
        # Arms
        self.arms: Dict[str, Arm] = {}
        
        # Best arm (for regret calculation)
        self.best_arm_mean: float = 0.0
        
        # Statistics
        self.stats = {
            'total_pulls': 0,
            'total_reward': 0.0,
            'cumulative_regret': 0.0
        }
    
    def add_arm(self, arm: Arm):
        """Add arm to bandit"""
        self.arms[arm.arm_id] = arm
        
        # Update best arm
        self.best_arm_mean = max(
            self.best_arm_mean,
            arm.true_mean
        )
    
    def pull_arm(self, arm_id: str) -> float:
        """Pull specific arm"""
        arm = self.arms.get(arm_id)
        
        if not arm:
            raise ValueError(f"Arm {arm_id} not found")
        
        # Pull arm
        reward = arm.pull()
        
        # Update statistics
        self.stats['total_pulls'] += 1
        self.stats['total_reward'] += reward
        
        # Update regret
        regret = self.best_arm_mean - arm.true_mean
        self.stats['cumulative_regret'] += regret
        
        return reward
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get bandit statistics"""
        stats = self.stats.copy()
        stats['n_arms'] = len(self.arms)
        stats['avg_reward'] = (
            self.stats['total_reward'] / self.stats['total_pulls']
            if self.stats['total_pulls'] > 0 else 0.0
        )
        
        return stats


class MultiArmedBandit:
    """
    Multi-armed bandit problem
    
    Test and compare bandit algorithms
    """
    
    def __init__(self):
        # Bandits
        self.bandits: Dict[str, Bandit] = {}
        
        # Algorithms
        self.algorithms: Dict[str, BanditAlgorithm] = {}
        
        # Results
        self.results: Dict[str, Dict[str, Any]] = {}
    
    def add_bandit(self, bandit: Bandit) -> str:
        """Add bandit"""
        self.bandits[bandit.bandit_id] = bandit
        
        return bandit.bandit_id
    
    def add_algorithm(self, algorithm: BanditAlgorithm) -> str:
        """Add algorithm"""
        self.algorithms[algorithm.name] = algorithm
        
        return algorithm.name
    
    def run_experiment(
        self,
        bandit_id: str,
        algorithm_name: str,
        n_rounds: int = 1000
    ) -> Dict[str, Any]:
        """Run bandit experiment"""
        bandit = self.bandits.get(bandit_id)
        algorithm = self.algorithms.get(algorithm_name)
        
        if not bandit or not algorithm:
            raise ValueError("Bandit or algorithm not found")
        
        arms = list(bandit.arms.values())
        
        # Run rounds
        for round_num in range(n_rounds):
            # Select arm
            arm = algorithm.select_arm(arms)
            
            # Pull arm
            reward = bandit.pull_arm(arm.arm_id)
            
            # Update algorithm
            algorithm.update(arm, reward)
        
        # Store results
        result_key = f"{bandit_id}_{algorithm_name}"
        self.results[result_key] = {
            'bandit_id': bandit_id,
            'algorithm': algorithm_name,
            'n_rounds': n_rounds,
            'bandit_stats': bandit.get_statistics(),
            'algorithm_stats': algorithm.get_statistics()
        }
        
        return self.results[result_key]
    
    def compare_algorithms(
        self,
        bandit_id: str,
        n_rounds: int = 1000
    ) -> List[Dict[str, Any]]:
        """Compare all algorithms on bandit"""
        results = []
        
        for algorithm_name in self.algorithms.keys():
            result = self.run_experiment(bandit_id, algorithm_name, n_rounds)
            results.append(result)
        
        # Sort by average reward
        results.sort(
            key=lambda r: r['algorithm_stats']['avg_reward'],
            reverse=True
        )
        
        return results
    
    def get_best_algorithm(
        self,
        bandit_id: str
    ) -> Optional[str]:
        """Get best performing algorithm"""
        # Find results for this bandit
        bandit_results = [
            r for r in self.results.values()
            if r['bandit_id'] == bandit_id
        ]
        
        if not bandit_results:
            return None
        
        # Find best by average reward
        best = max(
            bandit_results,
            key=lambda r: r['algorithm_stats']['avg_reward']
        )
        
        return best['algorithm']
