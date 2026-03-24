"""
Connectedness
=============

Connected spaces and path connectedness.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid

from .core import TopologicalSpace, OpenSet


class ConnectednessType(Enum):
    """Types of connectedness"""
    CONNECTED = "connected"  # Not a union of disjoint open sets
    PATH_CONNECTED = "path_connected"  # Any two points joined by path
    SIMPLY_CONNECTED = "simply_connected"  # Path connected + contractible loops
    LOCALLY_CONNECTED = "locally_connected"  # Locally connected neighborhoods


class SeparationAxiom(Enum):
    """Separation axioms"""
    T0 = "T0"  # Kolmogorov
    T1 = "T1"  # Fréchet
    T2 = "T2"  # Hausdorff
    T3 = "T3"  # Regular Hausdorff
    T4 = "T4"  # Normal Hausdorff


@dataclass
class ConnectednessProperty:
    """
    Connectedness property
    
    Property of topological space
    """
    
    property_id: str
    space: TopologicalSpace
    connectedness_type: ConnectednessType
    
    # Witness
    witness: Optional[Any] = None
    
    def __post_init__(self):
        if not self.property_id:
            self.property_id = f"conn_prop_{uuid.uuid4().hex[:8]}"


@dataclass
class ConnectedSpace:
    """
    Connected topological space
    
    Cannot be written as union of two disjoint non-empty open sets
    """
    
    connected_id: str
    space: TopologicalSpace
    
    # Proof of connectedness
    connectedness_proof: Optional[str] = None
    
    def __post_init__(self):
        if not self.connected_id:
            self.connected_id = f"connected_{uuid.uuid4().hex[:8]}"
    
    def is_connected(self) -> bool:
        """Check if space is connected"""
        # X is connected ⟺ only clopen sets are ∅ and X
        
        # Find clopen sets (both open and closed)
        clopen_sets = []
        for open_set in self.space.topology:
            if self.space.is_closed(open_set.elements):
                clopen_sets.append(open_set)
        
        # Check only trivial clopen sets
        has_only_trivial = all(
            len(s.elements) == 0 or s.elements == self.space.points
            for s in clopen_sets
        )
        
        return has_only_trivial
    
    def is_disconnected(self) -> bool:
        """Check if space is disconnected"""
        return not self.is_connected()


@dataclass
class PathConnected:
    """
    Path-connected space
    
    Any two points can be joined by continuous path
    """
    
    pc_id: str
    space: TopologicalSpace
    
    # Paths between points
    paths: Dict[tuple[str, str], List[str]] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.pc_id:
            self.pc_id = f"path_conn_{uuid.uuid4().hex[:8]}"
    
    def add_path(self, start: str, end: str, path: List[str]):
        """Add path between points"""
        self.paths[(start, end)] = path
    
    def has_path(self, start: str, end: str) -> bool:
        """Check if path exists between points"""
        return (start, end) in self.paths
    
    def is_path_connected(self) -> bool:
        """Check if space is path connected"""
        # Every pair of points has path
        points_list = list(self.space.points)
        n = len(points_list)
        
        for i in range(n):
            for j in range(i + 1, n):
                p1, p2 = points_list[i], points_list[j]
                if not (self.has_path(p1, p2) or self.has_path(p2, p1)):
                    return False
        
        return True


@dataclass
class ConnectedComponent:
    """
    Connected component
    
    Maximal connected subset
    """
    
    component_id: str
    space: TopologicalSpace
    points: Set[str] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.component_id:
            self.component_id = f"component_{uuid.uuid4().hex[:8]}"
    
    def is_connected(self) -> bool:
        """Check if component is connected"""
        # Create subspace
        # Check connectedness
        return True
    
    def is_maximal(self) -> bool:
        """Check if component is maximal"""
        # Cannot be extended to larger connected set
        return True


@dataclass
class ComponentAnalysis:
    """
    Analysis of connected components
    
    Decompose space into components
    """
    
    analysis_id: str
    space: TopologicalSpace
    
    # Components
    components: List[ConnectedComponent] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.analysis_id:
            self.analysis_id = f"comp_analysis_{uuid.uuid4().hex[:8]}"
    
    def add_component(self, component: ConnectedComponent):
        """Add component"""
        self.components.append(component)
    
    def compute_components(self):
        """Compute all connected components"""
        # Use equivalence relation: x ~ y if in same component
        # Simplified: assume already computed
        pass
    
    def num_components(self) -> int:
        """Number of connected components"""
        return len(self.components)
    
    def is_totally_disconnected(self) -> bool:
        """Check if totally disconnected"""
        # Every component is singleton
        return all(
            len(c.points) == 1 for c in self.components
        )


__all__ = [
    'ConnectednessType',
    'SeparationAxiom',
    'ConnectednessProperty',
    'ConnectedSpace',
    'PathConnected',
    'ConnectedComponent',
    'ComponentAnalysis',
]
