"""
Logical Equivalence
===================

Equivalence, entailment, and compactness.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
import uuid
from itertools import product


@dataclass
class LogicalEquivalence:
    """
    Logical equivalence φ ≡ ψ
    
    φ and ψ have same truth value in all models
    """
    
    equiv_id: str
    formula1: Any = None
    formula2: Any = None
    
    def __post_init__(self):
        if not self.equiv_id:
            self.equiv_id = f"equiv_{uuid.uuid4().hex[:8]}"
    
    def check(self) -> bool:
        """
        φ ≡ ψ iff ∀v. v(φ) = v(ψ)
        """
        if not self.formula1 or not self.formula2:
            return False
        
        # Get all atoms from both formulas
        atoms = sorted(list(self.formula1.atoms() | self.formula2.atoms()))
        
        # Check all assignments
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            v1 = self.formula1.evaluate(assignment)
            v2 = self.formula2.evaluate(assignment)
            if v1 != v2:
                return False
        
        return True
    
    def find_counterexample(self) -> Optional[Dict[str, bool]]:
        """Find assignment where φ and ψ differ"""
        if not self.formula1 or not self.formula2:
            return None
        
        atoms = sorted(list(self.formula1.atoms() | self.formula2.atoms()))
        
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            v1 = self.formula1.evaluate(assignment)
            v2 = self.formula2.evaluate(assignment)
            if v1 != v2:
                return assignment
        
        return None


@dataclass
class Tautology:
    """
    Tautology ⊨ φ
    
    Formula true in all models
    """
    
    tautology_id: str
    formula: Any = None
    
    def __post_init__(self):
        if not self.tautology_id:
            self.tautology_id = f"tautology_{uuid.uuid4().hex[:8]}"
    
    def check(self) -> bool:
        """
        ⊨ φ iff ∀v. v ⊨ φ
        """
        if not self.formula:
            return False
        
        atoms = sorted(list(self.formula.atoms()))
        
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            if not self.formula.evaluate(assignment):
                return False
        
        return True
    
    def examples(self) -> List[str]:
        """Classic tautologies"""
        return [
            "p ∨ ¬p (excluded middle)",
            "¬(p ∧ ¬p) (non-contradiction)",
            "(p → q) ≡ (¬p ∨ q)",
            "(p ∧ q) → p (simplification)",
        ]


@dataclass
class Contradiction:
    """
    Contradiction (unsatisfiable)
    
    Formula false in all models
    """
    
    contradiction_id: str
    formula: Any = None
    
    def __post_init__(self):
        if not self.contradiction_id:
            self.contradiction_id = f"contradiction_{uuid.uuid4().hex[:8]}"
    
    def check(self) -> bool:
        """
        φ is contradiction iff ∀v. v ⊭ φ
        """
        if not self.formula:
            return False
        
        atoms = sorted(list(self.formula.atoms()))
        
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            if self.formula.evaluate(assignment):
                return False
        
        return True
    
    def is_equivalent_to_negated_tautology(self) -> bool:
        """
        φ is contradiction iff ¬φ is tautology
        """
        return True


@dataclass
class Contingency:
    """
    Contingency
    
    Formula that is neither tautology nor contradiction
    """
    
    contingency_id: str
    formula: Any = None
    
    def __post_init__(self):
        if not self.contingency_id:
            self.contingency_id = f"contingency_{uuid.uuid4().hex[:8]}"
    
    def check(self) -> bool:
        """
        φ is contingent iff ∃v. v ⊨ φ and ∃v'. v' ⊭ φ
        """
        if not self.formula:
            return False
        
        atoms = sorted(list(self.formula.atoms()))
        
        has_true = False
        has_false = False
        
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            if self.formula.evaluate(assignment):
                has_true = True
            else:
                has_false = True
        
        return has_true and has_false


@dataclass
class LogicalEntailment:
    """
    Logical entailment Γ ⊨ φ
    
    φ true in all models of Γ
    """
    
    entailment_id: str
    
    # Premises Γ
    premises: List[Any] = field(default_factory=list)
    
    # Conclusion φ
    conclusion: Any = None
    
    def __post_init__(self):
        if not self.entailment_id:
            self.entailment_id = f"entailment_{uuid.uuid4().hex[:8]}"
    
    def check(self) -> bool:
        """
        Γ ⊨ φ iff ∀v. (v ⊨ Γ ⟹ v ⊨ φ)
        """
        if not self.conclusion:
            return False
        
        # Get all atoms
        atoms = set()
        for premise in self.premises:
            atoms |= premise.atoms()
        if self.conclusion:
            atoms |= self.conclusion.atoms()
        atoms = sorted(list(atoms))
        
        # Check all assignments
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            
            # Check if assignment satisfies all premises
            satisfies_premises = all(
                premise.evaluate(assignment)
                for premise in self.premises
            )
            
            # If satisfies premises, must satisfy conclusion
            if satisfies_premises:
                if not self.conclusion.evaluate(assignment):
                    return False
        
        return True
    
    def deduction_theorem(self) -> str:
        """
        Γ, φ ⊨ ψ iff Γ ⊨ (φ → ψ)
        """
        return "Deduction theorem"


@dataclass
class Compactness:
    """
    Compactness theorem
    
    Γ ⊨ φ iff Γ₀ ⊨ φ for some finite Γ₀ ⊆ Γ
    """
    
    compactness_id: str
    
    def __post_init__(self):
        if not self.compactness_id:
            self.compactness_id = f"compactness_{uuid.uuid4().hex[:8]}"
    
    def statement(self) -> str:
        """
        Compactness theorem for propositional logic
        """
        return "If Γ ⊨ φ, then Γ₀ ⊨ φ for some finite Γ₀ ⊆ Γ"
    
    def satisfiability_version(self) -> str:
        """
        Γ satisfiable iff every finite Γ₀ ⊆ Γ satisfiable
        """
        return "Γ has model iff every finite subset has model"
    
    def proof_via_konigs_lemma(self) -> str:
        """
        Proved using König's lemma on infinite trees
        """
        return "Proof uses König's lemma"


__all__ = [
    'LogicalEquivalence',
    'Tautology',
    'Contradiction',
    'Contingency',
    'LogicalEntailment',
    'Compactness',
]
