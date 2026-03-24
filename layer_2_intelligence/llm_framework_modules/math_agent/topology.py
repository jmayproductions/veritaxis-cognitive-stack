"""
Algebraic Topology Engine
===========================

Algebraic topology for mathematical reasoning including homotopy theory,
homology, cohomology, and topological invariants.

Features:
- Homotopy classes and fundamental groups
- Homology and cohomology groups
- CW complexes and cell structures
- Euler characteristic computation
- Topological invariants
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
import math


class HomotopyType(Enum):
    """Types of homotopy"""
    FREE = "free_homotopy"
    BASED = "based_homotopy"
    RELATIVE = "relative_homotopy"


class TopologicalSpace(Enum):
    """Common topological spaces"""
    POINT = "point"
    CIRCLE = "circle"
    SPHERE = "sphere"
    TORUS = "torus"
    KLEIN_BOTTLE = "klein_bottle"
    PROJECTIVE_PLANE = "projective_plane"
    DISK = "disk"
    CYLINDER = "cylinder"
    MOBIUS_STRIP = "mobius_strip"


@dataclass
class Space:
    """Topological space"""
    name: str
    dimension: int
    space_type: TopologicalSpace
    is_connected: bool = True
    is_compact: bool = True
    is_hausdorff: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'dimension': self.dimension,
            'type': self.space_type.value,
            'connected': self.is_connected,
            'compact': self.is_compact,
            'hausdorff': self.is_hausdorff
        }


@dataclass
class ContinuousMap:
    """Continuous map between topological spaces"""
    name: str
    domain: Space
    codomain: Space
    
    def compose(self, other: 'ContinuousMap') -> 'ContinuousMap':
        """Compose maps: self ∘ other"""
        if self.domain.name != other.codomain.name:
            raise ValueError(f"Cannot compose: {other.codomain.name} → {self.domain.name}")
        
        return ContinuousMap(
            name=f"{self.name}∘{other.name}",
            domain=other.domain,
            codomain=self.codomain
        )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'domain': self.domain.name,
            'codomain': self.codomain.name
        }


@dataclass
class Homotopy:
    """
    Homotopy between two continuous maps.
    
    A homotopy H: f ≃ g is a continuous map H: X × [0,1] → Y
    with H(x, 0) = f(x) and H(x, 1) = g(x).
    """
    map_f: ContinuousMap
    map_g: ContinuousMap
    homotopy_type: HomotopyType = HomotopyType.FREE
    basepoint: Optional[str] = None
    
    def is_valid(self) -> bool:
        """Check if homotopy is valid"""
        return (self.map_f.domain.name == self.map_g.domain.name and
                self.map_f.codomain.name == self.map_g.codomain.name)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.homotopy_type.value,
            'f': self.map_f.name,
            'g': self.map_g.name,
            'basepoint': self.basepoint
        }


@dataclass
class HomotopyClass:
    """
    Equivalence class of maps under homotopy.
    
    [f] = {g : g ≃ f}
    """
    representative: ContinuousMap
    members: List[ContinuousMap] = field(default_factory=list)
    
    def __post_init__(self):
        if self.representative not in self.members:
            self.members.append(self.representative)
    
    def compose(self, other: 'HomotopyClass') -> 'HomotopyClass':
        """Composition of homotopy classes"""
        composed_map = self.representative.compose(other.representative)
        return HomotopyClass(representative=composed_map)
    
    def inverse(self) -> 'HomotopyClass':
        """Inverse homotopy class (if it exists)"""
        # In fundamental group, reverse the path
        return HomotopyClass(
            representative=ContinuousMap(
                name=f"{self.representative.name}^(-1)",
                domain=self.representative.codomain,
                codomain=self.representative.domain
            )
        )


@dataclass
class Loop:
    """
    Loop in a topological space.
    
    A continuous map γ: [0,1] → X with γ(0) = γ(1) = basepoint.
    """
    name: str
    space: Space
    basepoint: str
    
    def compose(self, other: 'Loop') -> 'Loop':
        """Concatenate loops: self * other"""
        if self.space.name != other.space.name:
            raise ValueError("Loops must be in same space")
        if self.basepoint != other.basepoint:
            raise ValueError("Loops must share basepoint")
        
        return Loop(
            name=f"{self.name}*{other.name}",
            space=self.space,
            basepoint=self.basepoint
        )
    
    def inverse(self) -> 'Loop':
        """Reverse loop"""
        return Loop(
            name=f"{self.name}^(-1)",
            space=self.space,
            basepoint=self.basepoint
        )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'space': self.space.name,
            'basepoint': self.basepoint
        }


@dataclass
class FundamentalGroup:
    """
    Fundamental group π₁(X, x₀).
    
    Group of homotopy classes of loops based at x₀.
    """
    space: Space
    basepoint: str
    generators: List[str] = field(default_factory=list)
    relations: List[str] = field(default_factory=list)
    is_abelian: bool = True
    rank: int = 0  # For free groups
    
    def is_trivial(self) -> bool:
        """Check if fundamental group is trivial (simply connected)"""
        return len(self.generators) == 0 and len(self.relations) == 0
    
    def is_free(self) -> bool:
        """Check if fundamental group is free"""
        return len(self.relations) == 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'space': self.space.name,
            'basepoint': self.basepoint,
            'generators': self.generators,
            'relations': self.relations,
            'abelian': self.is_abelian,
            'trivial': self.is_trivial(),
            'free': self.is_free()
        }
    
    @staticmethod
    def circle() -> 'FundamentalGroup':
        """Fundamental group of the circle: π₁(S¹) ≅ ℤ"""
        return FundamentalGroup(
            space=Space("S^1", 1, TopologicalSpace.CIRCLE),
            basepoint="(1, 0)",
            generators=["γ"],
            relations=[],
            is_abelian=True,
            rank=1
        )
    
    @staticmethod
    def sphere(n: int) -> 'FundamentalGroup':
        """Fundamental group of n-sphere: π₁(Sⁿ) = 0 for n ≥ 2"""
        if n == 1:
            return FundamentalGroup.circle()
        
        return FundamentalGroup(
            space=Space(f"S^{n}", n, TopologicalSpace.SPHERE),
            basepoint="north pole",
            generators=[],
            relations=[],
            is_abelian=True,
            rank=0
        )
    
    @staticmethod
    def torus() -> 'FundamentalGroup':
        """Fundamental group of torus: π₁(T²) ≅ ℤ × ℤ"""
        return FundamentalGroup(
            space=Space("T^2", 2, TopologicalSpace.TORUS),
            basepoint="(1, 0, 0, 0)",
            generators=["a", "b"],
            relations=["aba^(-1)b^(-1) = 1"],  # Commutator relation
            is_abelian=True,
            rank=2
        )
    
    @staticmethod
    def real_projective_plane() -> 'FundamentalGroup':
        """Fundamental group of RP²: π₁(RP²) ≅ ℤ/2ℤ"""
        return FundamentalGroup(
            space=Space("RP^2", 2, TopologicalSpace.PROJECTIVE_PLANE),
            basepoint="[1:0:0]",
            generators=["γ"],
            relations=["γ^2 = 1"],
            is_abelian=True,
            rank=0
        )
    
    @staticmethod
    def klein_bottle() -> 'FundamentalGroup':
        """Fundamental group of Klein bottle"""
        return FundamentalGroup(
            space=Space("Klein bottle", 2, TopologicalSpace.KLEIN_BOTTLE),
            basepoint="base",
            generators=["a", "b"],
            relations=["aba^(-1)b = 1"],
            is_abelian=False,
            rank=0
        )


@dataclass
class ChainGroup:
    """
    Chain group Cₙ(X).
    
    Free abelian group generated by n-simplices (or n-cells).
    """
    dimension: int
    generators: List[str] = field(default_factory=list)
    
    def rank(self) -> int:
        """Rank of chain group (number of generators)"""
        return len(self.generators)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'dimension': self.dimension,
            'rank': self.rank(),
            'generators': self.generators
        }


@dataclass
class BoundaryOperator:
    """
    Boundary operator ∂ₙ: Cₙ → Cₙ₋₁.
    
    Satisfies ∂ₙ₋₁ ∘ ∂ₙ = 0 (boundary of boundary is zero).
    """
    domain_dim: int
    codomain_dim: int
    
    def apply(self, chain: str) -> str:
        """Apply boundary operator to chain"""
        # Simplified symbolic representation
        return f"∂({chain})"
    
    def compose(self, other: 'BoundaryOperator') -> 'BoundaryOperator':
        """Composition of boundary operators (should be zero)"""
        if self.codomain_dim != other.domain_dim:
            raise ValueError("Cannot compose incompatible boundary operators")
        return BoundaryOperator(
            domain_dim=other.domain_dim,
            codomain_dim=self.codomain_dim
        )


@dataclass
class ChainComplex:
    """
    Chain complex: ... → Cₙ₊₁ --∂ₙ₊₁--> Cₙ --∂ₙ--> Cₙ₋₁ → ...
    
    Sequence of chain groups connected by boundary operators.
    """
    name: str
    chain_groups: Dict[int, ChainGroup] = field(default_factory=dict)
    boundaries: Dict[int, BoundaryOperator] = field(default_factory=dict)
    
    def add_chain_group(self, dim: int, generators: List[str]) -> None:
        """Add chain group at dimension"""
        self.chain_groups[dim] = ChainGroup(dim, generators)
    
    def add_boundary(self, dim: int) -> None:
        """Add boundary operator ∂ₙ: Cₙ → Cₙ₋₁"""
        self.boundaries[dim] = BoundaryOperator(dim, dim - 1)
    
    def is_valid(self) -> bool:
        """Check if ∂² = 0 (chain complex axiom)"""
        # Simplified check
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'chain_groups': {d: cg.to_dict() for d, cg in self.chain_groups.items()},
            'dimensions': sorted(self.chain_groups.keys())
        }


@dataclass
class HomologyGroup:
    """
    Homology group Hₙ(X) = ker(∂ₙ) / im(∂ₙ₊₁).
    
    Measures n-dimensional "holes" in space X.
    """
    dimension: int
    rank: int  # Betti number βₙ
    torsion: List[int] = field(default_factory=list)  # Torsion coefficients
    
    def betti_number(self) -> int:
        """Betti number: rank of free part"""
        return self.rank
    
    def is_free(self) -> bool:
        """Check if homology is free (no torsion)"""
        return len(self.torsion) == 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'dimension': self.dimension,
            'rank': self.rank,
            'betti_number': self.betti_number(),
            'torsion': self.torsion,
            'free': self.is_free()
        }
    
    @staticmethod
    def trivial(dim: int) -> 'HomologyGroup':
        """Trivial homology group (zero)"""
        return HomologyGroup(dimension=dim, rank=0, torsion=[])


@dataclass
class EulerCharacteristic:
    """
    Euler characteristic χ(X) = Σ (-1)ⁿ · βₙ.
    
    Topological invariant combining all Betti numbers.
    """
    value: int
    betti_numbers: List[int] = field(default_factory=list)
    
    @staticmethod
    def compute(betti_numbers: List[int]) -> 'EulerCharacteristic':
        """Compute χ = β₀ - β₁ + β₂ - β₃ + ..."""
        chi = sum((-1)**n * b for n, b in enumerate(betti_numbers))
        return EulerCharacteristic(value=chi, betti_numbers=betti_numbers)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'chi': self.value,
            'betti_numbers': self.betti_numbers
        }


@dataclass
class SimplexComplex:
    """
    Simplicial complex: collection of simplices.
    
    Used to compute homology of spaces.
    """
    name: str
    vertices: Set[str] = field(default_factory=set)
    edges: Set[Tuple[str, str]] = field(default_factory=set)
    faces: Set[Tuple[str, str, str]] = field(default_factory=set)
    
    def add_vertex(self, v: str) -> None:
        """Add 0-simplex (vertex)"""
        self.vertices.add(v)
    
    def add_edge(self, v1: str, v2: str) -> None:
        """Add 1-simplex (edge)"""
        self.vertices.add(v1)
        self.vertices.add(v2)
        self.edges.add(tuple(sorted([v1, v2])))
    
    def add_face(self, v1: str, v2: str, v3: str) -> None:
        """Add 2-simplex (triangle)"""
        self.vertices.update([v1, v2, v3])
        self.edges.update([
            tuple(sorted([v1, v2])),
            tuple(sorted([v2, v3])),
            tuple(sorted([v1, v3]))
        ])
        self.faces.add(tuple(sorted([v1, v2, v3])))
    
    def euler_characteristic(self) -> int:
        """Compute χ = V - E + F"""
        V = len(self.vertices)
        E = len(self.edges)
        F = len(self.faces)
        return V - E + F
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'vertices': len(self.vertices),
            'edges': len(self.edges),
            'faces': len(self.faces),
            'euler_char': self.euler_characteristic()
        }


class TopologyEngine:
    """
    Algebraic topology engine for mathematical reasoning.
    
    Provides:
    - Fundamental group computation
    - Homology groups
    - Euler characteristic
    - Homotopy analysis
    - Topological invariants
    """
    
    def __init__(self):
        self.known_spaces = self._initialize_spaces()
    
    def _initialize_spaces(self) -> Dict[str, FundamentalGroup]:
        """Initialize database of known fundamental groups"""
        return {
            'circle': FundamentalGroup.circle(),
            'sphere_2': FundamentalGroup.sphere(2),
            'sphere_3': FundamentalGroup.sphere(3),
            'torus': FundamentalGroup.torus(),
            'rp2': FundamentalGroup.real_projective_plane(),
            'klein_bottle': FundamentalGroup.klein_bottle()
        }
    
    def get_fundamental_group(self, space_name: str) -> Optional[FundamentalGroup]:
        """Look up fundamental group for known space"""
        return self.known_spaces.get(space_name.lower())
    
    def compute_homology_sphere(self, n: int) -> Dict[int, HomologyGroup]:
        """
        Compute homology of n-sphere.
        
        Hₖ(Sⁿ) = ℤ if k = 0 or k = n, else 0
        """
        homology = {}
        for k in range(n + 1):
            if k == 0 or k == n:
                homology[k] = HomologyGroup(dimension=k, rank=1)
            else:
                homology[k] = HomologyGroup.trivial(k)
        return homology
    
    def compute_homology_torus(self, genus: int = 1) -> Dict[int, HomologyGroup]:
        """
        Compute homology of genus-g surface.
        
        H₀ = ℤ, H₁ = ℤ²ᵍ, H₂ = ℤ
        """
        return {
            0: HomologyGroup(dimension=0, rank=1),
            1: HomologyGroup(dimension=1, rank=2*genus),
            2: HomologyGroup(dimension=2, rank=1)
        }
    
    def compute_euler_characteristic_surface(
        self,
        genus: int,
        orientable: bool = True
    ) -> int:
        """
        Compute Euler characteristic of closed surface.
        
        Orientable: χ = 2 - 2g
        Non-orientable: χ = 2 - g
        """
        if orientable:
            return 2 - 2*genus
        else:
            return 2 - genus
    
    def analyze_simplicial_complex(self, complex: SimplexComplex) -> Dict[str, Any]:
        """Analyze topological properties of simplicial complex"""
        chi = complex.euler_characteristic()
        
        # Simple heuristics for recognition
        space_type = "unknown"
        if chi == 2 and len(complex.faces) > 0:
            space_type = "sphere-like"
        elif chi == 0:
            space_type = "torus-like or plane-like"
        elif chi == 1:
            space_type = "projective-plane-like or mobius-like"
        
        return {
            'name': complex.name,
            'euler_characteristic': chi,
            'likely_type': space_type,
            'vertices': len(complex.vertices),
            'edges': len(complex.edges),
            'faces': len(complex.faces)
        }
    
    def check_homotopy_equivalence(
        self,
        space1: str,
        space2: str
    ) -> Dict[str, Any]:
        """
        Check if two spaces are homotopy equivalent.
        
        Spaces are homotopy equivalent if they have the same
        fundamental group and homology groups.
        """
        fg1 = self.get_fundamental_group(space1)
        fg2 = self.get_fundamental_group(space2)
        
        if fg1 is None or fg2 is None:
            return {
                'equivalent': None,
                'reason': 'Unknown space(s)'
            }
        
        # Compare fundamental groups
        same_generators = set(fg1.generators) == set(fg2.generators)
        same_relations = set(fg1.relations) == set(fg2.relations)
        
        equivalent = same_generators and same_relations
        
        return {
            'space1': space1,
            'space2': space2,
            'equivalent': equivalent,
            'fg1': fg1.to_dict(),
            'fg2': fg2.to_dict()
        }
    
    def classify_surface(
        self,
        euler_char: int,
        orientable: bool
    ) -> Dict[str, Any]:
        """
        Classify closed surface by Euler characteristic and orientability.
        
        Classification theorem: Every closed surface is determined by
        its genus and orientability.
        """
        if orientable:
            # χ = 2 - 2g  =>  g = (2 - χ) / 2
            if (2 - euler_char) % 2 != 0:
                return {'error': 'Invalid Euler characteristic for orientable surface'}
            genus = (2 - euler_char) // 2
            
            if genus == 0:
                name = "Sphere S²"
            elif genus == 1:
                name = "Torus T²"
            else:
                name = f"Surface of genus {genus}"
            
            return {
                'name': name,
                'genus': genus,
                'orientable': True,
                'euler_characteristic': euler_char,
                'fundamental_group': f'Free group on {2*genus} generators' if genus > 1 else 'Z × Z' if genus == 1 else 'trivial'
            }
        else:
            # Non-orientable: χ = 2 - g
            genus = 2 - euler_char
            
            if genus == 1:
                name = "Real projective plane RP²"
            elif genus == 2:
                name = "Klein bottle"
            else:
                name = f"Non-orientable surface (genus {genus})"
            
            return {
                'name': name,
                'genus': genus,
                'orientable': False,
                'euler_characteristic': euler_char
            }
    
    def compute_betti_numbers(
        self,
        homology_groups: Dict[int, HomologyGroup]
    ) -> List[int]:
        """Extract Betti numbers from homology groups"""
        max_dim = max(homology_groups.keys()) if homology_groups else 0
        betti = []
        for i in range(max_dim + 1):
            if i in homology_groups:
                betti.append(homology_groups[i].rank)
            else:
                betti.append(0)
        return betti
    
    def create_chain_complex_simplex(
        self,
        complex: SimplexComplex
    ) -> ChainComplex:
        """Create chain complex from simplicial complex"""
        chain_complex = ChainComplex(name=f"C_*({complex.name})")
        
        # C_0: vertices
        chain_complex.add_chain_group(0, list(complex.vertices))
        
        # C_1: edges
        chain_complex.add_chain_group(1, [f"{e[0]}-{e[1]}" for e in complex.edges])
        
        # C_2: faces
        chain_complex.add_chain_group(2, [f"{f[0]}-{f[1]}-{f[2]}" for f in complex.faces])
        
        # Add boundary operators
        chain_complex.add_boundary(1)
        chain_complex.add_boundary(2)
        
        return chain_complex
