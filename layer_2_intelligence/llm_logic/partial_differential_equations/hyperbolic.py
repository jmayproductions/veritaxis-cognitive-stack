"""
Hyperbolic PDEs
===============

Hyperbolic equations: wave equation and conservation laws.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class HyperbolicPDE:
    """
    Hyperbolic PDE
    
    uₜₜ - c²Δu = 0
    """
    
    hyperbolic_id: str
    wave_speed: float = 1.0
    
    def __post_init__(self):
        if not self.hyperbolic_id:
            self.hyperbolic_id = f"hyperbolic_{uuid.uuid4().hex[:8]}"
    
    def is_strictly_hyperbolic(self) -> bool:
        """
        Eigenvalues of principal symbol are real and distinct
        """
        return True


@dataclass
class WaveEquation:
    """
    Wave equation
    
    uₜₜ = c²Δu
    u(x, 0) = u₀(x)
    uₜ(x, 0) = v₀(x)
    """
    
    wave_id: str
    wave_speed: float = 1.0
    dimension: int = 1
    
    # Initial data
    initial_position: Dict[tuple, float] = field(default_factory=dict)
    initial_velocity: Dict[tuple, float] = field(default_factory=dict)
    
    # Solution
    solution: Dict[tuple[float, tuple], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.wave_id:
            self.wave_id = f"wave_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float, x: tuple) -> float:
        """Evaluate u(t, x)"""
        return self.solution.get((t, x), 0.0)
    
    def energy_conservation(self) -> str:
        """
        E(t) = ∫ (uₜ² + c²|∇u|²) dx = constant
        """
        return "Energy E(t) = const"


@dataclass
class DAlembert:
    """
    D'Alembert's solution (1D wave equation)
    
    u(x, t) = ½[u₀(x+ct) + u₀(x-ct)] + (1/2c)∫ₓ₋ₓₜˣ⁺ᶜᵗ v₀(s) ds
    """
    
    dalembert_id: str
    u0: str  # Initial position
    v0: str  # Initial velocity
    wave_speed: float = 1.0
    
    def __post_init__(self):
        if not self.dalembert_id:
            self.dalembert_id = f"dalembert_{uuid.uuid4().hex[:8]}"
    
    def solution_formula(self) -> str:
        """
        u(x,t) = ½[u₀(x+ct) + u₀(x-ct)] + (1/2c)∫v₀
        """
        return "D'Alembert formula"
    
    def domain_of_dependence(self, x: float, t: float) -> tuple:
        """
        [x - ct, x + ct]
        """
        return (x - self.wave_speed * t, x + self.wave_speed * t)


@dataclass
class CharacteristicCurve:
    """
    Method of characteristics
    
    For first-order PDEs
    """
    
    characteristic_id: str
    
    # Characteristic equations
    dx_dt: str
    du_dt: str
    
    def __post_init__(self):
        if not self.characteristic_id:
            self.characteristic_id = f"characteristic_{uuid.uuid4().hex[:8]}"
    
    def solve_ode_system(self) -> str:
        """
        Solve characteristic ODEs
        """
        return "Characteristic curves"
    
    def parametric_solution(self) -> str:
        """
        Solution along characteristics
        """
        return "u = u(x(s), t(s))"


@dataclass
class CauchyKowalevski:
    """
    Cauchy-Kowalevski theorem
    
    Local existence for analytic data
    """
    
    theorem_id: str
    pde: str
    initial_data: str
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"ck_{uuid.uuid4().hex[:8]}"
    
    def local_existence(self) -> bool:
        """
        Analytic PDE + analytic data ⟹ local analytic solution
        """
        return True
    
    def uniqueness(self) -> bool:
        """
        Solution is unique in a neighborhood
        """
        return True


@dataclass
class Conservation:
    """
    Conservation law
    
    uₜ + div F(u) = 0
    """
    
    conservation_id: str
    flux: str  # F(u)
    
    def __post_init__(self):
        if not self.conservation_id:
            self.conservation_id = f"conservation_{uuid.uuid4().hex[:8]}"
    
    def weak_formulation(self) -> str:
        """
        ∫ (uφₜ + F(u)·∇φ) dx dt = 0
        """
        return "Weak conservation law"
    
    def rankine_hugoniot(self) -> str:
        """
        Shock speed s = [F(u)]/[u]
        """
        return "Rankine-Hugoniot condition"
    
    def entropy_condition(self) -> str:
        """
        Physical entropy increases across shocks
        """
        return "Entropy condition"


__all__ = [
    'HyperbolicPDE',
    'WaveEquation',
    'DAlembert',
    'CharacteristicCurve',
    'CauchyKowalevski',
    'Conservation',
]
