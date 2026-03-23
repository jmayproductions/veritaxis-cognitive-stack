"""
Fundamental Group
=================

Fundamental group and covering spaces.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
import uuid


@dataclass
class Loop:
    """
    Loop in topological space
    
    Continuous map γ: [0,1] → X with γ(0) = γ(1)
    """
    
    loop_id: str
    space: str
    basepoint: str
    
    # Path (simplified as list of points)
    path: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.loop_id:
            self.loop_id = f"loop_{uuid.uuid4().hex[:8]}"
    
    def is_closed(self) -> bool:
        """Check if loop is closed"""
        return (len(self.path) >= 2 and 
                self.path[0] == self.basepoint and
                self.path[-1] == self.basepoint)
    
    def inverse(self) -> 'Loop':
        """Inverse loop (reverse path)"""
        return Loop(
            loop_id=f"inv_{self.loop_id}",
            space=self.space,
            basepoint=self.basepoint,
            path=list(reversed(self.path))
        )


@dataclass
class LoopComposition:
    """
    Composition of loops
    
    Product γ₁ * γ₂
    """
    
    composition_id: str
    loop1: Loop
    loop2: Loop
    
    # Resulting loop
    composed_loop: Optional[Loop] = None
    
    def __post_init__(self):
        if not self.composition_id:
            self.composition_id = f"comp_{uuid.uuid4().hex[:8]}"
        
        # Verify basepoints match
        if self.loop1.basepoint != self.loop2.basepoint:
            raise ValueError("Basepoints must match for composition")
        
        self._compose()
    
    def _compose(self):
        """Compose loops"""
        # γ₁ * γ₂: first γ₁, then γ₂
        composed_path = self.loop1.path[:-1] + self.loop2.path
        
        self.composed_loop = Loop(
            loop_id=f"composed_{uuid.uuid4().hex[:8]}",
            space=self.loop1.space,
            basepoint=self.loop1.basepoint,
            path=composed_path
        )


@dataclass
class BasepointPreserving:
    """
    Basepoint-preserving map
    
    Map f: (X, x₀) → (Y, y₀) with f(x₀) = y₀
    """
    
    map_id: str
    domain: str
    codomain: str
    basepoint_x: str
    basepoint_y: str
    
    # Map function
    map_name: str
    
    def __post_init__(self):
        if not self.map_id:
            self.map_id = f"based_map_{uuid.uuid4().hex[:8]}"
    
    def induced_homomorphism(self) -> str:
        """Induced homomorphism on fundamental group"""
        # f₊: π₁(X, x₀) → π₁(Y, y₀)
        return f"{self.map_name}₊"


@dataclass
class FundamentalGroup:
    """
    Fundamental group π₁(X, x₀)
    
    Group of homotopy classes of loops
    """
    
    group_id: str
    space: str
    basepoint: str
    
    # Loops (representatives of homotopy classes)
    loops: Dict[str, Loop] = field(default_factory=dict)
    
    # Group operation (composition)
    compositions: List[LoopComposition] = field(default_factory=list)
    
    # Group properties
    is_abelian: bool = False
    is_trivial: bool = False
    
    def __post_init__(self):
        if not self.group_id:
            self.group_id = f"pi1_{uuid.uuid4().hex[:8]}"
    
    def add_loop(self, loop: Loop):
        """Add loop to fundamental group"""
        if loop.basepoint != self.basepoint:
            raise ValueError("Loop basepoint must match group basepoint")
        
        self.loops[loop.loop_id] = loop
    
    def compose_loops(self, loop1: Loop, loop2: Loop) -> Loop:
        """Compose two loops"""
        composition = LoopComposition(
            composition_id=f"comp_{len(self.compositions)}",
            loop1=loop1,
            loop2=loop2
        )
        
        self.compositions.append(composition)
        return composition.composed_loop
    
    def is_simply_connected(self) -> bool:
        """Check if space is simply connected"""
        # π₁(X, x₀) is trivial
        return self.is_trivial
    
    def order(self) -> int:
        """Order of fundamental group"""
        # Simplified: count loops
        return len(self.loops)


@dataclass
class FundamentalGroupoid:
    """
    Fundamental groupoid Π₁(X)
    
    Category with paths as morphisms
    """
    
    groupoid_id: str
    space: str
    
    # Objects (points)
    points: Set[str] = field(default_factory=set)
    
    # Morphisms (homotopy classes of paths)
    paths: Dict[tuple[str, str], List[str]] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.groupoid_id:
            self.groupoid_id = f"groupoid_{uuid.uuid4().hex[:8]}"
    
    def add_point(self, point: str):
        """Add object to groupoid"""
        self.points.add(point)
    
    def add_path(self, start: str, end: str, path: List[str]):
        """Add morphism to groupoid"""
        if (start, end) not in self.paths:
            self.paths[(start, end)] = []
        
        self.paths[(start, end)].append(str(path))
    
    def fundamental_group_at(self, basepoint: str) -> FundamentalGroup:
        """Get fundamental group at basepoint"""
        return FundamentalGroup(
            group_id=f"pi1_{basepoint}",
            space=self.space,
            basepoint=basepoint
        )


@dataclass
class VanKampenTheorem:
    """
    Van Kampen theorem
    
    Compute π₁(X) from π₁(U), π₁(V)
    """
    
    theorem_id: str
    space: str
    
    # Open cover
    subspace_u: str
    subspace_v: str
    intersection: str
    
    # Fundamental groups
    pi1_u: Optional[FundamentalGroup] = None
    pi1_v: Optional[FundamentalGroup] = None
    pi1_intersection: Optional[FundamentalGroup] = None
    pi1_x: Optional[FundamentalGroup] = None
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"van_kampen_{uuid.uuid4().hex[:8]}"
    
    def compute_fundamental_group(self) -> FundamentalGroup:
        """Compute π₁(X) using van Kampen"""
        # π₁(X) = π₁(U) *_{π₁(U∩V)} π₁(V)
        # Amalgamated free product
        
        if not all([self.pi1_u, self.pi1_v, self.pi1_intersection]):
            raise ValueError("Need fundamental groups of U, V, U∩V")
        
        # Simplified: create result
        self.pi1_x = FundamentalGroup(
            group_id=f"pi1_{self.space}",
            space=self.space,
            basepoint=self.pi1_u.basepoint
        )
        
        return self.pi1_x


__all__ = [
    'Loop',
    'LoopComposition',
    'BasepointPreserving',
    'FundamentalGroup',
    'FundamentalGroupoid',
    'VanKampenTheorem',
]
