"""
Decision Theory Module
=====================

Decision-making under uncertainty, utility theory, and rational choice.
"""

from .core import (
    DecisionTheoryModule,
    Decision,
    DecisionMaker,
    Outcome,
    Alternative,
    State,
    Consequence,
)

from .normative import (
    RationalChoice,
    UtilityFunction,
    PreferenceRelation,
    ExpectedUtility,
    VonNeumannMorgensternUtility,
    UtilityMaximization,
)

from .uncertainty import (
    DecisionUnderUncertainty,
    DecisionUnderRisk,
    ProbabilityDistribution,
    ExpectedValue,
    Lottery,
    RiskAttitude,
)

from .sequential import (
    SequentialDecision,
    DecisionTree,
    DecisionNode,
    ChanceNode,
    BackwardInduction,
    DynamicProgramming,
)

from .bayesian import (
    BayesianDecision,
    PriorBelief,
    PosteriorBelief,
    ValueOfInformation,
    BayesianUpdating,
    InformationAcquisition,
)

from .multi_criteria import (
    MultiCriteriaDecision,
    Criterion,
    WeightedSum,
    ParetoOptimality,
    DominanceRelation,
    TradeoffAnalysis,
)

__all__ = [
    # Core
    'DecisionTheoryModule',
    'Decision',
    'DecisionMaker',
    'Outcome',
    'Alternative',
    'State',
    'Consequence',
    # Normative
    'RationalChoice',
    'UtilityFunction',
    'PreferenceRelation',
    'ExpectedUtility',
    'VonNeumannMorgensternUtility',
    'UtilityMaximization',
    # Uncertainty
    'DecisionUnderUncertainty',
    'DecisionUnderRisk',
    'ProbabilityDistribution',
    'ExpectedValue',
    'Lottery',
    'RiskAttitude',
    # Sequential
    'SequentialDecision',
    'DecisionTree',
    'DecisionNode',
    'ChanceNode',
    'BackwardInduction',
    'DynamicProgramming',
    # Bayesian
    'BayesianDecision',
    'PriorBelief',
    'PosteriorBelief',
    'ValueOfInformation',
    'BayesianUpdating',
    'InformationAcquisition',
    # Multi-criteria
    'MultiCriteriaDecision',
    'Criterion',
    'WeightedSum',
    'ParetoOptimality',
    'DominanceRelation',
    'TradeoffAnalysis',
]
