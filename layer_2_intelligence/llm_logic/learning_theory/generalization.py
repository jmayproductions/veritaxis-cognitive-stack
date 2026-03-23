"""
Generalization Theory
=====================

Generalization bounds and error analysis.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
import uuid
from .core import Hypothesis, TrainingData


@dataclass
class TrainingError:
    """
    Training error (empirical risk)
    
    ε̂(h) = (1/m)Σ ℓ(h(xᵢ), yᵢ)
    """
    
    error_id: str
    
    # Error value
    value: float = 0.0
    
    def __post_init__(self):
        if not self.error_id:
            self.error_id = f"train_error_{uuid.uuid4().hex[:8]}"
    
    def compute(self, hypothesis: Hypothesis, data: TrainingData) -> float:
        """Compute empirical error"""
        self.value = hypothesis.empirical_error(data)
        return self.value


@dataclass
class TestError:
    """
    Test error (true risk)
    
    ε(h) = E_{(x,y)~D}[ℓ(h(x), y)]
    """
    
    error_id: str
    
    # Error value
    value: float = 0.0
    
    def __post_init__(self):
        if not self.error_id:
            self.error_id = f"test_error_{uuid.uuid4().hex[:8]}"
    
    def estimate(self, hypothesis: Hypothesis, test_data: TrainingData) -> float:
        """Estimate test error on held-out data"""
        self.value = hypothesis.empirical_error(test_data)
        return self.value


@dataclass
class GeneralizationGap:
    """
    Generalization gap
    
    ε(h) - ε̂(h)
    """
    
    gap_id: str
    
    # Gap value
    value: float = 0.0
    
    def __post_init__(self):
        if not self.gap_id:
            self.gap_id = f"gap_{uuid.uuid4().hex[:8]}"
    
    def compute(self, test_error: float, training_error: float) -> float:
        """Compute generalization gap"""
        self.value = test_error - training_error
        return self.value
    
    def is_good_generalization(self, threshold: float = 0.1) -> bool:
        """Check if gap is small (good generalization)"""
        return abs(self.value) <= threshold


@dataclass
class GeneralizationBound:
    """
    Generalization bound
    
    Bound on generalization gap
    """
    
    bound_id: str
    
    def __post_init__(self):
        if not self.bound_id:
            self.bound_id = f"bound_{uuid.uuid4().hex[:8]}"
    
    def hoeffding_bound(
        self,
        m: int,
        delta: float
    ) -> float:
        """
        Hoeffding's inequality
        
        With probability ≥ 1-δ:
        |ε(h) - ε̂(h)| ≤ √(log(2/δ)/(2m))
        """
        import math
        if m <= 0 or delta <= 0:
            return float('inf')
        
        return math.sqrt(math.log(2 / delta) / (2 * m))
    
    def union_bound(
        self,
        m: int,
        hypothesis_class_size: int,
        delta: float
    ) -> float:
        """
        Union bound for finite H
        
        With probability ≥ 1-δ:
        ε(h) ≤ ε̂(h) + √((log|H| + log(2/δ))/(2m))
        """
        import math
        if m <= 0 or delta <= 0 or hypothesis_class_size <= 0:
            return float('inf')
        
        numerator = math.log(hypothesis_class_size) + math.log(2 / delta)
        return math.sqrt(numerator / (2 * m))
    
    def vc_bound(
        self,
        m: int,
        vc_dimension: int,
        delta: float
    ) -> float:
        """
        VC-based generalization bound
        
        ε(h) ≤ ε̂(h) + O(√((d log(m/d) + log(1/δ))/m))
        """
        import math
        if m <= 0 or vc_dimension <= 0 or delta <= 0:
            return float('inf')
        
        if m <= vc_dimension:
            return float('inf')
        
        numerator = vc_dimension * math.log(m / vc_dimension) + math.log(1 / delta)
        return math.sqrt(numerator / m)


@dataclass
class Overfitting:
    """
    Overfitting
    
    Model performs well on training but poorly on test
    """
    
    overfit_id: str
    
    def __post_init__(self):
        if not self.overfit_id:
            self.overfit_id = f"overfit_{uuid.uuid4().hex[:8]}"
    
    def detect(
        self,
        training_error: float,
        test_error: float,
        threshold: float = 0.15
    ) -> bool:
        """
        Detect overfitting
        
        Large gap: test_error >> training_error
        """
        gap = test_error - training_error
        return gap > threshold
    
    def causes(self) -> List[str]:
        """Common causes of overfitting"""
        return [
            "Model too complex (high VC dimension)",
            "Insufficient training data",
            "Noisy labels",
            "Training too long (optimization)",
            "No regularization",
        ]
    
    def remedies(self) -> List[str]:
        """Ways to reduce overfitting"""
        return [
            "Increase training data",
            "Simplify model (reduce capacity)",
            "Regularization (L1, L2)",
            "Early stopping",
            "Cross-validation",
            "Dropout / data augmentation",
        ]


@dataclass
class Underfitting:
    """
    Underfitting
    
    Model performs poorly on both training and test
    """
    
    underfit_id: str
    
    def __post_init__(self):
        if not self.underfit_id:
            self.underfit_id = f"underfit_{uuid.uuid4().hex[:8]}"
    
    def detect(
        self,
        training_error: float,
        test_error: float,
        threshold: float = 0.20
    ) -> bool:
        """
        Detect underfitting
        
        Both errors high
        """
        return training_error > threshold and test_error > threshold
    
    def causes(self) -> List[str]:
        """Common causes of underfitting"""
        return [
            "Model too simple (low capacity)",
            "Insufficient features",
            "High bias",
            "Over-regularization",
            "Inappropriate hypothesis class",
        ]
    
    def remedies(self) -> List[str]:
        """Ways to reduce underfitting"""
        return [
            "Increase model complexity",
            "Add more features",
            "Reduce regularization",
            "Train longer",
            "Use better hypothesis class",
        ]


__all__ = [
    'GeneralizationBound',
    'TrainingError',
    'TestError',
    'GeneralizationGap',
    'Overfitting',
    'Underfitting',
]
