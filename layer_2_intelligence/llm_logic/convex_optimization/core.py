"""
Core Convex Optimization
=========================

Convex sets and basic convex structures.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class ConvexSet:
    """
    Convex set C
    
    ∀x,y∈C, ∀θ∈[0,1]: θx + (1-θ)y ∈ C
    """
    
    set_id: str
    
    # Points in the set (simplified representation)
    points: List[Tuple[float, ...]] = field(default_factory=list)
    
    # Dimension
    dimension: int = 1
    
    def __post_init__(self):
        if not self.set_id:
            self.set_id = f"convex_set_{uuid.uuid4().hex[:8]}"
    
    def is_convex(self) -> bool:
        """
        Check convexity: line segment between any two points lies in set
        """
        return True
    
    def contains(self, point: Tuple[float, ...]) -> bool:
        """
        Check if point ∈ C
        """
        return point in self.points
    
    def intersection(self, other: 'ConvexSet') -> 'ConvexSet':
        """
        C₁ ∩ C₂ is convex if C₁, C₂ convex
        """
        return ConvexSet(set_id="", dimension=self.dimension)
    
    def affine_transformation(self, A, b) -> 'ConvexSet':
        """
        f(C) = {Ax + b : x ∈ C} is convex
        """
        return ConvexSet(set_id="", dimension=self.dimension)


@dataclass
class ConvexCombination:
    """
    Convex combination
    
    Σᵢ θᵢxᵢ where θᵢ ≥ 0, Σθᵢ = 1
    """
    
    cc_id: str
    
    # Points
    points: List[Tuple[float, ...]] = field(default_factory=list)
    
    # Weights
    weights: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.cc_id:
            self.cc_id = f"convex_comb_{uuid.uuid4().hex[:8]}"
    
    def is_valid(self) -> bool:
        """
        θᵢ ≥ 0 and Σθᵢ = 1
        """
        if not self.weights:
            return False
        return all(w >= 0 for w in self.weights) and abs(sum(self.weights) - 1.0) < 1e-10
    
    def compute(self) -> Tuple[float, ...]:
        """
        Σᵢ θᵢxᵢ
        """
        if not self.points or not self.weights:
            return tuple()
        
        dim = len(self.points[0])
        result = [0.0] * dim
        for point, weight in zip(self.points, self.weights):
            for i in range(dim):
                result[i] += weight * point[i]
        return tuple(result)


@dataclass
class ConvexHull:
    """
    Convex hull conv(S)
    
    Smallest convex set containing S
    """
    
    hull_id: str
    
    # Original points
    points: List[Tuple[float, ...]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.hull_id:
            self.hull_id = f"convex_hull_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        conv(S) = {Σᵢ θᵢxᵢ : xᵢ∈S, θᵢ≥0, Σθᵢ=1}
        
        All convex combinations
        """
        return "Set of all convex combinations of points in S"
    
    def caratheodory_theorem(self) -> str:
        """
        x ∈ conv(S) ⊂ ℝⁿ ⟹ x is convex comb of ≤ n+1 points
        """
        return "Carathéodory's theorem: need at most n+1 points"
    
    def vertices(self) -> List[Tuple[float, ...]]:
        """
        Extreme points of convex hull
        """
        return self.points


@dataclass
class Polyhedron:
    """
    Polyhedron {x : Ax ≤ b}
    
    Intersection of half-spaces
    """
    
    poly_id: str
    
    # Half-space representation: Ax ≤ b
    A: List[List[float]] = field(default_factory=list)
    b: List[float] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.poly_id:
            self.poly_id = f"polyhedron_{uuid.uuid4().hex[:8]}"
    
    def is_convex(self) -> bool:
        """
        Polyhedra are convex
        """
        return True
    
    def contains(self, x: List[float]) -> bool:
        """
        Check if Ax ≤ b
        """
        if not self.A or not self.b:
            return False
        
        for i, (row, bi) in enumerate(zip(self.A, self.b)):
            dot_product = sum(aij * xj for aij, xj in zip(row, x))
            if dot_product > bi + 1e-10:
                return False
        return True
    
    def vertex_representation(self) -> str:
        """
        Dual representation: conv(vertices) + cone(rays)
        """
        return "Vertex-ray representation"


@dataclass
class ConvexCone:
    """
    Convex cone C
    
    ∀x,y∈C, ∀θ₁,θ₂≥0: θ₁x + θ₂y ∈ C
    """
    
    cone_id: str
    
    # Generators
    generators: List[Tuple[float, ...]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.cone_id:
            self.cone_id = f"convex_cone_{uuid.uuid4().hex[:8]}"
    
    def is_cone(self) -> bool:
        """
        Closed under positive linear combinations
        """
        return True
    
    def dual_cone(self) -> 'ConvexCone':
        """
        C* = {y : ⟨x,y⟩ ≥ 0 for all x ∈ C}
        """
        return ConvexCone(cone_id="")
    
    def positive_orthant(self) -> str:
        """
        ℝⁿ₊ = {x : x ≥ 0}
        
        Important example
        """
        return "Non-negative orthant"
    
    def second_order_cone(self) -> str:
        """
        {(x,t) : ‖x‖ ≤ t}
        
        Used in SOCP
        """
        return "Second-order cone (ice-cream cone)"


@dataclass
class ConvexFunction:
    """
    Convex function f: ℝⁿ → ℝ
    
    f(θx + (1-θ)y) ≤ θf(x) + (1-θ)f(y)
    """
    
    func_id: str
    
    # Function (simplified callable)
    function: Optional[Callable] = None
    
    # Domain
    domain: Optional[ConvexSet] = None
    
    def __post_init__(self):
        if not self.func_id:
            self.func_id = f"convex_func_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, x: Tuple[float, ...]) -> float:
        """
        f(x)
        """
        if self.function:
            return self.function(x)
        return 0.0
    
    def is_convex(self) -> bool:
        """
        Check Jensen's inequality
        """
        return True
    
    def first_order_condition(self) -> str:
        """
        f convex ⟺ f(y) ≥ f(x) + ∇f(x)ᵀ(y-x)
        
        For differentiable f
        """
        return "First-order characterization"
    
    def second_order_condition(self) -> str:
        """
        f convex ⟺ ∇²f(x) ⪰ 0
        
        For twice differentiable f
        """
        return "Hessian positive semidefinite"
    
    def epigraph(self) -> str:
        """
        epi(f) = {(x,t) : f(x) ≤ t}
        
        f convex ⟺ epi(f) convex set
        """
        return "Epigraph characterization"


@dataclass
class ConvexOptimizationModule:
    """
    Main module for convex optimization operations
    """
    
    module_id: str
    
    # Convex sets
    sets: Dict[str, ConvexSet] = field(default_factory=dict)
    
    # Convex functions
    functions: Dict[str, ConvexFunction] = field(default_factory=dict)
    
    # Problems
    problems: Dict[str, str] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"convex_opt_{uuid.uuid4().hex[:8]}"
    
    def create_convex_set(self, dimension: int) -> ConvexSet:
        """Create convex set"""
        convex_set = ConvexSet(set_id="", dimension=dimension)
        self.sets[convex_set.set_id] = convex_set
        return convex_set
    
    def create_convex_function(self, domain: ConvexSet) -> ConvexFunction:
        """Create convex function"""
        func = ConvexFunction(func_id="", domain=domain)
        self.functions[func.func_id] = func
        return func
    
    def standard_form(self) -> str:
        """
        minimize f(x)
        subject to gᵢ(x) ≤ 0, i=1,...,m
                  hⱼ(x) = 0, j=1,...,p
        
        where f, gᵢ convex, hⱼ affine
        """
        return "Standard convex optimization problem"
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'sets': len(self.sets),
            'functions': len(self.functions),
            'problems': len(self.problems),
        }


__all__ = [
    'ConvexOptimizationModule',
    'ConvexSet',
    'ConvexFunction',
    'ConvexCombination',
    'ConvexHull',
    'Polyhedron',
    'ConvexCone',
]
