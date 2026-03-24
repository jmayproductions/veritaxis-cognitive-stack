"""
Set Theory & Collections Module
=================================

Mathematical set operations and collection theory.

This module provides:
- Set operations and algebra
- Relations and functions
- Cardinality and ordering
- Power sets and partitions
- Set-based reasoning
- Collection operations
"""

from .core import (
    SetTheoryModule,
    MathSet,
    SetElement,
    SetOperation,
    SetProperty,
    EmptySet,
    UniversalSet
)

from .operations import (
    SetAlgebra,
    Union,
    Intersection,
    Difference,
    SymmetricDifference,
    Complement,
    CartesianProduct
)

from .relations import (
    Relation,
    RelationType,
    BinaryRelation,
    EquivalenceRelation,
    PartialOrder,
    TotalOrder,
    Function
)

from .cardinality import (
    Cardinality,
    CardinalityType,
    FiniteCardinality,
    CountablyInfinite,
    Uncountable,
    CardinalComparison
)

from .partitions import (
    Partition,
    PowerSet,
    Cover,
    PartitionRefinement,
    EquivalenceClass,
    Quotient
)

from .collection_ops import (
    Collection,
    CollectionType,
    Multiset,
    OrderedSet,
    FuzzySet,
    IntervalSet,
    IndexedFamily
)

__all__ = [
    # Core
    'SetTheoryModule',
    'MathSet',
    'SetElement',
    'SetOperation',
    'SetProperty',
    'EmptySet',
    'UniversalSet',
    
    # Operations
    'SetAlgebra',
    'Union',
    'Intersection',
    'Difference',
    'SymmetricDifference',
    'Complement',
    'CartesianProduct',
    
    # Relations
    'Relation',
    'RelationType',
    'BinaryRelation',
    'EquivalenceRelation',
    'PartialOrder',
    'TotalOrder',
    'Function',
    
    # Cardinality
    'Cardinality',
    'CardinalityType',
    'FiniteCardinality',
    'CountablyInfinite',
    'Uncountable',
    'CardinalComparison',
    
    # Partitions
    'Partition',
    'PowerSet',
    'Cover',
    'PartitionRefinement',
    'EquivalenceClass',
    'Quotient',
    
    # Collection Operations
    'Collection',
    'CollectionType',
    'Multiset',
    'OrderedSet',
    'FuzzySet',
    'IntervalSet',
    'IndexedFamily'
]
