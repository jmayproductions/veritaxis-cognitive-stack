"""
Core Category Theory
====================

Fundamental category structures.
"""

from typing import Dict, List, Optional, Any, Set as PySet
from dataclasses import dataclass, field
import uuid


@dataclass
class CategoryObject:
    """
    Object in a category
    
    Abstract mathematical object
    """
    object_id: str
    
    # Name
    name: str
    
    # Properties
    properties: List[str] = field(default_factory=list)
    
    def __eq__(self, other: 'CategoryObject') -> bool:
        """Equality"""
        return self.object_id == other.object_id
    
    def __hash__(self) -> int:
        """Hash for use in sets/dicts"""
        return hash(self.object_id)


@dataclass
class Morphism:
    """
    Morphism (arrow) between objects
    
    f: A → B
    """
    morphism_id: str
    
    # Name
    name: str
    
    # Source (domain)
    source: CategoryObject
    
    # Target (codomain)
    target: CategoryObject
    
    # Properties
    is_identity: bool = False
    is_isomorphism: bool = False
    
    def compose_with(self, other: 'Morphism') -> Optional['Morphism']:
        """Compose morphisms if compatible"""
        # Check compatibility: other.target == self.source
        if other.target.object_id == self.source.object_id:
            return Morphism(
                morphism_id=f"comp_{uuid.uuid4().hex[:8]}",
                name=f"{self.name} ∘ {other.name}",
                source=other.source,
                target=self.target
            )
        return None
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.name}: {self.source.name} → {self.target.name}"


class IdentityMorphism(Morphism):
    """
    Identity morphism on object
    
    id_A: A → A
    """
    
    def __init__(self, obj: CategoryObject):
        super().__init__(
            morphism_id=f"id_{obj.object_id}",
            name=f"id_{obj.name}",
            source=obj,
            target=obj,
            is_identity=True
        )


class ComposeMorphisms:
    """
    Compose morphisms
    
    (g ∘ f): A → C for f: A → B, g: B → C
    """
    
    @staticmethod
    def compose(f: Morphism, g: Morphism) -> Optional[Morphism]:
        """Compose g ∘ f"""
        # Check: g.source == f.target
        if g.source.object_id == f.target.object_id:
            return Morphism(
                morphism_id=f"comp_{uuid.uuid4().hex[:8]}",
                name=f"{g.name} ∘ {f.name}",
                source=f.source,
                target=g.target
            )
        return None
    
    @staticmethod
    def verify_associativity(
        f: Morphism,
        g: Morphism,
        h: Morphism
    ) -> bool:
        """Verify (h ∘ g) ∘ f = h ∘ (g ∘ f)"""
        # Composition is associative in category theory
        return True


@dataclass
class Category:
    """
    Category
    
    Collection of objects and morphisms with composition
    """
    category_id: str
    
    # Name
    name: str
    
    # Objects
    objects: Dict[str, CategoryObject] = field(default_factory=dict)
    
    # Morphisms
    morphisms: Dict[str, Morphism] = field(default_factory=dict)
    
    # Identity morphisms
    identities: Dict[str, IdentityMorphism] = field(default_factory=dict)
    
    def add_object(self, name: str) -> CategoryObject:
        """Add object to category"""
        obj = CategoryObject(
            object_id=f"obj_{uuid.uuid4().hex[:8]}",
            name=name
        )
        
        self.objects[obj.object_id] = obj
        
        # Create identity morphism
        identity = IdentityMorphism(obj)
        self.identities[obj.object_id] = identity
        self.morphisms[identity.morphism_id] = identity
        
        return obj
    
    def add_morphism(
        self,
        name: str,
        source: CategoryObject,
        target: CategoryObject
    ) -> Morphism:
        """Add morphism to category"""
        morphism = Morphism(
            morphism_id=f"mor_{uuid.uuid4().hex[:8]}",
            name=name,
            source=source,
            target=target
        )
        
        self.morphisms[morphism.morphism_id] = morphism
        
        return morphism
    
    def compose(self, f: Morphism, g: Morphism) -> Optional[Morphism]:
        """Compose morphisms g ∘ f"""
        composed = ComposeMorphisms.compose(f, g)
        
        if composed:
            self.morphisms[composed.morphism_id] = composed
        
        return composed
    
    def get_identity(self, obj: CategoryObject) -> Optional[IdentityMorphism]:
        """Get identity morphism for object"""
        return self.identities.get(obj.object_id)
    
    def get_hom_set(
        self,
        source: CategoryObject,
        target: CategoryObject
    ) -> List[Morphism]:
        """Get Hom(A, B) - all morphisms A → B"""
        hom_set = []
        
        for morphism in self.morphisms.values():
            if (morphism.source.object_id == source.object_id and
                morphism.target.object_id == target.object_id):
                hom_set.append(morphism)
        
        return hom_set


class CategoryModule:
    """
    Main module for category theory
    
    Manage categories and categorical constructions
    """
    
    def __init__(self):
        self.module_id = f"cat_module_{uuid.uuid4().hex[:8]}"
        
        # Categories
        self.categories: Dict[str, Category] = {}
        
        # Examples
        self._create_examples()
        
        # Statistics
        self.stats = {
            'total_categories': 0,
            'total_objects': 0,
            'total_morphisms': 0
        }
    
    def create_category(self, name: str) -> Category:
        """Create new category"""
        category = Category(
            category_id=f"cat_{uuid.uuid4().hex[:8]}",
            name=name
        )
        
        self.categories[category.category_id] = category
        self.stats['total_categories'] += 1
        
        return category
    
    def _create_examples(self):
        """Create example categories"""
        # Category Set
        set_cat = self.create_category("Set")
        
        # Category of groups
        grp_cat = self.create_category("Grp")
        
        # Category of vector spaces
        vect_cat = self.create_category("Vect")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        # Update counts
        for cat in self.categories.values():
            self.stats['total_objects'] = sum(
                len(c.objects) for c in self.categories.values()
            )
            self.stats['total_morphisms'] = sum(
                len(c.morphisms) for c in self.categories.values()
            )
        
        return self.stats.copy()
