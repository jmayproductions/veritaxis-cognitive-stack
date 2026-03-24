"""
Tangent Spaces
==============

Tangent vectors and tangent bundles.
"""

from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, field
import uuid

from .core import SmoothManifold


@dataclass
class TangentVector:
    """
    Tangent vector v ∈ T_pM
    
    Derivation on functions at p
    """
    
    vector_id: str
    point: str
    manifold: SmoothManifold
    
    # Components in local coordinates
    components: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.vector_id:
            self.vector_id = f"tangent_{uuid.uuid4().hex[:8]}"
    
    def apply_to_function(self, function: str) -> float:
        """Apply vector as derivation v(f)"""
        # Directional derivative
        return 0.0  # Simplified
    
    def add(self, other: 'TangentVector') -> 'TangentVector':
        """Add tangent vectors v + w"""
        if self.point != other.point:
            raise ValueError("Vectors must be at same point")
        
        new_components = {
            coord: self.components.get(coord, 0) + other.components.get(coord, 0)
            for coord in set(self.components) | set(other.components)
        }
        
        return TangentVector(
            vector_id=f"sum_{uuid.uuid4().hex[:8]}",
            point=self.point,
            manifold=self.manifold,
            components=new_components
        )
    
    def scale(self, scalar: float) -> 'TangentVector':
        """Scale tangent vector c·v"""
        new_components = {
            coord: scalar * val
            for coord, val in self.components.items()
        }
        
        return TangentVector(
            vector_id=f"scaled_{uuid.uuid4().hex[:8]}",
            point=self.point,
            manifold=self.manifold,
            components=new_components
        )


@dataclass
class TangentSpace:
    """
    Tangent space T_pM
    
    Vector space of tangent vectors at p
    """
    
    space_id: str
    point: str
    manifold: SmoothManifold
    
    # Basis vectors
    basis: List[TangentVector] = field(default_factory=list)
    
    # Vectors in space
    vectors: Dict[str, TangentVector] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.space_id:
            self.space_id = f"T{self.point}_{uuid.uuid4().hex[:8]}"
    
    def add_vector(self, vector: TangentVector):
        """Add vector to tangent space"""
        if vector.point != self.point:
            raise ValueError("Vector must be at correct point")
        
        self.vectors[vector.vector_id] = vector
    
    def dimension(self) -> int:
        """Dimension of tangent space"""
        return self.manifold.dimension


@dataclass
class Cotangent:
    """
    Cotangent vector (covector) ω ∈ T*_pM
    
    Linear functional on T_pM
    """
    
    covector_id: str
    point: str
    manifold: SmoothManifold
    
    # Components in dual basis
    components: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.covector_id:
            self.covector_id = f"cotangent_{uuid.uuid4().hex[:8]}"
    
    def apply_to_vector(self, vector: TangentVector) -> float:
        """Apply covector to vector ⟨ω, v⟩"""
        # Pairing between T*M and TM
        result = 0.0
        for coord, val in self.components.items():
            result += val * vector.components.get(coord, 0.0)
        return result


@dataclass
class CotangentSpace:
    """
    Cotangent space T*_pM
    
    Dual space to tangent space
    """
    
    space_id: str
    point: str
    manifold: SmoothManifold
    
    # Covectors
    covectors: Dict[str, Cotangent] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.space_id:
            self.space_id = f"T*{self.point}_{uuid.uuid4().hex[:8]}"
    
    def add_covector(self, covector: Cotangent):
        """Add covector to cotangent space"""
        self.covectors[covector.covector_id] = covector


@dataclass
class TangentBundle:
    """
    Tangent bundle TM
    
    Union of all tangent spaces ⋃_p T_pM
    """
    
    bundle_id: str
    manifold: SmoothManifold
    
    # Tangent spaces at each point
    tangent_spaces: Dict[str, TangentSpace] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.bundle_id:
            self.bundle_id = f"TM_{uuid.uuid4().hex[:8]}"
    
    def get_tangent_space(self, point: str) -> TangentSpace:
        """Get tangent space at point"""
        if point not in self.tangent_spaces:
            self.tangent_spaces[point] = TangentSpace(
                space_id=f"T{point}",
                point=point,
                manifold=self.manifold
            )
        
        return self.tangent_spaces[point]
    
    def add_vector(self, point: str, vector: TangentVector):
        """Add vector to bundle"""
        tangent_space = self.get_tangent_space(point)
        tangent_space.add_vector(vector)
    
    def dimension(self) -> int:
        """Dimension of tangent bundle"""
        return 2 * self.manifold.dimension


@dataclass
class VectorField:
    """
    Vector field X on M
    
    Smooth assignment of tangent vectors
    """
    
    field_id: str
    name: str
    manifold: SmoothManifold
    
    # Vector at each point
    vectors: Dict[str, TangentVector] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.field_id:
            self.field_id = f"field_{uuid.uuid4().hex[:8]}"
    
    def at_point(self, point: str) -> Optional[TangentVector]:
        """Get vector field at point X(p)"""
        return self.vectors.get(point)
    
    def set_at_point(self, point: str, vector: TangentVector):
        """Set vector field at point"""
        if vector.point != point:
            raise ValueError("Vector must be at specified point")
        
        self.vectors[point] = vector
    
    def lie_bracket(self, other: 'VectorField') -> 'VectorField':
        """Lie bracket [X, Y]"""
        bracket = VectorField(
            field_id=f"bracket_{uuid.uuid4().hex[:8]}",
            name=f"[{self.name}, {other.name}]",
            manifold=self.manifold
        )
        
        # Compute [X, Y] = XY - YX
        # Simplified
        
        return bracket
    
    def flow(self, t: float, point: str) -> str:
        """Flow φ_t(p) along vector field"""
        # Integral curve
        return f"φ_{t}({point})"


__all__ = [
    'TangentVector',
    'TangentSpace',
    'Cotangent',
    'CotangentSpace',
    'TangentBundle',
    'VectorField',
]
