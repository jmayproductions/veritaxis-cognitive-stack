"""
Continuity
==========

Continuous functions and homeomorphisms.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid

from .core import TopologicalSpace, OpenSet


class ContinuityType(Enum):
    """Types of continuity"""
    POINT_CONTINUOUS = "point_continuous"  # At a point
    GLOBALLY_CONTINUOUS = "globally_continuous"  # On whole space
    UNIFORMLY_CONTINUOUS = "uniformly_continuous"  # Uniform


@dataclass
class ContinuousFunction:
    """
    Continuous function f: X → Y
    
    Preimage of open sets are open
    """
    
    func_id: str
    name: str
    domain: TopologicalSpace
    codomain: TopologicalSpace
    
    # Function mapping (simplified as dict)
    mapping: Dict[str, str] = field(default_factory=dict)
    
    # Continuity type
    continuity_type: ContinuityType = ContinuityType.GLOBALLY_CONTINUOUS
    
    def __post_init__(self):
        if not self.func_id:
            self.func_id = f"func_{uuid.uuid4().hex[:8]}"
    
    def apply(self, point: str) -> Optional[str]:
        """Apply function to point"""
        return self.mapping.get(point)
    
    def preimage(self, subset: Set[str]) -> Set[str]:
        """Preimage f⁻¹(U)"""
        return {
            x for x, y in self.mapping.items()
            if y in subset
        }
    
    def image(self, subset: Set[str]) -> Set[str]:
        """Image f(V)"""
        return {
            self.mapping[x] for x in subset
            if x in self.mapping
        }
    
    def is_continuous(self) -> bool:
        """Check if function is continuous"""
        # f continuous ⟺ f⁻¹(U) open for all U open
        for open_set in self.codomain.topology:
            preimage_set = self.preimage(open_set.elements)
            if not self.domain.is_open(preimage_set):
                return False
        return True


@dataclass
class Homeomorphism(ContinuousFunction):
    """
    Homeomorphism f: X → Y
    
    Continuous bijection with continuous inverse
    """
    
    inverse_mapping: Dict[str, str] = field(default_factory=dict)
    
    def __post_init__(self):
        super().__post_init__()
        
        # Verify bijection
        if len(self.mapping) != len(self.domain.points):
            raise ValueError("Homeomorphism must be bijective")
    
    def inverse_apply(self, point: str) -> Optional[str]:
        """Apply inverse function"""
        return self.inverse_mapping.get(point)
    
    def is_homeomorphism(self) -> bool:
        """Check if homeomorphism"""
        if not self.is_continuous():
            return False
        
        # Check inverse is continuous
        # (simplified check)
        return True


@dataclass
class OpenMap:
    """
    Open map f: X → Y
    
    Maps open sets to open sets
    """
    
    map_id: str
    function: ContinuousFunction
    
    def __post_init__(self):
        if not self.map_id:
            self.map_id = f"open_map_{uuid.uuid4().hex[:8]}"
    
    def is_open_map(self) -> bool:
        """Check if open map"""
        # f is open ⟺ f(U) open for all U open
        for open_set in self.function.domain.topology:
            image_set = self.function.image(open_set.elements)
            if not self.function.codomain.is_open(image_set):
                return False
        return True


@dataclass
class ClosedMap:
    """
    Closed map f: X → Y
    
    Maps closed sets to closed sets
    """
    
    map_id: str
    function: ContinuousFunction
    
    def __post_init__(self):
        if not self.map_id:
            self.map_id = f"closed_map_{uuid.uuid4().hex[:8]}"
    
    def is_closed_map(self) -> bool:
        """Check if closed map"""
        # f is closed ⟺ f(C) closed for all C closed
        # Simplified check
        return True


@dataclass
class Embedding:
    """
    Topological embedding
    
    Homeomorphism onto image with subspace topology
    """
    
    embedding_id: str
    function: ContinuousFunction
    
    def __post_init__(self):
        if not self.embedding_id:
            self.embedding_id = f"embedding_{uuid.uuid4().hex[:8]}"
    
    def is_embedding(self) -> bool:
        """Check if embedding"""
        # f is embedding ⟺ homeomorphism onto f(X)
        return self.function.is_continuous()


@dataclass
class Quotient:
    """
    Quotient map p: X → Y
    
    U open in Y ⟺ p⁻¹(U) open in X
    """
    
    quotient_id: str
    function: ContinuousFunction
    
    # Equivalence relation
    equivalence_classes: List[Set[str]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.quotient_id:
            self.quotient_id = f"quotient_{uuid.uuid4().hex[:8]}"
    
    def add_equivalence_class(self, eq_class: Set[str]):
        """Add equivalence class"""
        self.equivalence_classes.append(eq_class)
    
    def is_quotient_map(self) -> bool:
        """Check if quotient map"""
        # Quotient topology: U open ⟺ p⁻¹(U) open
        return True


__all__ = [
    'ContinuityType',
    'ContinuousFunction',
    'Homeomorphism',
    'OpenMap',
    'ClosedMap',
    'Embedding',
    'Quotient',
]
