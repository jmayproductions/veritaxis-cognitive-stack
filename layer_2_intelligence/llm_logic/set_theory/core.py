"""
Core Set Theory
===============

Basic set structures and properties.
"""

from typing import Dict, List, Optional, Any, Set as PySet, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid


class SetOperation(Enum):
    """Set operations"""
    UNION = "union"
    INTERSECTION = "intersection"
    DIFFERENCE = "difference"
    SYMMETRIC_DIFFERENCE = "symmetric_difference"
    COMPLEMENT = "complement"
    CARTESIAN_PRODUCT = "cartesian_product"


class SetProperty(Enum):
    """Set properties"""
    FINITE = "finite"
    INFINITE = "infinite"
    COUNTABLE = "countable"
    UNCOUNTABLE = "uncountable"
    EMPTY = "empty"
    SINGLETON = "singleton"
    BOUNDED = "bounded"


@dataclass
class SetElement:
    """Element of a set"""
    element_id: str
    value: Any
    
    # Metadata
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def __hash__(self):
        """Make hashable"""
        return hash(self.element_id)
    
    def __eq__(self, other):
        """Equality by element_id"""
        if isinstance(other, SetElement):
            return self.element_id == other.element_id
        return False


class MathSet:
    """
    Mathematical set
    
    Unordered collection of distinct elements
    """
    
    def __init__(self, name: str = "set"):
        self.set_id = f"set_{uuid.uuid4().hex[:8]}"
        self.name = name
        
        # Elements
        self.elements: PySet[SetElement] = set()
        
        # Properties
        self.properties: PySet[SetProperty] = set()
        
        # Characteristic function (membership test)
        self.characteristic_function: Optional[Callable[[Any], bool]] = None
        
        # Statistics
        self.stats = {
            'n_elements': 0,
            'n_operations': 0
        }
    
    def add_element(self, element: SetElement):
        """Add element to set"""
        self.elements.add(element)
        self.stats['n_elements'] = len(self.elements)
        
        # Update properties
        self._update_properties()
    
    def remove_element(self, element: SetElement):
        """Remove element from set"""
        self.elements.discard(element)
        self.stats['n_elements'] = len(self.elements)
        
        self._update_properties()
    
    def contains(self, element: SetElement) -> bool:
        """Check if element is in set"""
        if self.characteristic_function:
            return self.characteristic_function(element.value)
        
        return element in self.elements
    
    def is_subset_of(self, other: 'MathSet') -> bool:
        """Check if this is subset of other"""
        return all(other.contains(elem) for elem in self.elements)
    
    def is_proper_subset_of(self, other: 'MathSet') -> bool:
        """Check if this is proper subset of other"""
        return self.is_subset_of(other) and len(self.elements) < len(other.elements)
    
    def is_superset_of(self, other: 'MathSet') -> bool:
        """Check if this is superset of other"""
        return other.is_subset_of(self)
    
    def is_disjoint_from(self, other: 'MathSet') -> bool:
        """Check if sets are disjoint"""
        return not any(other.contains(elem) for elem in self.elements)
    
    def cardinality(self) -> int:
        """Get set cardinality"""
        if SetProperty.INFINITE in self.properties:
            return float('inf')
        
        return len(self.elements)
    
    def is_empty(self) -> bool:
        """Check if set is empty"""
        return len(self.elements) == 0
    
    def _update_properties(self):
        """Update set properties"""
        self.properties.clear()
        
        if len(self.elements) == 0:
            self.properties.add(SetProperty.EMPTY)
        elif len(self.elements) == 1:
            self.properties.add(SetProperty.SINGLETON)
        
        # Assume finite unless explicitly marked
        self.properties.add(SetProperty.FINITE)
        self.properties.add(SetProperty.COUNTABLE)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return {
            **self.stats,
            'properties': [p.value for p in self.properties]
        }


class EmptySet(MathSet):
    """The empty set ∅"""
    
    def __init__(self):
        super().__init__(name="∅")
        self.properties.add(SetProperty.EMPTY)
        self.properties.add(SetProperty.FINITE)
    
    def add_element(self, element: SetElement):
        """Empty set cannot have elements added"""
        raise ValueError("Cannot add elements to empty set")


class UniversalSet(MathSet):
    """
    Universal set U
    
    Contains all elements under consideration
    """
    
    def __init__(self, domain: Optional[PySet[SetElement]] = None):
        super().__init__(name="U")
        
        if domain:
            self.elements = domain
        
        # Characteristic function always returns True
        self.characteristic_function = lambda x: True
        
        self.properties.add(SetProperty.INFINITE)
        self.properties.add(SetProperty.UNCOUNTABLE)
    
    def contains(self, element: SetElement) -> bool:
        """Universal set contains everything"""
        if self.elements:
            return element in self.elements
        return True


class SetTheoryModule:
    """
    Main set theory module
    
    Manages sets and operations
    """
    
    def __init__(self):
        # Sets
        self.sets: Dict[str, MathSet] = {}
        
        # Empty and universal sets
        self.empty_set = EmptySet()
        self.universal_set = UniversalSet()
        
        # Operation history
        self.operations: List[Dict[str, Any]] = []
        
        # Statistics
        self.stats = {
            'total_sets': 0,
            'total_operations': 0
        }
    
    def create_set(
        self,
        name: str = "set",
        elements: Optional[List[SetElement]] = None
    ) -> MathSet:
        """Create new set"""
        math_set = MathSet(name=name)
        
        if elements:
            for elem in elements:
                math_set.add_element(elem)
        
        self.sets[math_set.set_id] = math_set
        self.stats['total_sets'] += 1
        
        return math_set
    
    def create_set_by_property(
        self,
        name: str,
        characteristic_function: Callable[[Any], bool]
    ) -> MathSet:
        """Create set defined by property"""
        math_set = MathSet(name=name)
        math_set.characteristic_function = characteristic_function
        
        # Mark as potentially infinite
        math_set.properties.add(SetProperty.INFINITE)
        
        self.sets[math_set.set_id] = math_set
        self.stats['total_sets'] += 1
        
        return math_set
    
    def union(self, set1: MathSet, set2: MathSet) -> MathSet:
        """Compute union of two sets"""
        result = MathSet(name=f"{set1.name} ∪ {set2.name}")
        
        # Add all elements
        for elem in set1.elements:
            result.add_element(elem)
        
        for elem in set2.elements:
            result.add_element(elem)
        
        # Record operation
        self._record_operation(SetOperation.UNION, [set1, set2], result)
        
        return result
    
    def intersection(self, set1: MathSet, set2: MathSet) -> MathSet:
        """Compute intersection of two sets"""
        result = MathSet(name=f"{set1.name} ∩ {set2.name}")
        
        # Add elements in both sets
        for elem in set1.elements:
            if set2.contains(elem):
                result.add_element(elem)
        
        self._record_operation(SetOperation.INTERSECTION, [set1, set2], result)
        
        return result
    
    def difference(self, set1: MathSet, set2: MathSet) -> MathSet:
        """Compute set difference"""
        result = MathSet(name=f"{set1.name} \\ {set2.name}")
        
        # Add elements in set1 but not set2
        for elem in set1.elements:
            if not set2.contains(elem):
                result.add_element(elem)
        
        self._record_operation(SetOperation.DIFFERENCE, [set1, set2], result)
        
        return result
    
    def symmetric_difference(self, set1: MathSet, set2: MathSet) -> MathSet:
        """Compute symmetric difference"""
        result = MathSet(name=f"{set1.name} △ {set2.name}")
        
        # Elements in set1 XOR set2
        for elem in set1.elements:
            if not set2.contains(elem):
                result.add_element(elem)
        
        for elem in set2.elements:
            if not set1.contains(elem):
                result.add_element(elem)
        
        self._record_operation(SetOperation.SYMMETRIC_DIFFERENCE, [set1, set2], result)
        
        return result
    
    def complement(self, math_set: MathSet) -> MathSet:
        """Compute complement relative to universal set"""
        result = MathSet(name=f"{math_set.name}'")
        
        # Add elements in universal but not in set
        for elem in self.universal_set.elements:
            if not math_set.contains(elem):
                result.add_element(elem)
        
        self._record_operation(SetOperation.COMPLEMENT, [math_set], result)
        
        return result
    
    def _record_operation(
        self,
        operation: SetOperation,
        operands: List[MathSet],
        result: MathSet
    ):
        """Record operation"""
        self.operations.append({
            'operation': operation,
            'operands': [s.set_id for s in operands],
            'result': result.set_id
        })
        
        self.stats['total_operations'] += 1
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get module statistics"""
        return self.stats.copy()
