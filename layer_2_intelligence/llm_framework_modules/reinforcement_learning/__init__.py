"""
Reinforcement Learning & Decision Making Module
================================================

Interactive learning and decision optimization.

This module provides:
- Reinforcement learning algorithms
- Policy learning
- Value estimation
- Exploration strategies
- Multi-armed bandits
- Decision making under uncertainty
"""

from .core import (
    ReinforcementLearningModule,
    Environment,
    State,
    Action,
    Reward,
    Episode,
    Trajectory
)

from .policy import (
    Policy,
    PolicyType,
    DeterministicPolicy,
    StochasticPolicy,
    EpsilonGreedyPolicy,
    SoftmaxPolicy,
    PolicyGradient
)

from .value_estimation import (
    ValueEstimator,
    StateValue,
    ActionValue,
    QTable,
    QLearning,
    SARSA,
    TemporalDifference
)

from .exploration import (
    ExplorationStrategy,
    EpsilonGreedy,
    UCB,
    ThompsonSampling,
    BoltzmannExploration,
    NoiseInjection
)

from .bandit import (
    MultiArmedBandit,
    Bandit,
    Arm,
    BanditAlgorithm,
    EpsilonGreedyBandit,
    UCBBandit,
    ThompsonSamplingBandit
)

from .decision_making import (
    DecisionMaker,
    DecisionProblem,
    DecisionCriteria,
    ExpectedUtility,
    RiskAttitude,
    RLDecisionTree
)

__all__ = [
    # Core
    'ReinforcementLearningModule',
    'Environment',
    'State',
    'Action',
    'Reward',
    'Episode',
    'Trajectory',
    
    # Policy
    'Policy',
    'PolicyType',
    'DeterministicPolicy',
    'StochasticPolicy',
    'EpsilonGreedyPolicy',
    'SoftmaxPolicy',
    'PolicyGradient',
    
    # Value Estimation
    'ValueEstimator',
    'StateValue',
    'ActionValue',
    'QTable',
    'QLearning',
    'SARSA',
    'TemporalDifference',
    
    # Exploration
    'ExplorationStrategy',
    'EpsilonGreedy',
    'UCB',
    'ThompsonSampling',
    'BoltzmannExploration',
    'NoiseInjection',
    
    # Multi-Armed Bandit
    'MultiArmedBandit',
    'Bandit',
    'Arm',
    'BanditAlgorithm',
    'EpsilonGreedyBandit',
    'UCBBandit',
    'ThompsonSamplingBandit',
    
    # Decision Making
    'DecisionMaker',
    'DecisionProblem',
    'DecisionCriteria',
    'ExpectedUtility',
    'RiskAttitude',
    'RLDecisionTree'
]
