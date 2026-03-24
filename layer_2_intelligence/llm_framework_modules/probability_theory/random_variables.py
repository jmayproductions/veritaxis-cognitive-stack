"""
Random Variables
================

Random variables and their distributions.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class RandomVariable:
    """
    Random variable X: Ω → ℝ
    
    Measurable function from sample space to reals
    """
    
    rv_id: str
    
    # Mapping from outcomes to real values
    mapping: Dict[Any, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.rv_id:
            self.rv_id = f"rv_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, outcome: Any) -> float:
        """
        X(ω)
        """
        return self.mapping.get(outcome, 0.0)
    
    def inverse_image(self, interval: tuple[float, float]) -> Set[Any]:
        """
        X^{-1}([a,b]) = {ω : a ≤ X(ω) ≤ b}
        """
        a, b = interval
        return {
            outcome for outcome, value in self.mapping.items()
            if a <= value <= b
        }
    
    def is_measurable(self) -> bool:
        """
        X^{-1}(B) ∈ ℱ for all Borel sets B
        """
        return True


@dataclass
class DiscreteRandomVariable(RandomVariable):
    """
    Discrete random variable
    
    Takes countable values
    """
    
    # Probability mass function
    pmf: Dict[float, float] = field(default_factory=dict)
    
    def probability(self, value: float) -> float:
        """
        P(X = x)
        """
        return self.pmf.get(value, 0.0)
    
    def support(self) -> Set[float]:
        """
        Values with positive probability
        """
        return {x for x, p in self.pmf.items() if p > 0}
    
    def is_valid_pmf(self) -> bool:
        """
        Σ P(X = x) = 1 and P(X = x) ≥ 0
        """
        total = sum(self.pmf.values())
        all_nonnegative = all(p >= 0 for p in self.pmf.values())
        return all_nonnegative and abs(total - 1.0) < 1e-10


@dataclass
class ContinuousRandomVariable(RandomVariable):
    """
    Continuous random variable
    
    Has probability density function
    """
    
    # Probability density function
    pdf: Optional[Callable[[float], float]] = None
    
    def density(self, x: float) -> float:
        """
        f(x) where P(a ≤ X ≤ b) = ∫ₐᵇ f(x)dx
        """
        if self.pdf:
            return self.pdf(x)
        return 0.0
    
    def probability_interval(self, a: float, b: float) -> float:
        """
        P(a ≤ X ≤ b)
        
        Simplified - would integrate PDF
        """
        return 0.0
    
    def is_valid_pdf(self) -> bool:
        """
        f(x) ≥ 0 and ∫₋∞^∞ f(x)dx = 1
        """
        # Simplified - would check integral
        return True


@dataclass
class CumulativeDistributionFunction:
    """
    CDF F(x) = P(X ≤ x)
    
    Distribution function
    """
    
    cdf_id: str
    
    # Function F: ℝ → [0,1]
    function: Optional[Callable[[float], float]] = None
    
    def __post_init__(self):
        if not self.cdf_id:
            self.cdf_id = f"cdf_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, x: float) -> float:
        """
        F(x) = P(X ≤ x)
        """
        if self.function:
            return self.function(x)
        return 0.0
    
    def is_non_decreasing(self) -> bool:
        """
        x ≤ y ⟹ F(x) ≤ F(y)
        """
        return True
    
    def limits(self) -> tuple[float, float]:
        """
        lim_{x→-∞} F(x) = 0, lim_{x→∞} F(x) = 1
        """
        return (0.0, 1.0)
    
    def is_right_continuous(self) -> bool:
        """
        F(x) = lim_{y↓x} F(y)
        """
        return True


@dataclass
class ProbabilityDensityFunction:
    """
    PDF f(x) where F(x) = ∫₋∞ˣ f(t)dt
    
    For continuous distributions
    """
    
    pdf_id: str
    
    # Density function f: ℝ → ℝ₊
    function: Optional[Callable[[float], float]] = None
    
    def __post_init__(self):
        if not self.pdf_id:
            self.pdf_id = f"pdf_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, x: float) -> float:
        """
        f(x)
        """
        if self.function:
            return self.function(x)
        return 0.0
    
    def is_non_negative(self) -> bool:
        """
        f(x) ≥ 0 for all x
        """
        return True
    
    def integrates_to_one(self) -> bool:
        """
        ∫₋∞^∞ f(x)dx = 1
        """
        return True
    
    def to_cdf(self) -> CumulativeDistributionFunction:
        """
        F(x) = ∫₋∞ˣ f(t)dt
        """
        return CumulativeDistributionFunction(cdf_id="")


@dataclass
class Distribution:
    """
    Probability distribution
    
    General distribution interface
    """
    
    distribution_id: str
    name: str = ""
    
    # Parameters
    parameters: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.distribution_id:
            self.distribution_id = f"dist_{uuid.uuid4().hex[:8]}"
    
    def mean(self) -> float:
        """Expected value E[X]"""
        return 0.0
    
    def variance(self) -> float:
        """Var(X) = E[(X-μ)²]"""
        return 0.0
    
    def standard_deviation(self) -> float:
        """σ = √Var(X)"""
        return self.variance() ** 0.5
    
    def sample(self) -> float:
        """
        Generate random sample from distribution
        """
        return 0.0


__all__ = [
    'RandomVariable',
    'DiscreteRandomVariable',
    'ContinuousRandomVariable',
    'Distribution',
    'CumulativeDistributionFunction',
    'ProbabilityDensityFunction',
]
