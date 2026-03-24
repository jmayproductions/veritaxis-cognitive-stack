"""
Module 83: Abstract Algebra

Provides algebraic structures including groups, rings, fields, and Galois theory.
Covers homomorphisms, quotient structures, and representation theory.
"""

from .core import (
    AbstractAlgebraModule,
    AlgebraicStructure,
    BinaryOperation,
    Identity,
    Inverse,
    AlgebraicAxiom
)

from .groups import (
    Group,
    AbelianGroup,
    Subgroup,
    Coset,
    NormalSubgroup,
    QuotientGroup,
    CyclicGroup,
    SymmetricGroup,
    PermutationGroup
)

from .rings_fields import (
    Ring,
    CommutativeRing,
    Field,
    Ideal,
    PrincipalIdeal,
    PolynomialRing,
    FieldExtension,
    AlgebraicElement
)

from .homomorphisms import (
    Homomorphism,
    Isomorphism,
    Kernel,
    Image,
    FirstIsomorphismTheorem,
    ExactSequence
)

from .galois_theory import (
    GaloisGroup,
    FieldAutomorphism,
    GaloisCorrespondence,
    SolvableGroup,
    SolvabilityByRadicals
)

from .representation_theory import (
    GroupRepresentation,
    Character,
    CharacterTable,
    IrreducibleRepresentation,
    Module,
    ModuleHomomorphism
)

__all__ = [
    # Core abstractions
    'AbstractAlgebraModule',
    'AlgebraicStructure',
    'BinaryOperation',
    'Identity',
    'Inverse',
    'AlgebraicAxiom',
    
    # Group theory
    'Group',
    'AbelianGroup',
    'Subgroup',
    'Coset',
    'NormalSubgroup',
    'QuotientGroup',
    'CyclicGroup',
    'SymmetricGroup',
    'PermutationGroup',
    
    # Rings and fields
    'Ring',
    'CommutativeRing',
    'Field',
    'Ideal',
    'PrincipalIdeal',
    'PolynomialRing',
    'FieldExtension',
    'AlgebraicElement',
    
    # Homomorphisms
    'Homomorphism',
    'Isomorphism',
    'Kernel',
    'Image',
    'FirstIsomorphismTheorem',
    'ExactSequence',
    
    # Galois theory
    'GaloisGroup',
    'FieldAutomorphism',
    'GaloisCorrespondence',
    'SolvableGroup',
    'SolvabilityByRadicals',
    
    # Representation theory
    'GroupRepresentation',
    'Character',
    'CharacterTable',
    'IrreducibleRepresentation',
    'Module',
    'ModuleHomomorphism'
]
