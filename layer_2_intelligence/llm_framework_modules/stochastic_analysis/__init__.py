"""
Stochastic Analysis Module
===========================

Provides comprehensive stochastic calculus and stochastic analysis capabilities.

This module implements:
- Stochastic processes (Brownian motion, Lévy processes)
- Stochastic integration (Itô integral)
- Stochastic differential equations (SDEs)
- Martingale theory
- Girsanov theorem and change of measure
- Stochastic optimal control
"""

from .core import (
    StochasticAnalysisModule,
    BrownianMotion,
    StochasticProcess,
    FiltrationSpace,
    AdaptedProcess,
    PathContinuity,
    QuadraticVariation,
)

from .stochastic_integration import (
    ItoIntegral,
    StratonovichIntegral,
    SimpleProcess,
    IntegrationTheory,
    ItoIsometry,
    LocalMartingale,
)

from .sde import (
    StochasticDifferentialEquation,
    ItoFormula,
    DriftCoefficient,
    DiffusionCoefficient,
    ExistenceUniqueness,
    StrongSolution,
)

from .martingale_theory import (
    Martingale,
    Submartingale,
    Supermartingale,
    DoobDecomposition,
    StoppingTime,
    OptionalStopping,
)

from .measure_change import (
    GirsanovTheorem,
    RadonNikodymDerivative,
    CameronMartin,
    EquivalentMeasure,
    Novikov,
    DensityProcess,
)

from .optimal_control import (
    StochasticControl,
    HJBEquation,
    ValueFunction,
    OptimalPolicy,
    VerificationTheorem,
    DynamicProgramming,
)

__all__ = [
    # Core
    'StochasticAnalysisModule',
    'BrownianMotion',
    'StochasticProcess',
    'FiltrationSpace',
    'AdaptedProcess',
    'PathContinuity',
    'QuadraticVariation',
    
    # Stochastic Integration
    'ItoIntegral',
    'StratonovichIntegral',
    'SimpleProcess',
    'IntegrationTheory',
    'ItoIsometry',
    'LocalMartingale',
    
    # SDE
    'StochasticDifferentialEquation',
    'ItoFormula',
    'DriftCoefficient',
    'DiffusionCoefficient',
    'ExistenceUniqueness',
    'StrongSolution',
    
    # Martingale Theory
    'Martingale',
    'Submartingale',
    'Supermartingale',
    'DoobDecomposition',
    'StoppingTime',
    'OptionalStopping',
    
    # Measure Change
    'GirsanovTheorem',
    'RadonNikodymDerivative',
    'CameronMartin',
    'EquivalentMeasure',
    'Novikov',
    'DensityProcess',
    
    # Optimal Control
    'StochasticControl',
    'HJBEquation',
    'ValueFunction',
    'OptimalPolicy',
    'VerificationTheorem',
    'DynamicProgramming',
]
