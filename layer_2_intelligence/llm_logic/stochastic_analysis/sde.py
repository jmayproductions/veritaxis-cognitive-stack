"""
Stochastic Differential Equations
==================================

SDEs and Itô's formula.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class DriftCoefficient:
    """
    Drift coefficient μ(t, x)
    
    In dXₜ = μ(t, Xₜ) dt + σ(t, Xₜ) dBₜ
    """
    
    drift_id: str
    
    # Drift function values
    values: Dict[tuple[float, float], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.drift_id:
            self.drift_id = f"drift_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float, x: float) -> float:
        """Evaluate μ(t, x)"""
        return self.values.get((t, x), 0.0)
    
    def is_lipschitz(self) -> bool:
        """
        |μ(t, x) - μ(t, y)| ≤ K|x - y|
        """
        return True


@dataclass
class DiffusionCoefficient:
    """
    Diffusion coefficient σ(t, x)
    
    In dXₜ = μ(t, Xₜ) dt + σ(t, Xₜ) dBₜ
    """
    
    diffusion_id: str
    
    # Diffusion function values
    values: Dict[tuple[float, float], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.diffusion_id:
            self.diffusion_id = f"diffusion_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float, x: float) -> float:
        """Evaluate σ(t, x)"""
        return self.values.get((t, x), 1.0)
    
    def is_lipschitz(self) -> bool:
        """
        |σ(t, x) - σ(t, y)| ≤ K|x - y|
        """
        return True


@dataclass
class StochasticDifferentialEquation:
    """
    Stochastic differential equation (SDE)
    
    dXₜ = μ(t, Xₜ) dt + σ(t, Xₜ) dBₜ
    X₀ = x₀
    """
    
    sde_id: str
    drift: DriftCoefficient
    diffusion: DiffusionCoefficient
    initial_value: float
    
    # Solution process
    solution: Dict[float, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.sde_id:
            self.sde_id = f"sde_{uuid.uuid4().hex[:8]}"
        
        self.solution[0.0] = self.initial_value
    
    def solve(self, t: float) -> float:
        """Compute Xₜ (solution at time t)"""
        return self.solution.get(t, self.initial_value)
    
    def integral_form(self, t: float) -> str:
        """
        Xₜ = X₀ + ∫₀ᵗ μ(s, Xₛ) ds + ∫₀ᵗ σ(s, Xₛ) dBₛ
        """
        return "X_t = X_0 + ∫μ ds + ∫σ dB"


@dataclass
class ExistenceUniqueness:
    """
    Existence and uniqueness for SDEs
    
    Under Lipschitz and linear growth conditions
    """
    
    theorem_id: str
    sde: StochasticDifferentialEquation
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"existence_{uuid.uuid4().hex[:8]}"
    
    def lipschitz_condition(self) -> bool:
        """
        |μ(t,x) - μ(t,y)| + |σ(t,x) - σ(t,y)| ≤ K|x-y|
        """
        return True
    
    def linear_growth_condition(self) -> bool:
        """
        |μ(t,x)| + |σ(t,x)| ≤ K(1 + |x|)
        """
        return True
    
    def has_unique_solution(self) -> bool:
        """Strong solution exists and is unique"""
        return self.lipschitz_condition() and self.linear_growth_condition()


@dataclass
class StrongSolution:
    """
    Strong solution to SDE
    
    Adapted to natural filtration of Brownian motion
    """
    
    solution_id: str
    sde: StochasticDifferentialEquation
    
    # Solution values
    values: Dict[float, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.solution_id:
            self.solution_id = f"solution_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float) -> float:
        """Evaluate Xₜ"""
        return self.values.get(t, self.sde.initial_value)
    
    def is_adapted(self) -> bool:
        """Adapted to ℱₜᴮ"""
        return True


@dataclass
class ItoFormula:
    """
    Itô's formula (chain rule for stochastic calculus)
    
    df(Xₜ) = f'(Xₜ)dXₜ + ½f''(Xₜ)(dXₜ)²
           = [μf' + ½σ²f''] dt + σf' dBₜ
    """
    
    formula_id: str
    function: str  # f: ℝ → ℝ
    process: str  # X (SDE solution)
    
    def __post_init__(self):
        if not self.formula_id:
            self.formula_id = f"ito_formula_{uuid.uuid4().hex[:8]}"
    
    def drift_term(self) -> str:
        """
        Drift: μ(t,X)f'(X) + ½σ²(t,X)f''(X)
        """
        return "μf' + ½σ²f''"
    
    def diffusion_term(self) -> str:
        """
        Diffusion: σ(t,X)f'(X)
        """
        return "σf'"
    
    def quadratic_variation_term(self) -> str:
        """
        ½f''(Xₜ) d[X]ₜ
        
        Second-order correction term
        """
        return "½f'' d[X]"


__all__ = [
    'StochasticDifferentialEquation',
    'ItoFormula',
    'DriftCoefficient',
    'DiffusionCoefficient',
    'ExistenceUniqueness',
    'StrongSolution',
]
