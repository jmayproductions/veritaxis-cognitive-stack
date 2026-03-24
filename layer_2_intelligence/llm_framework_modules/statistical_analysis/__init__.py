"""
Statistical Analysis Module (Modules 167-169)

Comprehensive statistical analysis capabilities including:
- Descriptive statistics (central tendency, dispersion, shape, correlation)
- Probability distributions (Normal, Binomial, Poisson, Uniform, Exponential)
- Data binning and discretization (fixed-width, quantile-based, categorical encoding)
"""

# Module 167: Descriptive Statistics
from .descriptive_statistics import (
    CentralTendency,
    Dispersion,
    Quantiles,
    Shape,
    Correlation,
    StatisticalSummary,
    DescriptiveStats,
    CorrelationMethod,
    QuantileMethod,
    # Helper functions
    mean,
    median,
    mode,
    variance,
    std,
    quantile,
    describe,
    corr,
    cov
)

# Module 168: Probability & Distributions
from .probability_distributions import (
    NormalDistribution,
    BinomialDistribution,
    PoissonDistribution,
    UniformDistribution,
    ExponentialDistribution,
    MathHelpers,
    DistributionType,
    # Helper functions
    norm,
    binom,
    poisson,
    uniform,
    expon
)

# Module 169: Data Binning & Discretization
from .data_binning import (
    Binning,
    CategoricalEncoder,
    FrequencyAnalyzer,
    DiscretizationStrategy,
    BinInfo,
    BinningStrategy,
    LabelType,
    EdgeInclusion,
    # Helper functions
    cut,
    qcut,
    value_counts,
    label_encode,
    one_hot_encode
)

__all__ = [
    # Module 167 - Descriptive Statistics
    'CentralTendency',
    'Dispersion',
    'Quantiles',
    'Shape',
    'Correlation',
    'StatisticalSummary',
    'DescriptiveStats',
    'CorrelationMethod',
    'QuantileMethod',
    'mean',
    'median',
    'mode',
    'variance',
    'std',
    'quantile',
    'describe',
    'corr',
    'cov',
    
    # Module 168 - Probability & Distributions
    'NormalDistribution',
    'BinomialDistribution',
    'PoissonDistribution',
    'UniformDistribution',
    'ExponentialDistribution',
    'MathHelpers',
    'DistributionType',
    'norm',
    'binom',
    'poisson',
    'uniform',
    'expon',
    
    # Module 169 - Data Binning & Discretization
    'Binning',
    'CategoricalEncoder',
    'FrequencyAnalyzer',
    'DiscretizationStrategy',
    'BinInfo',
    'BinningStrategy',
    'LabelType',
    'EdgeInclusion',
    'cut',
    'qcut',
    'value_counts',
    'label_encode',
    'one_hot_encode',
]

# Version information
__version__ = '1.0.0'
__author__ = 'Veritaxis Development Team'
__date__ = 'November 2, 2025'

# Module information
STATISTICAL_ANALYSIS_MODULES = {
    167: 'Descriptive Statistics',
    168: 'Probability & Distributions',
    169: 'Data Binning & Discretization'
}

def get_module_info():
    """Get information about Statistical Analysis modules"""
    return {
        'version': __version__,
        'modules': STATISTICAL_ANALYSIS_MODULES,
        'total_modules': len(STATISTICAL_ANALYSIS_MODULES),
        'date': __date__,
        'subsystem': 'Statistical Analysis'
    }
