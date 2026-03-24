"""
Partial Differential Equations Module
======================================

Provides comprehensive PDE theory and solution methods.

This module implements:
- Classification of PDEs (elliptic, parabolic, hyperbolic)
- Fundamental solutions and Green's functions
- Weak solutions and Sobolev spaces
- Variational formulations
- Existence and uniqueness theorems
- Numerical methods for PDEs
"""

from .core import (
    PDEModule,
    PartialDifferentialEquation,
    PDEClassification,
    LinearPDE,
    QuasilinearPDE,
    NonlinearPDE,
)

from .elliptic import (
    EllipticPDE,
    LaplacianEquation,
    PoissonEquation,
    DirichletBoundary,
    NeumannBoundary,
    MaximumPrinciple,
)

from .parabolic import (
    ParabolicPDE,
    HeatEquation,
    DiffusionProcess,
    FundamentalSolution,
    CauchyProblem,
    ParabolicMaximum,
)

from .hyperbolic import (
    HyperbolicPDE,
    WaveEquation,
    DAlembert,
    CharacteristicCurve,
    CauchyKowalevski,
    Conservation,
)

from .weak_solutions import (
    WeakSolution,
    WeakFormulation,
    TestFunction,
    DistributionSolution,
    EnergyMethod,
    LaxMilgram,
)

from .variational import (
    VariationalFormulation,
    BilinearForm,
    EnergyFunctional,
    MinimizationProblem,
    EulerLagrange,
    GalerkinMethod,
)

__all__ = [
    # Core
    'PDEModule',
    'PartialDifferentialEquation',
    'PDEClassification',
    'LinearPDE',
    'QuasilinearPDE',
    'NonlinearPDE',
    
    # Elliptic
    'EllipticPDE',
    'LaplacianEquation',
    'PoissonEquation',
    'DirichletBoundary',
    'NeumannBoundary',
    'MaximumPrinciple',
    
    # Parabolic
    'ParabolicPDE',
    'HeatEquation',
    'DiffusionProcess',
    'FundamentalSolution',
    'CauchyProblem',
    'ParabolicMaximum',
    
    # Hyperbolic
    'HyperbolicPDE',
    'WaveEquation',
    'DAlembert',
    'CharacteristicCurve',
    'CauchyKowalevski',
    'Conservation',
    
    # Weak Solutions
    'WeakSolution',
    'WeakFormulation',
    'TestFunction',
    'DistributionSolution',
    'EnergyMethod',
    'LaxMilgram',
    
    # Variational
    'VariationalFormulation',
    'BilinearForm',
    'EnergyFunctional',
    'MinimizationProblem',
    'EulerLagrange',
    'GalerkinMethod',
]
