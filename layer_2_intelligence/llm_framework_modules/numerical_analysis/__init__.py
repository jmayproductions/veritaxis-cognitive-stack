"""
Numerical Analysis Module
==========================

Provides comprehensive numerical methods and algorithms.

This module implements:
- Root finding and optimization
- Numerical integration and differentiation
- Linear system solvers
- Eigenvalue algorithms
- Interpolation and approximation
- Numerical ODE/PDE solvers
"""

from .core import (
    NumericalAnalysisModule,
    NumericalMethod,
    ConvergenceRate,
    ErrorAnalysis,
    StabilityAnalysis,
    ConditionNumber,
)

from .root_finding import (
    BisectionMethod,
    NewtonMethod,
    SecantMethod,
    FixedPointIteration,
    ConvergenceCriterion,
    RootBracket,
)

from .linear_systems import (
    GaussianElimination,
    LUDecomposition,
    CholeskyDecomposition,
    IterativeMethod,
    JacobiMethod,
    GaussSeidel,
)

from .eigenvalues import (
    PowerMethod,
    QRAlgorithm,
    JacobiEigenvalue,
    GerschgorinCircle,
    EigenvalueProblem,
    SchurDecomposition,
)

from .interpolation import (
    LagrangeInterpolation,
    NewtonInterpolation,
    SplineInterpolation,
    CubicSpline,
    BarycentricForm,
    Rungephenomenon,
)

from .integration import (
    TrapezoidalRule,
    SimpsonsRule,
    GaussianQuadrature,
    RombergIntegration,
    AdaptiveQuadrature,
    MonteCarloIntegration,
)

__all__ = [
    # Core
    'NumericalAnalysisModule',
    'NumericalMethod',
    'ConvergenceRate',
    'ErrorAnalysis',
    'StabilityAnalysis',
    'ConditionNumber',
    
    # Root Finding
    'BisectionMethod',
    'NewtonMethod',
    'SecantMethod',
    'FixedPointIteration',
    'ConvergenceCriterion',
    'RootBracket',
    
    # Linear Systems
    'GaussianElimination',
    'LUDecomposition',
    'CholeskyDecomposition',
    'IterativeMethod',
    'JacobiMethod',
    'GaussSeidel',
    
    # Eigenvalues
    'PowerMethod',
    'QRAlgorithm',
    'JacobiEigenvalue',
    'GerschgorinCircle',
    'EigenvalueProblem',
    'SchurDecomposition',
    
    # Interpolation
    'LagrangeInterpolation',
    'NewtonInterpolation',
    'SplineInterpolation',
    'CubicSpline',
    'BarycentricForm',
    'Rungephenomenon',
    
    # Integration
    'TrapezoidalRule',
    'SimpsonsRule',
    'GaussianQuadrature',
    'RombergIntegration',
    'AdaptiveQuadrature',
    'MonteCarloIntegration',
]
