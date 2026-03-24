"""
Optimization Algorithms
=======================

Gradient-based methods for convex optimization.
"""

from typing import Dict, List, Optional, Callable, Tuple
from dataclasses import dataclass, field
import uuid


@dataclass
class GradientDescent:
    """
    Gradient descent
    
    xₖ₊₁ = xₖ - αₖ∇f(xₖ)
    """
    
    gd_id: str
    
    # Current point
    x: Tuple[float, ...] = tuple()
    
    # Step size
    alpha: float = 0.01
    
    # Iteration count
    iteration: int = 0
    
    def __post_init__(self):
        if not self.gd_id:
            self.gd_id = f"gradient_descent_{uuid.uuid4().hex[:8]}"
    
    def step(self, gradient: Tuple[float, ...]) -> Tuple[float, ...]:
        """
        xₖ₊₁ = xₖ - α∇f(xₖ)
        """
        self.iteration += 1
        return tuple(xi - self.alpha * gi for xi, gi in zip(self.x, gradient))
    
    def convergence_rate(self) -> str:
        """
        For smooth strongly convex: O((1-α)ᵏ) linear
        For smooth convex: O(1/k) sublinear
        """
        return "Convergence depends on strong convexity"
    
    def step_size_selection(self) -> List[str]:
        """
        Methods for choosing step size
        """
        return [
            "Fixed step size",
            "Backtracking line search",
            "Exact line search",
            "Diminishing step size: αₖ → 0, Σαₖ = ∞",
        ]


@dataclass
class AcceleratedGradientMethod:
    """
    Nesterov's accelerated gradient method
    
    Optimal first-order method
    """
    
    agm_id: str
    
    # Current point
    x: Tuple[float, ...] = tuple()
    
    # Momentum point
    y: Tuple[float, ...] = tuple()
    
    # Iteration
    k: int = 0
    
    def __post_init__(self):
        if not self.agm_id:
            self.agm_id = f"accelerated_gd_{uuid.uuid4().hex[:8]}"
    
    def step(self, grad_y: Tuple[float, ...], L: float) -> Tuple[float, ...]:
        """
        xₖ₊₁ = yₖ - (1/L)∇f(yₖ)
        yₖ₊₁ = xₖ₊₁ + ((k-1)/(k+2))(xₖ₊₁ - xₖ)
        """
        return tuple()  # Simplified
    
    def convergence_rate(self) -> str:
        """
        O(1/k²) for smooth convex
        
        Better than O(1/k) for gradient descent
        """
        return "Optimal convergence for smooth convex"
    
    def momentum(self) -> str:
        """
        Extrapolation step accelerates convergence
        """
        return "Momentum from previous iterates"


@dataclass
class SubgradientMethod:
    """
    Subgradient method for non-smooth convex
    
    xₖ₊₁ = xₖ - αₖgₖ where gₖ ∈ ∂f(xₖ)
    """
    
    subgrad_id: str
    
    # Current point
    x: Tuple[float, ...] = tuple()
    
    def __post_init__(self):
        if not self.subgrad_id:
            self.subgrad_id = f"subgradient_{uuid.uuid4().hex[:8]}"
    
    def step(self, subgradient: Tuple[float, ...], alpha: float) -> Tuple[float, ...]:
        """
        xₖ₊₁ = xₖ - αₖgₖ
        """
        return tuple(xi - alpha * gi for xi, gi in zip(self.x, subgradient))
    
    def step_size_rules(self) -> List[str]:
        """
        Step size selection for subgradient method
        """
        return [
            "Constant step: αₖ = α",
            "Square summable: Σαₖ² < ∞, Σαₖ = ∞",
            "Nonsummable diminishing: αₖ → 0, Σαₖ = ∞",
        ]
    
    def convergence(self) -> str:
        """
        f(best xₖ) - f* = O(1/√k)
        
        Slower than gradient descent
        """
        return "Sublinear convergence"


@dataclass
class ProximalGradientMethod:
    """
    Proximal gradient method for f(x) + g(x)
    
    xₖ₊₁ = prox_{αg}(xₖ - α∇f(xₖ))
    """
    
    proxgrad_id: str
    
    def __post_init__(self):
        if not self.proxgrad_id:
            self.proxgrad_id = f"prox_grad_{uuid.uuid4().hex[:8]}"
    
    def step(
        self,
        x: Tuple[float, ...],
        grad_f: Tuple[float, ...],
        prox_g: Callable,
        alpha: float
    ) -> Tuple[float, ...]:
        """
        Gradient step on smooth f, proximal step on non-smooth g
        """
        # Gradient step
        y = tuple(xi - alpha * gi for xi, gi in zip(x, grad_f))
        # Proximal step
        return prox_g(y, alpha)
    
    def composite_problems(self) -> str:
        """
        minimize f(x) + g(x)
        
        f smooth, g non-smooth with known prox
        """
        return "For composite objective"
    
    def examples(self) -> List[str]:
        """
        Applications
        """
        return [
            "LASSO: f(x) = ‖Ax-b‖² + λ‖x‖₁",
            "Total variation denoising",
            "Matrix completion",
        ]


@dataclass
class FrankWolfe:
    """
    Frank-Wolfe algorithm (conditional gradient)
    
    Projection-free method
    """
    
    fw_id: str
    
    def __post_init__(self):
        if not self.fw_id:
            self.fw_id = f"frank_wolfe_{uuid.uuid4().hex[:8]}"
    
    def step(self) -> str:
        """
        1. sₖ = argmin_{s∈C} ⟨∇f(xₖ),s⟩ (linear minimization)
        2. xₖ₊₁ = xₖ + γₖ(sₖ - xₖ) (move toward sₖ)
        """
        return "Linear minimization oracle"
    
    def projection_free(self) -> str:
        """
        Avoids projections onto C
        
        Only needs linear optimization over C
        """
        return "No projection step required"
    
    def convergence(self) -> str:
        """
        O(1/k) for smooth convex
        """
        return "Sublinear convergence"


@dataclass
class CoordinateDescent:
    """
    Coordinate descent
    
    Minimize over one coordinate at a time
    """
    
    cd_id: str
    
    def __post_init__(self):
        if not self.cd_id:
            self.cd_id = f"coord_descent_{uuid.uuid4().hex[:8]}"
    
    def step(self) -> str:
        """
        xₖ₊₁ = argmin_y f(x₁,...,xᵢ₋₁,y,xᵢ₊₁,...,xₙ)
        
        Optimize coordinate i
        """
        return "Univariate optimization"
    
    def coordinate_selection(self) -> List[str]:
        """
        Ways to choose coordinate
        """
        return [
            "Cyclic: 1,2,...,n,1,2,...",
            "Random: sample uniformly",
            "Greedy: largest gradient component",
        ]
    
    def separability(self) -> str:
        """
        Efficient when f separable or coordinate updates cheap
        """
        return "Exploits problem structure"


__all__ = [
    'GradientDescent',
    'AcceleratedGradientMethod',
    'SubgradientMethod',
    'ProximalGradientMethod',
    'FrankWolfe',
    'CoordinateDescent',
]
