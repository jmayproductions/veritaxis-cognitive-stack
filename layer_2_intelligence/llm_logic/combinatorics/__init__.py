"""
Module 85: Combinatorics
=========================

Comprehensive combinatorics module covering counting principles, permutations, combinations,
graph combinatorics, generating functions, combinatorial designs, and Ramsey theory.

Categories:
-----------
- Core Combinatorics: Fundamental counting principles
- Counting: Permutations, combinations, special sequences
- Graph Combinatorics: Graph coloring, matching, planar graphs
- Generating Functions: Ordinary and exponential generating functions
- Combinatorial Designs: Block designs, Latin squares
- Ramsey Theory: Ramsey numbers and extremal combinatorics
"""

# Core combinatorics
from .core import (
    CombinatoricsModule,
    CountingPrinciple,
    PigeonholePrinciple,
    InclusionExclusion,
    BinomialCoefficient,
    MultinomialCoefficient,
    DoubleCounting
)

# Counting
from .counting import (
    Permutation,
    Combination,
    Arrangement,
    Derangement,
    StirlingNumber,
    BellNumber,
    CatalanNumber
)

# Graph combinatorics
from .graph_combinatorics import (
    GraphColoring,
    MatchingTheory,
    PlanarGraph,
    EulerianPath,
    HamiltonianCycle,
    ChromaticNumber,
    IndependenceNumber
)

# Generating functions
from .generating_functions import (
    GeneratingFunction,
    OrdinaryGF,
    ExponentialGF,
    RecurrenceRelation,
    ConvolutionProduct,
    PartitionGF
)

# Combinatorial designs
from .designs import (
    BlockDesign,
    SteinerSystem,
    LatinSquare,
    OrthogonalArray,
    BalancedIncomplete,
    ResolvableDesign
)

# Ramsey theory
from .ramsey_theory import (
    RamseyNumber,
    RamseyTheorem,
    VanDerWaerdenNumber,
    SchurNumber,
    ExtremalCombinatorics,
    TuranTheorem,
    ErdosKoRado
)

__all__ = [
    # Core combinatorics (7 exports)
    'CombinatoricsModule',
    'CountingPrinciple',
    'PigeonholePrinciple',
    'InclusionExclusion',
    'BinomialCoefficient',
    'MultinomialCoefficient',
    'DoubleCounting',
    
    # Counting (7 exports)
    'Permutation',
    'Combination',
    'Arrangement',
    'Derangement',
    'StirlingNumber',
    'BellNumber',
    'CatalanNumber',
    
    # Graph combinatorics (7 exports)
    'GraphColoring',
    'MatchingTheory',
    'PlanarGraph',
    'EulerianPath',
    'HamiltonianCycle',
    'ChromaticNumber',
    'IndependenceNumber',
    
    # Generating functions (6 exports)
    'GeneratingFunction',
    'OrdinaryGF',
    'ExponentialGF',
    'RecurrenceRelation',
    'ConvolutionProduct',
    'PartitionGF',
    
    # Combinatorial designs (6 exports)
    'BlockDesign',
    'SteinerSystem',
    'LatinSquare',
    'OrthogonalArray',
    'BalancedIncomplete',
    'ResolvableDesign',
    
    # Ramsey theory (7 exports)
    'RamseyNumber',
    'RamseyTheorem',
    'VanDerWaerdenNumber',
    'SchurNumber',
    'ExtremalCombinatorics',
    'TuranTheorem',
    'ErdosKoRado',
]
