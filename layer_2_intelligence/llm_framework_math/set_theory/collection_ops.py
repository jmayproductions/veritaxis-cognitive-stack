"""
Collection Operations
=====================

Extended collection types and operations.
"""

from typing import Dict, List, Optional, Any, Set as PySet, Tuple
from dataclasses import dataclass, field
from enum import Enum
import uuid


class CollectionType(Enum):
    """Types of collections"""
    SET = "set"  # Standard set
    MULTISET = "multiset"  # Allows duplicates
    ORDERED_SET = "ordered_set"  # Maintains order
    FUZZY_SET = "fuzzy_set"  # Elements have degrees
    INTERVAL_SET = "interval_set"  # Continuous intervals
    INDEXED_FAMILY = "indexed_family"  # Indexed collection


@dataclass
class Collection:
    """Base collection type"""
    collection_id: str
    name: str
    collection_type: CollectionType
    
    # Statistics
    stats: Dict[str, Any] = field(default_factory=dict)


class Multiset(Collection):
    """
    Multiset (bag)
    
    Collection allowing duplicate elements with multiplicities
    """
    
    def __init__(self, name: str = "multiset"):
        super().__init__(
            collection_id=f"multiset_{uuid.uuid4().hex[:8]}",
            name=name,
            collection_type=CollectionType.MULTISET
        )
        
        # Element multiplicities
        self.multiplicities: Dict[str, int] = {}
    
    def add(self, element_id: str, count: int = 1):
        """Add element with count"""
        self.multiplicities[element_id] = \
            self.multiplicities.get(element_id, 0) + count
    
    def remove(self, element_id: str, count: int = 1):
        """Remove element occurrences"""
        if element_id in self.multiplicities:
            self.multiplicities[element_id] -= count
            
            if self.multiplicities[element_id] <= 0:
                del self.multiplicities[element_id]
    
    def count(self, element_id: str) -> int:
        """Get multiplicity of element"""
        return self.multiplicities.get(element_id, 0)
    
    def cardinality(self) -> int:
        """Get total number of elements (with multiplicities)"""
        return sum(self.multiplicities.values())
    
    def distinct_elements(self) -> int:
        """Get number of distinct elements"""
        return len(self.multiplicities)
    
    def union(self, other: 'Multiset') -> 'Multiset':
        """Multiset union (max multiplicities)"""
        result = Multiset(name=f"{self.name} ∪ {other.name}")
        
        all_elements = set(self.multiplicities.keys()) | set(other.multiplicities.keys())
        
        for elem_id in all_elements:
            max_count = max(
                self.multiplicities.get(elem_id, 0),
                other.multiplicities.get(elem_id, 0)
            )
            result.add(elem_id, max_count)
        
        return result
    
    def intersection(self, other: 'Multiset') -> 'Multiset':
        """Multiset intersection (min multiplicities)"""
        result = Multiset(name=f"{self.name} ∩ {other.name}")
        
        all_elements = set(self.multiplicities.keys()) & set(other.multiplicities.keys())
        
        for elem_id in all_elements:
            min_count = min(
                self.multiplicities.get(elem_id, 0),
                other.multiplicities.get(elem_id, 0)
            )
            if min_count > 0:
                result.add(elem_id, min_count)
        
        return result
    
    def sum(self, other: 'Multiset') -> 'Multiset':
        """Multiset sum (add multiplicities)"""
        result = Multiset(name=f"{self.name} + {other.name}")
        
        all_elements = set(self.multiplicities.keys()) | set(other.multiplicities.keys())
        
        for elem_id in all_elements:
            total_count = (self.multiplicities.get(elem_id, 0) +
                          other.multiplicities.get(elem_id, 0))
            result.add(elem_id, total_count)
        
        return result


class OrderedSet(Collection):
    """
    Ordered set
    
    Set that maintains insertion order
    """
    
    def __init__(self, name: str = "ordered_set"):
        super().__init__(
            collection_id=f"ordset_{uuid.uuid4().hex[:8]}",
            name=name,
            collection_type=CollectionType.ORDERED_SET
        )
        
        # Ordered elements
        self.elements: List[Any] = []
        self.element_set: PySet[str] = set()  # For fast lookup
    
    def add(self, element: Any):
        """Add element (if not present)"""
        element_id = getattr(element, 'element_id', str(element))
        
        if element_id not in self.element_set:
            self.elements.append(element)
            self.element_set.add(element_id)
    
    def remove(self, element: Any):
        """Remove element"""
        element_id = getattr(element, 'element_id', str(element))
        
        if element_id in self.element_set:
            self.elements = [e for e in self.elements 
                           if getattr(e, 'element_id', str(e)) != element_id]
            self.element_set.remove(element_id)
    
    def get_at(self, index: int) -> Optional[Any]:
        """Get element at index"""
        if 0 <= index < len(self.elements):
            return self.elements[index]
        return None
    
    def index_of(self, element: Any) -> int:
        """Get index of element"""
        element_id = getattr(element, 'element_id', str(element))
        
        for i, elem in enumerate(self.elements):
            if getattr(elem, 'element_id', str(elem)) == element_id:
                return i
        
        return -1
    
    def cardinality(self) -> int:
        """Get number of elements"""
        return len(self.elements)


class FuzzySet(Collection):
    """
    Fuzzy set
    
    Elements have membership degrees in [0, 1]
    """
    
    def __init__(self, name: str = "fuzzy_set"):
        super().__init__(
            collection_id=f"fuzzy_{uuid.uuid4().hex[:8]}",
            name=name,
            collection_type=CollectionType.FUZZY_SET
        )
        
        # Membership degrees
        self.memberships: Dict[str, float] = {}
    
    def add(self, element_id: str, degree: float):
        """Add element with membership degree"""
        # Clamp to [0, 1]
        degree = max(0.0, min(1.0, degree))
        
        if degree > 0:
            self.memberships[element_id] = degree
    
    def membership(self, element_id: str) -> float:
        """Get membership degree"""
        return self.memberships.get(element_id, 0.0)
    
    def alpha_cut(self, alpha: float) -> PySet[str]:
        """
        Get α-cut
        
        {x : μ(x) >= α}
        """
        return {elem_id for elem_id, degree in self.memberships.items()
                if degree >= alpha}
    
    def support(self) -> PySet[str]:
        """Get support (elements with degree > 0)"""
        return set(self.memberships.keys())
    
    def core(self) -> PySet[str]:
        """Get core (elements with degree = 1)"""
        return {elem_id for elem_id, degree in self.memberships.items()
                if degree >= 1.0}
    
    def union(self, other: 'FuzzySet') -> 'FuzzySet':
        """Fuzzy union (max degrees)"""
        result = FuzzySet(name=f"{self.name} ∪ {other.name}")
        
        all_elements = set(self.memberships.keys()) | set(other.memberships.keys())
        
        for elem_id in all_elements:
            max_degree = max(
                self.memberships.get(elem_id, 0.0),
                other.memberships.get(elem_id, 0.0)
            )
            result.add(elem_id, max_degree)
        
        return result
    
    def intersection(self, other: 'FuzzySet') -> 'FuzzySet':
        """Fuzzy intersection (min degrees)"""
        result = FuzzySet(name=f"{self.name} ∩ {other.name}")
        
        all_elements = set(self.memberships.keys()) | set(other.memberships.keys())
        
        for elem_id in all_elements:
            min_degree = min(
                self.memberships.get(elem_id, 0.0),
                other.memberships.get(elem_id, 0.0)
            )
            if min_degree > 0:
                result.add(elem_id, min_degree)
        
        return result
    
    def complement(self) -> 'FuzzySet':
        """Fuzzy complement (1 - degree)"""
        result = FuzzySet(name=f"{self.name}'")
        
        for elem_id, degree in self.memberships.items():
            result.add(elem_id, 1.0 - degree)
        
        return result


class IntervalSet(Collection):
    """
    Interval set
    
    Set of continuous intervals
    """
    
    def __init__(self, name: str = "interval_set"):
        super().__init__(
            collection_id=f"interval_{uuid.uuid4().hex[:8]}",
            name=name,
            collection_type=CollectionType.INTERVAL_SET
        )
        
        # Intervals (start, end, closed_start, closed_end)
        self.intervals: List[Tuple[float, float, bool, bool]] = []
    
    def add_interval(
        self,
        start: float,
        end: float,
        closed_start: bool = True,
        closed_end: bool = True
    ):
        """Add interval"""
        if start <= end:
            self.intervals.append((start, end, closed_start, closed_end))
    
    def contains(self, value: float) -> bool:
        """Check if value is in any interval"""
        for start, end, closed_start, closed_end in self.intervals:
            if closed_start:
                in_start = value >= start
            else:
                in_start = value > start
            
            if closed_end:
                in_end = value <= end
            else:
                in_end = value < end
            
            if in_start and in_end:
                return True
        
        return False
    
    def merge_overlapping(self):
        """Merge overlapping intervals"""
        if not self.intervals:
            return
        
        # Sort intervals
        sorted_intervals = sorted(self.intervals, key=lambda x: x[0])
        
        merged = [sorted_intervals[0]]
        
        for current in sorted_intervals[1:]:
            last = merged[-1]
            
            # Check overlap
            if current[0] <= last[1]:
                # Merge
                new_end = max(last[1], current[1])
                merged[-1] = (last[0], new_end, last[2], current[3])
            else:
                merged.append(current)
        
        self.intervals = merged


class IndexedFamily(Collection):
    """
    Indexed family of sets
    
    {A_i : i ∈ I}
    """
    
    def __init__(self, name: str = "indexed_family"):
        super().__init__(
            collection_id=f"indexed_{uuid.uuid4().hex[:8]}",
            name=name,
            collection_type=CollectionType.INDEXED_FAMILY
        )
        
        # Index set
        self.index_set: PySet[str] = set()
        
        # Indexed sets
        self.family: Dict[str, Any] = {}
    
    def add_set(self, index: str, math_set: Any):
        """Add set with index"""
        self.index_set.add(index)
        self.family[index] = math_set
    
    def get_set(self, index: str) -> Optional[Any]:
        """Get set by index"""
        return self.family.get(index)
    
    def union(self) -> Any:
        """Union of all sets in family"""
        from .core import MathSet
        
        result = MathSet(name=f"⋃{self.name}")
        
        for math_set in self.family.values():
            for elem in math_set.elements:
                result.add_element(elem)
        
        return result
    
    def intersection(self) -> Any:
        """Intersection of all sets in family"""
        from .core import MathSet
        
        if not self.family:
            return MathSet(name="∅")
        
        result = MathSet(name=f"⋂{self.name}")
        
        # Start with first set
        first_set = next(iter(self.family.values()))
        
        for elem in first_set.elements:
            # Check if in all sets
            if all(s.contains(elem) for s in self.family.values()):
                result.add_element(elem)
        
        return result
    
    def cardinality(self) -> int:
        """Get number of sets in family"""
        return len(self.family)
