"""
Module 84: Number Theory
=========================

Comprehensive number theory module covering prime numbers, divisibility, modular arithmetic,
Diophantine equations, analytic number theory, and algebraic number theory.

Categories:
-----------
- Core Number Theory: Fundamental concepts and algorithms
- Prime Numbers: Primes, primality testing, prime distribution
- Modular Arithmetic: Congruences, Chinese Remainder Theorem, Euler totient
- Diophantine Equations: Integer solutions to polynomial equations
- Analytic Number Theory: Riemann zeta, prime number theorem
- Algebraic Number Theory: Number fields, ideals, class groups
"""

# Core number theory
from .core import (
    NumberTheoryModule,
    IntegerDivisibility,
    GCD,
    LCM,
    EuclideanAlgorithm,
    ExtendedEuclidean,
    FundamentalTheoremArithmetic
)

# Prime numbers
from .primes import (
    PrimeNumber,
    PrimalityTest,
    SieveOfEratosthenes,
    PrimeDistribution,
    TwinPrimes,
    MersennePrime,
    PrimeGenerator
)

# Modular arithmetic
from .modular import (
    Congruence,
    ModularArithmetic,
    ChineseRemainderTheorem,
    FermatsLittleTheorem,
    EulerTotient,
    PrimitiveRoot,
    QuadraticResidue
)

# Diophantine equations
from .diophantine import (
    DiophantineEquation,
    LinearDiophantine,
    PellEquation,
    PythagoreanTriples,
    FermatsLastTheorem,
    IntegerSolutions
)

# Analytic number theory
from .analytic import (
    RiemannZetaFunction,
    PrimeNumberTheorem,
    DirichletSeries,
    AnalyticContinuation,
    CriticalLine,
    PartitionFunction
)

# Algebraic number theory
from .algebraic_number_theory import (
    AlgebraicNumber,
    NumberField,
    RingOfIntegers,
    Ideal,
    ClassNumber,
    Norm,
    Trace
)

__all__ = [
    # Core number theory (7 exports)
    'NumberTheoryModule',
    'IntegerDivisibility',
    'GCD',
    'LCM',
    'EuclideanAlgorithm',
    'ExtendedEuclidean',
    'FundamentalTheoremArithmetic',
    
    # Prime numbers (7 exports)
    'PrimeNumber',
    'PrimalityTest',
    'SieveOfEratosthenes',
    'PrimeDistribution',
    'TwinPrimes',
    'MersennePrime',
    'PrimeGenerator',
    
    # Modular arithmetic (7 exports)
    'Congruence',
    'ModularArithmetic',
    'ChineseRemainderTheorem',
    'FermatsLittleTheorem',
    'EulerTotient',
    'PrimitiveRoot',
    'QuadraticResidue',
    
    # Diophantine equations (6 exports)
    'DiophantineEquation',
    'LinearDiophantine',
    'PellEquation',
    'PythagoreanTriples',
    'FermatsLastTheorem',
    'IntegerSolutions',
    
    # Analytic number theory (6 exports)
    'RiemannZetaFunction',
    'PrimeNumberTheorem',
    'DirichletSeries',
    'AnalyticContinuation',
    'CriticalLine',
    'PartitionFunction',
    
    # Algebraic number theory (7 exports)
    'AlgebraicNumber',
    'NumberField',
    'RingOfIntegers',
    'Ideal',
    'ClassNumber',
    'Norm',
    'Trace',
]
