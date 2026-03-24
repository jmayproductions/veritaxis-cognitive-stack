"""
Core Propositional Logic
=========================

Fundamental syntax and formula construction.
"""

from typing import Dict, List, Set, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import uuid


class ConnectiveType(Enum):
    """Logical connectives"""
    NOT = "¬"
    AND = "∧"
    OR = "∨"
    IMPLIES = "→"
    IFF = "↔"


@dataclass
class Formula:
    """
    Abstract propositional formula
    
    Base class for all formulas
    """
    
    formula_id: str
    
    def __post_init__(self):
        if not self.formula_id:
            self.formula_id = f"formula_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        """Evaluate formula under truth assignment"""
        raise NotImplementedError(
            "Formula.evaluate() is abstract. Subclasses MUST implement truth value evaluation. "
            "Takes variable assignment (dict) and returns boolean result. "
            "Example: Atom('p').evaluate({'p': True}) → True"
        )
    
    def to_string(self) -> str:
        """Convert to readable string"""
        raise NotImplementedError(
            "Formula.to_string() is abstract. Subclasses MUST implement string representation. "
            "Should return readable formula with logical symbols (¬, ∧, ∨, →, ↔) or words. "
            "Example: Atom('p').to_string() → 'p'"
        )
    
    def atoms(self) -> Set[str]:
        """Get all atomic propositions"""
        raise NotImplementedError(
            "Formula.atoms() is abstract. Subclasses MUST implement extraction of atomic propositions. "
            "Should return set of all atomic proposition names in the formula. "
            "Example: Conjunction(Atom('p'), Atom('q')).atoms() → {'p', 'q'}"
        )


@dataclass
class Atom(Formula):
    """
    Atomic proposition p, q, r, ...
    
    Basic propositional variable
    """
    
    name: str = ""
    
    def __post_init__(self):
        super().__post_init__()
        if not self.name:
            self.name = f"p{uuid.uuid4().hex[:4]}"
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        """
        v(p) from assignment
        """
        return assignment.get(self.name, False)
    
    def to_string(self) -> str:
        return self.name
    
    def atoms(self) -> Set[str]:
        return {self.name}


@dataclass
class Negation(Formula):
    """
    Negation ¬φ
    
    v(¬φ) = not v(φ)
    """
    
    subformula: Formula = None
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        """
        v(¬φ) = ¬v(φ)
        """
        return not self.subformula.evaluate(assignment)
    
    def to_string(self) -> str:
        return f"¬{self.subformula.to_string()}"
    
    def atoms(self) -> Set[str]:
        return self.subformula.atoms()


@dataclass
class Conjunction(Formula):
    """
    Conjunction φ ∧ ψ
    
    v(φ ∧ ψ) = v(φ) and v(ψ)
    """
    
    left: Formula = None
    right: Formula = None
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        """
        v(φ ∧ ψ) = v(φ) ∧ v(ψ)
        """
        return self.left.evaluate(assignment) and self.right.evaluate(assignment)
    
    def to_string(self) -> str:
        return f"({self.left.to_string()} ∧ {self.right.to_string()})"
    
    def atoms(self) -> Set[str]:
        return self.left.atoms() | self.right.atoms()


@dataclass
class Disjunction(Formula):
    """
    Disjunction φ ∨ ψ
    
    v(φ ∨ ψ) = v(φ) or v(ψ)
    """
    
    left: Formula = None
    right: Formula = None
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        """
        v(φ ∨ ψ) = v(φ) ∨ v(ψ)
        """
        return self.left.evaluate(assignment) or self.right.evaluate(assignment)
    
    def to_string(self) -> str:
        return f"({self.left.to_string()} ∨ {self.right.to_string()})"
    
    def atoms(self) -> Set[str]:
        return self.left.atoms() | self.right.atoms()


@dataclass
class Implication(Formula):
    """
    Implication φ → ψ
    
    v(φ → ψ) = (not v(φ)) or v(ψ)
    """
    
    antecedent: Formula = None
    consequent: Formula = None
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        """
        v(φ → ψ) = ¬v(φ) ∨ v(ψ)
        """
        return (not self.antecedent.evaluate(assignment)) or self.consequent.evaluate(assignment)
    
    def to_string(self) -> str:
        return f"({self.antecedent.to_string()} → {self.consequent.to_string()})"
    
    def atoms(self) -> Set[str]:
        return self.antecedent.atoms() | self.consequent.atoms()
    
    def to_disjunction(self) -> Formula:
        """
        φ → ψ ≡ ¬φ ∨ ψ
        """
        return Disjunction(
            formula_id="",
            left=Negation(formula_id="", subformula=self.antecedent),
            right=self.consequent
        )


@dataclass
class Biconditional(Formula):
    """
    Biconditional φ ↔ ψ
    
    v(φ ↔ ψ) = v(φ) == v(ψ)
    """
    
    left: Formula = None
    right: Formula = None
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        """
        v(φ ↔ ψ) = (v(φ) → v(ψ)) ∧ (v(ψ) → v(φ))
        """
        left_val = self.left.evaluate(assignment)
        right_val = self.right.evaluate(assignment)
        return left_val == right_val
    
    def to_string(self) -> str:
        return f"({self.left.to_string()} ↔ {self.right.to_string()})"
    
    def atoms(self) -> Set[str]:
        return self.left.atoms() | self.right.atoms()
    
    def to_conjunction(self) -> Formula:
        """
        φ ↔ ψ ≡ (φ → ψ) ∧ (ψ → φ)
        """
        return Conjunction(
            formula_id="",
            left=Implication(formula_id="", antecedent=self.left, consequent=self.right),
            right=Implication(formula_id="", antecedent=self.right, consequent=self.left)
        )


@dataclass
class PropositionalLogicModule:
    """
    Main module for propositional logic operations
    """
    
    module_id: str
    
    # Formula registry
    formulas: Dict[str, Formula] = field(default_factory=dict)
    
    # Atom registry
    atoms: Dict[str, Atom] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"prop_logic_{uuid.uuid4().hex[:8]}"
    
    def create_atom(self, name: str) -> Atom:
        """Create or retrieve atomic proposition"""
        if name in self.atoms:
            return self.atoms[name]
        
        atom = Atom(formula_id="", name=name)
        self.atoms[name] = atom
        self.formulas[atom.formula_id] = atom
        return atom
    
    def create_negation(self, phi: Formula) -> Negation:
        """Create negation ¬φ"""
        neg = Negation(formula_id="", subformula=phi)
        self.formulas[neg.formula_id] = neg
        return neg
    
    def create_conjunction(self, phi: Formula, psi: Formula) -> Conjunction:
        """Create conjunction φ ∧ ψ"""
        conj = Conjunction(formula_id="", left=phi, right=psi)
        self.formulas[conj.formula_id] = conj
        return conj
    
    def create_disjunction(self, phi: Formula, psi: Formula) -> Disjunction:
        """Create disjunction φ ∨ ψ"""
        disj = Disjunction(formula_id="", left=phi, right=psi)
        self.formulas[disj.formula_id] = disj
        return disj
    
    def create_implication(self, phi: Formula, psi: Formula) -> Implication:
        """Create implication φ → ψ"""
        impl = Implication(formula_id="", antecedent=phi, consequent=psi)
        self.formulas[impl.formula_id] = impl
        return impl
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'total_formulas': len(self.formulas),
            'atoms': len(self.atoms),
        }


__all__ = [
    'PropositionalLogicModule',
    'Formula',
    'Atom',
    'Negation',
    'Conjunction',
    'Disjunction',
    'Implication',
]
