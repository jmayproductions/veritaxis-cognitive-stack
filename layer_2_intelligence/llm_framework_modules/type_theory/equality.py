"""
Equality Types
==============

Propositional and judgmental equality.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid

from .core import Type


@dataclass
class JudgmentalEquality:
    """
    Judgmental (definitional) equality
    
    a ≡ b (by definition)
    """
    equality_id: str
    
    # Left side
    left: str
    
    # Right side
    right: str
    
    # Type
    typ: Type
    
    # Justification
    justification: str = "definition"
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.left} ≡ {self.right} : {self.typ.name}"


@dataclass
class PropositionalEquality:
    """
    Propositional equality
    
    Equality as a type (proposition)
    """
    equality_id: str
    
    # Type of elements
    typ: Type
    
    # Left element
    left: Any
    
    # Right element
    right: Any
    
    # Witnesses/proofs
    proofs: List[Any] = field(default_factory=list)
    
    def add_proof(self, proof: Any):
        """Add proof of equality"""
        self.proofs.append(proof)
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.left} = {self.right} : {self.typ.name}"


@dataclass
class EqualityType(Type):
    """
    Equality type a =_A b
    
    Type of proofs that a equals b
    """
    
    def __init__(self, typ: Type, left: Any, right: Any):
        self.element_type = typ
        self.left = left
        self.right = right
        
        super().__init__(
            type_id=f"eq_{uuid.uuid4().hex[:8]}",
            name=f"{left} =_{typ.name} {right}",
            kind="Type"
        )


@dataclass
class IdentityType(Type):
    """
    Identity type Id_A(a, b)
    
    Martin-Löf identity type
    """
    
    def __init__(self, typ: Type, left: Any, right: Any):
        self.element_type = typ
        self.left = left
        self.right = right
        
        super().__init__(
            type_id=f"id_{uuid.uuid4().hex[:8]}",
            name=f"Id_{typ.name}({left}, {right})",
            kind="Type"
        )


@dataclass
class Refl:
    """
    Reflexivity constructor
    
    refl_a : Id_A(a, a)
    """
    refl_id: str
    
    # Element
    element: Any
    
    # Type
    typ: Type
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"refl_{self.element} : Id_{self.typ.name}({self.element}, {self.element})"


class PathInduction:
    """
    Path induction (J rule)
    
    Elimination principle for identity types
    """
    
    def __init__(self):
        self.induction_id = f"path_ind_{uuid.uuid4().hex[:8]}"
        
        # Motive
        self.motive: Optional[str] = None
        
        # Base case
        self.base_case: Optional[Any] = None
    
    def set_motive(self, motive: str):
        """Set motive C(x, y, p)"""
        self.motive = motive
    
    def set_base_case(self, base: Any):
        """Set c : Π(x:A).C(x, x, refl_x)"""
        self.base_case = base
    
    def eliminate(
        self,
        identity_proof: Any
    ) -> Any:
        """
        Apply path induction
        
        Given p : Id_A(a, b), derive C(a, b, p)
        """
        # Would apply J rule
        return None
