"""
Expectation and Moments
========================

Expected values, variance, covariance, and generating functions.
"""

from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
import uuid
import math


@dataclass
class Expectation:
    """
    Expected value E[X]
    
    E[X] = Σ x P(X=x) for discrete
    E[X] = ∫ x f(x)dx for continuous
    """
    
    expectation_id: str
    
    def __post_init__(self):
        if not self.expectation_id:
            self.expectation_id = f"expectation_{uuid.uuid4().hex[:8]}"
    
    def discrete(self, pmf: Dict[float, float]) -> float:
        """
        E[X] = Σ x P(X = x)
        """
        return sum(x * p for x, p in pmf.items())
    
    def linearity(self) -> str:
        """
        E[aX + bY] = aE[X] + bE[Y]
        """
        return "E[aX + bY] = aE[X] + bE[Y]"
    
    def law_of_unconscious_statistician(self) -> str:
        """
        E[g(X)] = Σ g(x)P(X=x) or ∫ g(x)f(x)dx
        """
        return "LOTUS: E[g(X)] can be computed from distribution of X"
    
    def monotonicity(self) -> str:
        """
        X ≤ Y a.s. ⟹ E[X] ≤ E[Y]
        """
        return "Expectation preserves order"


@dataclass
class Variance:
    """
    Variance Var(X) = E[(X - μ)²]
    
    Measures spread around mean
    """
    
    variance_id: str
    
    def __post_init__(self):
        if not self.variance_id:
            self.variance_id = f"variance_{uuid.uuid4().hex[:8]}"
    
    def compute(self, ex: float, ex2: float) -> float:
        """
        Var(X) = E[X²] - (E[X])²
        """
        return ex2 - (ex ** 2)
    
    def standard_deviation(self, variance: float) -> float:
        """
        σ = √Var(X)
        """
        return math.sqrt(max(0, variance))
    
    def scaling_property(self) -> str:
        """
        Var(aX + b) = a²Var(X)
        """
        return "Var(aX + b) = a²Var(X)"
    
    def sum_of_independent(self) -> str:
        """
        Var(X + Y) = Var(X) + Var(Y) if X ⊥ Y
        """
        return "Variance of independent sum is sum of variances"


@dataclass
class Covariance:
    """
    Covariance Cov(X,Y) = E[(X-μₓ)(Y-μᵧ)]
    
    Measures linear relationship
    """
    
    covariance_id: str
    
    def __post_init__(self):
        if not self.covariance_id:
            self.covariance_id = f"covariance_{uuid.uuid4().hex[:8]}"
    
    def compute(self, exy: float, ex: float, ey: float) -> float:
        """
        Cov(X,Y) = E[XY] - E[X]E[Y]
        """
        return exy - (ex * ey)
    
    def symmetry(self) -> str:
        """
        Cov(X,Y) = Cov(Y,X)
        """
        return "Covariance is symmetric"
    
    def bilinearity(self) -> str:
        """
        Cov(aX + bY, Z) = aCov(X,Z) + bCov(Y,Z)
        """
        return "Covariance is bilinear"
    
    def variance_from_covariance(self) -> str:
        """
        Var(X) = Cov(X,X)
        """
        return "Variance is covariance with itself"
    
    def independence_implies_zero(self) -> str:
        """
        X ⊥ Y ⟹ Cov(X,Y) = 0
        """
        return "Independent variables have zero covariance"


@dataclass
class Correlation:
    """
    Correlation ρ(X,Y) = Cov(X,Y)/(σₓσᵧ)
    
    Normalized covariance in [-1,1]
    """
    
    correlation_id: str
    
    def __post_init__(self):
        if not self.correlation_id:
            self.correlation_id = f"correlation_{uuid.uuid4().hex[:8]}"
    
    def compute(self, cov: float, sigma_x: float, sigma_y: float) -> float:
        """
        ρ(X,Y) = Cov(X,Y) / (σₓσᵧ)
        """
        if sigma_x == 0 or sigma_y == 0:
            return 0.0
        return cov / (sigma_x * sigma_y)
    
    def bounds(self) -> str:
        """
        -1 ≤ ρ(X,Y) ≤ 1
        """
        return "Correlation is bounded by -1 and 1"
    
    def perfect_linear(self) -> str:
        """
        |ρ| = 1 ⟺ Y = aX + b for some a,b
        """
        return "Perfect correlation means linear relationship"
    
    def cauchy_schwarz(self) -> str:
        """
        |E[XY]| ≤ √(E[X²]E[Y²])
        """
        return "Cauchy-Schwarz inequality"


@dataclass
class MomentGeneratingFunction:
    """
    MGF M_X(t) = E[e^{tX}]
    
    Generates moments
    """
    
    mgf_id: str
    
    # Function M: ℝ → ℝ
    function: Optional[Callable[[float], float]] = None
    
    def __post_init__(self):
        if not self.mgf_id:
            self.mgf_id = f"mgf_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float) -> float:
        """
        M_X(t) = E[e^{tX}]
        """
        if self.function:
            return self.function(t)
        return 0.0
    
    def nth_moment(self, n: int) -> str:
        """
        E[X^n] = M_X^{(n)}(0)
        
        nth derivative at 0
        """
        return f"E[X^{n}] = M_X^({n})(0)"
    
    def sum_of_independent(self) -> str:
        """
        M_{X+Y}(t) = M_X(t)M_Y(t) if X ⊥ Y
        """
        return "MGF of independent sum is product of MGFs"
    
    def uniqueness(self) -> str:
        """
        MGF determines distribution uniquely
        """
        return "Distribution is uniquely determined by MGF"


@dataclass
class CharacteristicFunction:
    """
    Characteristic function φ_X(t) = E[e^{itX}]
    
    Always exists, unlike MGF
    """
    
    cf_id: str
    
    # Function φ: ℝ → ℂ
    function: Optional[Callable[[float], complex]] = None
    
    def __post_init__(self):
        if not self.cf_id:
            self.cf_id = f"cf_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float) -> complex:
        """
        φ_X(t) = E[e^{itX}]
        """
        if self.function:
            return self.function(t)
        return 0.0 + 0.0j
    
    def properties(self) -> List[str]:
        """
        Key properties of characteristic function
        """
        return [
            "φ(0) = 1",
            "|φ(t)| ≤ 1",
            "φ(-t) = φ̄(t) (conjugate)",
            "φ is uniformly continuous",
        ]
    
    def inversion_formula(self) -> str:
        """
        f(x) = (1/2π) ∫ e^{-itx}φ(t)dt
        """
        return "Fourier inversion recovers density"
    
    def continuity_theorem(self) -> str:
        """
        X_n →^d X ⟺ φ_{X_n}(t) → φ_X(t)
        """
        return "Convergence in distribution iff pointwise CF convergence"


__all__ = [
    'Expectation',
    'Variance',
    'Covariance',
    'Correlation',
    'MomentGeneratingFunction',
    'CharacteristicFunction',
]
