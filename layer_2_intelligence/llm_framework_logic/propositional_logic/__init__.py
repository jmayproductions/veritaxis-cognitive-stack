"""
Propositional Logic Module
==========================

Provides comprehensive propositional logic foundations.

This module implements:
- Propositional formulas and connectives
- Truth tables and semantic evaluation
- Normal forms (CNF, DNF)
- SAT solving algorithms
- Resolution principle
- Logical equivalence and entailment
"""

from .core import (
    PropositionalLogicModule,
    Formula,
    Atom,
    Negation,
    Conjunction,
    Disjunction,
    Implication,
)

from .semantics import (
    TruthAssignment,
    TruthTable,
    Valuation,
    ModelChecker,
    Satisfiability,
    Validity,
)

from .normal_forms import (
    NormalForm,
    CNF,
    DNF,
    LiteralForm,
    ClauseForm,
    TseitinTransformation,
)

from .sat_solving import (
    SATSolver,
    DPLLAlgorithm,
    CDCLSolver,
    UnitPropagation,
    PureLiteralElimination,
    Backtracking,
)

from .resolution import (
    Resolution,
    ResolutionProof,
    Resolvent,
    RefutationProof,
    ClauseSet,
    Subsumption,
)

from .equivalence import (
    LogicalEquivalence,
    Tautology,
    Contradiction,
    Contingency,
    LogicalEntailment,
    Compactness,
)

__all__ = [
    # Core
    'PropositionalLogicModule',
    'Formula',
    'Atom',
    'Negation',
    'Conjunction',
    'Disjunction',
    'Implication',
    
    # Semantics
    'TruthAssignment',
    'TruthTable',
    'Valuation',
    'ModelChecker',
    'Satisfiability',
    'Validity',
    
    # Normal Forms
    'NormalForm',
    'CNF',
    'DNF',
    'LiteralForm',
    'ClauseForm',
    'TseitinTransformation',
    
    # SAT Solving
    'SATSolver',
    'DPLLAlgorithm',
    'CDCLSolver',
    'UnitPropagation',
    'PureLiteralElimination',
    'Backtracking',
    
    # Resolution
    'Resolution',
    'ResolutionProof',
    'Resolvent',
    'RefutationProof',
    'ClauseSet',
    'Subsumption',
    
    # Equivalence
    'LogicalEquivalence',
    'Tautology',
    'Contradiction',
    'Contingency',
    'LogicalEntailment',
    'Compactness',
]
