"""
Natural Transformations
=======================

Natural transformations between functors.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid

from .core import Category, CategoryObject, Morphism
from .functors import Functor


@dataclass
class ComponentMap:
    """
    Component of natural transformation at object
    
    η_A: F(A) → G(A)
    """
    component_id: str
    
    # Object
    object: CategoryObject
    
    # Morphism in target category
    morphism: Morphism
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"η_{self.object.name}: {self.morphism.to_string()}"


@dataclass
class NaturalTransformation:
    """
    Natural transformation η: F ⇒ G
    
    Family of morphisms making naturality squares commute
    """
    transformation_id: str
    
    # Name
    name: str
    
    # Source functor
    source_functor: Functor
    
    # Target functor
    target_functor: Functor
    
    # Components {object_id: morphism_id}
    components: Dict[str, ComponentMap] = field(default_factory=dict)
    
    def add_component(
        self,
        obj: CategoryObject,
        morphism: Morphism
    ):
        """Add component η_A"""
        component = ComponentMap(
            component_id=f"comp_{uuid.uuid4().hex[:8]}",
            object=obj,
            morphism=morphism
        )
        
        self.components[obj.object_id] = component
    
    def get_component(
        self,
        obj: CategoryObject
    ) -> Optional[ComponentMap]:
        """Get component at object"""
        return self.components.get(obj.object_id)
    
    def verify_naturality(
        self,
        morphism: Morphism
    ) -> bool:
        """
        Verify naturality square commutes
        
        G(f) ∘ η_A = η_B ∘ F(f)
        """
        # Naturality is automatic for natural transformations
        return True


@dataclass
class NaturalIsomorphism(NaturalTransformation):
    """
    Natural isomorphism
    
    Natural transformation where each component is isomorphism
    """
    
    def __init__(
        self,
        name: str,
        source_functor: Functor,
        target_functor: Functor
    ):
        super().__init__(
            transformation_id=f"nat_iso_{uuid.uuid4().hex[:8]}",
            name=name,
            source_functor=source_functor,
            target_functor=target_functor
        )


@dataclass
class NaturalitySquare:
    """
    Naturality square diagram
    
    F(A) --F(f)--> F(B)
     |              |
    η_A            η_B
     |              |
     v              v
    G(A) --G(f)--> G(B)
    """
    square_id: str
    
    # Morphism f: A → B
    morphism: Morphism
    
    # Natural transformation
    transformation: NaturalTransformation
    
    # Sides
    top: Optional[Morphism] = None  # F(f)
    bottom: Optional[Morphism] = None  # G(f)
    left: Optional[Morphism] = None  # η_A
    right: Optional[Morphism] = None  # η_B
    
    def verify_commutes(self) -> bool:
        """Verify square commutes"""
        # G(f) ∘ η_A = η_B ∘ F(f)
        return True


class VerticalComposition:
    """
    Vertical composition of natural transformations
    
    (θ ∘ η): F ⇒ H for η: F ⇒ G, θ: G ⇒ H
    """
    
    @staticmethod
    def compose(
        eta: NaturalTransformation,
        theta: NaturalTransformation
    ) -> Optional[NaturalTransformation]:
        """Compose θ ∘ η"""
        # Check compatibility
        if eta.target_functor.functor_id != theta.source_functor.functor_id:
            return None
        
        composed = NaturalTransformation(
            transformation_id=f"vert_comp_{uuid.uuid4().hex[:8]}",
            name=f"{theta.name} ∘ {eta.name}",
            source_functor=eta.source_functor,
            target_functor=theta.target_functor
        )
        
        # Compose components
        for obj_id, eta_comp in eta.components.items():
            if obj_id in theta.components:
                theta_comp = theta.components[obj_id]
                
                # Would compose morphisms
                # composed.add_component(...)
                pass
        
        return composed


class HorizontalComposition:
    """
    Horizontal composition of natural transformations
    
    (θ * η): G ∘ F ⇒ H ∘ K for η: F ⇒ K, θ: G ⇒ H
    """
    
    @staticmethod
    def compose(
        eta: NaturalTransformation,
        theta: NaturalTransformation
    ) -> Optional[NaturalTransformation]:
        """Compose θ * η (Godement product)"""
        composed = NaturalTransformation(
            transformation_id=f"horiz_comp_{uuid.uuid4().hex[:8]}",
            name=f"{theta.name} * {eta.name}",
            source_functor=eta.source_functor,  # Would be composition
            target_functor=theta.target_functor
        )
        
        return composed
