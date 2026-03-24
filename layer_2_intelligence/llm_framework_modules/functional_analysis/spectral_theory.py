"""
Spectral Theory
===============

Spectrum and spectral decomposition of operators.
"""

from typing import Dict, List, Set, Optional, Any, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
import uuid

from .linear_operators import LinearOperator, BoundedOperator


class SpectrumType(Enum):
    """Types of spectral components"""
    POINT = "point"  # Eigenvalues
    CONTINUOUS = "continuous"
    RESIDUAL = "residual"
    APPROXIMATE = "approximate"


@dataclass
class Spectrum:
    """
    Spectrum of operator σ(T)
    
    σ(T) = {λ ∈ ℂ : T - λI not invertible}
    """
    
    spectrum_id: str
    operator: LinearOperator
    
    # Spectral values
    spectral_values: Set[complex] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.spectrum_id:
            self.spectrum_id = f"spectrum_{uuid.uuid4().hex[:8]}"
    
    def contains(self, lambda_: complex) -> bool:
        """Check if λ ∈ σ(T)"""
        return lambda_ in self.spectral_values
    
    def is_closed(self) -> bool:
        """Spectrum is always closed"""
        return True
    
    def is_bounded(self) -> bool:
        """Check if σ(T) is bounded"""
        # For bounded operators, σ(T) is compact
        return isinstance(self.operator, BoundedOperator)
    
    def resolvent_set(self) -> Set[complex]:
        """Resolvent set ρ(T) = ℂ \ σ(T)"""
        # Complement of spectrum (infinite in general)
        return set()  # Simplified


@dataclass
class PointSpectrum:
    """
    Point spectrum σ_p(T)
    
    Eigenvalues: {λ : ∃x≠0 with T(x) = λx}
    """
    
    point_spectrum_id: str
    operator: LinearOperator
    
    # Eigenvalues and eigenvectors
    eigenvalues: Set[complex] = field(default_factory=set)
    eigenvectors: Dict[complex, Set[str]] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.point_spectrum_id:
            self.point_spectrum_id = f"point_spec_{uuid.uuid4().hex[:8]}"
    
    def add_eigenvalue(self, lambda_: complex, eigenvector: str):
        """Add eigenvalue with eigenvector"""
        self.eigenvalues.add(lambda_)
        if lambda_ not in self.eigenvectors:
            self.eigenvectors[lambda_] = set()
        self.eigenvectors[lambda_].add(eigenvector)
    
    def eigenspace(self, lambda_: complex) -> Set[str]:
        """Eigenspace E_λ = {x : T(x) = λx}"""
        return self.eigenvectors.get(lambda_, set())
    
    def algebraic_multiplicity(self, lambda_: complex) -> int:
        """Algebraic multiplicity of eigenvalue"""
        # Would compute multiplicity from characteristic polynomial
        return 1  # Simplified


@dataclass
class ContinuousSpectrum:
    """
    Continuous spectrum σ_c(T)
    
    λ where T - λI not invertible but injective
    """
    
    continuous_spectrum_id: str
    operator: LinearOperator
    
    # Continuous spectrum values
    spectral_values: Set[complex] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.continuous_spectrum_id:
            self.continuous_spectrum_id = f"cont_spec_{uuid.uuid4().hex[:8]}"


@dataclass
class ResidualSpectrum:
    """
    Residual spectrum σ_r(T)
    
    λ where T - λI is injective but range not dense
    """
    
    residual_spectrum_id: str
    operator: LinearOperator
    
    # Residual spectrum values
    spectral_values: Set[complex] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.residual_spectrum_id:
            self.residual_spectrum_id = f"res_spec_{uuid.uuid4().hex[:8]}"


@dataclass
class SpectralRadius:
    """
    Spectral radius r(T)
    
    r(T) = sup{|λ| : λ ∈ σ(T)}
    """
    
    radius_id: str
    operator: BoundedOperator
    spectrum: Spectrum
    
    # Computed radius
    radius: Optional[float] = None
    
    def __post_init__(self):
        if not self.radius_id:
            self.radius_id = f"spec_rad_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """Compute r(T) = sup{|λ| : λ ∈ σ(T)}"""
        if not self.spectrum.spectral_values:
            self.radius = 0.0
            return 0.0
        
        self.radius = max(abs(lambda_) for lambda_ in self.spectrum.spectral_values)
        return self.radius
    
    def gelfand_formula(self) -> float:
        """
        Gelfand formula: r(T) = lim_{n→∞} ‖T^n‖^(1/n)
        """
        # Would compute limit
        return self.radius if self.radius is not None else 0.0
    
    def bounded_by_norm(self) -> bool:
        """Verify r(T) ≤ ‖T‖"""
        if self.radius is None:
            self.compute()
        
        operator_norm = self.operator.operator_norm()
        return self.radius <= operator_norm + 1e-10


@dataclass
class SpectralTheorem:
    """
    Spectral theorem
    
    For self-adjoint/normal operators on Hilbert space
    """
    
    theorem_id: str
    operator: BoundedOperator
    
    # Spectral decomposition
    eigenvalues: List[complex] = field(default_factory=list)
    eigenprojections: List[Any] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"spec_thm_{uuid.uuid4().hex[:8]}"
    
    def is_self_adjoint(self) -> bool:
        """Check if T = T*"""
        # Would verify self-adjointness
        return True  # Simplified
    
    def spectral_decomposition(self) -> Dict[complex, Any]:
        """
        Decompose T = Σ λᵢ Pᵢ
        
        Where Pᵢ are orthogonal projections onto eigenspaces
        """
        decomposition = {}
        for i, lambda_ in enumerate(self.eigenvalues):
            if i < len(self.eigenprojections):
                decomposition[lambda_] = self.eigenprojections[i]
        
        return decomposition
    
    def spectral_measure(self) -> Any:
        """
        Spectral measure E
        
        T = ∫ λ dE(λ)
        """
        # Would construct spectral measure
        return None  # Simplified


__all__ = [
    'Spectrum',
    'PointSpectrum',
    'ContinuousSpectrum',
    'ResidualSpectrum',
    'SpectralRadius',
    'SpectralTheorem',
]
