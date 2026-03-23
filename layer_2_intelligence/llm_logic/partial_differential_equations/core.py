"""
Core PDE Theory
===============

Fundamental concepts for partial differential equations.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid


class PDEType(Enum):
    """Types of PDEs"""
    ELLIPTIC = "elliptic"
    PARABOLIC = "parabolic"
    HYPERBOLIC = "hyperbolic"
    MIXED = "mixed"


class PDEOrder(Enum):
    """Order of PDE"""
    FIRST = 1
    SECOND = 2
    HIGHER = 3


@dataclass
class PDEClassification:
    """
    Classification of second-order PDE
    
    Based on discriminant of characteristic form
    """
    
    classification_id: str
    
    # Coefficients A, B, C in Auₓₓ + Buₓᵧ + Cuᵧᵧ + ...
    coefficients: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.classification_id:
            self.classification_id = f"classification_{uuid.uuid4().hex[:8]}"
    
    def discriminant(self) -> float:
        """
        Δ = B² - 4AC
        
        Elliptic: Δ < 0
        Parabolic: Δ = 0
        Hyperbolic: Δ > 0
        """
        A = self.coefficients.get('A', 0.0)
        B = self.coefficients.get('B', 0.0)
        C = self.coefficients.get('C', 0.0)
        return B**2 - 4*A*C
    
    def classify(self) -> PDEType:
        """Classify PDE by discriminant"""
        delta = self.discriminant()
        if delta < 0:
            return PDEType.ELLIPTIC
        elif delta == 0:
            return PDEType.PARABOLIC
        else:
            return PDEType.HYPERBOLIC


@dataclass
class PartialDifferentialEquation:
    """
    General partial differential equation
    
    F(x, u, ∂u, ∂²u, ...) = 0
    """
    
    pde_id: str
    pde_type: PDEType
    order: PDEOrder
    
    # Spatial dimension
    dimension: int = 2
    
    # Unknown function
    unknown: str = "u"
    
    def __post_init__(self):
        if not self.pde_id:
            self.pde_id = f"pde_{uuid.uuid4().hex[:8]}"
    
    def is_linear(self) -> bool:
        """Check if PDE is linear in u and its derivatives"""
        return False
    
    def is_homogeneous(self) -> bool:
        """Check if PDE is homogeneous"""
        return False


@dataclass
class LinearPDE:
    """
    Linear PDE
    
    L[u] = f
    where L is a linear differential operator
    """
    
    linear_id: str
    operator: str  # Linear operator L
    
    # Right-hand side
    forcing_term: Optional[str] = None
    
    def __post_init__(self):
        if not self.linear_id:
            self.linear_id = f"linear_{uuid.uuid4().hex[:8]}"
    
    def is_homogeneous(self) -> bool:
        """L[u] = 0"""
        return self.forcing_term is None or self.forcing_term == "0"
    
    def superposition(self) -> bool:
        """
        If u₁, u₂ are solutions, so is c₁u₁ + c₂u₂
        """
        return True


@dataclass
class QuasilinearPDE:
    """
    Quasilinear PDE
    
    Linear in highest-order derivatives
    a(x, u, ∇u)∇²u + b(x, u, ∇u) = 0
    """
    
    quasilinear_id: str
    
    # Coefficients depend on u and ∇u
    principal_part: str
    lower_order: str
    
    def __post_init__(self):
        if not self.quasilinear_id:
            self.quasilinear_id = f"quasilinear_{uuid.uuid4().hex[:8]}"
    
    def is_semilinear(self) -> bool:
        """Coefficients of highest derivatives are independent of u"""
        return False


@dataclass
class NonlinearPDE:
    """
    Fully nonlinear PDE
    
    F(x, u, ∇u, ∇²u) = 0
    """
    
    nonlinear_id: str
    equation: str
    
    def __post_init__(self):
        if not self.nonlinear_id:
            self.nonlinear_id = f"nonlinear_{uuid.uuid4().hex[:8]}"
    
    def is_uniformly_elliptic(self) -> bool:
        """
        λ|ξ|² ≤ Σ aᵢⱼ(x)ξᵢξⱼ ≤ Λ|ξ|²
        """
        return False


@dataclass
class PDEModule:
    """
    Main module for PDE operations
    """
    
    module_id: str
    
    # Components
    pdes: Dict[str, PartialDifferentialEquation] = field(default_factory=dict)
    linear_pdes: Dict[str, LinearPDE] = field(default_factory=dict)
    classifications: Dict[str, PDEClassification] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"pde_{uuid.uuid4().hex[:8]}"
    
    def create_pde(
        self,
        pde_type: PDEType,
        order: PDEOrder = PDEOrder.SECOND
    ) -> PartialDifferentialEquation:
        """Create a PDE"""
        pde = PartialDifferentialEquation(
            pde_id="",
            pde_type=pde_type,
            order=order
        )
        self.pdes[pde.pde_id] = pde
        return pde
    
    def create_linear_pde(self, operator: str) -> LinearPDE:
        """Create a linear PDE"""
        linear = LinearPDE(
            linear_id="",
            operator=operator
        )
        self.linear_pdes[linear.linear_id] = linear
        return linear
    
    def classify_pde(
        self,
        coefficients: Dict[str, float]
    ) -> PDEClassification:
        """Classify a second-order PDE"""
        classification = PDEClassification(
            classification_id="",
            coefficients=coefficients
        )
        self.classifications[classification.classification_id] = classification
        return classification
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'pdes': len(self.pdes),
            'linear_pdes': len(self.linear_pdes),
            'classifications': len(self.classifications),
        }


__all__ = [
    'PDEModule',
    'PartialDifferentialEquation',
    'PDEClassification',
    'LinearPDE',
    'QuasilinearPDE',
    'NonlinearPDE',
]
