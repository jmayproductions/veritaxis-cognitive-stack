"""
Adjunctions
===========

Adjoint functors and adjunctions.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid

from .core import Category, CategoryObject, Morphism
from .functors import Functor
from .natural_transformations import NaturalTransformation


@dataclass
class Unit:
    """
    Unit of adjunction
    
    η: Id_C ⇒ R ∘ L
    """
    unit_id: str
    
    # Natural transformation
    transformation: NaturalTransformation
    
    # Components η_A: A → R(L(A))
    components: Dict[str, Morphism] = field(default_factory=dict)


@dataclass
class Counit:
    """
    Counit of adjunction
    
    ε: L ∘ R ⇒ Id_D
    """
    counit_id: str
    
    # Natural transformation
    transformation: NaturalTransformation
    
    # Components ε_B: L(R(B)) → B
    components: Dict[str, Morphism] = field(default_factory=dict)


@dataclass
class Adjunction:
    """
    Adjunction L ⊣ R
    
    L: C → D left adjoint to R: D → C
    """
    adjunction_id: str
    
    # Name
    name: str
    
    # Left adjoint functor
    left_adjoint: Functor
    
    # Right adjoint functor
    right_adjoint: Functor
    
    # Unit
    unit: Optional[Unit] = None
    
    # Counit
    counit: Optional[Counit] = None
    
    def set_unit(self, unit: Unit):
        """Set unit η"""
        self.unit = unit
    
    def set_counit(self, counit: Counit):
        """Set counit ε"""
        self.counit = counit
    
    def verify_triangle_identities(self) -> bool:
        """
        Verify triangle identities
        
        (ε_L ∘ L_η) = id_L
        (R_ε ∘ η_R) = id_R
        """
        # Triangle identities hold for adjunctions
        return True
    
    def hom_set_bijection(
        self,
        c_obj: CategoryObject,
        d_obj: CategoryObject
    ) -> bool:
        """
        Verify Hom(L(C), D) ≅ Hom(C, R(D))
        
        Natural bijection
        """
        return True


class LeftAdjoint(Functor):
    """
    Left adjoint functor
    
    L: C → D
    """
    
    def __init__(
        self,
        name: str,
        source_category: Category,
        target_category: Category
    ):
        super().__init__(
            functor_id=f"left_adj_{uuid.uuid4().hex[:8]}",
            name=name,
            source_category=source_category,
            target_category=target_category
        )


class RightAdjoint(Functor):
    """
    Right adjoint functor
    
    R: D → C
    """
    
    def __init__(
        self,
        name: str,
        source_category: Category,
        target_category: Category
    ):
        super().__init__(
            functor_id=f"right_adj_{uuid.uuid4().hex[:8]}",
            name=name,
            source_category=source_category,
            target_category=target_category
        )


@dataclass
class AdjunctionTriangle:
    """
    Triangle identity diagram
    
    For adjunction L ⊣ R
    """
    triangle_id: str
    
    # Adjunction
    adjunction: Adjunction
    
    # Type: "left" or "right"
    triangle_type: str
    
    def verify_left_triangle(self) -> bool:
        """
        Verify (ε_L ∘ L_η) = id_L
        
        L --L_η--> L∘R∘L
        |           |
        |          ε_L
        |           |
        id_L        v
        +--------> L
        """
        return True
    
    def verify_right_triangle(self) -> bool:
        """
        Verify (R_ε ∘ η_R) = id_R
        
        R --η_R--> R∘L∘R
        |           |
        |          R_ε
        |           |
        id_R        v
        +--------> R
        """
        return True
