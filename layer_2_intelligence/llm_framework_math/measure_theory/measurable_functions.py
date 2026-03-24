"""
Measurable Functions
====================

Measurable functions and transformations.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid

from .core import MeasurableSpace, Measure, SigmaAlgebra


@dataclass
class MeasurableFunction:
    """
    Measurable function f: X → ℝ
    
    f⁻¹(B) ∈ 𝓕 for all Borel sets B
    """
    
    function_id: str
    name: str
    domain: MeasurableSpace
    codomain: MeasurableSpace
    
    # Function values (simplified)
    values: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.function_id:
            self.function_id = f"meas_func_{uuid.uuid4().hex[:8]}"
    
    def apply(self, point: str) -> float:
        """Apply function f(x)"""
        return self.values.get(point, 0.0)
    
    def preimage(self, subset: Set[str]) -> Set[str]:
        """Preimage f⁻¹(B)"""
        return {
            x for x, y in self.values.items()
            if str(y) in {str(b) for b in subset}
        }
    
    def is_measurable(self) -> bool:
        """Check if function is measurable"""
        # f⁻¹(B) ∈ 𝓕 for all Borel B
        return True  # Simplified


@dataclass
class SimpleFunction(MeasurableFunction):
    """
    Simple function
    
    Takes finitely many values: f = Σ aᵢ 𝟙_Aᵢ
    """
    
    # Coefficients and sets
    coefficients: List[float] = field(default_factory=list)
    indicator_sets: List[Set[str]] = field(default_factory=list)
    
    def canonical_form(self) -> List[tuple[float, Set[str]]]:
        """Get canonical representation"""
        return list(zip(self.coefficients, self.indicator_sets))
    
    def evaluate(self, point: str) -> float:
        """Evaluate simple function"""
        result = 0.0
        for coef, indicator_set in zip(self.coefficients, self.indicator_sets):
            if point in indicator_set:
                result += coef
        return result


@dataclass
class IndicatorFunction:
    """
    Indicator function 𝟙_A
    
    𝟙_A(x) = 1 if x ∈ A, 0 otherwise
    """
    
    indicator_id: str
    measurable_set: Set[str]
    
    def __post_init__(self):
        if not self.indicator_id:
            self.indicator_id = f"indicator_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, point: str) -> float:
        """Evaluate 𝟙_A(x)"""
        return 1.0 if point in self.measurable_set else 0.0


@dataclass
class MeasurableSet:
    """
    Measurable set A ∈ 𝓕
    
    Set in σ-algebra
    """
    
    set_id: str
    sigma_algebra: SigmaAlgebra
    elements: Set[str] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.set_id:
            self.set_id = f"meas_set_{uuid.uuid4().hex[:8]}"
    
    def is_measurable(self) -> bool:
        """Check if set is measurable"""
        return self.sigma_algebra.is_measurable(self.elements)
    
    def indicator(self) -> IndicatorFunction:
        """Get indicator function"""
        return IndicatorFunction(
            indicator_id=f"ind_{self.set_id}",
            measurable_set=self.elements
        )


@dataclass
class PushforwardMeasure:
    """
    Pushforward measure f₊μ
    
    (f₊μ)(B) = μ(f⁻¹(B))
    """
    
    pushforward_id: str
    function: MeasurableFunction
    source_measure: Measure
    
    # Induced measure
    pushforward_measure: Optional[Measure] = None
    
    def __post_init__(self):
        if not self.pushforward_id:
            self.pushforward_id = f"pushforward_{uuid.uuid4().hex[:8]}"
        
        self._construct_pushforward()
    
    def _construct_pushforward(self):
        """Construct pushforward measure"""
        if not self.function.codomain.sigma_algebra:
            raise ValueError("Codomain needs σ-algebra")
        
        self.pushforward_measure = Measure(
            measure_id=f"f*_{self.source_measure.measure_id}",
            name=f"{self.function.name}₊{self.source_measure.name}",
            sigma_algebra=self.function.codomain.sigma_algebra
        )
    
    def measure_of(self, subset: Set[str]) -> float:
        """Compute (f₊μ)(B) = μ(f⁻¹(B))"""
        preimage = self.function.preimage(subset)
        return self.source_measure.measure_of(preimage)


@dataclass
class ImageMeasure:
    """
    Image measure (special case of pushforward)
    
    Distribution of random variable
    """
    
    image_id: str
    random_variable: MeasurableFunction
    probability_measure: Measure
    
    # Image measure
    distribution: Optional[Measure] = None
    
    def __post_init__(self):
        if not self.image_id:
            self.image_id = f"image_{uuid.uuid4().hex[:8]}"


__all__ = [
    'MeasurableFunction',
    'SimpleFunction',
    'IndicatorFunction',
    'MeasurableSet',
    'PushforwardMeasure',
    'ImageMeasure',
]
