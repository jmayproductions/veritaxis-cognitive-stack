"""
First-Order Logic Module
=========================

Provides comprehensive first-order logic foundations.

This module implements:
- Terms, predicates, and quantifiers
- First-order semantics and models
- Unification algorithm
- Resolution for FOL
- Herbrand's theorem
- Skolemization and prenex normal form
"""

from .core import (
    FirstOrderLogicModule,
    Term,
    Variable,
    Constant,
    FunctionApplication,
    Predicate,
    AtomicFormula,
    FOLFormula,
)

from .quantifiers import (
    UniversalQuantifier,
    ExistentialQuantifier,
    QuantifierScope,
    BoundVariable,
    FreeVariable,
    Substitution,
)

from .semantics import (
    Structure,
    Domain,
    Interpretation,
    Assignment,
    Satisfaction,
    FOLModel,
)

from .unification import (
    Unification,
    UnificationAlgorithm,
    MostGeneralUnifier,
    OccursCheck,
    UnificationFailure,
    SubstitutionComposition,
)

from .resolution_fol import (
    FOLResolution,
    FOLClause,
    Skolemization,
    ClauseNormalForm,
    HerbrandUniverse,
    HerbrandBase,
)

from .theorem_proving import (
    TheoremProver,
    ResolutionProver,
    TableauxMethod,
    NaturalDeduction,
    SequentCalculus,
    Completeness,
)

__all__ = [
    # Core
    'FirstOrderLogicModule',
    'Term',
    'Variable',
    'Constant',
    'FunctionApplication',
    'Predicate',
    'AtomicFormula',
    'FOLFormula',
    
    # Quantifiers
    'UniversalQuantifier',
    'ExistentialQuantifier',
    'QuantifierScope',
    'BoundVariable',
    'FreeVariable',
    'Substitution',
    
    # Semantics
    'Structure',
    'Domain',
    'Interpretation',
    'Assignment',
    'Satisfaction',
    'FOLModel',
    
    # Unification
    'Unification',
    'UnificationAlgorithm',
    'MostGeneralUnifier',
    'OccursCheck',
    'UnificationFailure',
    'SubstitutionComposition',
    
    # Resolution FOL
    'FOLResolution',
    'FOLClause',
    'Skolemization',
    'ClauseNormalForm',
    'HerbrandUniverse',
    'HerbrandBase',
    
    # Theorem Proving
    'TheoremProver',
    'ResolutionProver',
    'TableauxMethod',
    'NaturalDeduction',
    'SequentCalculus',
    'Completeness',
]
