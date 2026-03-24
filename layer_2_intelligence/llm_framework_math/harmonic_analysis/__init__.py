"""
Harmonic Analysis
=================

Fourier analysis and harmonic functions.
"""

from .core import (
    HarmonicAnalysisModule,
    FourierTransform,
    InverseFourierTransform,
    FourierSeries,
    Convolution,
    PlancherelTheorem,
)

from .fourier_theory import (
    FourierCoefficient,
    FourierExpansion,
    PeriodicFunction,
    OrthogonalBasis,
    ParsevalIdentity,
    RiemannLebesgue,
)

from .distributions import (
    Distribution,
    TestFunction,
    TemperateDistribution,
    DiracDelta,
    PrincipalValue,
    RegularDistribution,
)

from .harmonic_functions import (
    HarmonicFunction,
    LaplacianOperator,
    PoissonKernel,
    DirichletProblem,
    MeanValueProperty,
    MaximumPrinciple,
)

from .wavelets import (
    Wavelet,
    WaveletTransform,
    MotherWavelet,
    MultiresolutionAnalysis,
    DaubechiesWavelet,
    WaveletDecomposition,
)

from .time_frequency import (
    ShortTimeFourier,
    GaborTransform,
    WindowFunction,
    Spectrogram,
    UncertaintyPrinciple,
    WignerDistribution,
)

__all__ = [
    # Core
    'HarmonicAnalysisModule',
    'FourierTransform',
    'InverseFourierTransform',
    'FourierSeries',
    'Convolution',
    'PlancherelTheorem',
    
    # Fourier Theory
    'FourierCoefficient',
    'FourierExpansion',
    'PeriodicFunction',
    'OrthogonalBasis',
    'ParsevalIdentity',
    'RiemannLebesgue',
    
    # Distributions
    'Distribution',
    'TestFunction',
    'TemperateDistribution',
    'DiracDelta',
    'PrincipalValue',
    'RegularDistribution',
    
    # Harmonic Functions
    'HarmonicFunction',
    'LaplacianOperator',
    'PoissonKernel',
    'DirichletProblem',
    'MeanValueProperty',
    'MaximumPrinciple',
    
    # Wavelets
    'Wavelet',
    'WaveletTransform',
    'MotherWavelet',
    'MultiresolutionAnalysis',
    'DaubechiesWavelet',
    'WaveletDecomposition',
    
    # Time-Frequency Analysis
    'ShortTimeFourier',
    'GaborTransform',
    'WindowFunction',
    'Spectrogram',
    'UncertaintyPrinciple',
    'WignerDistribution',
]
