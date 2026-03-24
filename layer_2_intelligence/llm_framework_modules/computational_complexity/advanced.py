"""
Advanced Complexity Topics
===========================

Polynomial hierarchy, interactive proofs, approximation.
"""

from typing import Dict, List, Set, Optional, Callable, Any
from dataclasses import dataclass, field
import uuid
from .core import ComplexityClass, Problem


@dataclass
class PolynomialHierarchy:
    """
    Polynomial Hierarchy (PH)
    
    Generalization of P, NP, coNP
    """
    
    ph_id: str
    
    # Levels of hierarchy
    levels: Dict[int, ComplexityClass] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.ph_id:
            self.ph_id = f"poly_hierarchy_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        PH = ⋃_{k≥0} Σ_k^p
        
        Σ_0^p = Π_0^p = Δ_0^p = P
        Σ_1^p = NP, Π_1^p = coNP
        """
        return "PH: alternating quantifiers"
    
    def sigma_k(self, k: int) -> str:
        """
        Σ_k^p: ∃^k problems
        
        k alternating quantifiers starting with ∃
        """
        return f"Σ_{k}^p: {k} alternations (∃ first)"
    
    def pi_k(self, k: int) -> str:
        """
        Π_k^p: ∀^k problems
        
        k alternating quantifiers starting with ∀
        """
        return f"Π_{k}^p: {k} alternations (∀ first)"
    
    def delta_k(self, k: int) -> str:
        """
        Δ_k^p: P with Σ_{k-1}^p oracle
        """
        return f"Δ_{k}^p: P^Σ_{k-1}^p"
    
    def collapse_theorem(self) -> str:
        """
        If Σ_k^p = Π_k^p for any k, then PH collapses to Σ_k^p
        """
        return "Equality at any level ⟹ PH collapses"
    
    def pspace_contains_ph(self) -> str:
        """
        PH ⊆ PSPACE
        
        PSPACE contains entire hierarchy
        """
        return "PH ⊆ PSPACE"


@dataclass
class InteractiveProofs:
    """
    Interactive proof systems
    
    Prover and verifier interaction
    """
    
    ip_id: str
    
    def __post_init__(self):
        if not self.ip_id:
            self.ip_id = f"interactive_proofs_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Interactive proof: verifier interacts with prover
        
        Completeness and soundness
        """
        return "Prover-verifier protocol"
    
    def ip_class(self) -> str:
        """
        IP = languages with interactive proofs
        
        IP = PSPACE (surprising result!)
        """
        return "IP = PSPACE"
    
    def arthur_merlin(self) -> str:
        """
        AM: Arthur-Merlin games
        
        Public randomness
        """
        return "AM: public-coin interactive proofs"
    
    def zero_knowledge(self) -> str:
        """
        Zero-knowledge proofs
        
        Prove statement without revealing why
        """
        return "ZK: no knowledge beyond validity"


@dataclass
class ProbabilisticComplexity:
    """
    Probabilistic complexity classes
    
    BPP, RP, ZPP
    """
    
    prob_id: str
    
    def __post_init__(self):
        if not self.prob_id:
            self.prob_id = f"probabilistic_{uuid.uuid4().hex[:8]}"
    
    def bpp(self) -> str:
        """
        BPP: Bounded-error Probabilistic Polynomial time
        
        Correct with probability ≥ 2/3
        """
        return "BPP: efficient randomized algorithms"
    
    def rp(self) -> str:
        """
        RP: Randomized Polynomial time
        
        One-sided error
        """
        return "RP: one-sided error"
    
    def zpp(self) -> str:
        """
        ZPP: Zero-error Probabilistic Polynomial
        
        Las Vegas algorithms
        """
        return "ZPP = RP ∩ coRP"
    
    def derandomization(self) -> str:
        """
        P vs BPP question
        
        Can randomness be eliminated?
        """
        return "P = BPP? (widely believed)"


@dataclass
class ApproximationAlgorithm:
    """
    Approximation algorithms
    
    Near-optimal solutions in polynomial time
    """
    
    approx_id: str
    
    # Approximation ratio
    ratio: float = 1.0
    
    def __post_init__(self):
        if not self.approx_id:
            self.approx_id = f"approximation_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        α-approximation: solution within factor α of optimal
        
        OPT ≤ ALG(I) ≤ α · OPT (minimization)
        """
        return f"{self.ratio}-approximation algorithm"
    
    def ptas(self) -> str:
        """
        PTAS: Polynomial-Time Approximation Scheme
        
        (1+ε)-approximation for any ε > 0
        """
        return "PTAS: arbitrary precision, poly time"
    
    def fptas(self) -> str:
        """
        FPTAS: Fully Polynomial-Time Approximation Scheme
        
        Polynomial in n and 1/ε
        """
        return "FPTAS: poly in n and 1/ε"
    
    def apx(self) -> str:
        """
        APX: problems with constant-factor approximation
        """
        return "APX: constant approximation exists"
    
    def hardness_of_approximation(self) -> str:
        """
        Some problems hard to approximate
        
        E.g., CLIQUE, TSP (unless P=NP)
        """
        return "Approximation hardness from PCP theorem"


@dataclass
class ParameterizedComplexity:
    """
    Parameterized complexity
    
    Complexity with respect to parameter k
    """
    
    param_id: str
    
    def __post_init__(self):
        if not self.param_id:
            self.param_id = f"parameterized_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Problem parameterized by k
        
        Complexity f(k) · poly(n)
        """
        return "Complexity depends on parameter k"
    
    def fpt_class(self) -> str:
        """
        FPT: Fixed-Parameter Tractable
        
        Time f(k) · poly(n) for computable f
        """
        return "FPT: tractable for small k"
    
    def w_hierarchy(self) -> str:
        """
        W-hierarchy: FPT ⊆ W[1] ⊆ W[2] ⊆ ...
        
        Hardness hierarchy
        """
        return "W-hierarchy of intractable problems"
    
    def kernelization(self) -> str:
        """
        Kernel: reduce to instance of size g(k)
        """
        return "Kernelization: reduce to core instance"


@dataclass
class FixedParameterTractable:
    """
    FPT: Fixed-Parameter Tractable
    
    Problems solvable in f(k) · poly(n) time
    """
    
    fpt_id: str
    
    def __post_init__(self):
        if not self.fpt_id:
            self.fpt_id = f"fpt_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Time O(f(k) · n^c)
        
        Exponential only in parameter k
        """
        return "FPT: f(k) · poly(n) time"
    
    def examples(self) -> List[str]:
        """
        Example FPT problems
        """
        return [
            "Vertex Cover: O(2^k · n) via bounded search tree",
            "k-Path: path of length k",
            "Feedback Vertex Set: O(5^k · n²)",
        ]
    
    def techniques(self) -> List[str]:
        """
        FPT algorithm techniques
        """
        return [
            "Bounded search trees",
            "Kernelization",
            "Color coding",
            "Iterative compression",
            "Treewidth-based dynamic programming",
        ]


__all__ = [
    'PolynomialHierarchy',
    'InteractiveProofs',
    'ProbabilisticComplexity',
    'ApproximationAlgorithm',
    'ParameterizedComplexity',
    'FixedParameterTractable',
]
