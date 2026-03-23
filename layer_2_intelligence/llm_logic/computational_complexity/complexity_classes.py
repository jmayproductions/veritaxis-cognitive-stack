"""
Standard Complexity Classes
============================

P, NP, PSPACE, EXPTIME, and related classes.
"""

from typing import Dict, List, Set, Optional, Callable, Any
from dataclasses import dataclass, field
import uuid
from .core import ComplexityClass, TimeComplexity, SpaceComplexity, DecisionProblem


@dataclass
class PClass(ComplexityClass):
    """
    P (Polynomial Time)
    
    Problems solvable in polynomial time
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "P"
        self.time_bound = TimeComplexity(
            complexity_id="",
            function="O(n^k) for some k"
        )
        self.model = "deterministic Turing machine"
    
    def definition(self) -> str:
        """
        P = ⋃_{k≥0} TIME(n^k)
        
        Union of all polynomial time bounds
        """
        return "P = {L : L decidable in polynomial time}"
    
    def robust(self) -> str:
        """
        P is robust across computational models
        
        Same class for RAM, Turing machines, etc. (up to polynomial)
        """
        return "P invariant under reasonable model changes"
    
    def examples(self) -> List[str]:
        """
        Example problems in P
        """
        return [
            "Sorting: O(n log n)",
            "Shortest paths: Dijkstra O((V+E)log V)",
            "Matching: O(VE)",
            "Linear programming: polynomial (Khachiyan)",
            "Primality testing: AKS O(log^6 n)",
        ]


@dataclass
class NPClass(ComplexityClass):
    """
    NP (Nondeterministic Polynomial Time)
    
    Problems verifiable in polynomial time
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "NP"
        self.time_bound = TimeComplexity(
            complexity_id="",
            function="O(n^k) nondeterministic"
        )
        self.model = "nondeterministic Turing machine"
    
    def definition(self) -> str:
        """
        NP = {L : ∃ polynomial-time verifier V}
        
        L ∈ NP iff ∃ polynomial p, verifier V such that:
        x ∈ L ⟺ ∃ certificate c (|c| ≤ p(|x|)) : V(x,c) accepts
        """
        return "NP = problems with polynomial-time verifiable solutions"
    
    def certificate_definition(self) -> str:
        """
        Certificate-based definition
        
        Solution can be verified in polynomial time
        """
        return "NP: polynomial-time verification of certificates"
    
    def examples(self) -> List[str]:
        """
        Example NP problems
        """
        return [
            "SAT: Boolean satisfiability",
            "3-SAT: 3-CNF satisfiability",
            "CLIQUE: k-clique in graph",
            "Hamiltonian Cycle: cycle visiting all vertices",
            "Vertex Cover: cover of size k",
            "Integer Programming",
        ]
    
    def p_vs_np(self) -> str:
        """
        P vs NP problem
        
        Major open question: P = NP?
        """
        return "P ⊆ NP known, P = NP? open (Clay Millennium Prize)"


@dataclass
class CoNP(ComplexityClass):
    """
    coNP (Complement of NP)
    
    Complements of NP problems
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "coNP"
        self.model = "complement of nondeterministic polynomial time"
    
    def definition(self) -> str:
        """
        coNP = {L̄ : L ∈ NP}
        
        NO instances have polynomial certificates
        """
        return "coNP = complements of NP languages"
    
    def examples(self) -> List[str]:
        """
        Example coNP problems
        """
        return [
            "UNSAT: Boolean unsatisfiability",
            "Tautology: formula always true",
            "Non-Hamiltonicity: no Hamiltonian cycle",
            "Graph non-isomorphism (also in NP!)",
        ]
    
    def relationship_to_np(self) -> str:
        """
        NP vs coNP
        
        If NP ≠ coNP, then P ≠ NP
        """
        return "NP = coNP? open, but believed NP ≠ coNP"


@dataclass
class PSPACEClass(ComplexityClass):
    """
    PSPACE (Polynomial Space)
    
    Problems solvable in polynomial space
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "PSPACE"
        self.space_bound = SpaceComplexity(
            complexity_id="",
            function="O(n^k) for some k"
        )
        self.model = "deterministic Turing machine"
    
    def definition(self) -> str:
        """
        PSPACE = ⋃_{k≥0} SPACE(n^k)
        """
        return "PSPACE = polynomial space problems"
    
    def savitch_theorem(self) -> str:
        """
        Savitch's theorem
        
        NSPACE(s(n)) ⊆ SPACE(s(n)²)
        """
        return "PSPACE = NPSPACE (Savitch)"
    
    def examples(self) -> List[str]:
        """
        PSPACE-complete problems
        """
        return [
            "TQBF: Quantified Boolean formulas",
            "Game evaluation: generalized geography",
            "Planning problems",
            "Model checking (LTL)",
        ]
    
    def inclusions(self) -> str:
        """
        P ⊆ NP ⊆ PSPACE ⊆ EXPTIME
        
        At least one inclusion strict
        """
        return "NP ⊆ PSPACE ⊆ EXPTIME"


@dataclass
class EXPTIMEClass(ComplexityClass):
    """
    EXPTIME (Exponential Time)
    
    Problems solvable in exponential time
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "EXPTIME"
        self.time_bound = TimeComplexity(
            complexity_id="",
            function="O(2^{n^k}) for some k"
        )
        self.model = "deterministic Turing machine"
    
    def definition(self) -> str:
        """
        EXPTIME = ⋃_{k≥0} TIME(2^{n^k})
        """
        return "EXPTIME = exponential time problems"
    
    def strict_inclusion(self) -> str:
        """
        P ⊊ EXPTIME (strict)
        
        By time hierarchy theorem
        """
        return "P ⊊ EXPTIME by hierarchy theorem"
    
    def examples(self) -> List[str]:
        """
        EXPTIME-complete problems
        """
        return [
            "Generalized checkers/chess on n×n board",
            "Succinct circuit satisfiability",
            "First-order theory of real arithmetic",
        ]


@dataclass
class LClass(ComplexityClass):
    """
    L (Logarithmic Space)
    
    Problems solvable in logarithmic space
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "L"
        self.space_bound = SpaceComplexity(
            complexity_id="",
            function="O(log n)"
        )
        self.model = "deterministic Turing machine"
    
    def definition(self) -> str:
        """
        L = SPACE(log n)
        
        Logarithmic space
        """
        return "L = logarithmic space"
    
    def nl_complete(self) -> str:
        """
        NL-complete problems
        
        Reachability is NL-complete
        """
        return "Graph reachability is NL-complete"
    
    def inclusions(self) -> str:
        """
        L ⊆ NL ⊆ P
        """
        return "L ⊆ NL ⊆ P, L ≠ NL open"


__all__ = [
    'PClass',
    'NPClass',
    'CoNP',
    'PSPACEClass',
    'EXPTIMEClass',
    'LClass',
]
