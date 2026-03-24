"""
First-Order Semantics
=====================

Structures, interpretations, and satisfaction.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class Domain:
    """
    Domain of discourse D
    
    Non-empty set of elements
    """
    
    domain_id: str
    
    # Elements in domain
    elements: Set[Any] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.domain_id:
            self.domain_id = f"domain_{uuid.uuid4().hex[:8]}"
    
    def add_element(self, element: Any) -> None:
        """Add element to domain"""
        self.elements.add(element)
    
    def is_nonempty(self) -> bool:
        """Domain must be non-empty"""
        return len(self.elements) > 0
    
    def cardinality(self) -> int:
        """Size of domain"""
        return len(self.elements)


@dataclass
class Interpretation:
    """
    Interpretation ℐ
    
    Maps symbols to semantic values
    """
    
    interpretation_id: str
    domain: Domain = None
    
    # Map constants to domain elements
    constant_map: Dict[str, Any] = field(default_factory=dict)
    
    # Map function symbols to functions
    function_map: Dict[str, Callable] = field(default_factory=dict)
    
    # Map predicates to relations (sets of tuples)
    predicate_map: Dict[str, Set[tuple]] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.interpretation_id:
            self.interpretation_id = f"interp_{uuid.uuid4().hex[:8]}"
    
    def interpret_constant(self, symbol: str) -> Any:
        """
        ℐ(c) ∈ D
        """
        return self.constant_map.get(symbol)
    
    def interpret_function(self, symbol: str, args: List[Any]) -> Any:
        """
        ℐ(f): Dⁿ → D
        """
        func = self.function_map.get(symbol)
        if func:
            return func(*args)
        return None
    
    def interpret_predicate(self, symbol: str, args: tuple) -> bool:
        """
        ℐ(P) ⊆ Dⁿ
        
        Check if tuple in relation
        """
        relation = self.predicate_map.get(symbol, set())
        return args in relation


@dataclass
class Assignment:
    """
    Variable assignment α
    
    Maps variables to domain elements
    """
    
    assignment_id: str
    
    # Map variable names to domain elements
    mapping: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.assignment_id:
            self.assignment_id = f"assign_{uuid.uuid4().hex[:8]}"
    
    def assign(self, var: str, value: Any) -> None:
        """α(x) = d"""
        self.mapping[var] = value
    
    def get(self, var: str) -> Any:
        """Get assigned value"""
        return self.mapping.get(var)
    
    def variant(self, var: str, value: Any) -> 'Assignment':
        """
        Create variant α[x↦d]
        
        Same as α except x maps to d
        """
        new_assignment = Assignment(assignment_id="")
        new_assignment.mapping = self.mapping.copy()
        new_assignment.mapping[var] = value
        return new_assignment


@dataclass
class Structure:
    """
    First-order structure 𝔐 = (D, ℐ)
    
    Domain + interpretation
    """
    
    structure_id: str
    domain: Domain = None
    interpretation: Interpretation = None
    
    def __post_init__(self):
        if not self.structure_id:
            self.structure_id = f"structure_{uuid.uuid4().hex[:8]}"
    
    def evaluate_term(self, term: Any, assignment: Assignment) -> Any:
        """
        Evaluate term t under assignment α
        
        ⟦t⟧^{𝔐,α}
        """
        if hasattr(term, 'name'):  # Variable
            return assignment.get(term.name)
        elif hasattr(term, 'symbol'):  # Constant
            return self.interpretation.interpret_constant(term.symbol)
        elif hasattr(term, 'function_symbol'):  # Function
            arg_values = [
                self.evaluate_term(arg, assignment)
                for arg in term.arguments
            ]
            return self.interpretation.interpret_function(
                term.function_symbol,
                arg_values
            )
        return None
    
    def is_finite(self) -> bool:
        """Check if domain is finite"""
        return self.domain.cardinality() < float('inf') if self.domain else False


@dataclass
class Satisfaction:
    """
    Satisfaction relation 𝔐, α ⊨ φ
    
    Formula φ is true in structure 𝔐 under assignment α
    """
    
    satisfaction_id: str
    structure: Structure = None
    
    def __post_init__(self):
        if not self.satisfaction_id:
            self.satisfaction_id = f"satisfaction_{uuid.uuid4().hex[:8]}"
    
    def satisfies_atomic(self, formula: Any, assignment: Assignment) -> bool:
        """
        𝔐, α ⊨ P(t₁,...,tₙ)
        
        iff (⟦t₁⟧,...,⟦tₙ⟧) ∈ ℐ(P)
        """
        if not self.structure or not formula:
            return False
        
        # Evaluate all terms
        values = tuple(
            self.structure.evaluate_term(term, assignment)
            for term in formula.terms
        )
        
        # Check if tuple in predicate's relation
        return self.structure.interpretation.interpret_predicate(
            formula.predicate.symbol,
            values
        )
    
    def satisfies_universal(self, quantifier: Any, assignment: Assignment) -> bool:
        """
        𝔐, α ⊨ ∀x.φ
        
        iff 𝔐, α[x↦d] ⊨ φ for all d ∈ D
        """
        if not self.structure or not self.structure.domain:
            return False
        
        for element in self.structure.domain.elements:
            variant = assignment.variant(quantifier.variable, element)
            if not self.satisfies(quantifier.body, variant):
                return False
        
        return True
    
    def satisfies_existential(self, quantifier: Any, assignment: Assignment) -> bool:
        """
        𝔐, α ⊨ ∃x.φ
        
        iff 𝔐, α[x↦d] ⊨ φ for some d ∈ D
        """
        if not self.structure or not self.structure.domain:
            return False
        
        for element in self.structure.domain.elements:
            variant = assignment.variant(quantifier.variable, element)
            if self.satisfies(quantifier.body, variant):
                return True
        
        return False
    
    def satisfies(self, formula: Any, assignment: Assignment) -> bool:
        """
        General satisfaction check
        """
        # Simplified - would dispatch based on formula type
        return False


@dataclass
class FOLModel:
    """
    Model of formula/theory
    
    Structure that satisfies formula
    """
    
    model_id: str
    structure: Structure = None
    formula: Any = None
    
    def __post_init__(self):
        if not self.model_id:
            self.model_id = f"model_{uuid.uuid4().hex[:8]}"
    
    def is_model(self) -> bool:
        """
        𝔐 ⊨ φ
        
        For sentences (closed formulas)
        """
        if not self.structure or not self.formula:
            return False
        
        # For sentence, assignment doesn't matter
        satisfaction = Satisfaction(satisfaction_id="", structure=self.structure)
        assignment = Assignment(assignment_id="")
        
        return satisfaction.satisfies(self.formula, assignment)
    
    def model_size(self) -> int:
        """Size of model's domain"""
        return self.structure.domain.cardinality() if self.structure and self.structure.domain else 0


__all__ = [
    'Structure',
    'Domain',
    'Interpretation',
    'Assignment',
    'Satisfaction',
    'FOLModel',
]
