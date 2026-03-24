"""
Online Learning
===============

Sequential learning and regret minimization.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
import uuid


@dataclass
class OnlineLearning:
    """
    Online learning
    
    Sequential decision making
    """
    
    online_id: str
    
    # Number of rounds
    T: int = 0
    
    def __post_init__(self):
        if not self.online_id:
            self.online_id = f"online_{uuid.uuid4().hex[:8]}"
    
    def protocol(self) -> str:
        """
        Online learning protocol
        
        For t=1..T:
          1. Learner predicts ŷₜ
          2. Environment reveals yₜ
          3. Learner suffers loss ℓ(ŷₜ, yₜ)
        """
        return "Online: predict, reveal, suffer loss, repeat"


@dataclass
class RegretMinimization:
    """
    Regret minimization
    
    Regret = cumulative loss - best fixed strategy in hindsight
    """
    
    regret_id: str
    
    # Cumulative regret
    regret: float = 0.0
    
    def __post_init__(self):
        if not self.regret_id:
            self.regret_id = f"regret_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Regret definition
        
        R_T = Σₜ ℓ(ŷₜ, yₜ) - min_h Σₜ ℓ(h(xₜ), yₜ)
        """
        return "Regret: learner loss - best fixed predictor"
    
    def no_regret(self, T: int) -> str:
        """
        No-regret learning
        
        R_T / T → 0 as T → ∞
        """
        return "No-regret: average regret → 0"
    
    def sublinear_regret(self) -> str:
        """
        Sublinear regret
        
        R_T = o(T)
        """
        return "Sublinear: R_T = O(√T) or O(log T)"


@dataclass
class ExpertAlgorithm:
    """
    Expert algorithms
    
    Learning with expert advice
    """
    
    expert_id: str
    
    # Number of experts
    N: int = 0
    
    # Expert weights
    weights: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.expert_id:
            self.expert_id = f"expert_{uuid.uuid4().hex[:8]}"
        if not self.weights and self.N > 0:
            self.weights = [1.0] * self.N
    
    def weighted_majority(self, learning_rate: float = 0.5) -> str:
        """
        Weighted majority algorithm
        
        wₜ₊₁(i) = wₜ(i) · β^(loss_t(i))
        where β = (1 - η)
        """
        return f"WM: downweight experts by β={1-learning_rate}"
    
    def hedge(self, eta: float = 0.1) -> str:
        """
        Hedge algorithm (exponential weights)
        
        wₜ₊₁(i) = wₜ(i) · exp(-η · lossₜ(i))
        """
        return f"Hedge: exp weights with η={eta}"
    
    def regret_bound(self, T: int, eta: float) -> float:
        """
        Regret bound for Hedge
        
        R_T ≤ (ln N)/η + ηT/2
        """
        import math
        if self.N <= 0:
            return 0.0
        return (math.log(self.N) / eta) + (eta * T / 2)
    
    def optimal_learning_rate(self, T: int) -> float:
        """
        Optimal learning rate
        
        η* = √(2 ln N / T)
        """
        import math
        if T <= 0 or self.N <= 0:
            return 0.0
        return math.sqrt(2 * math.log(self.N) / T)


@dataclass
class MultiArmedBandit:
    """
    Multi-armed bandit
    
    Online learning with partial feedback
    """
    
    bandit_id: str
    
    # Number of arms
    K: int = 0
    
    # Arm rewards (unknown to learner)
    rewards: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.bandit_id:
            self.bandit_id = f"bandit_{uuid.uuid4().hex[:8]}"
    
    def problem(self) -> str:
        """
        Multi-armed bandit problem
        
        Choose arm → observe reward (only for chosen arm)
        """
        return "Bandit: partial feedback (only chosen arm)"
    
    def regret_definition(self) -> str:
        """
        Bandit regret
        
        R_T = T·μ* - Σₜ rₜ
        where μ* = max arm mean
        """
        return "Regret: T·best_mean - total_reward"


@dataclass
class ExplorationExploitation:
    """
    Exploration-exploitation tradeoff
    
    Balance trying new arms vs exploiting best known
    """
    
    ee_id: str
    
    def __post_init__(self):
        if not self.ee_id:
            self.ee_id = f"exp_exp_{uuid.uuid4().hex[:8]}"
    
    def epsilon_greedy(self, epsilon: float = 0.1) -> str:
        """
        ε-greedy algorithm
        
        With prob ε: explore random arm
        With prob 1-ε: exploit best arm
        """
        return f"ε-greedy: explore w/ prob {epsilon}"
    
    def tradeoff(self) -> str:
        """
        The tradeoff
        
        Explore: learn about arms
        Exploit: maximize immediate reward
        """
        return "Explore to learn, exploit to earn"


@dataclass
class UpperConfidenceBound:
    """
    Upper Confidence Bound (UCB)
    
    Optimism in face of uncertainty
    """
    
    ucb_id: str
    
    def __post_init__(self):
        if not self.ucb_id:
            self.ucb_id = f"UCB_{uuid.uuid4().hex[:8]}"
    
    def ucb1_algorithm(self) -> str:
        """
        UCB1 algorithm
        
        Choose arm with max: μ̂ᵢ + √(2 ln t / nᵢ)
        where μ̂ᵢ = empirical mean, nᵢ = times played
        """
        return "UCB1: mean + confidence bonus"
    
    def regret_bound(self, T: int, K: int) -> str:
        """
        UCB regret bound
        
        R_T = O(√(KT ln T))
        """
        return f"UCB regret: O(√(KT ln T))"
    
    def optimism_principle(self) -> str:
        """
        Optimism principle
        
        Act as if environment is as nice as plausibly possible
        """
        return "Optimism: assume best plausible scenario"


__all__ = [
    'OnlineLearning',
    'RegretMinimization',
    'ExpertAlgorithm',
    'MultiArmedBandit',
    'ExplorationExploitation',
    'UpperConfidenceBound',
]
