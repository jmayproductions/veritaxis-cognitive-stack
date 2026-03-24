"""
Root Finding Methods
====================

Algorithms for finding zeros of functions.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class RootBracket:
    """
    Bracket containing a root
    
    f(a)f(b) < 0 ⟹ root in [a, b]
    """
    
    bracket_id: str
    left: float
    right: float
    
    def __post_init__(self):
        if not self.bracket_id:
            self.bracket_id = f"bracket_{uuid.uuid4().hex[:8]}"
    
    def width(self) -> float:
        """Width of bracket"""
        return abs(self.right - self.left)
    
    def midpoint(self) -> float:
        """Midpoint of bracket"""
        return (self.left + self.right) / 2


@dataclass
class BisectionMethod:
    """
    Bisection method
    
    Repeatedly halve the interval [a, b]
    """
    
    bisection_id: str
    bracket: RootBracket
    tolerance: float = 1e-6
    
    # Iteration history
    iterations: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.bisection_id:
            self.bisection_id = f"bisection_{uuid.uuid4().hex[:8]}"
    
    def iterate(self) -> float:
        """One bisection step"""
        midpoint = self.bracket.midpoint()
        self.iterations.append(midpoint)
        return midpoint
    
    def convergence_rate(self) -> str:
        """Linear convergence"""
        return "Linear: eₙ₊₁ = ½eₙ"


@dataclass
class NewtonMethod:
    """
    Newton's method
    
    xₙ₊₁ = xₙ - f(xₙ)/f'(xₙ)
    """
    
    newton_id: str
    initial_guess: float
    tolerance: float = 1e-6
    
    # Iteration history
    iterates: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.newton_id:
            self.newton_id = f"newton_{uuid.uuid4().hex[:8]}"
        self.iterates.append(self.initial_guess)
    
    def iterate(self, f_value: float, f_prime: float) -> float:
        """
        Newton iteration
        """
        if abs(f_prime) < 1e-15:
            return self.iterates[-1]
        
        x_new = self.iterates[-1] - f_value / f_prime
        self.iterates.append(x_new)
        return x_new
    
    def convergence_rate(self) -> str:
        """Quadratic convergence (if root is simple)"""
        return "Quadratic: eₙ₊₁ = C eₙ²"


@dataclass
class SecantMethod:
    """
    Secant method (finite difference approximation)
    
    xₙ₊₁ = xₙ - f(xₙ)(xₙ - xₙ₋₁)/(f(xₙ) - f(xₙ₋₁))
    """
    
    secant_id: str
    x0: float
    x1: float
    tolerance: float = 1e-6
    
    # Iteration history
    iterates: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.secant_id:
            self.secant_id = f"secant_{uuid.uuid4().hex[:8]}"
        self.iterates.extend([self.x0, self.x1])
    
    def iterate(self, f_n: float, f_n_minus_1: float) -> float:
        """Secant iteration"""
        if abs(f_n - f_n_minus_1) < 1e-15:
            return self.iterates[-1]
        
        x_new = self.iterates[-1] - f_n * (self.iterates[-1] - self.iterates[-2]) / (f_n - f_n_minus_1)
        self.iterates.append(x_new)
        return x_new
    
    def convergence_rate(self) -> str:
        """Superlinear: order (1+√5)/2 ≈ 1.618"""
        return "Superlinear: p ≈ 1.618"


@dataclass
class FixedPointIteration:
    """
    Fixed-point iteration
    
    xₙ₊₁ = g(xₙ)
    
    Converges if |g'(x)| < 1 near fixed point
    """
    
    fixed_point_id: str
    initial_guess: float
    tolerance: float = 1e-6
    
    # Iteration history
    iterates: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.fixed_point_id:
            self.fixed_point_id = f"fixed_point_{uuid.uuid4().hex[:8]}"
        self.iterates.append(self.initial_guess)
    
    def iterate(self, g_value: float) -> float:
        """Fixed-point iteration"""
        self.iterates.append(g_value)
        return g_value
    
    def convergence_condition(self, g_prime: float) -> bool:
        """
        |g'(x*)| < 1 ⟹ convergence
        """
        return abs(g_prime) < 1


@dataclass
class ConvergenceCriterion:
    """
    Stopping criteria for iterative methods
    """
    
    criterion_id: str
    
    # Tolerances
    absolute_tolerance: float = 1e-6
    relative_tolerance: float = 1e-6
    
    def __post_init__(self):
        if not self.criterion_id:
            self.criterion_id = f"criterion_{uuid.uuid4().hex[:8]}"
    
    def check_absolute(self, error: float) -> bool:
        """
        |xₙ₊₁ - xₙ| < ε
        """
        return error < self.absolute_tolerance
    
    def check_relative(self, x_new: float, x_old: float) -> bool:
        """
        |xₙ₊₁ - xₙ| / |xₙ₊₁| < ε
        """
        if abs(x_new) < 1e-15:
            return True
        return abs(x_new - x_old) / abs(x_new) < self.relative_tolerance
    
    def check_residual(self, f_value: float) -> bool:
        """
        |f(xₙ)| < ε
        """
        return abs(f_value) < self.absolute_tolerance


__all__ = [
    'BisectionMethod',
    'NewtonMethod',
    'SecantMethod',
    'FixedPointIteration',
    'ConvergenceCriterion',
    'RootBracket',
]
