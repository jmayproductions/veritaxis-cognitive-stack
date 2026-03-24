"""
Set Construction & Advanced Topics
===================================

Advanced set construction techniques and topics.
"""

from .core import (
    SetConstructionModule,
    ConstructionMethod,
    SetBuilder,
    ComprehensionSchema,
    ConstructedSet,
    ConstructionValidator
)

from .recursion import (
    RecursiveDefinition,
    RecursiveSet,
    BaseCase,
    RecursiveStep,
    InductiveConstruction,
    RecursionValidator
)

from .ordinals import (
    OrdinalNumber,
    OrdinalArithmetic,
    Successor,
    LimitOrdinal,
    OrdinalComparison,
    TransfiniteInduction
)

from .zfc_axioms import (
    ZFCAxiom,
    AxiomOfExtensionality,
    AxiomOfPairing,
    AxiomOfUnion,
    AxiomOfPowerSet,
    AxiomOfInfinity,
    AxiomOfReplacement
)

from .transfinite import (
    TransfiniteSequence,
    OrdinalIndexed,
    TransfiniteRecursion,
    ContinuityProperty,
    Cofinality,
    TransfiniteInductionProof
)

from .advanced_topics import (
    ChoiceFunction,
    WellOrdering,
    ZornsLemma,
    CardinalArithmetic,
    ContinuumHypothesis,
    LargeCardinals
)

__all__ = [
    # Core
    'SetConstructionModule', 'ConstructionMethod', 'SetBuilder',
    'ComprehensionSchema', 'ConstructedSet', 'ConstructionValidator',
    # Recursion
    'RecursiveDefinition', 'RecursiveSet', 'BaseCase',
    'RecursiveStep', 'InductiveConstruction', 'RecursionValidator',
    # Ordinals
    'OrdinalNumber', 'OrdinalArithmetic', 'Successor',
    'LimitOrdinal', 'OrdinalComparison', 'TransfiniteInduction',
    # ZFC Axioms
    'ZFCAxiom', 'AxiomOfExtensionality', 'AxiomOfPairing',
    'AxiomOfUnion', 'AxiomOfPowerSet', 'AxiomOfInfinity', 'AxiomOfReplacement',
    # Transfinite
    'TransfiniteSequence', 'OrdinalIndexed', 'TransfiniteRecursion',
    'ContinuityProperty', 'Cofinality', 'TransfiniteInductionProof',
    # Advanced Topics
    'ChoiceFunction', 'WellOrdering', 'ZornsLemma',
    'CardinalArithmetic', 'ContinuumHypothesis', 'LargeCardinals'
]
