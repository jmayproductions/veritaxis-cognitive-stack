"""
Set Operations
==============

Advanced set operations and algebra.
"""

from typing import Dict, List, Optional, Any, Set as PySet, Tuple
from dataclasses import dataclass, field
import uuid


@dataclass
class Union:
    """Union operation"""
    union_id: str = field(default_factory=lambda: f"union_{uuid.uuid4().hex[:8]}")
    
    # Operands
    sets: List[Any] = field(default_factory=list)
    
    # Result
    result: Optional[Any] = None
    
    def compute(self) -> Any:
        """Compute union"""
        if not self.sets:
            return None
        
        # Import here to avoid circular dependency
        from .core import MathSet, SetElement
        
        result = MathSet(name="∪".join(s.name for s in self.sets))
        
        for s in self.sets:
            for elem in s.elements:
                result.add_element(elem)
        
        self.result = result
        return result


@dataclass
class Intersection:
    """Intersection operation"""
    intersection_id: str = field(default_factory=lambda: f"intersect_{uuid.uuid4().hex[:8]}")
    
    # Operands
    sets: List[Any] = field(default_factory=list)
    
    # Result
    result: Optional[Any] = None
    
    def compute(self) -> Any:
        """Compute intersection"""
        if not self.sets:
            return None
        
        from .core import MathSet
        
        result = MathSet(name="∩".join(s.name for s in self.sets))
        
        # Start with first set
        first_set = self.sets[0]
        
        for elem in first_set.elements:
            # Check if in all other sets
            if all(s.contains(elem) for s in self.sets[1:]):
                result.add_element(elem)
        
        self.result = result
        return result


@dataclass
class Difference:
    """Set difference operation"""
    difference_id: str = field(default_factory=lambda: f"diff_{uuid.uuid4().hex[:8]}")
    
    # Operands
    minuend: Optional[Any] = None
    subtrahend: Optional[Any] = None
    
    # Result
    result: Optional[Any] = None
    
    def compute(self) -> Any:
        """Compute difference"""
        if not self.minuend or not self.subtrahend:
            return None
        
        from .core import MathSet
        
        result = MathSet(name=f"{self.minuend.name}\\{self.subtrahend.name}")
        
        for elem in self.minuend.elements:
            if not self.subtrahend.contains(elem):
                result.add_element(elem)
        
        self.result = result
        return result


@dataclass
class SymmetricDifference:
    """Symmetric difference operation"""
    sym_diff_id: str = field(default_factory=lambda: f"symdiff_{uuid.uuid4().hex[:8]}")
    
    # Operands
    set1: Optional[Any] = None
    set2: Optional[Any] = None
    
    # Result
    result: Optional[Any] = None
    
    def compute(self) -> Any:
        """Compute symmetric difference"""
        if not self.set1 or not self.set2:
            return None
        
        from .core import MathSet
        
        result = MathSet(name=f"{self.set1.name}△{self.set2.name}")
        
        # Elements in set1 but not set2
        for elem in self.set1.elements:
            if not self.set2.contains(elem):
                result.add_element(elem)
        
        # Elements in set2 but not set1
        for elem in self.set2.elements:
            if not self.set1.contains(elem):
                result.add_element(elem)
        
        self.result = result
        return result


@dataclass
class Complement:
    """Complement operation"""
    complement_id: str = field(default_factory=lambda: f"comp_{uuid.uuid4().hex[:8]}")
    
    # Operands
    math_set: Optional[Any] = None
    universal_set: Optional[Any] = None
    
    # Result
    result: Optional[Any] = None
    
    def compute(self) -> Any:
        """Compute complement"""
        if not self.math_set or not self.universal_set:
            return None
        
        from .core import MathSet
        
        result = MathSet(name=f"{self.math_set.name}'")
        
        for elem in self.universal_set.elements:
            if not self.math_set.contains(elem):
                result.add_element(elem)
        
        self.result = result
        return result


@dataclass
class CartesianProduct:
    """Cartesian product operation"""
    product_id: str = field(default_factory=lambda: f"product_{uuid.uuid4().hex[:8]}")
    
    # Operands
    set1: Optional[Any] = None
    set2: Optional[Any] = None
    
    # Result (set of ordered pairs)
    result: Optional[Any] = None
    
    def compute(self) -> Any:
        """Compute Cartesian product"""
        if not self.set1 or not self.set2:
            return None
        
        from .core import MathSet, SetElement
        
        result = MathSet(name=f"{self.set1.name}×{self.set2.name}")
        
        # Generate all ordered pairs
        for elem1 in self.set1.elements:
            for elem2 in self.set2.elements:
                pair = SetElement(
                    element_id=f"({elem1.element_id},{elem2.element_id})",
                    value=(elem1.value, elem2.value)
                )
                result.add_element(pair)
        
        self.result = result
        return result


class SetAlgebra:
    """
    Set algebra operations
    
    Laws and properties of set operations
    """
    
    def __init__(self):
        # Operation results
        self.results: Dict[str, Any] = {}
        
        # Statistics
        self.stats = {
            'total_operations': 0,
            'operations_by_type': {}
        }
    
    def verify_commutative_law(
        self,
        set1: Any,
        set2: Any,
        operation: str
    ) -> bool:
        """
        Verify commutative law: A ∘ B = B ∘ A
        
        Valid for union, intersection, symmetric difference
        """
        from .core import MathSet
        
        if operation == "union":
            result1 = Union(sets=[set1, set2]).compute()
            result2 = Union(sets=[set2, set1]).compute()
        elif operation == "intersection":
            result1 = Intersection(sets=[set1, set2]).compute()
            result2 = Intersection(sets=[set2, set1]).compute()
        elif operation == "symmetric_difference":
            result1 = SymmetricDifference(set1=set1, set2=set2).compute()
            result2 = SymmetricDifference(set1=set2, set2=set1).compute()
        else:
            return False
        
        # Check if results are equal
        return result1.elements == result2.elements
    
    def verify_associative_law(
        self,
        set1: Any,
        set2: Any,
        set3: Any,
        operation: str
    ) -> bool:
        """
        Verify associative law: (A ∘ B) ∘ C = A ∘ (B ∘ C)
        
        Valid for union, intersection
        """
        if operation == "union":
            # (A ∪ B) ∪ C
            temp1 = Union(sets=[set1, set2]).compute()
            result1 = Union(sets=[temp1, set3]).compute()
            
            # A ∪ (B ∪ C)
            temp2 = Union(sets=[set2, set3]).compute()
            result2 = Union(sets=[set1, temp2]).compute()
        elif operation == "intersection":
            # (A ∩ B) ∩ C
            temp1 = Intersection(sets=[set1, set2]).compute()
            result1 = Intersection(sets=[temp1, set3]).compute()
            
            # A ∩ (B ∩ C)
            temp2 = Intersection(sets=[set2, set3]).compute()
            result2 = Intersection(sets=[set1, temp2]).compute()
        else:
            return False
        
        return result1.elements == result2.elements
    
    def verify_distributive_law(
        self,
        set1: Any,
        set2: Any,
        set3: Any
    ) -> bool:
        """
        Verify distributive law: A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C)
        """
        # A ∩ (B ∪ C)
        temp1 = Union(sets=[set2, set3]).compute()
        result1 = Intersection(sets=[set1, temp1]).compute()
        
        # (A ∩ B) ∪ (A ∩ C)
        temp2 = Intersection(sets=[set1, set2]).compute()
        temp3 = Intersection(sets=[set1, set3]).compute()
        result2 = Union(sets=[temp2, temp3]).compute()
        
        return result1.elements == result2.elements
    
    def verify_de_morgan_law(
        self,
        set1: Any,
        set2: Any,
        universal_set: Any
    ) -> bool:
        """
        Verify De Morgan's law: (A ∪ B)' = A' ∩ B'
        """
        # (A ∪ B)'
        temp1 = Union(sets=[set1, set2]).compute()
        result1 = Complement(math_set=temp1, universal_set=universal_set).compute()
        
        # A' ∩ B'
        comp1 = Complement(math_set=set1, universal_set=universal_set).compute()
        comp2 = Complement(math_set=set2, universal_set=universal_set).compute()
        result2 = Intersection(sets=[comp1, comp2]).compute()
        
        return result1.elements == result2.elements
    
    def apply_operation(
        self,
        operation_type: str,
        *operands: Any
    ) -> Any:
        """Apply set operation"""
        if operation_type == "union":
            result = Union(sets=list(operands)).compute()
        elif operation_type == "intersection":
            result = Intersection(sets=list(operands)).compute()
        elif operation_type == "difference":
            result = Difference(minuend=operands[0], subtrahend=operands[1]).compute()
        elif operation_type == "symmetric_difference":
            result = SymmetricDifference(set1=operands[0], set2=operands[1]).compute()
        elif operation_type == "complement":
            result = Complement(math_set=operands[0], universal_set=operands[1]).compute()
        elif operation_type == "cartesian_product":
            result = CartesianProduct(set1=operands[0], set2=operands[1]).compute()
        else:
            return None
        
        # Update statistics
        self.stats['total_operations'] += 1
        self.stats['operations_by_type'][operation_type] = \
            self.stats['operations_by_type'].get(operation_type, 0) + 1
        
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
