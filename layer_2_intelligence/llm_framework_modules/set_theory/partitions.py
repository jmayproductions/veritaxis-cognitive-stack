"""
Partitions and Power Sets
==========================

Set partitions and power sets.
"""

from typing import Dict, List, Optional, Any, Set as PySet
from dataclasses import dataclass, field
import uuid


@dataclass
class Partition:
    """
    Partition of a set
    
    Collection of disjoint subsets that cover the set
    """
    partition_id: str
    name: str
    
    # Base set being partitioned
    base_set: Optional[Any] = None
    
    # Blocks (subsets) in partition
    blocks: List[Any] = field(default_factory=list)
    
    def add_block(self, block: Any):
        """Add block to partition"""
        self.blocks.append(block)
    
    def is_valid(self) -> bool:
        """Check if partition is valid"""
        if not self.base_set:
            return False
        
        # Check disjoint
        for i, block1 in enumerate(self.blocks):
            for block2 in self.blocks[i+1:]:
                if not block1.is_disjoint_from(block2):
                    return False
        
        # Check coverage
        covered = set()
        for block in self.blocks:
            for elem in block.elements:
                covered.add(elem.element_id)
        
        all_elements = {e.element_id for e in self.base_set.elements}
        
        return covered == all_elements
    
    def get_block_containing(self, element_id: str) -> Optional[Any]:
        """Get block containing element"""
        for block in self.blocks:
            for elem in block.elements:
                if elem.element_id == element_id:
                    return block
        
        return None
    
    def refine(self, other: 'Partition') -> bool:
        """
        Check if this partition refines other
        
        Every block in this is subset of some block in other
        """
        for block1 in self.blocks:
            found = False
            
            for block2 in other.blocks:
                if block1.is_subset_of(block2):
                    found = True
                    break
            
            if not found:
                return False
        
        return True


class PowerSet:
    """
    Power set P(S)
    
    Set of all subsets of S
    """
    
    def __init__(self, base_set: Any):
        self.powerset_id = f"powerset_{uuid.uuid4().hex[:8]}"
        self.base_set = base_set
        
        # Generated power set
        self.power_set: Optional[Any] = None
    
    def generate(self) -> Any:
        """Generate power set"""
        from .core import MathSet, SetElement
        
        power_set = MathSet(name=f"P({self.base_set.name})")
        
        # Get base elements
        base_elements = list(self.base_set.elements)
        n = len(base_elements)
        
        # Generate all 2^n subsets
        for i in range(2 ** n):
            subset = MathSet(name=f"subset_{i}")
            
            # Check each bit
            for j in range(n):
                if i & (1 << j):
                    subset.add_element(base_elements[j])
            
            # Add subset as element
            subset_elem = SetElement(
                element_id=f"subset_{i}",
                value=subset
            )
            power_set.add_element(subset_elem)
        
        self.power_set = power_set
        return power_set
    
    def cardinality(self) -> int:
        """Get cardinality of power set"""
        n = len(self.base_set.elements)
        return 2 ** n


class Cover:
    """
    Cover of a set
    
    Collection of subsets whose union equals the set
    (not necessarily disjoint)
    """
    
    def __init__(self, name: str, base_set: Any):
        self.cover_id = f"cover_{uuid.uuid4().hex[:8]}"
        self.name = name
        self.base_set = base_set
        
        # Subsets in cover
        self.subsets: List[Any] = []
    
    def add_subset(self, subset: Any):
        """Add subset to cover"""
        self.subsets.append(subset)
    
    def is_valid(self) -> bool:
        """Check if this is a valid cover"""
        if not self.base_set:
            return False
        
        # Check that union covers all elements
        covered = set()
        
        for subset in self.subsets:
            for elem in subset.elements:
                covered.add(elem.element_id)
        
        all_elements = {e.element_id for e in self.base_set.elements}
        
        return all_elements.issubset(covered)
    
    def is_partition(self) -> bool:
        """Check if cover is also a partition"""
        if not self.is_valid():
            return False
        
        # Check pairwise disjoint
        for i, subset1 in enumerate(self.subsets):
            for subset2 in self.subsets[i+1:]:
                if not subset1.is_disjoint_from(subset2):
                    return False
        
        return True


class EquivalenceClass:
    """
    Equivalence class under equivalence relation
    
    [a] = {x : x ~ a}
    """
    
    def __init__(self, representative: Any, relation: Any):
        self.class_id = f"eqclass_{uuid.uuid4().hex[:8]}"
        self.representative = representative
        self.relation = relation
        
        # Members of class
        self.members: PySet[str] = set()
    
    def compute_members(self):
        """Compute all members of equivalence class"""
        self.members.clear()
        
        if not self.relation or not self.relation.domain:
            return
        
        rep_id = (self.representative.element_id 
                  if hasattr(self.representative, 'element_id')
                  else str(self.representative))
        
        for elem in self.relation.domain.elements:
            if self.relation.contains_pair(rep_id, elem.element_id):
                self.members.add(elem.element_id)
    
    def contains(self, element_id: str) -> bool:
        """Check if element is in class"""
        return element_id in self.members


class Quotient:
    """
    Quotient set S/~
    
    Set of equivalence classes under equivalence relation
    """
    
    def __init__(self, base_set: Any, equivalence_relation: Any):
        self.quotient_id = f"quotient_{uuid.uuid4().hex[:8]}"
        self.base_set = base_set
        self.equivalence_relation = equivalence_relation
        
        # Equivalence classes
        self.classes: List[EquivalenceClass] = []
    
    def compute_quotient(self):
        """Compute quotient set"""
        from .core import MathSet, SetElement
        
        self.classes.clear()
        
        if not self.base_set or not self.equivalence_relation:
            return
        
        processed = set()
        
        for elem in self.base_set.elements:
            if elem.element_id not in processed:
                # Create equivalence class
                equiv_class = EquivalenceClass(elem, self.equivalence_relation)
                equiv_class.compute_members()
                
                self.classes.append(equiv_class)
                
                # Mark all in class as processed
                processed.update(equiv_class.members)
    
    def to_set(self) -> Any:
        """Convert to MathSet"""
        from .core import MathSet, SetElement
        
        quotient_set = MathSet(name=f"{self.base_set.name}/~")
        
        for i, equiv_class in enumerate(self.classes):
            class_elem = SetElement(
                element_id=f"class_{i}",
                value=equiv_class
            )
            quotient_set.add_element(class_elem)
        
        return quotient_set


class PartitionRefinement:
    """
    Partition refinement operations
    
    Compare and refine partitions
    """
    
    def __init__(self):
        # Refinements
        self.refinements: List[Dict[str, Any]] = []
        
        # Statistics
        self.stats = {
            'total_refinements': 0
        }
    
    def refines(self, partition1: Partition, partition2: Partition) -> bool:
        """
        Check if partition1 refines partition2
        
        Every block in partition1 is subset of some block in partition2
        """
        return partition1.refine(partition2)
    
    def common_refinement(
        self,
        partition1: Partition,
        partition2: Partition
    ) -> Partition:
        """
        Compute common refinement (meet in partition lattice)
        
        Finest partition that both partitions refine
        """
        from .core import MathSet
        
        result = Partition(
            partition_id=f"partition_{uuid.uuid4().hex[:8]}",
            name=f"{partition1.name} ∧ {partition2.name}",
            base_set=partition1.base_set
        )
        
        # Intersect all pairs of blocks
        for block1 in partition1.blocks:
            for block2 in partition2.blocks:
                # Compute intersection
                intersection = MathSet(name=f"{block1.name} ∩ {block2.name}")
                
                for elem in block1.elements:
                    if block2.contains(elem):
                        intersection.add_element(elem)
                
                # Add non-empty intersections
                if not intersection.is_empty():
                    result.add_block(intersection)
        
        # Record refinement
        self.refinements.append({
            'partition1': partition1.partition_id,
            'partition2': partition2.partition_id,
            'result': result.partition_id
        })
        
        self.stats['total_refinements'] += 1
        
        return result
    
    def from_equivalence_relation(
        self,
        base_set: Any,
        relation: Any
    ) -> Partition:
        """Create partition from equivalence relation"""
        partition = Partition(
            partition_id=f"partition_{uuid.uuid4().hex[:8]}",
            name=f"Partition from {relation.name}",
            base_set=base_set
        )
        
        # Compute quotient
        quotient = Quotient(base_set, relation)
        quotient.compute_quotient()
        
        # Convert classes to blocks
        from .core import MathSet
        
        for equiv_class in quotient.classes:
            block = MathSet(name=f"[{list(equiv_class.members)[0]}]")
            
            for elem_id in equiv_class.members:
                # Find element
                for elem in base_set.elements:
                    if elem.element_id == elem_id:
                        block.add_element(elem)
                        break
            
            partition.add_block(block)
        
        return partition
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
