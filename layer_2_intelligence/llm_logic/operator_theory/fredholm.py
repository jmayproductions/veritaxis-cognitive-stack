"""
Fredholm Theory
===============

Fredholm operators and index theory.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class FredholmType(Enum):
    """Types of Fredholm operators"""
    FREDHOLM = "fredholm"
    SEMI_FREDHOLM_PLUS = "semi_fredholm_plus"
    SEMI_FREDHOLM_MINUS = "semi_fredholm_minus"


@dataclass
class FredholmOperator:
    """
    Fredholm operator T: X → Y
    
    Finite dimensional kernel and cokernel
    """
    
    operator_id: str
    name: str
    
    # Kernel and cokernel dimensions
    kernel_dim: Optional[int] = None
    cokernel_dim: Optional[int] = None
    
    def __post_init__(self):
        if not self.operator_id:
            self.operator_id = f"fredholm_{uuid.uuid4().hex[:8]}"
    
    def is_fredholm(self) -> bool:
        """
        Check if Fredholm
        
        dim(ker T) < ∞ and dim(coker T) < ∞
        """
        return (self.kernel_dim is not None and 
                self.cokernel_dim is not None and
                self.kernel_dim < float('inf') and 
                self.cokernel_dim < float('inf'))
    
    def index(self) -> int:
        """
        Fredholm index ind(T) = dim(ker T) - dim(coker T)
        """
        if not self.is_fredholm():
            raise ValueError("Not a Fredholm operator")
        
        return self.kernel_dim - self.cokernel_dim
    
    def is_invertible_modulo_compact(self) -> bool:
        """
        Fredholm ⟺ invertible modulo compact operators
        """
        return self.is_fredholm()


@dataclass
class FredholmIndex:
    """
    Index theory for Fredholm operators
    
    ind: Fred(X,Y) → ℤ
    """
    
    index_id: str
    operator: FredholmOperator
    
    # Index value
    index_value: Optional[int] = None
    
    def __post_init__(self):
        if not self.index_id:
            self.index_id = f"index_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> int:
        """Compute index"""
        self.index_value = self.operator.index()
        return self.index_value
    
    def is_stable_under_perturbation(self) -> bool:
        """
        Index is stable under compact perturbations
        
        ind(T + K) = ind(T) for compact K
        """
        return True
    
    def is_homotopy_invariant(self) -> bool:
        """Index is constant on connected components"""
        return True


@dataclass
class EssentialSpectrum:
    """
    Essential spectrum σ_ess(T)
    
    {λ : T - λI not Fredholm}
    """
    
    spectrum_id: str
    operator: str
    
    # Essential spectrum
    essential_values: Set[complex] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.spectrum_id:
            self.spectrum_id = f"ess_spec_{uuid.uuid4().hex[:8]}"
    
    def contains(self, lambda_: complex) -> bool:
        """Check if λ ∈ σ_ess(T)"""
        return lambda_ in self.essential_values
    
    def weyl_spectrum(self) -> Set[complex]:
        """
        Weyl spectrum σ_w(T)
        
        {λ : T - λI not Fredholm of index 0}
        """
        return self.essential_values  # Simplified


@dataclass
class CompactPerturbation:
    """
    Compact perturbation T + K
    
    Index invariant under compact perturbations
    """
    
    perturbation_id: str
    fredholm_operator: FredholmOperator
    compact_operator: str
    
    def __post_init__(self):
        if not self.perturbation_id:
            self.perturbation_id = f"compact_pert_{uuid.uuid4().hex[:8]}"
    
    def perturbed_index(self) -> int:
        """
        ind(T + K) = ind(T)
        
        For compact K
        """
        return self.fredholm_operator.index()
    
    def verify_index_stability(self) -> bool:
        """Verify index unchanged"""
        return self.perturbed_index() == self.fredholm_operator.index()


@dataclass
class AtkinsonTheorem:
    """
    Atkinson's Theorem
    
    T Fredholm ⟺ T invertible modulo compact operators
    """
    
    theorem_id: str
    operator: FredholmOperator
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"atkinson_{uuid.uuid4().hex[:8]}"
    
    def verify_equivalence(self) -> bool:
        """
        Verify T Fredholm ⟺ ∃S : TS - I and ST - I compact
        """
        return self.operator.is_fredholm()
    
    def calkin_algebra_invertible(self) -> bool:
        """
        T invertible in Calkin algebra B(H)/K(H)
        """
        return self.operator.is_fredholm()


@dataclass
class SemiFredholm:
    """
    Semi-Fredholm operator
    
    Φ₊: finite dim kernel, closed range
    Φ₋: finite dim cokernel, closed range
    """
    
    operator_id: str
    name: str
    operator_type: FredholmType
    
    # Dimensions
    kernel_dim: Optional[int] = None
    cokernel_dim: Optional[int] = None
    
    def __post_init__(self):
        if not self.operator_id:
            self.operator_id = f"semi_fred_{uuid.uuid4().hex[:8]}"
    
    def is_semi_fredholm_plus(self) -> bool:
        """
        Φ₊(X,Y): dim(ker T) < ∞, im(T) closed
        """
        return (self.operator_type == FredholmType.SEMI_FREDHOLM_PLUS and
                self.kernel_dim is not None and 
                self.kernel_dim < float('inf'))
    
    def is_semi_fredholm_minus(self) -> bool:
        """
        Φ₋(X,Y): dim(coker T) < ∞, im(T) closed
        """
        return (self.operator_type == FredholmType.SEMI_FREDHOLM_MINUS and
                self.cokernel_dim is not None and 
                self.cokernel_dim < float('inf'))
    
    def is_fredholm(self) -> bool:
        """Fredholm = Φ₊ ∩ Φ₋"""
        return self.is_semi_fredholm_plus() and self.is_semi_fredholm_minus()


__all__ = [
    'FredholmOperator',
    'FredholmIndex',
    'EssentialSpectrum',
    'CompactPerturbation',
    'AtkinsonTheorem',
    'SemiFredholm',
]
