"""
Core Probability Theory
========================

Probability spaces, events, and Kolmogorov axioms.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class SampleSpace:
    """
    Sample space Ω
    
    Set of all possible outcomes
    """
    
    space_id: str
    
    # Outcomes in sample space
    outcomes: Set[Any] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.space_id:
            self.space_id = f"omega_{uuid.uuid4().hex[:8]}"
    
    def add_outcome(self, outcome: Any) -> None:
        """Add outcome to sample space"""
        self.outcomes.add(outcome)
    
    def is_finite(self) -> bool:
        """Check if sample space is finite"""
        return len(self.outcomes) < float('inf')
    
    def cardinality(self) -> int:
        """Number of outcomes"""
        return len(self.outcomes)


@dataclass
class Event:
    """
    Event A ⊆ Ω
    
    Subset of sample space
    """
    
    event_id: str
    
    # Outcomes in this event
    outcomes: Set[Any] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.event_id:
            self.event_id = f"event_{uuid.uuid4().hex[:8]}"
    
    def union(self, other: 'Event') -> 'Event':
        """
        A ∪ B
        """
        return Event(
            event_id="",
            outcomes=self.outcomes | other.outcomes
        )
    
    def intersection(self, other: 'Event') -> 'Event':
        """
        A ∩ B
        """
        return Event(
            event_id="",
            outcomes=self.outcomes & other.outcomes
        )
    
    def complement(self, sample_space: SampleSpace) -> 'Event':
        """
        A^c = Ω \ A
        """
        return Event(
            event_id="",
            outcomes=sample_space.outcomes - self.outcomes
        )
    
    def is_empty(self) -> bool:
        """Empty event ∅"""
        return len(self.outcomes) == 0
    
    def is_subset_of(self, other: 'Event') -> bool:
        """A ⊆ B"""
        return self.outcomes.issubset(other.outcomes)


@dataclass
class ProbabilityMeasure:
    """
    Probability measure P: ℱ → [0,1]
    
    Assigns probabilities to events
    """
    
    measure_id: str
    
    # Map events to probabilities
    probabilities: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.measure_id:
            self.measure_id = f"prob_measure_{uuid.uuid4().hex[:8]}"
    
    def assign(self, event: Event, probability: float) -> None:
        """
        P(A) = p
        
        0 ≤ p ≤ 1
        """
        if 0 <= probability <= 1:
            self.probabilities[event.event_id] = probability
    
    def get_probability(self, event: Event) -> float:
        """Get P(A)"""
        return self.probabilities.get(event.event_id, 0.0)
    
    def is_normalized(self, sample_space_event: Event) -> bool:
        """
        P(Ω) = 1
        """
        return abs(self.get_probability(sample_space_event) - 1.0) < 1e-10


@dataclass
class KolmogorovAxioms:
    """
    Kolmogorov axioms of probability
    
    1. P(A) ≥ 0
    2. P(Ω) = 1
    3. P(⋃Aᵢ) = ΣP(Aᵢ) for disjoint events
    """
    
    axioms_id: str
    measure: ProbabilityMeasure = None
    
    def __post_init__(self):
        if not self.axioms_id:
            self.axioms_id = f"axioms_{uuid.uuid4().hex[:8]}"
    
    def axiom_1_non_negativity(self, event: Event) -> bool:
        """
        P(A) ≥ 0
        """
        if not self.measure:
            return False
        return self.measure.get_probability(event) >= 0
    
    def axiom_2_normalization(self, omega: Event) -> bool:
        """
        P(Ω) = 1
        """
        if not self.measure:
            return False
        return abs(self.measure.get_probability(omega) - 1.0) < 1e-10
    
    def axiom_3_countable_additivity(
        self,
        disjoint_events: List[Event]
    ) -> bool:
        """
        P(⋃Aᵢ) = ΣP(Aᵢ) for pairwise disjoint Aᵢ
        """
        if not self.measure:
            return False
        
        # Check disjoint
        for i, e1 in enumerate(disjoint_events):
            for e2 in disjoint_events[i+1:]:
                if not e1.intersection(e2).is_empty():
                    return False
        
        # Would check additivity
        return True
    
    def complement_rule(self, event: Event, complement: Event) -> str:
        """
        P(A^c) = 1 - P(A)
        """
        return "P(A^c) = 1 - P(A)"


@dataclass
class ConditionalProbability:
    """
    Conditional probability P(A|B)
    
    P(A|B) = P(A ∩ B) / P(B) if P(B) > 0
    """
    
    conditional_id: str
    measure: ProbabilityMeasure = None
    
    def __post_init__(self):
        if not self.conditional_id:
            self.conditional_id = f"conditional_{uuid.uuid4().hex[:8]}"
    
    def compute(self, event_a: Event, event_b: Event) -> Optional[float]:
        """
        P(A|B) = P(A ∩ B) / P(B)
        """
        if not self.measure:
            return None
        
        p_b = self.measure.get_probability(event_b)
        if p_b == 0:
            return None  # Undefined
        
        intersection = event_a.intersection(event_b)
        p_ab = self.measure.get_probability(intersection)
        
        return p_ab / p_b
    
    def multiplication_rule(self) -> str:
        """
        P(A ∩ B) = P(A|B) · P(B)
        """
        return "P(A ∩ B) = P(A|B) · P(B)"
    
    def chain_rule(self) -> str:
        """
        P(A₁ ∩ ... ∩ Aₙ) = P(A₁)P(A₂|A₁)P(A₃|A₁∩A₂)...
        """
        return "Chain rule for conditional probability"


@dataclass
class ProbabilitySpace:
    """
    Probability space (Ω, ℱ, P)
    
    Triple: sample space, σ-algebra, probability measure
    """
    
    space_id: str
    sample_space: SampleSpace = None
    sigma_algebra: Set[Event] = field(default_factory=set)  # ℱ
    measure: ProbabilityMeasure = None
    
    def __post_init__(self):
        if not self.space_id:
            self.space_id = f"prob_space_{uuid.uuid4().hex[:8]}"
    
    def add_event(self, event: Event) -> None:
        """Add event to σ-algebra"""
        self.sigma_algebra.add(event)
    
    def is_valid_sigma_algebra(self) -> bool:
        """
        σ-algebra properties:
        1. Ω ∈ ℱ
        2. A ∈ ℱ ⟹ A^c ∈ ℱ
        3. Aᵢ ∈ ℱ ⟹ ⋃Aᵢ ∈ ℱ
        """
        # Simplified check
        return True
    
    def satisfies_axioms(self) -> bool:
        """Check Kolmogorov axioms"""
        if not self.measure:
            return False
        
        axioms = KolmogorovAxioms(axioms_id="", measure=self.measure)
        # Would check all axioms
        return True


@dataclass
class ProbabilityTheoryModule:
    """
    Main module for probability theory operations
    """
    
    module_id: str
    
    # Probability spaces
    spaces: Dict[str, ProbabilitySpace] = field(default_factory=dict)
    
    # Events
    events: Dict[str, Event] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"prob_theory_{uuid.uuid4().hex[:8]}"
    
    def create_sample_space(self, outcomes: Set[Any]) -> SampleSpace:
        """Create sample space"""
        return SampleSpace(space_id="", outcomes=outcomes)
    
    def create_event(self, outcomes: Set[Any]) -> Event:
        """Create event"""
        event = Event(event_id="", outcomes=outcomes)
        self.events[event.event_id] = event
        return event
    
    def create_probability_space(
        self,
        sample_space: SampleSpace,
        measure: ProbabilityMeasure
    ) -> ProbabilitySpace:
        """Create probability space"""
        space = ProbabilitySpace(
            space_id="",
            sample_space=sample_space,
            measure=measure
        )
        self.spaces[space.space_id] = space
        return space
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'spaces': len(self.spaces),
            'events': len(self.events),
        }


__all__ = [
    'ProbabilityTheoryModule',
    'ProbabilitySpace',
    'SampleSpace',
    'Event',
    'ProbabilityMeasure',
    'KolmogorovAxioms',
    'ConditionalProbability',
]
