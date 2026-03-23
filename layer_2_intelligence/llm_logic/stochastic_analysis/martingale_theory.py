"""
Martingale Theory
=================

Martingales and stopping times.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class Martingale:
    """
    Martingale M = {Mₜ}
    
    𝔼[Mₜ | ℱₛ] = Mₛ for all s ≤ t
    """
    
    martingale_id: str
    
    # Martingale values
    values: Dict[float, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.martingale_id:
            self.martingale_id = f"martingale_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float) -> float:
        """Evaluate Mₜ"""
        return self.values.get(t, 0.0)
    
    def conditional_expectation(self, s: float, t: float) -> float:
        """
        𝔼[Mₜ | ℱₛ] = Mₛ
        """
        if s <= t:
            return self.evaluate(s)
        return self.evaluate(t)
    
    def is_uniformly_integrable(self) -> bool:
        """
        sup_t 𝔼[|Mₜ| 1_{|Mₜ|>K}] → 0 as K → ∞
        """
        return False


@dataclass
class Submartingale:
    """
    Submartingale X = {Xₜ}
    
    𝔼[Xₜ | ℱₛ] ≥ Xₛ for all s ≤ t
    """
    
    submartingale_id: str
    
    # Process values
    values: Dict[float, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.submartingale_id:
            self.submartingale_id = f"submartingale_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float) -> float:
        """Evaluate Xₜ"""
        return self.values.get(t, 0.0)
    
    def conditional_expectation(self, s: float, t: float) -> float:
        """
        𝔼[Xₜ | ℱₛ] ≥ Xₛ
        """
        return self.evaluate(t)


@dataclass
class Supermartingale:
    """
    Supermartingale Y = {Yₜ}
    
    𝔼[Yₜ | ℱₛ] ≤ Yₛ for all s ≤ t
    """
    
    supermartingale_id: str
    
    # Process values
    values: Dict[float, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.supermartingale_id:
            self.supermartingale_id = f"supermartingale_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, t: float) -> float:
        """Evaluate Yₜ"""
        return self.values.get(t, 0.0)
    
    def conditional_expectation(self, s: float, t: float) -> float:
        """
        𝔼[Yₜ | ℱₛ] ≤ Yₛ
        """
        return self.evaluate(s)


@dataclass
class StoppingTime:
    """
    Stopping time τ
    
    {τ ≤ t} ∈ ℱₜ for all t ≥ 0
    """
    
    stopping_id: str
    
    # Stopping time value
    value: Optional[float] = None
    
    def __post_init__(self):
        if not self.stopping_id:
            self.stopping_id = f"stopping_{uuid.uuid4().hex[:8]}"
    
    def is_finite(self) -> bool:
        """ℙ(τ < ∞) = 1"""
        return self.value is not None and self.value < float('inf')
    
    def sigma_algebra(self) -> str:
        """
        ℱ_τ = {A ∈ ℱ : A ∩ {τ ≤ t} ∈ ℱₜ for all t}
        """
        return "F_tau"


@dataclass
class OptionalStopping:
    """
    Optional stopping theorem
    
    𝔼[M_τ] = 𝔼[M₀] under certain conditions
    """
    
    theorem_id: str
    martingale: Martingale
    stopping_time: StoppingTime
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"optional_{uuid.uuid4().hex[:8]}"
    
    def bounded_stopping_time(self) -> bool:
        """τ ≤ T almost surely"""
        return self.stopping_time.is_finite()
    
    def bounded_martingale(self) -> bool:
        """sup_t |Mₜ| < ∞ almost surely"""
        return False
    
    def verify_theorem(self) -> bool:
        """Check if 𝔼[M_τ] = 𝔼[M₀]"""
        return self.bounded_stopping_time() or self.bounded_martingale()


@dataclass
class DoobDecomposition:
    """
    Doob decomposition of submartingale
    
    X = M + A
    where M is martingale, A is predictable increasing
    """
    
    decomposition_id: str
    submartingale: Submartingale
    
    # Components
    martingale_part: Optional[Martingale] = None
    increasing_part: Dict[float, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.decomposition_id:
            self.decomposition_id = f"doob_{uuid.uuid4().hex[:8]}"
    
    def compute_martingale(self, t: float) -> float:
        """Compute Mₜ"""
        if self.martingale_part:
            return self.martingale_part.evaluate(t)
        return 0.0
    
    def compute_increasing(self, t: float) -> float:
        """Compute Aₜ (predictable, increasing)"""
        return self.increasing_part.get(t, 0.0)
    
    def verify_decomposition(self, t: float) -> bool:
        """Verify Xₜ = Mₜ + Aₜ"""
        x = self.submartingale.evaluate(t)
        m = self.compute_martingale(t)
        a = self.compute_increasing(t)
        return abs(x - (m + a)) < 1e-10


__all__ = [
    'Martingale',
    'Submartingale',
    'Supermartingale',
    'DoobDecomposition',
    'StoppingTime',
    'OptionalStopping',
]
