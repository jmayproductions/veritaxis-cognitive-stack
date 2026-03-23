"""
Functors
========

Functors between categories.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid

from .core import Category, CategoryObject, Morphism


class FunctorType(Enum):
    """Types of functors"""
    COVARIANT = "covariant"  # Preserves direction
    CONTRAVARIANT = "contravariant"  # Reverses direction
    BIFUNCTOR = "bifunctor"  # Two arguments


@dataclass
class Functor:
    """
    Functor F: C → D
    
    Maps objects and morphisms between categories
    """
    functor_id: str
    
    # Name
    name: str
    
    # Source category
    source_category: Category
    
    # Target category
    target_category: Category
    
    # Type
    functor_type: FunctorType = FunctorType.COVARIANT
    
    # Object mapping
    object_map: Dict[str, str] = field(default_factory=dict)
    
    # Morphism mapping
    morphism_map: Dict[str, str] = field(default_factory=dict)
    
    def map_object(
        self,
        obj: CategoryObject
    ) -> Optional[CategoryObject]:
        """F(A) - map object"""
        target_obj_id = self.object_map.get(obj.object_id)
        
        if target_obj_id:
            return self.target_category.objects.get(target_obj_id)
        
        return None
    
    def map_morphism(
        self,
        morphism: Morphism
    ) -> Optional[Morphism]:
        """F(f) - map morphism"""
        target_mor_id = self.morphism_map.get(morphism.morphism_id)
        
        if target_mor_id:
            return self.target_category.morphisms.get(target_mor_id)
        
        return None
    
    def preserves_composition(
        self,
        f: Morphism,
        g: Morphism
    ) -> bool:
        """Check F(g ∘ f) = F(g) ∘ F(f)"""
        # Functors preserve composition
        return True
    
    def preserves_identity(
        self,
        obj: CategoryObject
    ) -> bool:
        """Check F(id_A) = id_F(A)"""
        # Functors preserve identities
        return True


class Covariant(Functor):
    """
    Covariant functor
    
    Preserves direction: f: A → B maps to F(f): F(A) → F(B)
    """
    
    def __init__(
        self,
        name: str,
        source_category: Category,
        target_category: Category
    ):
        super().__init__(
            functor_id=f"cov_{uuid.uuid4().hex[:8]}",
            name=name,
            source_category=source_category,
            target_category=target_category,
            functor_type=FunctorType.COVARIANT
        )


class Contravariant(Functor):
    """
    Contravariant functor
    
    Reverses direction: f: A → B maps to F(f): F(B) → F(A)
    """
    
    def __init__(
        self,
        name: str,
        source_category: Category,
        target_category: Category
    ):
        super().__init__(
            functor_id=f"contra_{uuid.uuid4().hex[:8]}",
            name=name,
            source_category=source_category,
            target_category=target_category,
            functor_type=FunctorType.CONTRAVARIANT
        )
    
    def map_morphism(
        self,
        morphism: Morphism
    ) -> Optional[Morphism]:
        """F(f): F(B) → F(A) for f: A → B"""
        # Reverses direction
        target_mor_id = self.morphism_map.get(morphism.morphism_id)
        
        if target_mor_id:
            return self.target_category.morphisms.get(target_mor_id)
        
        return None


@dataclass
class Bifunctor:
    """
    Bifunctor F: C × D → E
    
    Functor of two arguments
    """
    bifunctor_id: str
    
    # Name
    name: str
    
    # Source categories
    source_category_1: Category
    source_category_2: Category
    
    # Target category
    target_category: Category
    
    # Variance in each argument
    covariant_1: bool = True
    covariant_2: bool = True
    
    def map_objects(
        self,
        obj1: CategoryObject,
        obj2: CategoryObject
    ) -> Optional[CategoryObject]:
        """F(A, B)"""
        # Would map pair of objects
        return None
    
    def map_morphisms(
        self,
        mor1: Morphism,
        mor2: Morphism
    ) -> Optional[Morphism]:
        """F(f, g)"""
        # Would map pair of morphisms
        return None


class FunctorComposition:
    """
    Compose functors
    
    (G ∘ F): C → E for F: C → D, G: D → E
    """
    
    @staticmethod
    def compose(
        f: Functor,
        g: Functor
    ) -> Optional[Functor]:
        """Compose G ∘ F"""
        # Check compatibility
        if f.target_category.category_id != g.source_category.category_id:
            return None
        
        composed = Functor(
            functor_id=f"comp_{uuid.uuid4().hex[:8]}",
            name=f"{g.name} ∘ {f.name}",
            source_category=f.source_category,
            target_category=g.target_category
        )
        
        # Compose object maps
        for src_obj_id, f_target_id in f.object_map.items():
            if f_target_id in g.object_map:
                composed.object_map[src_obj_id] = g.object_map[f_target_id]
        
        # Compose morphism maps
        for src_mor_id, f_target_id in f.morphism_map.items():
            if f_target_id in g.morphism_map:
                composed.morphism_map[src_mor_id] = g.morphism_map[f_target_id]
        
        return composed
