"""
Duality Theory
==============

Lagrangian duality and strong/weak duality.
"""

from typing import Dict, List, Optional, Callable, Tuple
from dataclasses import dataclass, field
import uuid


@dataclass
class LagrangianDual:
    """
    Lagrangian L(x,λ,ν) = f(x) + Σλᵢgᵢ(x) + Σνⱼhⱼ(x)
    
    Combines objective and constraints
    """
    
    lagrangian_id: str
    
    # Objective f
    f: Optional[Callable] = None
    
    # Inequality constraints gᵢ
    g: List[Callable] = field(default_factory=list)
    
    # Equality constraints hⱼ
    h: List[Callable] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.lagrangian_id:
            self.lagrangian_id = f"lagrangian_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, x: Tuple[float, ...], lambda_: List[float], nu: List[float]) -> float:
        """
        L(x,λ,ν) = f(x) + Σλᵢgᵢ(x) + Σνⱼhⱼ(x)
        """
        result = self.f(x) if self.f else 0.0
        
        for gi, li in zip(self.g, lambda_):
            result += li * gi(x)
        
        for hj, nj in zip(self.h, nu):
            result += nj * hj(x)
        
        return result
    
    def saddle_point(self) -> str:
        """
        (x*,λ*,ν*) is saddle point if
        L(x*,λ,ν) ≤ L(x*,λ*,ν*) ≤ L(x,λ*,ν*)
        """
        return "Saddle point characterizes optimality"
    
    def dual_variables(self) -> str:
        """
        λ ≥ 0: inequality multipliers
        ν: equality multipliers
        """
        return "Lagrange multipliers"


@dataclass
class DualProblem:
    """
    Dual problem
    
    maximize g(λ,ν) = inf_x L(x,λ,ν)
    subject to λ ≥ 0
    """
    
    dual_id: str
    
    # Dual function
    g: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.dual_id:
            self.dual_id = f"dual_problem_{uuid.uuid4().hex[:8]}"
    
    def dual_function(self) -> str:
        """
        g(λ,ν) = inf_x L(x,λ,ν)
        
        Always concave (supremum of affine functions)
        """
        return "Dual objective is concave"
    
    def dual_feasibility(self) -> str:
        """
        λ ≥ 0
        
        Non-negative dual variables for inequalities
        """
        return "Dual feasible region"
    
    def dual_optimal_value(self) -> str:
        """
        d* = sup_{λ≥0,ν} g(λ,ν)
        """
        return "Dual optimal value"


@dataclass
class WeakDuality:
    """
    Weak duality
    
    d* ≤ p*
    
    Dual optimal ≤ primal optimal
    """
    
    weak_id: str
    
    def __post_init__(self):
        if not self.weak_id:
            self.weak_id = f"weak_duality_{uuid.uuid4().hex[:8]}"
    
    def theorem(self) -> str:
        """
        For any λ ≥ 0, ν: g(λ,ν) ≤ p*
        
        Always holds
        """
        return "Dual provides lower bound on primal"
    
    def certificate(self) -> str:
        """
        Dual feasible point gives lower bound
        """
        return "Dual solution certifies primal bound"


@dataclass
class StrongDuality:
    """
    Strong duality
    
    d* = p*
    
    Duality gap is zero
    """
    
    strong_id: str
    
    def __post_init__(self):
        if not self.strong_id:
            self.strong_id = f"strong_duality_{uuid.uuid4().hex[:8]}"
    
    def when_holds(self) -> str:
        """
        Strong duality holds for convex problems under
        constraint qualifications (e.g., Slater's condition)
        """
        return "Holds under constraint qualifications"
    
    def consequences(self) -> List[str]:
        """
        Implications of strong duality
        """
        return [
            "Can solve dual instead of primal",
            "KKT conditions are necessary and sufficient",
            "Complementary slackness",
            "Sensitivity analysis via dual variables",
        ]


@dataclass
class SlaterCondition:
    """
    Slater's condition (constraint qualification)
    
    ∃x : gᵢ(x) < 0 for all i, hⱼ(x) = 0 for all j
    
    Ensures strong duality
    """
    
    slater_id: str
    
    def __post_init__(self):
        if not self.slater_id:
            self.slater_id = f"slater_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Strictly feasible point exists
        """
        return "Interior point of feasible region"
    
    def for_convex_problems(self) -> str:
        """
        If convex problem satisfies Slater, then strong duality
        """
        return "Slater ⟹ d* = p* for convex problems"
    
    def refined_slater(self) -> str:
        """
        Only need strict inequality for non-affine gᵢ
        """
        return "Can relax for affine constraints"


@dataclass
class DualityGap:
    """
    Duality gap p* - d*
    
    Difference between primal and dual optimal values
    """
    
    gap_id: str
    
    # Primal value
    p: float = 0.0
    
    # Dual value
    d: float = 0.0
    
    def __post_init__(self):
        if not self.gap_id:
            self.gap_id = f"duality_gap_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        gap = p* - d* ≥ 0 (by weak duality)
        """
        return max(0.0, self.p - self.d)
    
    def optimality_certificate(self) -> str:
        """
        gap = 0 ⟺ x primal optimal and (λ,ν) dual optimal
        """
        return "Zero gap certifies optimality"
    
    def stopping_criterion(self) -> str:
        """
        Can use gap < ε as stopping condition
        """
        return "Practical stopping criterion for algorithms"


__all__ = [
    'LagrangianDual',
    'DualProblem',
    'StrongDuality',
    'WeakDuality',
    'SlaterCondition',
    'DualityGap',
]
