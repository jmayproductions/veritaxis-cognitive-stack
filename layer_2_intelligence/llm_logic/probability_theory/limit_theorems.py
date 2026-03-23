"""
Limit Theorems
==============

Convergence modes, law of large numbers, central limit theorem.
"""

from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class Convergence:
    """
    Convergence of random variables
    
    Different modes: in probability, almost sure, in distribution
    """
    
    convergence_id: str
    
    def __post_init__(self):
        if not self.convergence_id:
            self.convergence_id = f"convergence_{uuid.uuid4().hex[:8]}"
    
    def modes(self) -> List[str]:
        """
        Different convergence modes
        """
        return [
            "Almost sure convergence",
            "Convergence in probability",
            "Convergence in Lᵖ",
            "Convergence in distribution",
        ]
    
    def hierarchy(self) -> str:
        """
        a.s. ⟹ in prob. ⟹ in dist.
        L² ⟹ in prob.
        """
        return "Almost sure and L² imply in probability, which implies in distribution"


@dataclass
class ConvergenceInProbability:
    """
    Convergence in probability Xₙ →ᵖ X
    
    P(|Xₙ - X| > ε) → 0 for all ε > 0
    """
    
    cp_id: str
    
    def __post_init__(self):
        if not self.cp_id:
            self.cp_id = f"conv_prob_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Xₙ →ᵖ X ⟺ ∀ε>0: lim_{n→∞} P(|Xₙ-X| > ε) = 0
        """
        return "Probability of large deviation goes to zero"
    
    def continuous_mapping(self) -> str:
        """
        Xₙ →ᵖ X and g continuous ⟹ g(Xₙ) →ᵖ g(X)
        """
        return "Continuous functions preserve convergence in probability"
    
    def slutsky_theorem(self) -> str:
        """
        Xₙ →ᵈ X, Yₙ →ᵖ c ⟹ XₙYₙ →ᵈ cX
        """
        return "Slutsky's theorem for products and sums"


@dataclass
class AlmostSureConvergence:
    """
    Almost sure convergence Xₙ →^{a.s.} X
    
    P(Xₙ → X) = 1
    """
    
    as_id: str
    
    def __post_init__(self):
        if not self.as_id:
            self.as_id = f"conv_as_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Xₙ →^{a.s.} X ⟺ P({ω : lim_{n→∞} Xₙ(ω) = X(ω)}) = 1
        """
        return "Pointwise convergence except on null set"
    
    def borel_cantelli_lemma(self) -> str:
        """
        Σ P(Aₙ) < ∞ ⟹ P(Aₙ i.o.) = 0
        """
        return "If probabilities sum to finite, infinitely often has prob 0"
    
    def implies_in_probability(self) -> str:
        """
        Xₙ →^{a.s.} X ⟹ Xₙ →ᵖ X
        """
        return "Almost sure convergence implies convergence in probability"


@dataclass
class ConvergenceInDistribution:
    """
    Convergence in distribution Xₙ →ᵈ X
    
    F_Xₙ(x) → F_X(x) at continuity points
    """
    
    cd_id: str
    
    def __post_init__(self):
        if not self.cd_id:
            self.cd_id = f"conv_dist_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Xₙ →ᵈ X ⟺ lim_{n→∞} F_Xₙ(x) = F_X(x) for all x where F_X continuous
        """
        return "CDFs converge at continuity points"
    
    def portmanteau_theorem(self) -> str:
        """
        Xₙ →ᵈ X ⟺ E[f(Xₙ)] → E[f(X)] for all bounded continuous f
        """
        return "Equivalent to convergence of expectations of bounded continuous functions"
    
    def continuous_mapping_theorem(self) -> str:
        """
        Xₙ →ᵈ X and g continuous ⟹ g(Xₙ) →ᵈ g(X)
        """
        return "Continuous functions preserve convergence in distribution"


@dataclass
class LawOfLargeNumbers:
    """
    Law of large numbers (LLN)
    
    Sample mean converges to population mean
    """
    
    lln_id: str
    
    def __post_init__(self):
        if not self.lln_id:
            self.lln_id = f"lln_{uuid.uuid4().hex[:8]}"
    
    def weak_lln(self) -> str:
        """
        X₁,X₂,... i.i.d. with E[Xᵢ] = μ
        ⟹ (X₁+...+Xₙ)/n →ᵖ μ
        """
        return "Sample mean converges in probability to population mean"
    
    def strong_lln(self) -> str:
        """
        X₁,X₂,... i.i.d. with E[Xᵢ] = μ
        ⟹ (X₁+...+Xₙ)/n →^{a.s.} μ
        """
        return "Sample mean converges almost surely to population mean"
    
    def chebyshev_inequality(self) -> str:
        """
        P(|X - μ| ≥ kσ) ≤ 1/k²
        """
        return "Probability bound used in weak LLN proof"
    
    def implications(self) -> str:
        """
        Justifies using sample averages to estimate expectations
        """
        return "Theoretical foundation for statistical estimation"


@dataclass
class CentralLimitTheorem:
    """
    Central limit theorem (CLT)
    
    Normalized sum converges to normal distribution
    """
    
    clt_id: str
    
    def __post_init__(self):
        if not self.clt_id:
            self.clt_id = f"clt_{uuid.uuid4().hex[:8]}"
    
    def statement(self) -> str:
        """
        X₁,X₂,... i.i.d. with E[Xᵢ]=μ, Var(Xᵢ)=σ²
        ⟹ (Sₙ - nμ)/(σ√n) →ᵈ N(0,1)
        where Sₙ = X₁+...+Xₙ
        """
        return "Standardized sum converges to standard normal"
    
    def equivalent_form(self) -> str:
        """
        √n(X̄ₙ - μ)/σ →ᵈ N(0,1)
        
        where X̄ₙ = (X₁+...+Xₙ)/n
        """
        return "Sample mean is approximately normal for large n"
    
    def lindeberg_levy(self) -> str:
        """
        Classical CLT for i.i.d. random variables
        """
        return "Lindeberg-Lévy CLT (i.i.d. case)"
    
    def lyapunov_clt(self) -> str:
        """
        CLT for independent but not identically distributed
        """
        return "Lyapunov CLT (non-identical case)"
    
    def berry_esseen_bound(self) -> str:
        """
        |F_{Sₙ}(x) - Φ(x)| ≤ CE[|X₁|³]/(σ³√n)
        
        Quantifies rate of convergence
        """
        return "Berry-Esseen gives convergence rate O(n^{-1/2})"
    
    def applications(self) -> List[str]:
        """
        Why CLT is fundamental
        """
        return [
            "Approximate distributions of sums",
            "Confidence intervals",
            "Hypothesis testing",
            "Normal approximation to binomial",
        ]


__all__ = [
    'Convergence',
    'ConvergenceInProbability',
    'AlmostSureConvergence',
    'ConvergenceInDistribution',
    'LawOfLargeNumbers',
    'CentralLimitTheorem',
]
