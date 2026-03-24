"""
Reductions and NP-Completeness
===============================

Polynomial-time reductions and completeness.
"""

from typing import Dict, List, Set, Optional, Callable, Any
from dataclasses import dataclass, field
import uuid
from .core import Problem, DecisionProblem


@dataclass
class Reduction:
    """
    Reduction from problem A to problem B
    
    A ≤ B: solving B allows solving A
    """
    
    reduction_id: str
    
    # Source problem
    source: Problem
    
    # Target problem
    target: Problem
    
    # Reduction function
    reduction_function: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.reduction_id:
            self.reduction_id = f"reduction_{uuid.uuid4().hex[:8]}"
    
    def reduce(self, instance_a: Any) -> Any:
        """
        Map instance of A to instance of B
        
        x ∈ A ⟺ f(x) ∈ B
        """
        if self.reduction_function:
            return self.reduction_function(instance_a)
        return None
    
    def transitivity(self) -> str:
        """
        Reductions are transitive
        
        A ≤ B and B ≤ C implies A ≤ C
        """
        return "Reductions compose transitively"


@dataclass
class PolynomialTimeReduction(Reduction):
    """
    Polynomial-time reduction (Karp reduction)
    
    A ≤_p B: polynomial-time computable function f
    """
    
    # Time complexity of reduction
    time_bound: str = "O(n^k)"
    
    def definition(self) -> str:
        """
        A ≤_p B iff ∃ polynomial-time f such that
        x ∈ A ⟺ f(x) ∈ B
        """
        return "Polynomial-time many-one reduction"
    
    def implications(self) -> str:
        """
        If A ≤_p B and B ∈ P, then A ∈ P
        """
        return "Preserves polynomial-time solvability"


@dataclass
class ManyOneReduction(PolynomialTimeReduction):
    """
    Many-one reduction (mapping reduction)
    
    Function maps instances to instances
    """
    
    def properties(self) -> List[str]:
        """
        Properties of many-one reductions
        """
        return [
            "x ∈ A ⟺ f(x) ∈ B",
            "f computable in polynomial time",
            "Preserves YES and NO instances",
        ]


@dataclass
class TuringReduction(Reduction):
    """
    Turing reduction (Cook reduction)
    
    A ≤_T B: A solvable with oracle for B
    """
    
    def definition(self) -> str:
        """
        A ≤_T B iff A decidable using oracle for B
        
        More general than many-one reduction
        """
        return "Oracle-based reduction"
    
    def oracle_calls(self) -> str:
        """
        Can make multiple oracle calls
        """
        return "Allows polynomial oracle queries"


@dataclass
class LogSpaceReduction(Reduction):
    """
    Logarithmic space reduction
    
    A ≤_L B: reduction computable in log space
    """
    
    space_bound: str = "O(log n)"
    
    def definition(self) -> str:
        """
        Log-space computable reduction function
        """
        return "Logarithmic space reduction"
    
    def implications(self) -> str:
        """
        Finer than polynomial-time reductions
        
        ≤_L ⊆ ≤_p
        """
        return "Log-space ⟹ polynomial-time"


@dataclass
class NPCompleteness:
    """
    NP-completeness
    
    Hardest problems in NP
    """
    
    npc_id: str
    
    # NP-complete problems
    complete_problems: Set[Problem] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.npc_id:
            self.npc_id = f"npc_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        L is NP-complete iff:
        1. L ∈ NP
        2. ∀ L' ∈ NP: L' ≤_p L
        """
        return "NP-complete = NP-hard ∩ NP"
    
    def add_complete_problem(self, problem: Problem):
        """
        Add NP-complete problem
        """
        self.complete_problems.add(problem)
    
    def cook_levin_significance(self) -> str:
        """
        Cook-Levin theorem: SAT is NP-complete
        
        First NP-complete problem
        """
        return "SAT is NP-complete (Cook-Levin)"
    
    def reduction_technique(self) -> str:
        """
        To show L is NP-complete:
        1. Show L ∈ NP
        2. Reduce known NP-complete problem to L
        """
        return "Prove NP-completeness by reduction from known NPC problem"
    
    def implications(self) -> str:
        """
        If any NP-complete problem is in P, then P = NP
        """
        return "NPC problem in P ⟹ P = NP"
    
    def common_reductions(self) -> List[str]:
        """
        Common reduction chain
        """
        return [
            "SAT (Cook-Levin)",
            "3-SAT (from SAT)",
            "CLIQUE (from 3-SAT)",
            "Vertex Cover (from CLIQUE)",
            "Hamiltonian Cycle (from Vertex Cover)",
            "TSP (from Hamiltonian Cycle)",
        ]


__all__ = [
    'Reduction',
    'PolynomialTimeReduction',
    'LogSpaceReduction',
    'TuringReduction',
    'ManyOneReduction',
    'NPCompleteness',
]
