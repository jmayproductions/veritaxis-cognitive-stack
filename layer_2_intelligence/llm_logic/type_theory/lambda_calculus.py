"""
Lambda Calculus
===============

Untyped and typed lambda calculus.
"""

from typing import Dict, List, Optional, Any, Set as PySet
from dataclasses import dataclass
from enum import Enum
import uuid


class TermType(Enum):
    """Types of lambda terms"""
    VARIABLE = "variable"
    ABSTRACTION = "abstraction"
    APPLICATION = "application"


@dataclass
class LambdaTerm:
    """
    Lambda calculus term
    
    Base class for terms
    """
    term_id: str
    
    # Term type
    term_type: TermType
    
    # Free variables
    free_vars: PySet[str]
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return ""
    
    def alpha_equivalent(self, other: 'LambdaTerm') -> bool:
        """Check α-equivalence"""
        return False


@dataclass
class Variable(LambdaTerm):
    """
    Variable x
    """
    
    def __init__(self, name: str):
        self.name = name
        
        super().__init__(
            term_id=f"var_{uuid.uuid4().hex[:8]}",
            term_type=TermType.VARIABLE,
            free_vars={name}
        )
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return self.name


@dataclass
class Abstraction(LambdaTerm):
    """
    Abstraction λx.t
    
    Function with parameter x and body t
    """
    
    def __init__(self, variable: str, body: LambdaTerm):
        self.variable = variable
        self.body = body
        
        # Free variables: FV(λx.t) = FV(t) \ {x}
        free_vars = body.free_vars - {variable}
        
        super().__init__(
            term_id=f"abs_{uuid.uuid4().hex[:8]}",
            term_type=TermType.ABSTRACTION,
            free_vars=free_vars
        )
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"λ{self.variable}.{self.body.to_string()}"


@dataclass
class Application(LambdaTerm):
    """
    Application f a
    
    Apply function f to argument a
    """
    
    def __init__(self, function: LambdaTerm, argument: LambdaTerm):
        self.function = function
        self.argument = argument
        
        # Free variables: FV(f a) = FV(f) ∪ FV(a)
        free_vars = function.free_vars | argument.free_vars
        
        super().__init__(
            term_id=f"app_{uuid.uuid4().hex[:8]}",
            term_type=TermType.APPLICATION,
            free_vars=free_vars
        )
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"({self.function.to_string()} {self.argument.to_string()})"


class Substitution:
    """
    Substitution t[x := s]
    
    Replace x with s in t
    """
    
    @staticmethod
    def substitute(
        term: LambdaTerm,
        variable: str,
        replacement: LambdaTerm
    ) -> LambdaTerm:
        """Perform substitution t[x := s]"""
        if isinstance(term, Variable):
            if term.name == variable:
                return replacement
            else:
                return term
        
        elif isinstance(term, Abstraction):
            if term.variable == variable:
                # Bound variable, no substitution
                return term
            elif term.variable not in replacement.free_vars:
                # Safe to substitute in body
                new_body = Substitution.substitute(
                    term.body, variable, replacement
                )
                return Abstraction(term.variable, new_body)
            else:
                # Need α-conversion to avoid capture
                return term
        
        elif isinstance(term, Application):
            new_func = Substitution.substitute(
                term.function, variable, replacement
            )
            new_arg = Substitution.substitute(
                term.argument, variable, replacement
            )
            return Application(new_func, new_arg)
        
        return term


class BetaReduction:
    """
    β-reduction
    
    (λx.t) s →β t[x := s]
    """
    
    @staticmethod
    def reduce_once(term: LambdaTerm) -> Optional[LambdaTerm]:
        """Perform one β-reduction step"""
        if isinstance(term, Application):
            if isinstance(term.function, Abstraction):
                # β-redex: (λx.t) s
                return Substitution.substitute(
                    term.function.body,
                    term.function.variable,
                    term.argument
                )
            
            # Try reducing function
            reduced_func = BetaReduction.reduce_once(term.function)
            if reduced_func:
                return Application(reduced_func, term.argument)
            
            # Try reducing argument
            reduced_arg = BetaReduction.reduce_once(term.argument)
            if reduced_arg:
                return Application(term.function, reduced_arg)
        
        elif isinstance(term, Abstraction):
            # Try reducing body
            reduced_body = BetaReduction.reduce_once(term.body)
            if reduced_body:
                return Abstraction(term.variable, reduced_body)
        
        return None
    
    @staticmethod
    def normalize(term: LambdaTerm, max_steps: int = 100) -> LambdaTerm:
        """Reduce to normal form"""
        current = term
        
        for _ in range(max_steps):
            reduced = BetaReduction.reduce_once(current)
            if reduced is None:
                # Normal form reached
                return current
            current = reduced
        
        # Max steps reached
        return current
    
    @staticmethod
    def is_normal_form(term: LambdaTerm) -> bool:
        """Check if term is in normal form"""
        return BetaReduction.reduce_once(term) is None
