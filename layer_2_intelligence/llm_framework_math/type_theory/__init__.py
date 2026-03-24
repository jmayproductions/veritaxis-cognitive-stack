"""
Type Theory
===========

Type systems, dependent types, and type-theoretic foundations.
"""

from .core import (
    TypeTheoryModule,
    Type,
    TypeContext,
    TypeJudgment,
    TypeRule,
    TypeDerivation
)

from .simple_types import (
    SimpleType,
    BaseType,
    FunctionType,
    ProductType,
    SumType,
    TypeInference
)

from .dependent_types import (
    DependentType,
    PiType,
    SigmaType,
    DependentFunction,
    DependentPair,
    TypeFamily
)

from .lambda_calculus import (
    LambdaTerm,
    Variable,
    Abstraction,
    Application,
    BetaReduction,
    Substitution
)

from .equality import (
    PropositionalEquality,
    JudgmentalEquality,
    EqualityType,
    IdentityType,
    Refl,
    PathInduction
)

from .universes import (
    Universe,
    TypeUniverse,
    UniverseHierarchy,
    Cumulative,
    Impredicative,
    Predicative
)

__all__ = [
    # Core
    'TypeTheoryModule', 'Type', 'TypeContext',
    'TypeJudgment', 'TypeRule', 'TypeDerivation',
    # Simple Types
    'SimpleType', 'BaseType', 'FunctionType',
    'ProductType', 'SumType', 'TypeInference',
    # Dependent Types
    'DependentType', 'PiType', 'SigmaType',
    'DependentFunction', 'DependentPair', 'TypeFamily',
    # Lambda Calculus
    'LambdaTerm', 'Variable', 'Abstraction',
    'Application', 'BetaReduction', 'Substitution',
    # Equality
    'PropositionalEquality', 'JudgmentalEquality', 'EqualityType',
    'IdentityType', 'Refl', 'PathInduction',
    # Universes
    'Universe', 'TypeUniverse', 'UniverseHierarchy',
    'Cumulative', 'Impredicative', 'Predicative'
]
