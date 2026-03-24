"""
Numerical Integration
=====================

Quadrature rules for numerical integration.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class TrapezoidalRule:
    """
    Trapezoidal rule
    
    ∫ₐᵇ f(x) dx ≈ (b-a)/2 [f(a) + f(b)]
    """
    
    trapezoid_id: str
    a: float  # Lower bound
    b: float  # Upper bound
    n: int = 1  # Number of subintervals
    
    def __post_init__(self):
        if not self.trapezoid_id:
            self.trapezoid_id = f"trapezoid_{uuid.uuid4().hex[:8]}"
    
    def step_size(self) -> float:
        """h = (b-a)/n"""
        return (self.b - self.a) / self.n
    
    def composite_rule(self) -> str:
        """
        ∫ f ≈ h[½f(a) + Σf(xᵢ) + ½f(b)]
        """
        return "Composite trapezoidal"
    
    def error_order(self) -> str:
        """O(h²) for smooth f"""
        return "O(h²)"


@dataclass
class SimpsonsRule:
    """
    Simpson's rule
    
    ∫ₐᵇ f(x) dx ≈ (b-a)/6 [f(a) + 4f((a+b)/2) + f(b)]
    """
    
    simpson_id: str
    a: float
    b: float
    n: int = 2  # Must be even
    
    def __post_init__(self):
        if not self.simpson_id:
            self.simpson_id = f"simpson_{uuid.uuid4().hex[:8]}"
    
    def composite_rule(self) -> str:
        """
        ∫ f ≈ h/3 [f(a) + 4Σf(x₂ᵢ₋₁) + 2Σf(x₂ᵢ) + f(b)]
        """
        return "Composite Simpson's"
    
    def error_order(self) -> str:
        """O(h⁴) for smooth f"""
        return "O(h⁴)"


@dataclass
class GaussianQuadrature:
    """
    Gaussian quadrature
    
    ∫₋₁¹ f(x) dx ≈ Σ wᵢ f(xᵢ)
    
    Exact for polynomials of degree ≤ 2n-1
    """
    
    gauss_id: str
    n: int  # Number of nodes
    
    # Nodes and weights
    nodes: List[float] = field(default_factory=list)
    weights: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.gauss_id:
            self.gauss_id = f"gauss_{uuid.uuid4().hex[:8]}"
    
    def legendre_nodes(self) -> List[float]:
        """
        Nodes are zeros of Legendre polynomial Pₙ
        """
        return self.nodes
    
    def exactness_degree(self) -> int:
        """
        Exact for degree ≤ 2n-1
        """
        return 2 * self.n - 1


@dataclass
class RombergIntegration:
    """
    Romberg integration
    
    Richardson extrapolation on trapezoidal rule
    """
    
    romberg_id: str
    a: float
    b: float
    max_level: int = 5
    
    # Romberg table
    table: Dict[tuple[int, int], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.romberg_id:
            self.romberg_id = f"romberg_{uuid.uuid4().hex[:8]}"
    
    def extrapolation(self, i: int, j: int) -> float:
        """
        Rᵢⱼ = (4ʲRᵢ,ⱼ₋₁ - Rᵢ₋₁,ⱼ₋₁) / (4ʲ - 1)
        """
        return self.table.get((i, j), 0.0)
    
    def convergence_rate(self) -> str:
        """Very rapid convergence"""
        return "O(4⁻ᵐ) for level m"


@dataclass
class AdaptiveQuadrature:
    """
    Adaptive quadrature
    
    Refine where error is large
    """
    
    adaptive_id: str
    a: float
    b: float
    tolerance: float = 1e-6
    
    # Subintervals
    intervals: List[tuple[float, float]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.adaptive_id:
            self.adaptive_id = f"adaptive_{uuid.uuid4().hex[:8]}"
    
    def error_estimate(self, interval: tuple) -> float:
        """
        Estimate error on interval
        """
        return 0.0
    
    def subdivide(self, interval: tuple) -> List[tuple]:
        """
        Split interval if error too large
        """
        a, b = interval
        mid = (a + b) / 2
        return [(a, mid), (mid, b)]


@dataclass
class MonteCarloIntegration:
    """
    Monte Carlo integration
    
    ∫ f dx ≈ V/N Σ f(xᵢ) for random xᵢ
    """
    
    monte_carlo_id: str
    dimension: int
    n_samples: int = 1000
    
    # Random samples
    samples: List[List[float]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.monte_carlo_id:
            self.monte_carlo_id = f"monte_carlo_{uuid.uuid4().hex[:8]}"
    
    def estimate(self, values: List[float]) -> float:
        """
        V/N Σ f(xᵢ)
        """
        if not values:
            return 0.0
        return sum(values) / len(values)
    
    def error_rate(self) -> str:
        """O(N^{-1/2}) independent of dimension"""
        return "O(N^{-1/2})"


__all__ = [
    'TrapezoidalRule',
    'SimpsonsRule',
    'GaussianQuadrature',
    'RombergIntegration',
    'AdaptiveQuadrature',
    'MonteCarloIntegration',
]
