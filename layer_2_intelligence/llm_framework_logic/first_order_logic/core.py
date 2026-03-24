"""
Core First-Order Logic
=======================

Terms, predicates, and formula construction.
"""

from typing import Dict, List, Set, Optional, Any, Union
from dataclasses import dataclass, field
import uuid


@dataclass
class Term:
    """
    Abstract term
    
    Base class for variables, constants, functions
    """
    
    term_id: str
    
    def __post_init__(self):
        if not self.term_id:
            self.term_id = f"term_{uuid.uuid4().hex[:8]}"
    
    def variables(self) -> Set[str]:
        """Get all variables in term"""
        raise NotImplementedError(
            "Term.variables() is abstract. Subclasses MUST extract all variables in term. "
            "Should return set of variable names. Example: FunctionTerm('f', [Variable('x')]).variables() → {'x'}"
        )
    
    def substitute(self, var: str, replacement: 'Term') -> 'Term':
        """Substitute variable with term"""
        raise NotImplementedError(
            "Term.substitute() is abstract. Subclasses MUST implement variable substitution. "
            "Replaces all occurrences of variable with replacement term. "
            "Must handle capture-avoiding substitution for proper semantics."
        )
    
    def to_string(self) -> str:
        """String representation"""
        raise NotImplementedError(
            "Term.to_string() is abstract. Subclasses MUST return readable string representation. "
            "Variables return 'x', constants return 'a', functions return 'f(x, y)', etc."
        )


@dataclass
class Variable(Term):
    """
    Variable x, y, z, ...
    
    Ranges over domain elements
    """
    
    name: str = ""
    
    def __post_init__(self):
        super().__post_init__()
        if not self.name:
            self.name = f"x{uuid.uuid4().hex[:4]}"
    
    def variables(self) -> Set[str]:
        return {self.name}
    
    def substitute(self, var: str, replacement: Term) -> Term:
        if self.name == var:
            return replacement
        return self
    
    def to_string(self) -> str:
        return self.name


@dataclass
class Constant(Term):
    """
    Constant a, b, c, ...
    
    Denotes specific domain element
    """
    
    symbol: str = ""
    
    def __post_init__(self):
        super().__post_init__()
        if not self.symbol:
            self.symbol = f"a{uuid.uuid4().hex[:4]}"
    
    def variables(self) -> Set[str]:
        return set()
    
    def substitute(self, var: str, replacement: Term) -> Term:
        return self
    
    def to_string(self) -> str:
        return self.symbol


@dataclass
class FunctionApplication(Term):
    """
    Function application f(t₁, ..., tₙ)
    
    Apply function symbol to terms
    """
    
    function_symbol: str = ""
    arguments: List[Term] = field(default_factory=list)
    
    def __post_init__(self):
        super().__post_init__()
        if not self.function_symbol:
            self.function_symbol = f"f{uuid.uuid4().hex[:4]}"
    
    def variables(self) -> Set[str]:
        result = set()
        for arg in self.arguments:
            result |= arg.variables()
        return result
    
    def substitute(self, var: str, replacement: Term) -> Term:
        new_args = [arg.substitute(var, replacement) for arg in self.arguments]
        return FunctionApplication(
            term_id="",
            function_symbol=self.function_symbol,
            arguments=new_args
        )
    
    def to_string(self) -> str:
        if not self.arguments:
            return self.function_symbol
        args_str = ", ".join(arg.to_string() for arg in self.arguments)
        return f"{self.function_symbol}({args_str})"


@dataclass
class Predicate:
    """
    Predicate symbol P, Q, R, ...
    
    Relations on domain
    """
    
    predicate_id: str
    symbol: str = ""
    arity: int = 1
    
    def __post_init__(self):
        if not self.predicate_id:
            self.predicate_id = f"pred_{uuid.uuid4().hex[:8]}"
        if not self.symbol:
            self.symbol = f"P{uuid.uuid4().hex[:4]}"
    
    def to_string(self) -> str:
        return f"{self.symbol}/{self.arity}"


@dataclass
class AtomicFormula:
    """
    Atomic formula P(t₁, ..., tₙ)
    
    Predicate applied to terms
    """
    
    formula_id: str
    predicate: Predicate = None
    terms: List[Term] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.formula_id:
            self.formula_id = f"atomic_{uuid.uuid4().hex[:8]}"
    
    def free_variables(self) -> Set[str]:
        """Get free variables"""
        result = set()
        for term in self.terms:
            result |= term.variables()
        return result
    
    def substitute(self, var: str, replacement: Term) -> 'AtomicFormula':
        """Substitute variable in all terms"""
        new_terms = [term.substitute(var, replacement) for term in self.terms]
        return AtomicFormula(
            formula_id="",
            predicate=self.predicate,
            terms=new_terms
        )
    
    def to_string(self) -> str:
        if not self.terms:
            return self.predicate.symbol
        terms_str = ", ".join(term.to_string() for term in self.terms)
        return f"{self.predicate.symbol}({terms_str})"


@dataclass
class FOLFormula:
    """
    Abstract first-order formula
    
    Base class for all FOL formulas
    """
    
    formula_id: str
    
    def __post_init__(self):
        if not self.formula_id:
            self.formula_id = f"fol_{uuid.uuid4().hex[:8]}"
    
    def free_variables(self) -> Set[str]:
        """Get free variables"""
        raise NotImplementedError(
            "FOLFormula.free_variables() is abstract. Subclasses MUST extract unquantified variables. "
            "Variables are free if not bound by quantifier. Used for type checking and substitution."
        )
    
    def bound_variables(self) -> Set[str]:
        """Get bound variables"""
        raise NotImplementedError(
            "FOLFormula.bound_variables() is abstract. Subclasses MUST extract quantified variables. "
            "Variables are bound if under scope of ∀ or ∃ quantifier. Important for capture avoidance."
        )
    
    def to_string(self) -> str:
        """String representation"""
        raise NotImplementedError(
            "FOLFormula.to_string() is abstract. Subclasses MUST return readable string representation. "
            "Use logical symbols: ¬, ∧, ∨, →, ↔, ∀, ∃. Format: ∀x. P(x) ∧ Q(x), etc."
        )
    """
    Negation ¬φ
    """
    
    subformula: FOLFormula = None
    
    def free_variables(self) -> Set[str]:
        return self.subformula.free_variables() if self.subformula else set()
    
    def bound_variables(self) -> Set[str]:
        return self.subformula.bound_variables() if self.subformula else set()
    
    def to_string(self) -> str:
        return f"¬{self.subformula.to_string()}" if self.subformula else "¬?"


@dataclass
class FOLConjunction(FOLFormula):
    """
    Conjunction φ ∧ ψ
    """
    
    left: FOLFormula = None
    right: FOLFormula = None
    
    def free_variables(self) -> Set[str]:
        left_vars = self.left.free_variables() if self.left else set()
        right_vars = self.right.free_variables() if self.right else set()
        return left_vars | right_vars
    
    def bound_variables(self) -> Set[str]:
        left_vars = self.left.bound_variables() if self.left else set()
        right_vars = self.right.bound_variables() if self.right else set()
        return left_vars | right_vars
    
    def to_string(self) -> str:
        left_str = self.left.to_string() if self.left else "?"
        right_str = self.right.to_string() if self.right else "?"
        return f"({left_str} ∧ {right_str})"


@dataclass
class FOLDisjunction(FOLFormula):
    """
    Disjunction φ ∨ ψ
    """
    
    left: FOLFormula = None
    right: FOLFormula = None
    
    def free_variables(self) -> Set[str]:
        left_vars = self.left.free_variables() if self.left else set()
        right_vars = self.right.free_variables() if self.right else set()
        return left_vars | right_vars
    
    def bound_variables(self) -> Set[str]:
        left_vars = self.left.bound_variables() if self.left else set()
        right_vars = self.right.bound_variables() if self.right else set()
        return left_vars | right_vars
    
    def to_string(self) -> str:
        left_str = self.left.to_string() if self.left else "?"
        right_str = self.right.to_string() if self.right else "?"
        return f"({left_str} ∨ {right_str})"


@dataclass
class FirstOrderLogicModule:
    """
    Main module for first-order logic operations
    """
    
    module_id: str
    
    # Symbol registries
    variables: Dict[str, Variable] = field(default_factory=dict)
    constants: Dict[str, Constant] = field(default_factory=dict)
    functions: Dict[str, str] = field(default_factory=dict)
    predicates: Dict[str, Predicate] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"fol_{uuid.uuid4().hex[:8]}"
    
    def create_variable(self, name: str) -> Variable:
        """Create or retrieve variable"""
        if name in self.variables:
            return self.variables[name]
        var = Variable(term_id="", name=name)
        self.variables[name] = var
        return var
    
    def create_constant(self, symbol: str) -> Constant:
        """Create or retrieve constant"""
        if symbol in self.constants:
            return self.constants[symbol]
        const = Constant(term_id="", symbol=symbol)
        self.constants[symbol] = const
        return const
    
    def create_predicate(self, symbol: str, arity: int) -> Predicate:
        """Create or retrieve predicate"""
        key = f"{symbol}/{arity}"
        if key in self.predicates:
            return self.predicates[key]
        pred = Predicate(predicate_id="", symbol=symbol, arity=arity)
        self.predicates[key] = pred
        return pred
    
    def create_atomic(self, predicate: Predicate, terms: List[Term]) -> AtomicFormula:
        """Create atomic formula"""
        return AtomicFormula(
            formula_id="",
            predicate=predicate,
            terms=terms
        )
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'variables': len(self.variables),
            'constants': len(self.constants),
            'predicates': len(self.predicates),
        }


__all__ = [
    'FirstOrderLogicModule',
    'Term',
    'Variable',
    'Constant',
    'FunctionApplication',
    'Predicate',
    'AtomicFormula',
    'FOLFormula',
]
