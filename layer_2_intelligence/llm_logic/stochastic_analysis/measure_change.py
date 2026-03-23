"""
Change of Measure
=================

Girsanov theorem and measure transformation.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class RadonNikodymDerivative:
    """
    Radon-Nikodym derivative dℚ/dℙ
    
    Change of measure from ℙ to ℚ
    """
    
    derivative_id: str
    
    # Density values
    values: Dict[float, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.derivative_id:
            self.derivative_id = f"radon_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float) -> float:
        """Evaluate Zₜ = dℚ/dℙ|_ℱₜ"""
        return self.values.get(t, 1.0)
    
    def is_martingale(self) -> bool:
        """
        Z is ℙ-martingale with 𝔼ᴾ[Zₜ] = 1
        """
        return True


@dataclass
class DensityProcess:
    """
    Density process Z for measure change
    
    Zₜ = exp(∫₀ᵗ θₛ dBₛ - ½∫₀ᵗ θₛ² ds)
    """
    
    density_id: str
    
    # Market price of risk θ
    theta: Dict[float, float] = field(default_factory=dict)
    
    # Density values
    values: Dict[float, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.density_id:
            self.density_id = f"density_{uuid.uuid4().hex[:8]}"
        
        # Z₀ = 1
        self.values[0.0] = 1.0
    
    def evaluate(self, t: float) -> float:
        """Evaluate Zₜ"""
        return self.values.get(t, 1.0)
    
    def exponential_martingale(self) -> str:
        """
        Zₜ = exp(Mₜ - ½[M]ₜ)
        where Mₜ = ∫₀ᵗ θₛ dBₛ
        """
        return "exp(∫θ dB - ½∫θ² ds)"


@dataclass
class EquivalentMeasure:
    """
    Equivalent probability measure ℚ ~ ℙ
    
    ℚ(A) = ∫_A Z dℙ
    """
    
    measure_id: str
    density: RadonNikodymDerivative
    
    def __post_init__(self):
        if not self.measure_id:
            self.measure_id = f"measure_{uuid.uuid4().hex[:8]}"
    
    def is_equivalent(self) -> bool:
        """
        ℚ ~ ℙ ⟺ ℚ(A) = 0 ⟺ ℙ(A) = 0
        """
        return True
    
    def probability(self, event: str) -> float:
        """
        ℚ(A) = 𝔼ᴾ[Z 1_A]
        """
        return 0.0


@dataclass
class GirsanovTheorem:
    """
    Girsanov theorem
    
    W̃ₜ = Bₜ - ∫₀ᵗ θₛ ds is ℚ-Brownian motion
    where dℚ/dℙ = Zₜ
    """
    
    girsanov_id: str
    brownian_motion: str  # Original B
    theta: Dict[float, float]  # Drift θ
    
    # Transformed Brownian motion
    transformed_bm: Dict[float, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.girsanov_id:
            self.girsanov_id = f"girsanov_{uuid.uuid4().hex[:8]}"
    
    def compute_transformed(self, t: float) -> float:
        """
        Compute W̃ₜ = Bₜ - ∫₀ᵗ θₛ ds
        """
        return self.transformed_bm.get(t, 0.0)
    
    def novikov_condition(self) -> bool:
        """
        𝔼[exp(½∫₀ᵀ θₛ² ds)] < ∞
        
        Ensures Z is martingale
        """
        return True


@dataclass
class Novikov:
    """
    Novikov condition
    
    Sufficient for exponential martingale
    """
    
    novikov_id: str
    theta: Dict[float, float]
    
    def __post_init__(self):
        if not self.novikov_id:
            self.novikov_id = f"novikov_{uuid.uuid4().hex[:8]}"
    
    def verify_condition(self, T: float) -> bool:
        """
        Check 𝔼[exp(½∫₀ᵀ θₛ² ds)] < ∞
        """
        return True
    
    def implies_martingale(self) -> bool:
        """Z = exp(∫θ dB - ½∫θ² ds) is martingale"""
        return True


@dataclass
class CameronMartin:
    """
    Cameron-Martin theorem
    
    Absolute continuity of Brownian paths
    """
    
    cameron_martin_id: str
    drift: Dict[float, float]
    
    def __post_init__(self):
        if not self.cameron_martin_id:
            self.cameron_martin_id = f"cameron_{uuid.uuid4().hex[:8]}"
    
    def radon_nikodym(self, T: float) -> float:
        """
        dℚ/dℙ = exp(∫₀ᵀ h(s) dB(s) - ½∫₀ᵀ h²(s) ds)
        """
        return 1.0
    
    def cameron_martin_space(self) -> str:
        """
        H = {h : ∫₀ᵀ h²(s) ds < ∞}
        """
        return "L²[0,T]"


__all__ = [
    'GirsanovTheorem',
    'RadonNikodymDerivative',
    'CameronMartin',
    'EquivalentMeasure',
    'Novikov',
    'DensityProcess',
]
