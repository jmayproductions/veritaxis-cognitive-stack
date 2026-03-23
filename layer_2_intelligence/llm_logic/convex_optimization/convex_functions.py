"""
Convex Functions
================

Properties and operations on convex functions.
"""

from typing import Dict, List, Optional, Callable, Tuple
from dataclasses import dataclass, field
import uuid


@dataclass
class StronglyConvex:
    """
    Strongly convex function with parameter m
    
    f(θx + (1-θ)y) ≤ θf(x) + (1-θ)f(y) - (m/2)θ(1-θ)‖x-y‖²
    """
    
    sc_id: str
    
    # Strong convexity parameter
    m: float = 0.0
    
    # Function
    function: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.sc_id:
            self.sc_id = f"strongly_convex_{uuid.uuid4().hex[:8]}"
    
    def first_order_condition(self) -> str:
        """
        f(y) ≥ f(x) + ∇f(x)ᵀ(y-x) + (m/2)‖y-x‖²
        """
        return "Stronger than convexity"
    
    def second_order_condition(self) -> str:
        """
        ∇²f(x) ⪰ mI
        
        Hessian bounded below
        """
        return "Eigenvalues of Hessian ≥ m"
    
    def unique_minimizer(self) -> str:
        """
        Strongly convex functions have unique minimizers
        """
        return "x* is unique"


@dataclass
class StrictlyConvex:
    """
    Strictly convex function
    
    f(θx + (1-θ)y) < θf(x) + (1-θ)f(y) for x ≠ y, θ∈(0,1)
    """
    
    strict_id: str
    
    def __post_init__(self):
        if not self.strict_id:
            self.strict_id = f"strictly_convex_{uuid.uuid4().hex[:8]}"
    
    def hierarchy(self) -> str:
        """
        Strongly convex ⟹ Strictly convex ⟹ Convex
        """
        return "Strong > Strict > Convex"
    
    def unique_minimizer(self) -> str:
        """
        Strictly convex implies unique minimizer
        """
        return "At most one minimizer"


@dataclass
class Subgradient:
    """
    Subgradient g ∈ ∂f(x)
    
    f(y) ≥ f(x) + gᵀ(y-x) for all y
    """
    
    subgrad_id: str
    
    # Point
    x: Tuple[float, ...] = tuple()
    
    # Subgradient vector
    g: Tuple[float, ...] = tuple()
    
    def __post_init__(self):
        if not self.subgrad_id:
            self.subgrad_id = f"subgradient_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        g supports f from below at x
        """
        return "Generalized gradient"
    
    def subdifferential(self) -> str:
        """
        ∂f(x) = {g : f(y) ≥ f(x) + gᵀ(y-x) ∀y}
        
        Set of all subgradients
        """
        return "Subdifferential is convex set"
    
    def optimality_condition(self) -> str:
        """
        x* optimal ⟺ 0 ∈ ∂f(x*)
        """
        return "Zero in subdifferential"
    
    def calculus_rules(self) -> List[str]:
        """
        Subdifferential calculus
        """
        return [
            "∂(f+g) = ∂f + ∂g",
            "∂(αf) = α∂f for α ≥ 0",
            "∂max{f,g} ⊇ ∂f ∪ ∂g",
        ]


@dataclass
class ConjugateFunction:
    """
    Convex conjugate f*(y) = sup_x (yᵀx - f(x))
    
    Fenchel conjugate / Legendre transform
    """
    
    conj_id: str
    
    # Original function
    f: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.conj_id:
            self.conj_id = f"conjugate_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        f*(y) = sup_x {⟨y,x⟩ - f(x)}
        """
        return "Supremum of affine functions"
    
    def always_convex(self) -> bool:
        """
        f* is convex even if f is not
        """
        return True
    
    def fenchel_young(self) -> str:
        """
        f(x) + f*(y) ≥ ⟨x,y⟩
        
        Fenchel-Young inequality
        """
        return "Fundamental inequality"
    
    def biconjugate(self) -> str:
        """
        f** = f if f is closed convex
        """
        return "Double conjugate recovers f"
    
    def examples(self) -> Dict[str, str]:
        """
        Common conjugate pairs
        """
        return {
            "f(x) = (1/2)‖x‖²": "f*(y) = (1/2)‖y‖²",
            "f(x) = ‖x‖": "f*(y) = indicator(‖y‖ ≤ 1)",
            "f(x) = -log(x)": "f*(y) = -log(-y) - 1",
        }


@dataclass
class ProximalOperator:
    """
    Proximal operator prox_f(v) = argmin_x {f(x) + (1/2)‖x-v‖²}
    
    Regularized minimization
    """
    
    prox_id: str
    
    # Function f
    f: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.prox_id:
            self.prox_id = f"proximal_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        prox_f(v) = argmin_x {f(x) + (1/2)‖x-v‖²}
        
        Trades off f(x) and proximity to v
        """
        return "Proximal point"
    
    def fixed_point(self) -> str:
        """
        x* = prox_f(x*) ⟺ x* minimizes f
        """
        return "Fixed point characterizes minimizer"
    
    def moreau_decomposition(self) -> str:
        """
        v = prox_f(v) + prox_f*(v)
        
        Moreau decomposition
        """
        return "Decomposition into prox of f and f*"
    
    def examples(self) -> Dict[str, str]:
        """
        Common proximal operators
        """
        return {
            "f(x) = λ‖x‖₁": "Soft-thresholding",
            "f(x) = indicator(C)": "Projection onto C",
            "f(x) = (λ/2)‖x‖²": "Scaling",
        }


@dataclass
class EpigraphFormulation:
    """
    Epigraph of function
    
    epi(f) = {(x,t) : f(x) ≤ t}
    """
    
    epi_id: str
    
    def __post_init__(self):
        if not self.epi_id:
            self.epi_id = f"epigraph_{uuid.uuid4().hex[:8]}"
    
    def convexity_characterization(self) -> str:
        """
        f convex ⟺ epi(f) is convex set
        """
        return "Epigraph provides geometric interpretation"
    
    def reformulation(self) -> str:
        """
        minimize f(x) ⟺ minimize t
                        subject to f(x) ≤ t
        
        Epigraph form
        """
        return "Transform to standard form"
    
    def perspective_function(self) -> str:
        """
        g(x,t) = tf(x/t) for t > 0
        
        Perspective preserves convexity
        """
        return "Perspective operation"


__all__ = [
    'StronglyConvex',
    'StrictlyConvex',
    'Subgradient',
    'ConjugateFunction',
    'ProximalOperator',
    'EpigraphFormulation',
]
