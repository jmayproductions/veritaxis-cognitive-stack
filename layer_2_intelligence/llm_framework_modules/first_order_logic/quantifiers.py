"""
Quantifiers
===========

Universal and existential quantification.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
import uuid


@dataclass
class UniversalQuantifier:
    """
    Universal quantifier ∀x. φ
    
    "For all x, φ holds"
    """
    
    quantifier_id: str
    variable: str = ""
    body: Any = None  # FOLFormula
    
    def __post_init__(self):
        if not self.quantifier_id:
            self.quantifier_id = f"forall_{uuid.uuid4().hex[:8]}"
    
    def free_variables(self) -> Set[str]:
        """
        Free variables: FV(∀x.φ) = FV(φ) \ {x}
        """
        if not self.body:
            return set()
        body_free = self.body.free_variables()
        return body_free - {self.variable}
    
    def bound_variables(self) -> Set[str]:
        """
        Bound variables: BV(∀x.φ) = BV(φ) ∪ {x}
        """
        if not self.body:
            return {self.variable}
        return self.body.bound_variables() | {self.variable}
    
    def to_string(self) -> str:
        body_str = self.body.to_string() if self.body else "?"
        return f"∀{self.variable}.{body_str}"
    
    def is_closed(self) -> bool:
        """Sentence: no free variables"""
        return len(self.free_variables()) == 0


@dataclass
class ExistentialQuantifier:
    """
    Existential quantifier ∃x. φ
    
    "There exists x such that φ holds"
    """
    
    quantifier_id: str
    variable: str = ""
    body: Any = None  # FOLFormula
    
    def __post_init__(self):
        if not self.quantifier_id:
            self.quantifier_id = f"exists_{uuid.uuid4().hex[:8]}"
    
    def free_variables(self) -> Set[str]:
        """
        Free variables: FV(∃x.φ) = FV(φ) \ {x}
        """
        if not self.body:
            return set()
        body_free = self.body.free_variables()
        return body_free - {self.variable}
    
    def bound_variables(self) -> Set[str]:
        """
        Bound variables: BV(∃x.φ) = BV(φ) ∪ {x}
        """
        if not self.body:
            return {self.variable}
        return self.body.bound_variables() | {self.variable}
    
    def to_string(self) -> str:
        body_str = self.body.to_string() if self.body else "?"
        return f"∃{self.variable}.{body_str}"
    
    def to_negated_universal(self) -> str:
        """
        ∃x.φ ≡ ¬∀x.¬φ
        """
        return "¬∀x.¬φ"


@dataclass
class QuantifierScope:
    """
    Scope of quantifier
    
    Tracks binding and scope
    """
    
    scope_id: str
    quantifier_var: str = ""
    scope_formula: Any = None
    
    def __post_init__(self):
        if not self.scope_id:
            self.scope_id = f"scope_{uuid.uuid4().hex[:8]}"
    
    def is_in_scope(self, var: str) -> bool:
        """Check if variable is in scope"""
        return var == self.quantifier_var
    
    def alpha_rename(self, new_var: str) -> None:
        """
        α-conversion: rename bound variable
        
        ∀x.φ ≡ ∀y.φ[x/y] (if y not free in φ)
        """
        # Would implement renaming
        pass


@dataclass
class BoundVariable:
    """
    Bound variable occurrence
    
    Variable bound by quantifier
    """
    
    var_id: str
    name: str = ""
    binding_quantifier: Any = None  # Quantifier that binds it
    
    def __post_init__(self):
        if not self.var_id:
            self.var_id = f"bound_{uuid.uuid4().hex[:8]}"
    
    def is_bound_by(self, quantifier: Any) -> bool:
        """Check if bound by specific quantifier"""
        return self.binding_quantifier == quantifier


@dataclass
class FreeVariable:
    """
    Free variable occurrence
    
    Variable not bound by any quantifier
    """
    
    var_id: str
    name: str = ""
    
    def __post_init__(self):
        if not self.var_id:
            self.var_id = f"free_{uuid.uuid4().hex[:8]}"
    
    def can_substitute(self, term: Any) -> bool:
        """
        Check if term can be substituted without capture
        """
        # Would check for variable capture
        return True


@dataclass
class Substitution:
    """
    Substitution φ[x/t]
    
    Replace variable x with term t in φ
    """
    
    substitution_id: str
    
    # Mapping from variables to terms
    mapping: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.substitution_id:
            self.substitution_id = f"subst_{uuid.uuid4().hex[:8]}"
    
    def add(self, var: str, term: Any) -> None:
        """Add variable -> term mapping"""
        self.mapping[var] = term
    
    def apply(self, formula: Any) -> Any:
        """
        Apply substitution to formula
        
        Must avoid variable capture
        """
        # Simplified - would implement full substitution
        return formula
    
    def is_capture_free(self, formula: Any) -> bool:
        """
        Check if substitution is capture-free
        
        No free variable becomes bound
        """
        # Would check for capture
        return True
    
    def compose(self, other: 'Substitution') -> 'Substitution':
        """
        Compose substitutions σ ∘ θ
        """
        result = Substitution(substitution_id="")
        # Would implement composition
        return result


__all__ = [
    'UniversalQuantifier',
    'ExistentialQuantifier',
    'QuantifierScope',
    'BoundVariable',
    'FreeVariable',
    'Substitution',
]
