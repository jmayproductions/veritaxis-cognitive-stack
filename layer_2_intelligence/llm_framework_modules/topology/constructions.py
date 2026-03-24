"""
Topological Constructions
==========================

Product, subspace, quotient and other constructions.
"""

from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, field
import uuid

from .core import TopologicalSpace, OpenSet


@dataclass
class ProductTopology:
    """
    Product topology X × Y
    
    Topology on cartesian product
    """
    
    product_id: str
    space_x: TopologicalSpace
    space_y: TopologicalSpace
    
    # Product space
    product_space: Optional[TopologicalSpace] = None
    
    def __post_init__(self):
        if not self.product_id:
            self.product_id = f"product_{uuid.uuid4().hex[:8]}"
        
        self._construct_product()
    
    def _construct_product(self):
        """Construct product space"""
        # Points: X × Y
        product_points = {
            f"({x}, {y})"
            for x in self.space_x.points
            for y in self.space_y.points
        }
        
        # Basis: U × V for U open in X, V open in Y
        product_opens = []
        for u in self.space_x.topology:
            for v in self.space_y.topology:
                product_set = {
                    f"({x}, {y})"
                    for x in u.elements
                    for y in v.elements
                }
                product_opens.append(OpenSet(
                    set_id=f"prod_{u.set_id}_{v.set_id}",
                    name=f"{u.name} × {v.name}",
                    elements=product_set
                ))
        
        self.product_space = TopologicalSpace(
            space_id=f"prod_{self.space_x.space_id}_{self.space_y.space_id}",
            name=f"{self.space_x.name} × {self.space_y.name}",
            points=product_points,
            topology=product_opens
        )
    
    def project_x(self, point: str) -> str:
        """Project to X"""
        # Extract x from (x, y)
        # Simplified
        return point.split(',')[0].strip('(')
    
    def project_y(self, point: str) -> str:
        """Project to Y"""
        # Extract y from (x, y)
        # Simplified
        return point.split(',')[1].strip(')')


@dataclass
class SubspaceTopology:
    """
    Subspace topology
    
    Induced topology on subset
    """
    
    subspace_id: str
    parent_space: TopologicalSpace
    subset: Set[str]
    
    # Subspace
    subspace: Optional[TopologicalSpace] = None
    
    def __post_init__(self):
        if not self.subspace_id:
            self.subspace_id = f"subspace_{uuid.uuid4().hex[:8]}"
        
        # Verify subset
        if not self.subset <= self.parent_space.points:
            raise ValueError("Not a subset of parent space")
        
        self._construct_subspace()
    
    def _construct_subspace(self):
        """Construct subspace"""
        # Topology: {U ∩ A : U open in X}
        subspace_opens = []
        for open_set in self.parent_space.topology:
            restricted = open_set.elements & self.subset
            subspace_opens.append(OpenSet(
                set_id=f"sub_{open_set.set_id}",
                name=f"{open_set.name} ∩ A",
                elements=restricted
            ))
        
        self.subspace = TopologicalSpace(
            space_id=f"sub_{self.parent_space.space_id}",
            name=f"Subspace of {self.parent_space.name}",
            points=self.subset.copy(),
            topology=subspace_opens
        )


@dataclass
class QuotientTopology:
    """
    Quotient topology X/~
    
    Topology on quotient by equivalence relation
    """
    
    quotient_id: str
    space: TopologicalSpace
    
    # Equivalence relation
    equivalence_classes: List[Set[str]] = field(default_factory=list)
    
    # Quotient space
    quotient_space: Optional[TopologicalSpace] = None
    
    def __post_init__(self):
        if not self.quotient_id:
            self.quotient_id = f"quotient_{uuid.uuid4().hex[:8]}"
    
    def add_equivalence_class(self, eq_class: Set[str]):
        """Add equivalence class"""
        self.equivalence_classes.append(eq_class)
    
    def construct_quotient(self):
        """Construct quotient space"""
        # Points: equivalence classes [x]
        quotient_points = {
            f"[{i}]" for i in range(len(self.equivalence_classes))
        }
        
        # Topology: U open ⟺ π⁻¹(U) open in X
        # Simplified construction
        quotient_opens = [
            OpenSet(
                set_id=f"quot_{i}",
                name=f"U{i}",
                elements={f"[{i}]"}
            )
            for i in range(len(self.equivalence_classes))
        ]
        
        self.quotient_space = TopologicalSpace(
            space_id=f"quot_{self.space.space_id}",
            name=f"{self.space.name}/~",
            points=quotient_points,
            topology=quotient_opens
        )


@dataclass
class DisjointUnion:
    """
    Disjoint union ⨆ Xᵢ
    
    Coproduct in category of topological spaces
    """
    
    union_id: str
    spaces: List[TopologicalSpace] = field(default_factory=list)
    
    # Disjoint union space
    union_space: Optional[TopologicalSpace] = None
    
    def __post_init__(self):
        if not self.union_id:
            self.union_id = f"disjoint_{uuid.uuid4().hex[:8]}"
    
    def add_space(self, space: TopologicalSpace):
        """Add space to disjoint union"""
        self.spaces.append(space)
    
    def construct_union(self):
        """Construct disjoint union"""
        # Points: tagged union
        union_points = {
            f"{i}:{p}"
            for i, space in enumerate(self.spaces)
            for p in space.points
        }
        
        # Topology: U open ⟺ U ∩ Xᵢ open in Xᵢ for all i
        union_opens = []
        for i, space in enumerate(self.spaces):
            for open_set in space.topology:
                tagged_set = {
                    f"{i}:{p}" for p in open_set.elements
                }
                union_opens.append(OpenSet(
                    set_id=f"union_{i}_{open_set.set_id}",
                    name=f"{open_set.name}_{i}",
                    elements=tagged_set
                ))
        
        self.union_space = TopologicalSpace(
            space_id=f"union_{self.union_id}",
            name="Disjoint Union",
            points=union_points,
            topology=union_opens
        )


@dataclass
class Wedge:
    """
    Wedge sum ⋁ Xᵢ
    
    Disjoint union with identified basepoints
    """
    
    wedge_id: str
    spaces: List[TopologicalSpace] = field(default_factory=list)
    basepoints: Dict[str, str] = field(default_factory=dict)  # space_id -> basepoint
    
    # Wedge space
    wedge_space: Optional[TopologicalSpace] = None
    
    def __post_init__(self):
        if not self.wedge_id:
            self.wedge_id = f"wedge_{uuid.uuid4().hex[:8]}"
    
    def add_space(self, space: TopologicalSpace, basepoint: str):
        """Add pointed space"""
        self.spaces.append(space)
        self.basepoints[space.space_id] = basepoint
    
    def construct_wedge(self):
        """Construct wedge sum"""
        # Quotient of disjoint union identifying basepoints
        # Simplified construction
        
        wedge_points = {'*'}  # Common basepoint
        for space in self.spaces:
            basepoint = self.basepoints.get(space.space_id, '')
            for p in space.points:
                if p != basepoint:
                    wedge_points.add(f"{space.space_id}:{p}")
        
        self.wedge_space = TopologicalSpace(
            space_id=f"wedge_{self.wedge_id}",
            name="Wedge Sum",
            points=wedge_points
        )


@dataclass
class Cone:
    """
    Cone CX
    
    X × [0,1] with X × {1} collapsed to point
    """
    
    cone_id: str
    base_space: TopologicalSpace
    
    # Cone space
    cone_space: Optional[TopologicalSpace] = None
    
    def __post_init__(self):
        if not self.cone_id:
            self.cone_id = f"cone_{uuid.uuid4().hex[:8]}"
        
        self._construct_cone()
    
    def _construct_cone(self):
        """Construct cone"""
        # Points: X × [0,1) ⨿ {apex}
        cone_points = {'apex'}
        for p in self.base_space.points:
            # Simplified: just add points from base
            cone_points.add(f"{p}:0")
        
        self.cone_space = TopologicalSpace(
            space_id=f"cone_{self.base_space.space_id}",
            name=f"Cone({self.base_space.name})",
            points=cone_points
        )


__all__ = [
    'ProductTopology',
    'SubspaceTopology',
    'QuotientTopology',
    'DisjointUnion',
    'Wedge',
    'Cone',
]
