"""
Bayesian Inference Module
==========================

Provides comprehensive Bayesian statistical inference.

This module implements:
- Prior and posterior distributions
- Conjugate priors
- Bayesian updating
- MCMC methods
- Variational inference
- Bayesian model selection
"""

from .core import (
    BayesianInferenceModule,
    PriorDistribution,
    PosteriorDistribution,
    Likelihood,
    BayesianUpdate,
    Evidence,
    PredictivePosterior,
)

from .conjugate_priors import (
    ConjugatePrior,
    BetaBinomialConjugate,
    GammaPoisson,
    NormalNormalConjugate,
    DirichletMultinomial,
    InverseGammaNormal,
    ConjugacyTable,
)

from .mcmc import (
    MarkovChainMonteCarlo,
    MetropolisHastings,
    GibbsSampling,
    HamiltonianMonteCarlo,
    Convergence,
    EffectiveSampleSize,
)

from .variational_inference import (
    VariationalInference,
    MeanFieldApproximation,
    EvidenceLowerBound,
    KLDivergence,
    CoordinateAscentVI,
    StochasticVI,
)

from .model_selection import (
    BayesianModelSelection,
    BayesFactor,
    ModelEvidence,
    DevianeeInformationCriterion,
    WatanabeAIC,
    PosteriorPredictiveCheck,
)

from .hierarchical import (
    HierarchicalModel,
    Hyperparameter,
    Hyperprior,
    PartialPooling,
    ShrinkageEstimator,
    EmpiricalBayes,
)

__all__ = [
    # Core
    'BayesianInferenceModule',
    'PriorDistribution',
    'PosteriorDistribution',
    'Likelihood',
    'BayesianUpdate',
    'Evidence',
    'PredictivePosterior',
    
    # Conjugate Priors
    'ConjugatePrior',
    'BetaBinomialConjugate',
    'GammaPoisson',
    'NormalNormalConjugate',
    'DirichletMultinomial',
    'InverseGammaNormal',
    'ConjugacyTable',
    
    # MCMC
    'MarkovChainMonteCarlo',
    'MetropolisHastings',
    'GibbsSampling',
    'HamiltonianMonteCarlo',
    'Convergence',
    'EffectiveSampleSize',
    
    # Variational Inference
    'VariationalInference',
    'MeanFieldApproximation',
    'EvidenceLowerBound',
    'KLDivergence',
    'CoordinateAscentVI',
    'StochasticVI',
    
    # Model Selection
    'BayesianModelSelection',
    'BayesFactor',
    'ModelEvidence',
    'DevianeeInformationCriterion',
    'WatanabeAIC',
    'PosteriorPredictiveCheck',
    
    # Hierarchical
    'HierarchicalModel',
    'Hyperparameter',
    'Hyperprior',
    'PartialPooling',
    'ShrinkageEstimator',
    'EmpiricalBayes',
]
