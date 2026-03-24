"""
Normal Forms
============

CNF, DNF, and transformation algorithms.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
import uuid


@dataclass
class LiteralForm:
    """
    Literal: p or ¬p
    
    Atomic proposition or its negation
    """
    
    literal_id: str
    atom: str
    negated: bool = False
    
    def __post_init__(self):
        if not self.literal_id:
            self.literal_id = f"literal_{uuid.uuid4().hex[:8]}"
    
    def to_string(self) -> str:
        if self.negated:
            return f"¬{self.atom}"
        return self.atom
    
    def negate(self) -> 'LiteralForm':
        """Return negated literal"""
        return LiteralForm(
            literal_id="",
            atom=self.atom,
            negated=not self.negated
        )


@dataclass
class ClauseForm:
    """
    Clause: disjunction of literals
    
    ℓ₁ ∨ ℓ₂ ∨ ... ∨ ℓₙ
    """
    
    clause_id: str
    literals: List[LiteralForm] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.clause_id:
            self.clause_id = f"clause_{uuid.uuid4().hex[:8]}"
    
    def to_string(self) -> str:
        if not self.literals:
            return "⊥"  # Empty clause (false)
        return " ∨ ".join(lit.to_string() for lit in self.literals)
    
    def is_unit(self) -> bool:
        """Single literal clause"""
        return len(self.literals) == 1
    
    def is_empty(self) -> bool:
        """Empty clause (contradiction)"""
        return len(self.literals) == 0


@dataclass
class CNF:
    """
    Conjunctive Normal Form
    
    (ℓ₁₁ ∨ ... ∨ ℓ₁ₙ₁) ∧ (ℓ₂₁ ∨ ... ∨ ℓ₂ₙ₂) ∧ ...
    
    Conjunction of clauses (disjunctions of literals)
    """
    
    cnf_id: str
    clauses: List[ClauseForm] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.cnf_id:
            self.cnf_id = f"cnf_{uuid.uuid4().hex[:8]}"
    
    def to_string(self) -> str:
        if not self.clauses:
            return "⊤"  # Empty CNF (true)
        clause_strings = [f"({clause.to_string()})" for clause in self.clauses]
        return " ∧ ".join(clause_strings)
    
    def num_clauses(self) -> int:
        """Number of clauses"""
        return len(self.clauses)
    
    def num_literals(self) -> int:
        """Total number of literals"""
        return sum(len(clause.literals) for clause in self.clauses)
    
    def is_horn(self) -> bool:
        """
        Horn formula: ≤1 positive literal per clause
        """
        for clause in self.clauses:
            positive_count = sum(1 for lit in clause.literals if not lit.negated)
            if positive_count > 1:
                return False
        return True


@dataclass
class DNF:
    """
    Disjunctive Normal Form
    
    (ℓ₁₁ ∧ ... ∧ ℓ₁ₙ₁) ∨ (ℓ₂₁ ∧ ... ∧ ℓ₂ₙ₂) ∨ ...
    
    Disjunction of conjunctions of literals
    """
    
    dnf_id: str
    
    # Each term is a conjunction of literals
    terms: List[List[LiteralForm]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.dnf_id:
            self.dnf_id = f"dnf_{uuid.uuid4().hex[:8]}"
    
    def to_string(self) -> str:
        if not self.terms:
            return "⊥"  # Empty DNF (false)
        
        term_strings = []
        for term in self.terms:
            if not term:
                term_strings.append("⊤")
            else:
                term_strings.append(" ∧ ".join(lit.to_string() for lit in term))
        
        return " ∨ ".join(f"({t})" for t in term_strings)
    
    def num_terms(self) -> int:
        """Number of disjunctive terms"""
        return len(self.terms)


@dataclass
class NormalForm:
    """
    Normal form conversion utilities
    """
    
    converter_id: str
    
    def __post_init__(self):
        if not self.converter_id:
            self.converter_id = f"converter_{uuid.uuid4().hex[:8]}"
    
    def to_nnf(self, formula: Any) -> Any:
        """
        Convert to Negation Normal Form
        
        Push negations to atoms using De Morgan's laws
        """
        # Simplified - would implement full NNF conversion
        return formula
    
    def distribute_or_over_and(self, left: Any, right: Any) -> Any:
        """
        (φ ∨ (ψ ∧ χ)) ≡ (φ ∨ ψ) ∧ (φ ∨ χ)
        """
        # Simplified distribution
        return None
    
    def distribute_and_over_or(self, left: Any, right: Any) -> Any:
        """
        (φ ∧ (ψ ∨ χ)) ≡ (φ ∧ ψ) ∨ (φ ∧ χ)
        """
        # Simplified distribution
        return None


@dataclass
class TseitinTransformation:
    """
    Tseitin transformation
    
    Convert formula to equisatisfiable CNF in linear time
    """
    
    tseitin_id: str
    
    # Auxiliary variables introduced
    aux_vars: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.tseitin_id:
            self.tseitin_id = f"tseitin_{uuid.uuid4().hex[:8]}"
    
    def transform(self, formula: Any) -> CNF:
        """
        Transform φ to equisatisfiable CNF
        
        Introduce auxiliary variables for subformulas
        """
        cnf = CNF(cnf_id="")
        # Simplified - would implement full Tseitin transformation
        return cnf
    
    def encode_and(self, aux: str, left: str, right: str) -> List[ClauseForm]:
        """
        Encode aux ↔ (left ∧ right)
        
        Clauses: (¬aux ∨ left), (¬aux ∨ right), (aux ∨ ¬left ∨ ¬right)
        """
        clauses = []
        
        # ¬aux ∨ left
        clauses.append(ClauseForm(
            clause_id="",
            literals=[
                LiteralForm(literal_id="", atom=aux, negated=True),
                LiteralForm(literal_id="", atom=left, negated=False)
            ]
        ))
        
        # ¬aux ∨ right
        clauses.append(ClauseForm(
            clause_id="",
            literals=[
                LiteralForm(literal_id="", atom=aux, negated=True),
                LiteralForm(literal_id="", atom=right, negated=False)
            ]
        ))
        
        # aux ∨ ¬left ∨ ¬right
        clauses.append(ClauseForm(
            clause_id="",
            literals=[
                LiteralForm(literal_id="", atom=aux, negated=False),
                LiteralForm(literal_id="", atom=left, negated=True),
                LiteralForm(literal_id="", atom=right, negated=True)
            ]
        ))
        
        return clauses
    
    def encode_or(self, aux: str, left: str, right: str) -> List[ClauseForm]:
        """
        Encode aux ↔ (left ∨ right)
        
        Clauses: (aux ∨ ¬left), (aux ∨ ¬right), (¬aux ∨ left ∨ right)
        """
        clauses = []
        
        # aux ∨ ¬left
        clauses.append(ClauseForm(
            clause_id="",
            literals=[
                LiteralForm(literal_id="", atom=aux, negated=False),
                LiteralForm(literal_id="", atom=left, negated=True)
            ]
        ))
        
        # aux ∨ ¬right
        clauses.append(ClauseForm(
            clause_id="",
            literals=[
                LiteralForm(literal_id="", atom=aux, negated=False),
                LiteralForm(literal_id="", atom=right, negated=True)
            ]
        ))
        
        # ¬aux ∨ left ∨ right
        clauses.append(ClauseForm(
            clause_id="",
            literals=[
                LiteralForm(literal_id="", atom=aux, negated=True),
                LiteralForm(literal_id="", atom=left, negated=False),
                LiteralForm(literal_id="", atom=right, negated=False)
            ]
        ))
        
        return clauses


__all__ = [
    'NormalForm',
    'CNF',
    'DNF',
    'LiteralForm',
    'ClauseForm',
    'TseitinTransformation',
]
