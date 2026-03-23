"""
Probability Theory Module
==========================

Provides comprehensive probability theory foundations.

This module implements:
- Probability spaces and axioms
- Random variables and distributions
- Expectation and variance
- Independence and conditioning
- Limit theorems (LLN, CLT)
- Convergence modes
"""

from .core import (
    ProbabilityTheoryModule,
    ProbabilitySpace,
    SampleSpace,
    Event,
    ProbabilityMeasure,
    KolmogorovAxioms,
    ConditionalProbability,
)

from .random_variables import (
    RandomVariable,
    DiscreteRandomVariable,
    ContinuousRandomVariable,
    Distribution,
    CumulativeDistributionFunction,
    ProbabilityDensityFunction,
)

from .distributions import (
    BernoulliDistribution,
    BinomialDistribution,
    PoissonDistribution,
    UniformDistribution,
    NormalDistribution,
    ExponentialDistribution,
)

from .expectation import (
    Expectation,
    Variance,
    Covariance,
    Correlation,
    MomentGeneratingFunction,
    CharacteristicFunction,
)

from .independence import (
    Independence,
    ConditionalExpectation,
    LawOfTotalProbability,
    BayesTheorem,
    ConditionalIndependence,
    MarkovProperty,
)

from .limit_theorems import (
    Convergence,
    ConvergenceInProbability,
    AlmostSureConvergence,
    ConvergenceInDistribution,
    LawOfLargeNumbers,
    CentralLimitTheorem,
)

__all__ = [
    # Core
    'ProbabilityTheoryModule',
    'ProbabilitySpace',
    'SampleSpace',
    'Event',
    'ProbabilityMeasure',
    'KolmogorovAxioms',
    'ConditionalProbability',
    
    # Random Variables
    'RandomVariable',
    'DiscreteRandomVariable',
    'ContinuousRandomVariable',
    'Distribution',
    'CumulativeDistributionFunction',
    'ProbabilityDensityFunction',
    
    # Distributions
    'BernoulliDistribution',
    'BinomialDistribution',
    'PoissonDistribution',
    'UniformDistribution',
    'NormalDistribution',
    'ExponentialDistribution',
    
    # Expectation
    'Expectation',
    'Variance',
    'Covariance',
    'Correlation',
    'MomentGeneratingFunction',
    'CharacteristicFunction',
    
    # Independence
    'Independence',
    'ConditionalExpectation',
    'LawOfTotalProbability',
    'BayesTheorem',
    'ConditionalIndependence',
    'MarkovProperty',
    
    # Limit Theorems
    'Convergence',
    'ConvergenceInProbability',
    'AlmostSureConvergence',
    'ConvergenceInDistribution',
    'LawOfLargeNumbers',
    'CentralLimitTheorem',
]
