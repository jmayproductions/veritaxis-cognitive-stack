"""
Propositional Semantics
========================

Truth assignments, models, and semantic evaluation.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
import uuid
from itertools import product


@dataclass
class TruthAssignment:
    """
    Truth assignment v: Atoms → {T, F}
    
    Maps atomic propositions to truth values
    """
    
    assignment_id: str
    
    # Mapping from atom names to truth values
    values: Dict[str, bool] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.assignment_id:
            self.assignment_id = f"assignment_{uuid.uuid4().hex[:8]}"
    
    def assign(self, atom: str, value: bool) -> None:
        """Set truth value for atom"""
        self.values[atom] = value
    
    def get_value(self, atom: str) -> bool:
        """Get truth value for atom"""
        return self.values.get(atom, False)
    
    def to_string(self) -> str:
        """String representation"""
        items = [f"{atom}={value}" for atom, value in sorted(self.values.items())]
        return "{" + ", ".join(items) + "}"


@dataclass
class TruthTable:
    """
    Truth table for formula
    
    Lists all possible truth assignments and results
    """
    
    table_id: str
    
    # The formula being evaluated
    formula: Any = None  # Formula type
    
    # All atomic propositions
    atoms: List[str] = field(default_factory=list)
    
    # Rows: (assignment, result)
    rows: List[tuple[Dict[str, bool], bool]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.table_id:
            self.table_id = f"table_{uuid.uuid4().hex[:8]}"
    
    def generate(self) -> None:
        """
        Generate all rows of truth table
        
        2^n rows for n atoms
        """
        if not self.formula:
            return
        
        self.atoms = sorted(list(self.formula.atoms()))
        n = len(self.atoms)
        
        # Generate all 2^n assignments
        for values in product([False, True], repeat=n):
            assignment = dict(zip(self.atoms, values))
            result = self.formula.evaluate(assignment)
            self.rows.append((assignment, result))
    
    def count_models(self) -> int:
        """
        Count satisfying assignments
        """
        return sum(1 for _, result in self.rows if result)
    
    def is_tautology(self) -> bool:
        """
        True in all rows
        """
        return all(result for _, result in self.rows)
    
    def is_contradiction(self) -> bool:
        """
        False in all rows
        """
        return all(not result for _, result in self.rows)


@dataclass
class Valuation:
    """
    Semantic valuation function
    
    v: Formula × Assignment → {T, F}
    """
    
    valuation_id: str
    
    def __post_init__(self):
        if not self.valuation_id:
            self.valuation_id = f"valuation_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, formula: Any, assignment: TruthAssignment) -> bool:
        """
        Compute v(φ, assignment)
        """
        return formula.evaluate(assignment.values)
    
    def satisfies(self, assignment: TruthAssignment, formula: Any) -> bool:
        """
        assignment ⊨ φ
        """
        return self.evaluate(formula, assignment)


@dataclass
class ModelChecker:
    """
    Model checking for propositional logic
    
    Determine if assignment is model of formula
    """
    
    checker_id: str
    
    def __post_init__(self):
        if not self.checker_id:
            self.checker_id = f"checker_{uuid.uuid4().hex[:8]}"
    
    def is_model(self, assignment: Dict[str, bool], formula: Any) -> bool:
        """
        Check if assignment ⊨ φ
        """
        return formula.evaluate(assignment)
    
    def find_models(self, formula: Any) -> List[Dict[str, bool]]:
        """
        Find all satisfying assignments
        """
        atoms = sorted(list(formula.atoms()))
        models = []
        
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            if formula.evaluate(assignment):
                models.append(assignment)
        
        return models


@dataclass
class Satisfiability:
    """
    Satisfiability checking
    
    Does there exist v such that v ⊨ φ?
    """
    
    sat_id: str
    formula: Any = None
    
    def __post_init__(self):
        if not self.sat_id:
            self.sat_id = f"sat_{uuid.uuid4().hex[:8]}"
    
    def is_satisfiable(self) -> bool:
        """
        ∃v. v ⊨ φ
        """
        if not self.formula:
            return False
        
        atoms = sorted(list(self.formula.atoms()))
        
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            if self.formula.evaluate(assignment):
                return True
        
        return False
    
    def find_satisfying_assignment(self) -> Optional[Dict[str, bool]]:
        """
        Return satisfying assignment if exists
        """
        if not self.formula:
            return None
        
        atoms = sorted(list(self.formula.atoms()))
        
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            if self.formula.evaluate(assignment):
                return assignment
        
        return None


@dataclass
class Validity:
    """
    Validity checking
    
    Is φ true under all assignments?
    """
    
    validity_id: str
    formula: Any = None
    
    def __post_init__(self):
        if not self.validity_id:
            self.validity_id = f"validity_{uuid.uuid4().hex[:8]}"
    
    def is_valid(self) -> bool:
        """
        ⊨ φ (tautology)
        
        ∀v. v ⊨ φ
        """
        if not self.formula:
            return False
        
        atoms = sorted(list(self.formula.atoms()))
        
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            if not self.formula.evaluate(assignment):
                return False
        
        return True
    
    def find_counterexample(self) -> Optional[Dict[str, bool]]:
        """
        Return assignment where φ is false
        """
        if not self.formula:
            return None
        
        atoms = sorted(list(self.formula.atoms()))
        
        for values in product([False, True], repeat=len(atoms)):
            assignment = dict(zip(atoms, values))
            if not self.formula.evaluate(assignment):
                return assignment
        
        return None


__all__ = [
    'TruthAssignment',
    'TruthTable',
    'Valuation',
    'ModelChecker',
    'Satisfiability',
    'Validity',
]
