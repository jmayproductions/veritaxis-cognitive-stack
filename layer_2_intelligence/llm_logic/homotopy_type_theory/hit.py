"""
Higher Inductive Types
======================

Higher inductive types with path constructors.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid

from .core import HomotopyType
from .paths import Path


@dataclass
class HigherInductiveType(HomotopyType):
    """
    Higher inductive type
    
    Type with point and path constructors
    """
    
    def __init__(self, name: str):
        super().__init__(
            type_id=f"hit_{uuid.uuid4().hex[:8]}",
            name=name
        )
        
        # Point constructors
        self.point_constructors: List[str] = []
        
        # Path constructors
        self.path_constructors: List[Path] = []
    
    def add_point_constructor(self, name: str):
        """Add point constructor"""
        self.point_constructors.append(name)
    
    def add_path_constructor(self, path: Path):
        """Add path constructor"""
        self.path_constructors.append(path)


@dataclass
class Circle(HigherInductiveType):
    """
    Circle S¹
    
    HIT with base point and loop
    """
    
    def __init__(self):
        super().__init__("S¹")
        
        # Point constructor: base : S¹
        self.add_point_constructor("base")
        
        # Path constructor: loop : base = base
        loop = Path(
            path_id="loop",
            typ=self,
            start="base",
            end="base"
        )
        self.add_path_constructor(loop)


@dataclass
class Suspension(HigherInductiveType):
    """
    Suspension ΣA
    
    HIT with north, south poles and meridians
    """
    
    def __init__(self, base_type: HomotopyType):
        super().__init__(f"Σ{base_type.name}")
        
        self.base_type = base_type
        
        # Point constructors
        self.add_point_constructor("north")
        self.add_point_constructor("south")
        
        # Path constructor: merid : A → (north = south)
        # For each a : A, path merid(a) : north = south


@dataclass
class Pushout(HigherInductiveType):
    """
    Pushout A +_C B
    
    HIT gluing A and B along C
    """
    
    def __init__(
        self,
        type_a: HomotopyType,
        type_b: HomotopyType,
        type_c: HomotopyType
    ):
        super().__init__(f"{type_a.name} +_{type_c.name} {type_b.name}")
        
        self.type_a = type_a
        self.type_b = type_b
        self.type_c = type_c
        
        # Injections: inl : A → Pushout, inr : B → Pushout
        # Glue paths: glue(c) : inl(f(c)) = inr(g(c)) for c : C


@dataclass
class Quotient(HigherInductiveType):
    """
    Quotient type A/~
    
    HIT quotienting by relation
    """
    
    def __init__(self, base_type: HomotopyType, relation: str):
        super().__init__(f"{base_type.name}/~")
        
        self.base_type = base_type
        self.relation = relation
        
        # Point constructor: [_] : A → A/~
        self.add_point_constructor("[-]")
        
        # Path constructor: eq(a, b, r) : [a] = [b] for r : a ~ b


class HITTruncation(HigherInductiveType):
    """
    Propositional truncation ||A||
    
    HIT forcing type to be proposition
    """
    
    def __init__(self, base_type: HomotopyType):
        super().__init__(f"||{base_type.name}||")
        
        self.base_type = base_type
        
        # Point constructor: |_| : A → ||A||
        self.add_point_constructor("|-|")
        
        # Path constructor: All elements equal
        # For x, y : ||A||, path : x = y


__all__ = [
    'HigherInductiveType',
    'Circle',
    'Suspension',
    'Pushout',
    'Quotient',
    'HITTruncation',
]
