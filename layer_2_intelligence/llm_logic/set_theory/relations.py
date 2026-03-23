"""
Relations and Functions
=======================

Binary relations and functions on sets.
"""

from typing import Dict, List, Optional, Any, Set as PySet, Tuple, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid


class RelationType(Enum):
    """Types of relations"""
    REFLEXIVE = "reflexive"  # aRa for all a
    SYMMETRIC = "symmetric"  # aRb implies bRa
    ANTISYMMETRIC = "antisymmetric"  # aRb and bRa implies a=b
    TRANSITIVE = "transitive"  # aRb and bRc implies aRc
    EQUIVALENCE = "equivalence"  # Reflexive, symmetric, transitive
    PARTIAL_ORDER = "partial_order"  # Reflexive, antisymmetric, transitive
    TOTAL_ORDER = "total_order"  # Partial order + total


@dataclass
class Relation:
    """
    General relation between sets
    
    R ⊆ A × B
    """
    relation_id: str
    name: str
    
    # Domain and codomain
    domain: Optional[Any] = None
    codomain: Optional[Any] = None
    
    # Pairs in relation
    pairs: PySet[Tuple[str, str]] = field(default_factory=set)
    
    # Properties
    properties: PySet[RelationType] = field(default_factory=set)
    
    def add_pair(self, a_id: str, b_id: str):
        """Add pair to relation"""
        self.pairs.add((a_id, b_id))
    
    def contains_pair(self, a_id: str, b_id: str) -> bool:
        """Check if pair is in relation"""
        return (a_id, b_id) in self.pairs
    
    def is_reflexive(self) -> bool:
        """Check if relation is reflexive"""
        if not self.domain:
            return False
        
        for elem in self.domain.elements:
            if not self.contains_pair(elem.element_id, elem.element_id):
                return False
        
        return True
    
    def is_symmetric(self) -> bool:
        """Check if relation is symmetric"""
        for (a, b) in self.pairs:
            if not self.contains_pair(b, a):
                return False
        
        return True
    
    def is_antisymmetric(self) -> bool:
        """Check if relation is antisymmetric"""
        for (a, b) in self.pairs:
            if a != b and self.contains_pair(b, a):
                return False
        
        return True
    
    def is_transitive(self) -> bool:
        """Check if relation is transitive"""
        for (a, b) in self.pairs:
            for (c, d) in self.pairs:
                if b == c:  # aRb and bRd
                    if not self.contains_pair(a, d):  # Check aRd
                        return False
        
        return True
    
    def analyze_properties(self):
        """Analyze and update relation properties"""
        self.properties.clear()
        
        if self.is_reflexive():
            self.properties.add(RelationType.REFLEXIVE)
        
        if self.is_symmetric():
            self.properties.add(RelationType.SYMMETRIC)
        
        if self.is_antisymmetric():
            self.properties.add(RelationType.ANTISYMMETRIC)
        
        if self.is_transitive():
            self.properties.add(RelationType.TRANSITIVE)
        
        # Check for equivalence relation
        if (RelationType.REFLEXIVE in self.properties and
            RelationType.SYMMETRIC in self.properties and
            RelationType.TRANSITIVE in self.properties):
            self.properties.add(RelationType.EQUIVALENCE)
        
        # Check for partial order
        if (RelationType.REFLEXIVE in self.properties and
            RelationType.ANTISYMMETRIC in self.properties and
            RelationType.TRANSITIVE in self.properties):
            self.properties.add(RelationType.PARTIAL_ORDER)


class BinaryRelation(Relation):
    """Binary relation on a single set"""
    
    def __init__(self, name: str, base_set: Any):
        super().__init__(
            relation_id=f"binrel_{uuid.uuid4().hex[:8]}",
            name=name
        )
        
        self.domain = base_set
        self.codomain = base_set


class EquivalenceRelation(BinaryRelation):
    """
    Equivalence relation
    
    Reflexive, symmetric, and transitive
    """
    
    def __init__(self, name: str, base_set: Any):
        super().__init__(name, base_set)
        
        self.properties.add(RelationType.EQUIVALENCE)
        
        # Equivalence classes
        self.equivalence_classes: Dict[str, PySet[str]] = {}
    
    def compute_equivalence_class(self, element_id: str) -> PySet[str]:
        """Compute equivalence class [a]"""
        equiv_class = set()
        
        for elem in self.domain.elements:
            if self.contains_pair(element_id, elem.element_id):
                equiv_class.add(elem.element_id)
        
        return equiv_class
    
    def compute_all_classes(self):
        """Compute all equivalence classes"""
        self.equivalence_classes.clear()
        
        processed = set()
        
        for elem in self.domain.elements:
            if elem.element_id not in processed:
                equiv_class = self.compute_equivalence_class(elem.element_id)
                
                # Use first element as representative
                self.equivalence_classes[elem.element_id] = equiv_class
                
                # Mark all in class as processed
                processed.update(equiv_class)


class PartialOrder(BinaryRelation):
    """
    Partial order
    
    Reflexive, antisymmetric, and transitive
    """
    
    def __init__(self, name: str, base_set: Any):
        super().__init__(name, base_set)
        
        self.properties.add(RelationType.PARTIAL_ORDER)
    
    def are_comparable(self, a_id: str, b_id: str) -> bool:
        """Check if two elements are comparable"""
        return (self.contains_pair(a_id, b_id) or
                self.contains_pair(b_id, a_id))
    
    def get_minimal_elements(self) -> List[str]:
        """Get minimal elements"""
        minimal = []
        
        for elem in self.domain.elements:
            is_minimal = True
            
            for other in self.domain.elements:
                if elem.element_id != other.element_id:
                    if self.contains_pair(other.element_id, elem.element_id):
                        is_minimal = False
                        break
            
            if is_minimal:
                minimal.append(elem.element_id)
        
        return minimal
    
    def get_maximal_elements(self) -> List[str]:
        """Get maximal elements"""
        maximal = []
        
        for elem in self.domain.elements:
            is_maximal = True
            
            for other in self.domain.elements:
                if elem.element_id != other.element_id:
                    if self.contains_pair(elem.element_id, other.element_id):
                        is_maximal = False
                        break
            
            if is_maximal:
                maximal.append(elem.element_id)
        
        return maximal


class TotalOrder(PartialOrder):
    """
    Total order (linear order)
    
    Partial order where all elements are comparable
    """
    
    def __init__(self, name: str, base_set: Any):
        super().__init__(name, base_set)
        
        self.properties.add(RelationType.TOTAL_ORDER)
    
    def verify_total(self) -> bool:
        """Verify that order is total"""
        for elem1 in self.domain.elements:
            for elem2 in self.domain.elements:
                if not self.are_comparable(elem1.element_id, elem2.element_id):
                    return False
        
        return True


class Function(Relation):
    """
    Function f: A → B
    
    Special relation where each element in domain
    maps to exactly one element in codomain
    """
    
    def __init__(self, name: str, domain: Any, codomain: Any):
        super().__init__(
            relation_id=f"func_{uuid.uuid4().hex[:8]}",
            name=name
        )
        
        self.domain = domain
        self.codomain = codomain
        
        # Function mapping
        self.mapping: Dict[str, str] = {}
        
        # Function properties
        self.is_injective_flag = False
        self.is_surjective_flag = False
        self.is_bijective_flag = False
    
    def define(self, input_id: str, output_id: str):
        """Define function mapping"""
        self.mapping[input_id] = output_id
        self.add_pair(input_id, output_id)
    
    def apply(self, input_id: str) -> Optional[str]:
        """Apply function"""
        return self.mapping.get(input_id)
    
    def is_well_defined(self) -> bool:
        """Check if function is well-defined"""
        # Each element in domain has exactly one image
        if not self.domain:
            return False
        
        for elem in self.domain.elements:
            if elem.element_id not in self.mapping:
                return False
        
        return True
    
    def is_injective(self) -> bool:
        """Check if function is injective (one-to-one)"""
        if not self.is_well_defined():
            return False
        
        # No two inputs map to same output
        outputs = set(self.mapping.values())
        
        return len(outputs) == len(self.mapping)
    
    def is_surjective(self) -> bool:
        """Check if function is surjective (onto)"""
        if not self.is_well_defined() or not self.codomain:
            return False
        
        # Every element in codomain is mapped to
        outputs = set(self.mapping.values())
        
        for elem in self.codomain.elements:
            if elem.element_id not in outputs:
                return False
        
        return True
    
    def is_bijective(self) -> bool:
        """Check if function is bijective"""
        return self.is_injective() and self.is_surjective()
    
    def analyze_function(self):
        """Analyze function properties"""
        self.is_injective_flag = self.is_injective()
        self.is_surjective_flag = self.is_surjective()
        self.is_bijective_flag = self.is_bijective()
    
    def get_image(self) -> PySet[str]:
        """Get image (range) of function"""
        return set(self.mapping.values())
    
    def get_preimage(self, output_id: str) -> PySet[str]:
        """Get preimage of element"""
        preimage = set()
        
        for input_id, out_id in self.mapping.items():
            if out_id == output_id:
                preimage.add(input_id)
        
        return preimage
