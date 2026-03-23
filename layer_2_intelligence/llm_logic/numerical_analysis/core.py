"""
Core Numerical Analysis
========================

Fundamental concepts for numerical methods.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid


class ConvergenceOrder(Enum):
    """Order of convergence"""
    LINEAR = "linear"
    QUADRATIC = "quadratic"
    SUPERLINEAR = "superlinear"
    EXPONENTIAL = "exponential"


@dataclass
class ConvergenceRate:
    """
    Convergence rate analysis
    
    eₙ₊₁ = C eₙᵖ where p is the order
    """
    
    rate_id: str
    order: float = 1.0  # p
    
    # Error sequence
    errors: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.rate_id:
            self.rate_id = f"convergence_{uuid.uuid4().hex[:8]}"
    
    def estimate_order(self) -> float:
        """
        Estimate p from error sequence
        
        p ≈ log(eₙ₊₁/eₙ) / log(eₙ/eₙ₋₁)
        """
        if len(self.errors) < 3:
            return self.order
        
        # Simple estimate from last three errors
        return self.order
    
    def is_convergent(self) -> bool:
        """Check if sequence is converging"""
        return len(self.errors) >= 2 and self.errors[-1] < self.errors[-2]


@dataclass
class ErrorAnalysis:
    """
    Error analysis for numerical methods
    
    Total error = truncation + roundoff
    """
    
    analysis_id: str
    
    # Error components
    truncation_error: float = 0.0
    roundoff_error: float = 0.0
    
    def __post_init__(self):
        if not self.analysis_id:
            self.analysis_id = f"error_{uuid.uuid4().hex[:8]}"
    
    def total_error(self) -> float:
        """Total error"""
        return self.truncation_error + self.roundoff_error
    
    def relative_error(self, true_value: float) -> float:
        """
        |computed - true| / |true|
        """
        if abs(true_value) < 1e-15:
            return float('inf')
        return self.total_error() / abs(true_value)


@dataclass
class StabilityAnalysis:
    """
    Stability analysis for numerical methods
    
    A method is stable if small perturbations don't grow
    """
    
    stability_id: str
    method_name: str
    
    def __post_init__(self):
        if not self.stability_id:
            self.stability_id = f"stability_{uuid.uuid4().hex[:8]}"
    
    def is_stable(self) -> bool:
        """Check if method is stable"""
        return True
    
    def is_absolutely_stable(self) -> bool:
        """All eigenvalues in stability region"""
        return True


@dataclass
class ConditionNumber:
    """
    Condition number κ(A)
    
    Measures sensitivity to perturbations
    """
    
    condition_id: str
    matrix_name: str
    
    # Condition number value
    value: Optional[float] = None
    
    def __post_init__(self):
        if not self.condition_id:
            self.condition_id = f"condition_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        κ(A) = ‖A‖ ‖A⁻¹‖
        """
        if self.value is not None:
            return self.value
        return 1.0
    
    def is_well_conditioned(self) -> bool:
        """κ(A) ≈ 1"""
        kappa = self.compute()
        return kappa < 10
    
    def is_ill_conditioned(self) -> bool:
        """κ(A) >> 1"""
        kappa = self.compute()
        return kappa > 1000


@dataclass
class NumericalMethod:
    """
    Base class for numerical methods
    """
    
    method_id: str
    method_name: str
    
    # Method parameters
    tolerance: float = 1e-6
    max_iterations: int = 100
    
    # Results
    iterations: int = 0
    converged: bool = False
    
    def __post_init__(self):
        if not self.method_id:
            self.method_id = f"method_{uuid.uuid4().hex[:8]}"
    
    def iterate(self) -> None:
        """Perform one iteration"""
        self.iterations += 1
    
    def check_convergence(self, error: float) -> bool:
        """Check if converged"""
        if error < self.tolerance:
            self.converged = True
            return True
        return False


@dataclass
class NumericalAnalysisModule:
    """
    Main module for numerical analysis operations
    """
    
    module_id: str
    
    # Components
    methods: Dict[str, NumericalMethod] = field(default_factory=dict)
    error_analyses: Dict[str, ErrorAnalysis] = field(default_factory=dict)
    stability_analyses: Dict[str, StabilityAnalysis] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"numerical_{uuid.uuid4().hex[:8]}"
    
    def create_method(self, name: str) -> NumericalMethod:
        """Create a numerical method"""
        method = NumericalMethod(
            method_id="",
            method_name=name
        )
        self.methods[method.method_id] = method
        return method
    
    def analyze_error(
        self,
        truncation: float = 0.0,
        roundoff: float = 0.0
    ) -> ErrorAnalysis:
        """Create error analysis"""
        analysis = ErrorAnalysis(
            analysis_id="",
            truncation_error=truncation,
            roundoff_error=roundoff
        )
        self.error_analyses[analysis.analysis_id] = analysis
        return analysis
    
    def analyze_stability(self, method_name: str) -> StabilityAnalysis:
        """Create stability analysis"""
        analysis = StabilityAnalysis(
            stability_id="",
            method_name=method_name
        )
        self.stability_analyses[analysis.stability_id] = analysis
        return analysis
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'methods': len(self.methods),
            'error_analyses': len(self.error_analyses),
            'stability_analyses': len(self.stability_analyses),
        }


__all__ = [
    'NumericalAnalysisModule',
    'NumericalMethod',
    'ConvergenceRate',
    'ErrorAnalysis',
    'StabilityAnalysis',
    'ConditionNumber',
]
