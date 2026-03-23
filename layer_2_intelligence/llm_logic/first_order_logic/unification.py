"""
Unification
===========

Unification algorithm for first-order terms.
"""

from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, field
import uuid


@dataclass
class UnificationFailure:
    """
    Unification failure
    
    Terms cannot be unified
    """
    
    failure_id: str
    reason: str = ""
    term1: Any = None
    term2: Any = None
    
    def __post_init__(self):
        if not self.failure_id:
            self.failure_id = f"failure_{uuid.uuid4().hex[:8]}"
    
    def to_string(self) -> str:
        return f"Cannot unify: {self.reason}"


@dataclass
class OccursCheck:
    """
    Occurs check
    
    Prevents cyclic substitutions
    """
    
    check_id: str
    
    def __post_init__(self):
        if not self.check_id:
            self.check_id = f"occurs_{uuid.uuid4().hex[:8]}"
    
    def occurs_in(self, var: str, term: Any) -> bool:
        """
        Check if variable x occurs in term t
        
        Prevents x ↦ f(x) (infinite term)
        """
        if not term:
            return False
        
        # Variable
        if hasattr(term, 'name'):
            return term.name == var
        
        # Constant
        if hasattr(term, 'symbol') and not hasattr(term, 'arguments'):
            return False
        
        # Function application
        if hasattr(term, 'arguments'):
            for arg in term.arguments:
                if self.occurs_in(var, arg):
                    return True
        
        return False


@dataclass
class SubstitutionComposition:
    """
    Composition of substitutions
    
    (σ ∘ θ)(x) = σ(θ(x))
    """
    
    composition_id: str
    
    def __post_init__(self):
        if not self.composition_id:
            self.composition_id = f"composition_{uuid.uuid4().hex[:8]}"
    
    def compose(self, sigma: Dict[str, Any], theta: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compose σ ∘ θ
        """
        result = {}
        
        # Apply σ to range of θ
        for var, term in theta.items():
            result[var] = self.apply_substitution(sigma, term)
        
        # Add mappings from σ not in θ
        for var, term in sigma.items():
            if var not in theta:
                result[var] = term
        
        return result
    
    def apply_substitution(self, subst: Dict[str, Any], term: Any) -> Any:
        """Apply substitution to term"""
        # Simplified - would implement full application
        return term


@dataclass
class MostGeneralUnifier:
    """
    Most general unifier (mgu)
    
    Most general substitution that unifies terms
    """
    
    mgu_id: str
    
    # The MGU substitution
    substitution: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.mgu_id:
            self.mgu_id = f"mgu_{uuid.uuid4().hex[:8]}"
    
    def is_more_general_than(self, other: Dict[str, Any]) -> bool:
        """
        σ is more general than θ if θ = τ ∘ σ for some τ
        """
        # Would check generality
        return True
    
    def apply(self, term: Any) -> Any:
        """Apply MGU to term"""
        # Would apply substitution
        return term


@dataclass
class UnificationAlgorithm:
    """
    Unification algorithm
    
    Robinson's unification algorithm
    """
    
    algorithm_id: str
    occurs_check: OccursCheck = None
    
    def __post_init__(self):
        if not self.algorithm_id:
            self.algorithm_id = f"unify_algo_{uuid.uuid4().hex[:8]}"
        if not self.occurs_check:
            self.occurs_check = OccursCheck(check_id="")
    
    def unify(self, term1: Any, term2: Any) -> Optional[Dict[str, Any]]:
        """
        Unify two terms
        
        Returns MGU or None if unification fails
        """
        return self._unify_recursive(term1, term2, {})
    
    def _unify_recursive(
        self,
        term1: Any,
        term2: Any,
        subst: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Recursive unification
        """
        # Apply current substitution
        t1 = self._apply_subst(subst, term1)
        t2 = self._apply_subst(subst, term2)
        
        # Same term
        if self._same_term(t1, t2):
            return subst
        
        # t1 is variable
        if self._is_variable(t1):
            if self.occurs_check.occurs_in(self._var_name(t1), t2):
                return None  # Occurs check fails
            new_subst = subst.copy()
            new_subst[self._var_name(t1)] = t2
            return new_subst
        
        # t2 is variable
        if self._is_variable(t2):
            if self.occurs_check.occurs_in(self._var_name(t2), t1):
                return None  # Occurs check fails
            new_subst = subst.copy()
            new_subst[self._var_name(t2)] = t1
            return new_subst
        
        # Both are function applications
        if self._is_function(t1) and self._is_function(t2):
            # Different function symbols
            if t1.function_symbol != t2.function_symbol:
                return None
            
            # Different arities
            if len(t1.arguments) != len(t2.arguments):
                return None
            
            # Unify arguments
            current_subst = subst
            for arg1, arg2 in zip(t1.arguments, t2.arguments):
                current_subst = self._unify_recursive(arg1, arg2, current_subst)
                if current_subst is None:
                    return None
            
            return current_subst
        
        # Cannot unify
        return None
    
    def _is_variable(self, term: Any) -> bool:
        """Check if term is variable"""
        return hasattr(term, 'name') and not hasattr(term, 'symbol')
    
    def _is_function(self, term: Any) -> bool:
        """Check if term is function application"""
        return hasattr(term, 'function_symbol') and hasattr(term, 'arguments')
    
    def _var_name(self, term: Any) -> str:
        """Get variable name"""
        return term.name if hasattr(term, 'name') else ""
    
    def _same_term(self, term1: Any, term2: Any) -> bool:
        """Check if terms are identical"""
        # Simplified equality check
        return term1 == term2
    
    def _apply_subst(self, subst: Dict[str, Any], term: Any) -> Any:
        """Apply substitution to term"""
        if self._is_variable(term):
            var_name = self._var_name(term)
            if var_name in subst:
                return subst[var_name]
        return term


@dataclass
class Unification:
    """
    Unification interface
    """
    
    unification_id: str
    algorithm: UnificationAlgorithm = None
    
    def __post_init__(self):
        if not self.unification_id:
            self.unification_id = f"unification_{uuid.uuid4().hex[:8]}"
        if not self.algorithm:
            self.algorithm = UnificationAlgorithm(algorithm_id="")
    
    def unify_terms(self, term1: Any, term2: Any) -> Optional[MostGeneralUnifier]:
        """
        Unify two terms
        
        Returns MGU or None
        """
        subst = self.algorithm.unify(term1, term2)
        if subst is None:
            return None
        
        mgu = MostGeneralUnifier(mgu_id="", substitution=subst)
        return mgu
    
    def unify_atomic_formulas(
        self,
        formula1: Any,
        formula2: Any
    ) -> Optional[MostGeneralUnifier]:
        """
        Unify two atomic formulas
        
        Must have same predicate
        """
        # Check same predicate
        if not (hasattr(formula1, 'predicate') and hasattr(formula2, 'predicate')):
            return None
        
        if formula1.predicate.symbol != formula2.predicate.symbol:
            return None
        
        if len(formula1.terms) != len(formula2.terms):
            return None
        
        # Unify corresponding terms
        subst = {}
        for t1, t2 in zip(formula1.terms, formula2.terms):
            current_subst = self.algorithm.unify(t1, t2)
            if current_subst is None:
                return None
            # Compose substitutions
            subst.update(current_subst)
        
        return MostGeneralUnifier(mgu_id="", substitution=subst)


__all__ = [
    'Unification',
    'UnificationAlgorithm',
    'MostGeneralUnifier',
    'OccursCheck',
    'UnificationFailure',
    'SubstitutionComposition',
]
