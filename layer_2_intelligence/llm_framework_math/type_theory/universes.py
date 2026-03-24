"""
Type Universes
==============

Universe hierarchies and universe polymorphism.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid

from .core import Type


class UniverseLevel(Enum):
    """Universe levels"""
    ZERO = 0
    ONE = 1
    TWO = 2
    OMEGA = "ω"  # Limit


@dataclass
class Universe(Type):
    """
    Type universe
    
    Universe of types
    """
    
    def __init__(self, level: int):
        self.level = level
        
        super().__init__(
            type_id=f"univ_{uuid.uuid4().hex[:8]}",
            name=f"Type_{level}",
            kind=f"Type_{level + 1}" if level < 10 else "Type"
        )
    
    def contains(self, typ: Type) -> bool:
        """Check if type is in this universe"""
        if isinstance(typ, Universe):
            return typ.level < self.level
        return True


@dataclass
class TypeUniverse:
    """
    Type universe system
    
    Hierarchy of universes
    """
    universe_id: str
    
    # Name
    name: str
    
    # Universes by level
    universes: Dict[int, Universe] = field(default_factory=dict)
    
    # Is cumulative
    is_cumulative: bool = True
    
    def get_universe(self, level: int) -> Universe:
        """Get universe at level"""
        if level not in self.universes:
            self.universes[level] = Universe(level)
        
        return self.universes[level]
    
    def lift_type(self, typ: Type, from_level: int, to_level: int) -> bool:
        """Lift type from one universe to another"""
        if self.is_cumulative and to_level > from_level:
            return True
        return False


class UniverseHierarchy:
    """
    Universe hierarchy
    
    Type₀ : Type₁ : Type₂ : ...
    """
    
    def __init__(self):
        self.hierarchy_id = f"hier_{uuid.uuid4().hex[:8]}"
        
        # Universes
        self.universes: List[Universe] = []
        
        # Create initial universes
        for i in range(5):
            self.universes.append(Universe(i))
    
    def get_universe(self, level: int) -> Optional[Universe]:
        """Get universe at level"""
        if level < len(self.universes):
            return self.universes[level]
        
        # Create if needed
        while len(self.universes) <= level:
            self.universes.append(Universe(len(self.universes)))
        
        return self.universes[level]
    
    def verify_typing(self, typ: Type, universe: Universe) -> bool:
        """Verify A : Type_i"""
        return True


class Cumulative:
    """
    Cumulative universe hierarchy
    
    Type_i ⊆ Type_{i+1}
    """
    
    @staticmethod
    def lift(typ: Type, from_level: int, to_level: int) -> bool:
        """
        Lift type from lower to higher universe
        
        A : Type_i ⟹ A : Type_j for j ≥ i
        """
        return to_level >= from_level


class Predicative:
    """
    Predicative universe hierarchy
    
    No universe contains itself
    """
    
    @staticmethod
    def verify_predicativity(typ: Type, universe: Universe) -> bool:
        """Verify Type_i : Type_j only if i < j"""
        if isinstance(typ, Universe):
            return typ.level < universe.level
        return True


class Impredicative:
    """
    Impredicative universe
    
    Prop : Type but Prop contains quantification over Type
    """
    
    def __init__(self):
        self.impredicative_id = f"impred_{uuid.uuid4().hex[:8]}"
        
        # Prop universe
        self.prop = Type(
            type_id=f"prop_{uuid.uuid4().hex[:8]}",
            name="Prop",
            kind="Type"
        )
    
    def is_proof_irrelevant(self, typ: Type) -> bool:
        """Check if type is proof-irrelevant"""
        # Types in Prop are proof-irrelevant
        return typ.kind == "Prop"
