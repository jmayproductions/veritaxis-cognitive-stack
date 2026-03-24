"""
Module 78: Computational Complexity Theory
===========================================

Complexity classes, reductions, and computational hardness.
"""

from .core import (
    ComputationalComplexityModule,
    ComplexityClass,
    TimeComplexity,
    SpaceComplexity,
    Problem,
    DecisionProblem,
    SearchProblem,
)

from .complexity_classes import (
    PClass,
    NPClass,
    CoNP,
    PSPACEClass,
    EXPTIMEClass,
    LClass,
)

from .reductions import (
    Reduction,
    PolynomialTimeReduction,
    LogSpaceReduction,
    TuringReduction,
    ManyOneReduction,
    NPCompleteness,
)

from .np_complete import (
    SAT,
    ThreeSAT,
    CLIQUE,
    VertexCover,
    HamiltonianCycle,
    CookLevinTheorem,
)

from .circuit_complexity import (
    BooleanCircuit,
    CircuitFamily,
    CircuitComplexity,
    CircuitDepth,
    UniformCircuits,
    NonUniformComplexity,
)

from .advanced import (
    PolynomialHierarchy,
    InteractiveProofs,
    ProbabilisticComplexity,
    ApproximationAlgorithm,
    ParameterizedComplexity,
    FixedParameterTractable,
)

__all__ = [
    # Core
    'ComputationalComplexityModule',
    'ComplexityClass',
    'TimeComplexity',
    'SpaceComplexity',
    'Problem',
    'DecisionProblem',
    'SearchProblem',
    # Complexity Classes
    'PClass',
    'NPClass',
    'CoNP',
    'PSPACEClass',
    'EXPTIMEClass',
    'LClass',
    # Reductions
    'Reduction',
    'PolynomialTimeReduction',
    'LogSpaceReduction',
    'TuringReduction',
    'ManyOneReduction',
    'NPCompleteness',
    # NP-Complete Problems
    'SAT',
    'ThreeSAT',
    'CLIQUE',
    'VertexCover',
    'HamiltonianCycle',
    'CookLevinTheorem',
    # Circuit Complexity
    'BooleanCircuit',
    'CircuitFamily',
    'CircuitComplexity',
    'CircuitDepth',
    'UniformCircuits',
    'NonUniformComplexity',
    # Advanced Topics
    'PolynomialHierarchy',
    'InteractiveProofs',
    'ProbabilisticComplexity',
    'ApproximationAlgorithm',
    'ParameterizedComplexity',
    'FixedParameterTractable',
]
