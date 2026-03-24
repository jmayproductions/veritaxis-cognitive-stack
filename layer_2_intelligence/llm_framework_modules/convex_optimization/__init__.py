"""
Convex Optimization Module
===========================

Provides comprehensive convex optimization foundations.

This module implements:
- Convex sets and functions
- Duality theory
- KKT conditions
- Gradient methods
- Interior-point methods
- Convex relaxations
"""

from .core import (
    ConvexOptimizationModule,
    ConvexSet,
    ConvexFunction,
    ConvexCombination,
    ConvexHull,
    Polyhedron,
    ConvexCone,
)

from .convex_functions import (
    StronglyConvex,
    StrictlyConvex,
    Subgradient,
    ConjugateFunction,
    ProximalOperator,
    EpigraphFormulation,
)

from .duality import (
    LagrangianDual,
    DualProblem,
    StrongDuality,
    WeakDuality,
    SlaterCondition,
    DualityGap,
)

from .kkt_conditions import (
    KKTConditions,
    StationarityCondition,
    PrimalFeasibility,
    DualFeasibility,
    ComplementarySlackness,
    OptimalityConditions,
)

from .algorithms import (
    GradientDescent,
    AcceleratedGradientMethod,
    SubgradientMethod,
    ProximalGradientMethod,
    FrankWolfe,
    CoordinateDescent,
)

from .interior_point import (
    InteriorPointMethod,
    BarrierMethod,
    CentralPath,
    NewtonStep,
    SelfConcordance,
    PathFollowing,
)

__all__ = [
    # Core
    'ConvexOptimizationModule',
    'ConvexSet',
    'ConvexFunction',
    'ConvexCombination',
    'ConvexHull',
    'Polyhedron',
    'ConvexCone',
    
    # Convex Functions
    'StronglyConvex',
    'StrictlyConvex',
    'Subgradient',
    'ConjugateFunction',
    'ProximalOperator',
    'EpigraphFormulation',
    
    # Duality
    'LagrangianDual',
    'DualProblem',
    'StrongDuality',
    'WeakDuality',
    'SlaterCondition',
    'DualityGap',
    
    # KKT Conditions
    'KKTConditions',
    'StationarityCondition',
    'PrimalFeasibility',
    'DualFeasibility',
    'ComplementarySlackness',
    'OptimalityConditions',
    
    # Algorithms
    'GradientDescent',
    'AcceleratedGradientMethod',
    'SubgradientMethod',
    'ProximalGradientMethod',
    'FrankWolfe',
    'CoordinateDescent',
    
    # Interior Point
    'InteriorPointMethod',
    'BarrierMethod',
    'CentralPath',
    'NewtonStep',
    'SelfConcordance',
    'PathFollowing',
]
