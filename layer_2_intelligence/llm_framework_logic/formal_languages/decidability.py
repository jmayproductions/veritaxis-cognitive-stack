"""
Decidability and Computability
===============================

Decidable, recognizable, and undecidable problems.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable
from dataclasses import dataclass, field
import uuid
from .core import Language
from .turing_machines import TuringMachine


@dataclass
class DecidableLanguage(Language):
    """
    Decidable language (recursive)
    
    TM halts on all inputs (accepts or rejects)
    """
    
    def is_decidable(self) -> bool:
        """
        Check if language is decidable
        """
        return True
    
    def decider(self) -> Optional[TuringMachine]:
        """
        TM that decides language
        
        Halts on all inputs
        """
        return None
    
    def examples(self) -> List[str]:
        """
        Example decidable languages
        """
        return [
            "Regular languages (DFA)",
            "Context-free languages (CFG membership)",
            "A_DFA = {⟨D,w⟩ : DFA D accepts w}",
            "A_CFG = {⟨G,w⟩ : CFG G generates w}",
            "E_DFA = {⟨D⟩ : L(D) = ∅}",
        ]


@dataclass
class RecursivelyEnumerableLanguage(Language):
    """
    Recursively enumerable (r.e.) language
    
    Recognized by TM (may not halt on rejection)
    """
    
    def is_recognizable(self) -> bool:
        """
        Check if language is recognizable
        """
        return True
    
    def recognizer(self) -> Optional[TuringMachine]:
        """
        TM that recognizes language
        
        Halts and accepts if w ∈ L
        May loop if w ∉ L
        """
        return None
    
    def relationship_to_decidable(self) -> str:
        """
        Decidable ⊊ Recognizable
        
        Decidable languages are subset
        """
        return "Decidable ⟹ recognizable (strict)"
    
    def closure_properties(self) -> List[str]:
        """
        R.E. languages closure
        """
        return [
            "Closed under union",
            "Closed under intersection",
            "Closed under concatenation",
            "Closed under Kleene star",
            "NOT closed under complement",
        ]


@dataclass
class UndecidableProblem:
    """
    Undecidable problem
    
    No algorithm exists
    """
    
    problem_id: str
    name: str
    
    def __post_init__(self):
        if not self.problem_id:
            self.problem_id = f"undecidable_{uuid.uuid4().hex[:8]}"
    
    def examples(self) -> List[str]:
        """
        Classic undecidable problems
        """
        return [
            "Halting problem: does M halt on w?",
            "A_TM = {⟨M,w⟩ : TM M accepts w}",
            "E_TM = {⟨M⟩ : L(M) = ∅}",
            "EQ_TM = {⟨M₁,M₂⟩ : L(M₁) = L(M₂)}",
            "Post Correspondence Problem",
            "Hilbert's 10th problem (Diophantine equations)",
        ]
    
    def halting_problem(self) -> str:
        """
        HALT is undecidable
        """
        return "Halting problem undecidable"
    
    def a_tm_recognizable(self) -> str:
        """
        A_TM is recognizable but not decidable
        """
        return "A_TM recognizable, not decidable"


@dataclass
class RicesTheorem:
    """
    Rice's theorem
    
    All non-trivial properties of r.e. languages undecidable
    """
    
    theorem_id: str
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"rice_{uuid.uuid4().hex[:8]}"
    
    def statement(self) -> str:
        """
        Every non-trivial semantic property of TMs is undecidable
        
        Property P of L(M):
        - Non-trivial: some TMs have it, some don't
        - Semantic: depends only on L(M), not ⟨M⟩
        
        Then P is undecidable
        """
        return "Non-trivial language properties undecidable"
    
    def examples(self) -> List[str]:
        """
        Undecidable by Rice's theorem
        """
        return [
            "Is L(M) regular?",
            "Is L(M) context-free?",
            "Is L(M) finite?",
            "Does L(M) contain specific string?",
            "Is L(M) = Σ*?",
        ]
    
    def proof_sketch(self) -> str:
        """
        Reduce HALT to property P
        
        Construct M' with L(M') having P iff M halts
        """
        return "Proof by reduction from A_TM"


@dataclass
class ReductionBetweenProblems:
    """
    Reduction between decision problems
    
    A ≤_m B: mapping reduction
    """
    
    reduction_id: str
    
    # Source problem
    source: str = ""
    
    # Target problem
    target: str = ""
    
    def __post_init__(self):
        if not self.reduction_id:
            self.reduction_id = f"reduction_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        A ≤_m B iff ∃ computable f:
        w ∈ A ⟺ f(w) ∈ B
        """
        return "Mapping reduction: transform instances"
    
    def implications(self) -> str:
        """
        A ≤_m B and B decidable ⟹ A decidable
        A ≤_m B and A undecidable ⟹ B undecidable
        """
        return "Reduction transfers (un)decidability"
    
    def transitivity(self) -> str:
        """
        A ≤_m B and B ≤_m C ⟹ A ≤_m C
        """
        return "Reductions compose"


@dataclass
class DiagonalizationArgument:
    """
    Diagonalization technique
    
    Cantor, Turing, Gödel
    """
    
    diag_id: str
    
    def __post_init__(self):
        if not self.diag_id:
            self.diag_id = f"diagonalization_{uuid.uuid4().hex[:8]}"
    
    def cantor(self) -> str:
        """
        Cantor's diagonalization
        
        |ℕ| < |ℝ| (reals uncountable)
        """
        return "Cantor: uncountability of reals"
    
    def turing(self) -> str:
        """
        Turing's diagonalization
        
        Halting problem undecidable
        """
        return "Turing: halting undecidable"
    
    def technique(self) -> str:
        """
        Construct element differing from all in list
        
        Shows set cannot be enumerated
        """
        return "Diagonal construction for contradiction"
    
    def applications(self) -> List[str]:
        """
        Uses of diagonalization
        """
        return [
            "Uncountability proofs",
            "Undecidability proofs",
            "Incompleteness theorems (Gödel)",
            "Hierarchy theorems (complexity)",
        ]


__all__ = [
    'DecidableLanguage',
    'RecursivelyEnumerableLanguage',
    'UndecidableProblem',
    'RicesTheorem',
    'ReductionBetweenProblems',
    'DiagonalizationArgument',
]
