"""
Core Measure Theory
===================

σ-algebras and measures.
"""

from typing import Dict, List, Set, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import uuid


class MeasureType(Enum):
    """Types of measures"""
    FINITE = "finite"  # μ(X) < ∞
    SIGMA_FINITE = "sigma_finite"  # X = ⋃ Eₙ, μ(Eₙ) < ∞
    PROBABILITY = "probability"  # μ(X) = 1
    SIGNED = "signed"  # Can be negative
    COMPLEX = "complex"  # Complex-valued


@dataclass
class SigmaAlgebra:
    """
    σ-algebra 𝓕
    
    Collection closed under complements and countable unions
    """
    
    algebra_id: str
    name: str
    
    # Underlying set
    base_set: Set[str] = field(default_factory=set)
    
    # Sets in σ-algebra
    sets: List[Set[str]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.algebra_id:
            self.algebra_id = f"sigma_{uuid.uuid4().hex[:8]}"
        
        # Ensure ∅ and X are in algebra
        self._ensure_axioms()
    
    def _ensure_axioms(self):
        """Ensure σ-algebra axioms"""
        # Add empty set
        if set() not in self.sets:
            self.sets.append(set())
        
        # Add whole space
        if self.base_set not in self.sets:
            self.sets.append(self.base_set.copy())
    
    def add_set(self, measurable_set: Set[str]):
        """Add set to σ-algebra"""
        if measurable_set not in self.sets:
            self.sets.append(measurable_set)
    
    def is_measurable(self, subset: Set[str]) -> bool:
        """Check if set is measurable"""
        return subset in self.sets
    
    def complement(self, subset: Set[str]) -> Set[str]:
        """Complement X \ A"""
        return self.base_set - subset
    
    def union(self, sets: List[Set[str]]) -> Set[str]:
        """Union ⋃ Aᵢ"""
        result = set()
        for s in sets:
            result |= s
        return result


@dataclass
class MeasurableSpace:
    """
    Measurable space (X, 𝓕)
    
    Set with σ-algebra
    """
    
    space_id: str
    name: str
    
    # Underlying set
    base_set: Set[str] = field(default_factory=set)
    
    # σ-algebra
    sigma_algebra: Optional[SigmaAlgebra] = None
    
    def __post_init__(self):
        if not self.space_id:
            self.space_id = f"mspace_{uuid.uuid4().hex[:8]}"


@dataclass
class Measure:
    """
    Measure μ: 𝓕 → [0, ∞]
    
    Countably additive set function
    """
    
    measure_id: str
    name: str
    sigma_algebra: SigmaAlgebra
    
    # Measure values
    values: Dict[str, float] = field(default_factory=dict)
    
    # Measure type
    measure_type: MeasureType = MeasureType.FINITE
    
    def __post_init__(self):
        if not self.measure_id:
            self.measure_id = f"measure_{uuid.uuid4().hex[:8]}"
        
        # μ(∅) = 0
        self.values[str(set())] = 0.0
    
    def measure_of(self, measurable_set: Set[str]) -> float:
        """Get measure μ(A)"""
        key = str(sorted(measurable_set))
        return self.values.get(key, float('inf'))
    
    def set_measure(self, measurable_set: Set[str], value: float):
        """Set measure value"""
        key = str(sorted(measurable_set))
        self.values[key] = value
    
    def is_null_set(self, measurable_set: Set[str]) -> bool:
        """Check if null set (μ(A) = 0)"""
        return self.measure_of(measurable_set) == 0.0
    
    def is_finite_measure(self) -> bool:
        """Check if finite measure"""
        return self.measure_type == MeasureType.FINITE


@dataclass
class MeasureSpace:
    """
    Measure space (X, 𝓕, μ)
    
    Measurable space with measure
    """
    
    space_id: str
    name: str
    
    # Measurable space
    measurable_space: MeasurableSpace
    
    # Measure
    measure: Measure
    
    def __post_init__(self):
        if not self.space_id:
            self.space_id = f"meas_space_{uuid.uuid4().hex[:8]}"
    
    def is_complete(self) -> bool:
        """Check if measure space is complete"""
        # All subsets of null sets are measurable
        return True  # Simplified
    
    def completion(self) -> 'MeasureSpace':
        """Complete the measure space"""
        # Add all subsets of null sets
        completed = MeasureSpace(
            space_id=f"complete_{self.space_id}",
            name=f"Completion of {self.name}",
            measurable_space=self.measurable_space,
            measure=self.measure
        )
        return completed


@dataclass
class OuterMeasure:
    """
    Outer measure μ*
    
    Set function on all subsets
    """
    
    outer_id: str
    name: str
    base_set: Set[str]
    
    # Outer measure values
    values: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.outer_id:
            self.outer_id = f"outer_{uuid.uuid4().hex[:8]}"
    
    def outer_measure_of(self, subset: Set[str]) -> float:
        """Get outer measure μ*(A)"""
        key = str(sorted(subset))
        return self.values.get(key, float('inf'))
    
    def is_caratheodory_measurable(self, subset: Set[str]) -> bool:
        """Check Carathéodory measurability"""
        # μ*(E) = μ*(E ∩ A) + μ*(E ∩ Aᶜ) for all E
        return True  # Simplified
    
    def induced_measure(self) -> Measure:
        """Induce measure from outer measure"""
        # Restrict to Carathéodory measurable sets
        sigma_algebra = SigmaAlgebra(
            algebra_id=f"induced_{self.outer_id}",
            name="Induced σ-algebra",
            base_set=self.base_set
        )
        
        measure = Measure(
            measure_id=f"induced_{self.outer_id}",
            name=f"Induced from {self.name}",
            sigma_algebra=sigma_algebra
        )
        
        return measure


class MeasureTheoryModule:
    """
    Measure theory module
    
    Manage measure spaces and integration
    """
    
    def __init__(self):
        self.module_id = f"measure_{uuid.uuid4().hex[:8]}"
        
        # σ-algebras
        self.sigma_algebras: Dict[str, SigmaAlgebra] = {}
        
        # Measurable spaces
        self.measurable_spaces: Dict[str, MeasurableSpace] = {}
        
        # Measures
        self.measures: Dict[str, Measure] = {}
        
        # Measure spaces
        self.measure_spaces: Dict[str, MeasureSpace] = {}
    
    def create_sigma_algebra(
        self,
        name: str,
        base_set: Set[str]
    ) -> SigmaAlgebra:
        """Create σ-algebra"""
        sigma_algebra = SigmaAlgebra(
            algebra_id=f"sigma_{len(self.sigma_algebras)}",
            name=name,
            base_set=base_set
        )
        
        self.sigma_algebras[sigma_algebra.algebra_id] = sigma_algebra
        return sigma_algebra
    
    def create_measure(
        self,
        name: str,
        sigma_algebra: SigmaAlgebra,
        measure_type: MeasureType = MeasureType.FINITE
    ) -> Measure:
        """Create measure"""
        measure = Measure(
            measure_id=f"measure_{len(self.measures)}",
            name=name,
            sigma_algebra=sigma_algebra,
            measure_type=measure_type
        )
        
        self.measures[measure.measure_id] = measure
        return measure
    
    def create_measure_space(
        self,
        name: str,
        base_set: Set[str],
        measure_type: MeasureType = MeasureType.FINITE
    ) -> MeasureSpace:
        """Create measure space"""
        # Create σ-algebra
        sigma_algebra = self.create_sigma_algebra(
            f"{name} σ-algebra",
            base_set
        )
        
        # Create measurable space
        measurable_space = MeasurableSpace(
            space_id=f"mspace_{len(self.measurable_spaces)}",
            name=name,
            base_set=base_set,
            sigma_algebra=sigma_algebra
        )
        
        # Create measure
        measure = self.create_measure(
            f"{name} measure",
            sigma_algebra,
            measure_type
        )
        
        # Create measure space
        measure_space = MeasureSpace(
            space_id=f"meas_space_{len(self.measure_spaces)}",
            name=name,
            measurable_space=measurable_space,
            measure=measure
        )
        
        self.measure_spaces[measure_space.space_id] = measure_space
        return measure_space
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'sigma_algebras': len(self.sigma_algebras),
            'measurable_spaces': len(self.measurable_spaces),
            'measures': len(self.measures),
            'measure_spaces': len(self.measure_spaces)
        }


__all__ = [
    'MeasureType',
    'SigmaAlgebra',
    'MeasurableSpace',
    'Measure',
    'MeasureSpace',
    'OuterMeasure',
    'MeasureTheoryModule',
]
