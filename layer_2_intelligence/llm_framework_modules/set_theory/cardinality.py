"""
Cardinality
===========

Set cardinality and size.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import uuid


class CardinalityType(Enum):
    """Types of cardinality"""
    FINITE = "finite"
    COUNTABLY_INFINITE = "countably_infinite"  # ℵ₀
    UNCOUNTABLE = "uncountable"  # > ℵ₀


@dataclass
class Cardinality:
    """
    Cardinality of a set
    
    Measure of set size
    """
    cardinality_id: str
    
    # Type
    card_type: CardinalityType
    
    # Value (for finite sets)
    value: Optional[int] = None
    
    # Notation
    notation: str = ""
    
    def is_finite(self) -> bool:
        """Check if finite"""
        return self.card_type == CardinalityType.FINITE
    
    def is_infinite(self) -> bool:
        """Check if infinite"""
        return self.card_type != CardinalityType.FINITE
    
    def is_countable(self) -> bool:
        """Check if countable"""
        return (self.card_type == CardinalityType.FINITE or
                self.card_type == CardinalityType.COUNTABLY_INFINITE)
    
    def __eq__(self, other):
        """Equality of cardinalities"""
        if not isinstance(other, Cardinality):
            return False
        
        if self.card_type != other.card_type:
            return False
        
        if self.card_type == CardinalityType.FINITE:
            return self.value == other.value
        
        return True
    
    def __lt__(self, other):
        """Less than comparison"""
        if not isinstance(other, Cardinality):
            return False
        
        if self.card_type == CardinalityType.FINITE:
            if other.card_type == CardinalityType.FINITE:
                return self.value < other.value
            else:
                return True  # Finite < infinite
        
        if self.card_type == CardinalityType.COUNTABLY_INFINITE:
            if other.card_type == CardinalityType.UNCOUNTABLE:
                return True
        
        return False
    
    def __le__(self, other):
        """Less than or equal"""
        return self == other or self < other


class FiniteCardinality(Cardinality):
    """Finite cardinality"""
    
    def __init__(self, n: int):
        super().__init__(
            cardinality_id=f"card_{uuid.uuid4().hex[:8]}",
            card_type=CardinalityType.FINITE,
            value=n,
            notation=str(n)
        )


class CountablyInfinite(Cardinality):
    """Countably infinite cardinality ℵ₀"""
    
    def __init__(self):
        super().__init__(
            cardinality_id=f"card_{uuid.uuid4().hex[:8]}",
            card_type=CardinalityType.COUNTABLY_INFINITE,
            notation="ℵ₀"
        )


class Uncountable(Cardinality):
    """Uncountable cardinality"""
    
    def __init__(self, notation: str = "c"):
        super().__init__(
            cardinality_id=f"card_{uuid.uuid4().hex[:8]}",
            card_type=CardinalityType.UNCOUNTABLE,
            notation=notation
        )


class CardinalComparison:
    """
    Compare cardinalities of sets
    
    Using bijections and injections
    """
    
    def __init__(self):
        # Comparison results
        self.comparisons: List[Dict[str, Any]] = []
        
        # Statistics
        self.stats = {
            'total_comparisons': 0
        }
    
    def are_equinumerous(self, set1: Any, set2: Any) -> bool:
        """
        Check if sets have same cardinality
        
        True if there exists bijection between sets
        """
        # For finite sets, just compare sizes
        if hasattr(set1, 'elements') and hasattr(set2, 'elements'):
            return len(set1.elements) == len(set2.elements)
        
        return False
    
    def compute_cardinality(self, math_set: Any) -> Cardinality:
        """Compute cardinality of set"""
        from .core import SetProperty
        
        if not hasattr(math_set, 'properties'):
            return FiniteCardinality(0)
        
        if SetProperty.EMPTY in math_set.properties:
            return FiniteCardinality(0)
        
        if SetProperty.FINITE in math_set.properties:
            n = len(math_set.elements) if hasattr(math_set, 'elements') else 0
            return FiniteCardinality(n)
        
        if SetProperty.COUNTABLE in math_set.properties:
            return CountablyInfinite()
        
        if SetProperty.UNCOUNTABLE in math_set.properties:
            return Uncountable()
        
        # Default to finite
        n = len(math_set.elements) if hasattr(math_set, 'elements') else 0
        return FiniteCardinality(n)
    
    def compare(self, set1: Any, set2: Any) -> int:
        """
        Compare cardinalities
        
        Returns: -1 if |set1| < |set2|
                  0 if |set1| = |set2|
                  1 if |set1| > |set2|
        """
        card1 = self.compute_cardinality(set1)
        card2 = self.compute_cardinality(set2)
        
        if card1 == card2:
            result = 0
        elif card1 < card2:
            result = -1
        else:
            result = 1
        
        # Record comparison
        self.comparisons.append({
            'set1': set1.set_id if hasattr(set1, 'set_id') else 'unknown',
            'set2': set2.set_id if hasattr(set2, 'set_id') else 'unknown',
            'card1': card1.notation,
            'card2': card2.notation,
            'result': result
        })
        
        self.stats['total_comparisons'] += 1
        
        return result
    
    def find_bijection(self, set1: Any, set2: Any) -> Optional[Dict[str, str]]:
        """
        Find bijection between sets (if exists)
        
        Returns mapping if sets are equinumerous
        """
        if not self.are_equinumerous(set1, set2):
            return None
        
        # For finite sets, create arbitrary bijection
        if not hasattr(set1, 'elements') or not hasattr(set2, 'elements'):
            return None
        
        elems1 = list(set1.elements)
        elems2 = list(set2.elements)
        
        bijection = {}
        
        for e1, e2 in zip(elems1, elems2):
            bijection[e1.element_id] = e2.element_id
        
        return bijection
    
    def verify_cantor_theorem(self, math_set: Any) -> bool:
        """
        Verify Cantor's theorem: |S| < |P(S)|
        
        Power set always has strictly greater cardinality
        """
        from .partitions import PowerSet
        
        # Compute power set
        power_set_gen = PowerSet(base_set=math_set)
        power_set = power_set_gen.generate()
        
        # Compare cardinalities
        return self.compare(math_set, power_set) < 0
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
