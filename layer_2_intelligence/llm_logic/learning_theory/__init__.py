"""
Learning Theory Module
======================

Computational learning theory, PAC learning, and generalization.
"""

from .core import (
    LearningTheoryModule,
    LearningAlgorithm,
    Hypothesis,
    HypothesisClass,
    TrainingData,
    LearningTask,
    Generalization,
)

from .pac_learning import (
    PACLearning,
    PACLearnability,
    SampleComplexity,
    VCDimension,
    RademachersComplexity,
    GrowthFunction,
)

from .generalization import (
    GeneralizationBound,
    TrainingError,
    TestError,
    GeneralizationGap,
    Overfitting,
    Underfitting,
)

from .complexity import (
    ComputationalComplexity,
    TimeComplexity,
    SpaceComplexity,
    LearnabilityComplexity,
    HardnessOfLearning,
    CryptographicHardness,
)

from .online_learning import (
    OnlineLearning,
    RegretMinimization,
    ExpertAlgorithm,
    MultiArmedBandit,
    ExplorationExploitation,
    UpperConfidenceBound,
)

from .statistical_learning import (
    StatisticalLearning,
    EmpiricalRiskMinimization,
    StructuralRiskMinimization,
    BiasVarianceTradeoff,
    RegularizationTechnique,
    CrossValidation,
)

__all__ = [
    # Core
    'LearningTheoryModule',
    'LearningAlgorithm',
    'Hypothesis',
    'HypothesisClass',
    'TrainingData',
    'LearningTask',
    'Generalization',
    # PAC Learning
    'PACLearning',
    'PACLearnability',
    'SampleComplexity',
    'VCDimension',
    'RademachersComplexity',
    'GrowthFunction',
    # Generalization
    'GeneralizationBound',
    'TrainingError',
    'TestError',
    'GeneralizationGap',
    'Overfitting',
    'Underfitting',
    # Complexity
    'ComputationalComplexity',
    'TimeComplexity',
    'SpaceComplexity',
    'LearnabilityComplexity',
    'HardnessOfLearning',
    'CryptographicHardness',
    # Online Learning
    'OnlineLearning',
    'RegretMinimization',
    'ExpertAlgorithm',
    'MultiArmedBandit',
    'ExplorationExploitation',
    'UpperConfidenceBound',
    # Statistical Learning
    'StatisticalLearning',
    'EmpiricalRiskMinimization',
    'StructuralRiskMinimization',
    'BiasVarianceTradeoff',
    'RegularizationTechnique',
    'CrossValidation',
]
