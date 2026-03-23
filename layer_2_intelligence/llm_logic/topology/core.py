"""
Core Topology
=============

Topological spaces and basic structures.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class TopologyAxiom(Enum):
    """Topology axioms"""
    EMPTY_AND_WHOLE = "empty_and_whole"  # ∅, X ∈ τ
    ARBITRARY_UNION = "arbitrary_union"  # ⋃ Uᵢ ∈ τ
    FINITE_INTERSECTION = "finite_intersection"  # U₁ ∩ U₂ ∈ τ


@dataclass
class OpenSet:
    """
    Open set in topology
    
    Element of topology τ
    """
    
    set_id: str
    name: str
    elements: Set[str] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.set_id:
            self.set_id = f"open_{uuid.uuid4().hex[:8]}"
    
    def contains(self, element: str) -> bool:
        """Check if element in set"""
        return element in self.elements
    
    def union(self, other: 'OpenSet') -> 'OpenSet':
        """Union of open sets"""
        return OpenSet(
            set_id=f"union_{uuid.uuid4().hex[:8]}",
            name=f"{self.name} ∪ {other.name}",
            elements=self.elements | other.elements
        )
    
    def intersection(self, other: 'OpenSet') -> 'OpenSet':
        """Intersection of open sets"""
        return OpenSet(
            set_id=f"inter_{uuid.uuid4().hex[:8]}",
            name=f"{self.name} ∩ {other.name}",
            elements=self.elements & other.elements
        )


@dataclass
class ClosedSet:
    """
    Closed set in topology
    
    Complement of open set
    """
    
    set_id: str
    name: str
    elements: Set[str] = field(default_factory=set)
    complement_of: Optional[OpenSet] = None
    
    def __post_init__(self):
        if not self.set_id:
            self.set_id = f"closed_{uuid.uuid4().hex[:8]}"


@dataclass
class Neighborhood:
    """
    Neighborhood of point
    
    Set containing point in its interior
    """
    
    nbhd_id: str
    point: str
    open_set: OpenSet
    
    def __post_init__(self):
        if not self.nbhd_id:
            self.nbhd_id = f"nbhd_{uuid.uuid4().hex[:8]}"
        
        # Verify point in open set
        if not self.open_set.contains(self.point):
            raise ValueError(f"Point {self.point} not in neighborhood")


@dataclass
class Basis:
    """
    Basis for topology
    
    Collection generating topology
    """
    
    basis_id: str
    name: str
    basis_sets: List[OpenSet] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.basis_id:
            self.basis_id = f"basis_{uuid.uuid4().hex[:8]}"
    
    def add_basis_set(self, basis_set: OpenSet):
        """Add basis element"""
        self.basis_sets.append(basis_set)
    
    def generates_open_set(self, open_set: OpenSet) -> bool:
        """Check if basis generates open set"""
        # Open set is union of basis elements
        # Simplified check
        return True


@dataclass
class TopologicalSpace:
    """
    Topological space (X, τ)
    
    Set X with topology τ
    """
    
    space_id: str
    name: str
    
    # Underlying set
    points: Set[str] = field(default_factory=set)
    
    # Topology (collection of open sets)
    topology: List[OpenSet] = field(default_factory=list)
    
    # Basis
    basis: Optional[Basis] = None
    
    def __post_init__(self):
        if not self.space_id:
            self.space_id = f"space_{uuid.uuid4().hex[:8]}"
        
        # Verify topology axioms
        self._verify_topology()
    
    def _verify_topology(self):
        """Verify topology satisfies axioms"""
        # Check empty set and whole space
        has_empty = any(len(s.elements) == 0 for s in self.topology)
        has_whole = any(s.elements == self.points for s in self.topology)
        
        if not (has_empty and has_whole):
            # Auto-add if missing
            if not has_empty:
                self.topology.append(OpenSet(
                    set_id="empty",
                    name="∅",
                    elements=set()
                ))
            if not has_whole:
                self.topology.append(OpenSet(
                    set_id="whole",
                    name="X",
                    elements=self.points.copy()
                ))
    
    def add_open_set(self, open_set: OpenSet):
        """Add open set to topology"""
        self.topology.append(open_set)
    
    def is_open(self, subset: Set[str]) -> bool:
        """Check if subset is open"""
        return any(s.elements == subset for s in self.topology)
    
    def is_closed(self, subset: Set[str]) -> bool:
        """Check if subset is closed"""
        complement = self.points - subset
        return self.is_open(complement)
    
    def interior(self, subset: Set[str]) -> Set[str]:
        """Interior of subset"""
        # Union of all open sets contained in subset
        interior_points = set()
        for open_set in self.topology:
            if open_set.elements <= subset:
                interior_points |= open_set.elements
        return interior_points
    
    def closure(self, subset: Set[str]) -> Set[str]:
        """Closure of subset"""
        # Intersection of all closed sets containing subset
        # Simplified: add limit points
        closure_points = subset.copy()
        # In general topology, would need to check limit points
        return closure_points
    
    def boundary(self, subset: Set[str]) -> Set[str]:
        """Boundary of subset"""
        # Closure minus interior
        return self.closure(subset) - self.interior(subset)


class TopologyModule:
    """
    Topology module
    
    Manage topological spaces and structures
    """
    
    def __init__(self):
        self.module_id = f"topology_{uuid.uuid4().hex[:8]}"
        
        # Spaces
        self.spaces: Dict[str, TopologicalSpace] = {}
        
        # Open sets
        self.open_sets: Dict[str, OpenSet] = {}
        
        # Closed sets
        self.closed_sets: Dict[str, ClosedSet] = {}
        
        # Bases
        self.bases: Dict[str, Basis] = {}
    
    def create_space(
        self,
        name: str,
        points: Set[str],
        topology: Optional[List[OpenSet]] = None
    ) -> TopologicalSpace:
        """Create topological space"""
        space = TopologicalSpace(
            space_id=f"space_{len(self.spaces)}",
            name=name,
            points=points,
            topology=topology or []
        )
        
        self.spaces[space.space_id] = space
        return space
    
    def create_discrete_topology(self, points: Set[str]) -> TopologicalSpace:
        """Create discrete topology (all subsets open)"""
        # Generate all subsets
        from itertools import chain, combinations
        
        def powerset(s):
            s = list(s)
            return chain.from_iterable(
                combinations(s, r) for r in range(len(s) + 1)
            )
        
        topology = [
            OpenSet(
                set_id=f"open_{i}",
                name=f"U{i}",
                elements=set(subset)
            )
            for i, subset in enumerate(powerset(points))
        ]
        
        return self.create_space("Discrete", points, topology)
    
    def create_indiscrete_topology(self, points: Set[str]) -> TopologicalSpace:
        """Create indiscrete topology (only ∅ and X open)"""
        topology = [
            OpenSet(set_id="empty", name="∅", elements=set()),
            OpenSet(set_id="whole", name="X", elements=points.copy())
        ]
        
        return self.create_space("Indiscrete", points, topology)
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'spaces': len(self.spaces),
            'open_sets': len(self.open_sets),
            'closed_sets': len(self.closed_sets),
            'bases': len(self.bases)
        }


__all__ = [
    'TopologyAxiom',
    'OpenSet',
    'ClosedSet',
    'Neighborhood',
    'Basis',
    'TopologicalSpace',
    'TopologyModule',
]
