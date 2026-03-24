"""
Functional Analysis
===================

Study of vector spaces with topological structure and linear operators.
"""

from .core import (
    FunctionalAnalysisModule,
    NormedSpace,
    BanachSpace,
    HilbertSpace,
    InnerProduct,
    Norm,
)

from .linear_operators import (
    LinearOperator,
    BoundedOperator,
    CompactOperator,
    UnboundedOperator,
    OperatorNorm,
    AdjointOperator,
)

from .spectral_theory import (
    Spectrum,
    PointSpectrum,
    ContinuousSpectrum,
    ResidualSpectrum,
    SpectralRadius,
    SpectralTheorem,
)

from .dual_spaces import (
    DualSpace,
    DualPairing,
    WeakTopology,
    WeakStarTopology,
    ReflexiveSpace,
    BanachAlaogluTheorem,
)

from .functional_calculus import (
    FunctionalCalculus,
    ContinuousFunctional,
    BoundedFunctional,
    RieszRepresentation,
    HahnBanachTheorem,
    UniformBoundedness,
)

from .sobolev_spaces import (
    SobolevSpace,
    WeakDerivative,
    EmbeddingTheorem,
    TraceOperator,
    SobolevEmbedding,
    PoincaréInequality,
)

__all__ = [
    # Core
    'FunctionalAnalysisModule',
    'NormedSpace',
    'BanachSpace',
    'HilbertSpace',
    'InnerProduct',
    'Norm',
    
    # Linear Operators
    'LinearOperator',
    'BoundedOperator',
    'CompactOperator',
    'UnboundedOperator',
    'OperatorNorm',
    'AdjointOperator',
    
    # Spectral Theory
    'Spectrum',
    'PointSpectrum',
    'ContinuousSpectrum',
    'ResidualSpectrum',
    'SpectralRadius',
    'SpectralTheorem',
    
    # Dual Spaces
    'DualSpace',
    'DualPairing',
    'WeakTopology',
    'WeakStarTopology',
    'ReflexiveSpace',
    'BanachAlaogluTheorem',
    
    # Functional Calculus
    'FunctionalCalculus',
    'ContinuousFunctional',
    'BoundedFunctional',
    'RieszRepresentation',
    'HahnBanachTheorem',
    'UniformBoundedness',
    
    # Sobolev Spaces
    'SobolevSpace',
    'WeakDerivative',
    'EmbeddingTheorem',
    'TraceOperator',
    'SobolevEmbedding',
    'PoincaréInequality',
]
