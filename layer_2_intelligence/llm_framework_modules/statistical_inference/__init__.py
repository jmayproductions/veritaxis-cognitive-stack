"""
Module 96: Statistical Inference
=================================

Comprehensive statistical inference module for hypothesis testing, confidence intervals,
statistical tests, and A/B testing frameworks.

Categories:
-----------
- Core Inference: Fundamental statistical inference concepts
- Hypothesis Testing: t-tests, chi-square, ANOVA, non-parametric tests
- Confidence Intervals: Interval estimation, bootstrap methods
- Effect Size: Cohen's d, correlation, practical significance
- Multiple Testing: Bonferroni, FDR, family-wise error rate
- A/B Testing: Online experimentation, sequential testing
- Bayesian Inference: Credible intervals, Bayes factors
"""

# Core inference
from .core import (
    StatisticalInferenceModule,
    SampleStatistic,
    PopulationParameter,
    SamplingDistribution,
    StandardError,
    PointEstimate,
    IntervalEstimate,
)

# Hypothesis testing
from .hypothesis_tests import (
    HypothesisTest,
    NullHypothesis,
    AlternativeHypothesis,
    PValue,
    SignificanceLevel,
    TestStatistic,
    CriticalValue,
    TTest,
    OneSampleTTest,
    TwoSampleTTest,
    PairedTTest,
    ChiSquareTest,
    GoodnessOfFit,
    TestOfIndependence,
    ANOVA,
    OneWayANOVA,
    TwoWayANOVA,
    KruskalWallis,
    MannWhitneyU,
    WilcoxonSignedRank,
)

# Confidence intervals
from .confidence_intervals import (
    ConfidenceInterval,
    ConfidenceLevel,
    MarginOfError,
    BootstrapCI,
    PercentileMethod,
    BCaMethod,
    NormalApproximation,
)

# Effect size
from .effect_size import (
    EffectSize,
    CohensD,
    HedgesG,
    GlasssDelta,
    CorrelationCoefficient,
    OddsRatio,
    RiskRatio,
    R2Coefficient,
)

# Multiple testing
from .multiple_testing import (
    MultipleTesting,
    BonferroniCorrection,
    FDRControl,
    BenjaminiHochberg,
    FamilyWiseErrorRate,
    PerComparisonErrorRate,
)

# A/B testing
from .ab_testing import (
    ABTest,
    TreatmentGroup,
    ControlGroup,
    ConversionRate,
    SequentialTesting,
    PowerAnalysis,
    SampleSizeCalculation,
)

__all__ = [
    # Core inference (7 exports)
    'StatisticalInferenceModule',
    'SampleStatistic',
    'PopulationParameter',
    'SamplingDistribution',
    'StandardError',
    'PointEstimate',
    'IntervalEstimate',
    
    # Hypothesis testing (22 exports)
    'HypothesisTest',
    'NullHypothesis',
    'AlternativeHypothesis',
    'PValue',
    'SignificanceLevel',
    'TestStatistic',
    'CriticalValue',
    'TTest',
    'OneSampleTTest',
    'TwoSampleTTest',
    'PairedTTest',
    'ChiSquareTest',
    'GoodnessOfFit',
    'TestOfIndependence',
    'ANOVA',
    'OneWayANOVA',
    'TwoWayANOVA',
    'KruskalWallis',
    'MannWhitneyU',
    'WilcoxonSignedRank',
    
    # Confidence intervals (7 exports)
    'ConfidenceInterval',
    'ConfidenceLevel',
    'MarginOfError',
    'BootstrapCI',
    'PercentileMethod',
    'BCaMethod',
    'NormalApproximation',
    
    # Effect size (8 exports)
    'EffectSize',
    'CohensD',
    'HedgesG',
    'GlasssDelta',
    'CorrelationCoefficient',
    'OddsRatio',
    'RiskRatio',
    'R2Coefficient',
    
    # Multiple testing (6 exports)
    'MultipleTesting',
    'BonferroniCorrection',
    'FDRControl',
    'BenjaminiHochberg',
    'FamilyWiseErrorRate',
    'PerComparisonErrorRate',
    
    # A/B testing (7 exports)
    'ABTest',
    'TreatmentGroup',
    'ControlGroup',
    'ConversionRate',
    'SequentialTesting',
    'PowerAnalysis',
    'SampleSizeCalculation',
]
