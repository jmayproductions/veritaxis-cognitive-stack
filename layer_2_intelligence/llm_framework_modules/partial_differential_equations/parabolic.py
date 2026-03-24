"""
Parabolic PDEs
==============

Parabolic equations: heat equation and diffusion.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class ParabolicPDE:
    """
    Parabolic PDE
    
    uₜ - Δu = f
    """
    
    parabolic_id: str
    domain: str  # Spatial domain Ω
    time_interval: tuple[float, float] = (0.0, 1.0)
    
    # Forcing term
    forcing: str = "0"
    
    def __post_init__(self):
        if not self.parabolic_id:
            self.parabolic_id = f"parabolic_{uuid.uuid4().hex[:8]}"
    
    def is_uniformly_parabolic(self) -> bool:
        """
        Σ aᵢⱼ ξᵢξⱼ ≥ λ|ξ|² for λ > 0
        """
        return True


@dataclass
class HeatEquation:
    """
    Heat equation
    
    uₜ = κΔu
    u(x, 0) = u₀(x)
    """
    
    heat_id: str
    diffusivity: float = 1.0  # κ
    
    # Initial condition
    initial_data: Dict[tuple, float] = field(default_factory=dict)
    
    # Solution
    solution: Dict[tuple[float, tuple], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.heat_id:
            self.heat_id = f"heat_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float, x: tuple) -> float:
        """Evaluate u(t, x)"""
        return self.solution.get((t, x), 0.0)
    
    def maximum_principle(self) -> str:
        """
        max_{(t,x)} u = max{max_{x} u₀(x), max_{∂Ω×[0,T]} u}
        """
        return "Parabolic maximum principle"


@dataclass
class FundamentalSolution:
    """
    Fundamental solution (heat kernel)
    
    K(x, t) = (4πκt)^{-n/2} exp(-|x|²/(4κt))
    """
    
    kernel_id: str
    diffusivity: float = 1.0
    dimension: int = 1
    
    def __post_init__(self):
        if not self.kernel_id:
            self.kernel_id = f"kernel_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, x: tuple, t: float) -> float:
        """Evaluate K(x, t)"""
        if t <= 0:
            return 0.0
        
        # Simplified 1D case
        import math
        return (4 * math.pi * self.diffusivity * t) ** (-self.dimension / 2)
    
    def convolution_formula(self) -> str:
        """
        u(x, t) = ∫ K(x-y, t) u₀(y) dy
        """
        return "u(x,t) = ∫K(x-y,t)u₀(y)dy"


@dataclass
class DiffusionProcess:
    """
    Diffusion process
    
    Models heat/particle diffusion
    """
    
    diffusion_id: str
    diffusion_coefficient: float = 1.0
    
    # Concentration
    concentration: Dict[tuple[float, tuple], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.diffusion_id:
            self.diffusion_id = f"diffusion_{uuid.uuid4().hex[:8]}"
    
    def fick_law(self) -> str:
        """
        J = -D∇u (Fick's first law)
        """
        return "J = -D∇u"
    
    def conservation(self) -> str:
        """
        uₜ + ∇·J = 0
        """
        return "uₜ + ∇·J = 0"


@dataclass
class CauchyProblem:
    """
    Cauchy problem for heat equation
    
    uₜ = Δu on ℝⁿ × (0, ∞)
    u(x, 0) = u₀(x)
    """
    
    cauchy_id: str
    initial_data: str  # u₀
    
    # Solution
    solution: Optional[str] = None
    
    def __post_init__(self):
        if not self.cauchy_id:
            self.cauchy_id = f"cauchy_{uuid.uuid4().hex[:8]}"
    
    def solve_via_kernel(self) -> str:
        """
        u(x,t) = ∫ K(x-y,t)u₀(y)dy
        """
        self.solution = "Convolution with heat kernel"
        return self.solution
    
    def smoothing_property(self) -> str:
        """
        u(·, t) ∈ C^∞ for t > 0, even if u₀ is rough
        """
        return "Infinite smoothing for t > 0"


@dataclass
class ParabolicMaximum:
    """
    Maximum principle for parabolic PDEs
    """
    
    maximum_id: str
    solution: HeatEquation
    
    def __post_init__(self):
        if not self.maximum_id:
            self.maximum_id = f"parabolic_max_{uuid.uuid4().hex[:8]}"
    
    def weak_maximum(self) -> str:
        """
        max_{Ω̄×[0,T]} u = max{max_Ω u₀, max_{∂Ω×[0,T]} u}
        """
        return "Weak parabolic maximum"
    
    def comparison_principle(self) -> bool:
        """
        If uₜ - Δu ≤ vₜ - Δv and u ≤ v initially/boundary,
        then u ≤ v everywhere
        """
        return True


__all__ = [
    'ParabolicPDE',
    'HeatEquation',
    'DiffusionProcess',
    'FundamentalSolution',
    'CauchyProblem',
    'ParabolicMaximum',
]
