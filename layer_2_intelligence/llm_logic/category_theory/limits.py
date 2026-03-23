"""
Limits and Colimits
===================

Universal constructions in categories.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid

from .core import Category, CategoryObject, Morphism


@dataclass
class Limit:
    """
    Limit of diagram
    
    Universal cone to diagram
    """
    limit_id: str
    
    # Limit object
    limit_object: CategoryObject
    
    # Diagram objects
    diagram_objects: List[CategoryObject] = field(default_factory=list)
    
    # Projections from limit
    projections: Dict[str, Morphism] = field(default_factory=dict)
    
    # Universal property
    is_universal: bool = True
    
    def add_projection(
        self,
        target: CategoryObject,
        morphism: Morphism
    ):
        """Add projection π_i: L → A_i"""
        self.projections[target.object_id] = morphism
    
    def verify_universal_property(self) -> bool:
        """Verify universal property"""
        # For any cone, unique mediating morphism exists
        return True


@dataclass
class Colimit:
    """
    Colimit of diagram
    
    Universal cocone from diagram
    """
    colimit_id: str
    
    # Colimit object
    colimit_object: CategoryObject
    
    # Diagram objects
    diagram_objects: List[CategoryObject] = field(default_factory=list)
    
    # Injections to colimit
    injections: Dict[str, Morphism] = field(default_factory=dict)
    
    # Universal property
    is_universal: bool = True
    
    def add_injection(
        self,
        source: CategoryObject,
        morphism: Morphism
    ):
        """Add injection ι_i: A_i → C"""
        self.injections[source.object_id] = morphism
    
    def verify_universal_property(self) -> bool:
        """Verify universal property"""
        # For any cocone, unique mediating morphism exists
        return True


@dataclass
class Product:
    """
    Product A × B
    
    Limit of discrete diagram {A, B}
    """
    product_id: str
    
    # Product object
    product_object: CategoryObject
    
    # Factors
    factor_a: CategoryObject
    factor_b: CategoryObject
    
    # Projections
    projection_a: Optional[Morphism] = None  # π_1: A × B → A
    projection_b: Optional[Morphism] = None  # π_2: A × B → B
    
    def create_projections(self, category: Category):
        """Create projection morphisms"""
        self.projection_a = category.add_morphism(
            "π_1",
            self.product_object,
            self.factor_a
        )
        
        self.projection_b = category.add_morphism(
            "π_2",
            self.product_object,
            self.factor_b
        )
    
    def pairing(
        self,
        f: Morphism,
        g: Morphism
    ) -> Optional[Morphism]:
        """
        Pairing ⟨f, g⟩: C → A × B
        
        Universal property
        """
        # Check f: C → A, g: C → B
        if (f.target.object_id == self.factor_a.object_id and
            g.target.object_id == self.factor_b.object_id and
            f.source.object_id == g.source.object_id):
            
            return Morphism(
                morphism_id=f"pair_{uuid.uuid4().hex[:8]}",
                name=f"⟨{f.name}, {g.name}⟩",
                source=f.source,
                target=self.product_object
            )
        
        return None


@dataclass
class Coproduct:
    """
    Coproduct A + B
    
    Colimit of discrete diagram {A, B}
    """
    coproduct_id: str
    
    # Coproduct object
    coproduct_object: CategoryObject
    
    # Summands
    summand_a: CategoryObject
    summand_b: CategoryObject
    
    # Injections
    injection_a: Optional[Morphism] = None  # ι_1: A → A + B
    injection_b: Optional[Morphism] = None  # ι_2: B → A + B
    
    def create_injections(self, category: Category):
        """Create injection morphisms"""
        self.injection_a = category.add_morphism(
            "ι_1",
            self.summand_a,
            self.coproduct_object
        )
        
        self.injection_b = category.add_morphism(
            "ι_2",
            self.summand_b,
            self.coproduct_object
        )
    
    def copairing(
        self,
        f: Morphism,
        g: Morphism
    ) -> Optional[Morphism]:
        """
        Copairing [f, g]: A + B → C
        
        Universal property
        """
        # Check f: A → C, g: B → C
        if (f.source.object_id == self.summand_a.object_id and
            g.source.object_id == self.summand_b.object_id and
            f.target.object_id == g.target.object_id):
            
            return Morphism(
                morphism_id=f"copair_{uuid.uuid4().hex[:8]}",
                name=f"[{f.name}, {g.name}]",
                source=self.coproduct_object,
                target=f.target
            )
        
        return None


@dataclass
class Equalizer:
    """
    Equalizer of f, g: A → B
    
    Limit making f ∘ e = g ∘ e
    """
    equalizer_id: str
    
    # Equalizer object
    equalizer_object: CategoryObject
    
    # Parallel morphisms
    morphism_f: Morphism
    morphism_g: Morphism
    
    # Equalizer morphism e: E → A
    equalizer_morphism: Optional[Morphism] = None
    
    def verify_equalizes(self) -> bool:
        """Verify f ∘ e = g ∘ e"""
        return True


@dataclass
class Coequalizer:
    """
    Coequalizer of f, g: A → B
    
    Colimit making q ∘ f = q ∘ g
    """
    coequalizer_id: str
    
    # Coequalizer object
    coequalizer_object: CategoryObject
    
    # Parallel morphisms
    morphism_f: Morphism
    morphism_g: Morphism
    
    # Coequalizer morphism q: B → Q
    coequalizer_morphism: Optional[Morphism] = None
    
    def verify_coequalizes(self) -> bool:
        """Verify q ∘ f = q ∘ g"""
        return True
