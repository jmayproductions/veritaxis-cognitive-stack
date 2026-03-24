"""
Dependent Types
===============

Dependent type theory - types depending on values.
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid

from .core import Type, TypeContext


@dataclass
class DependentType(Type):
    """
    Dependent type
    
    Type that depends on a term
    """
    
    def __init__(self, name: str, dependency: Optional[str] = None):
        super().__init__(
            type_id=f"dep_{uuid.uuid4().hex[:8]}",
            name=name,
            kind="Type"
        )
        
        # What this type depends on
        self.dependency = dependency


@dataclass
class TypeFamily:
    """
    Type family B : A → Type
    
    Family of types indexed by elements of A
    """
    family_id: str
    
    # Name
    name: str
    
    # Index type
    index_type: Type
    
    # Type assignment function
    type_at: Optional[Callable[[Any], Type]] = None
    
    def get_type(self, index: Any) -> Optional[Type]:
        """Get type B(a) for index a"""
        if self.type_at:
            return self.type_at(index)
        return None
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.name} : {self.index_type.name} → Type"


@dataclass
class PiType(DependentType):
    """
    Π-type (dependent function type)
    
    Π(x:A).B(x) - function type where codomain depends on argument
    """
    
    def __init__(self, variable: str, domain: Type, codomain_family: TypeFamily):
        self.variable = variable
        self.domain = domain
        self.codomain_family = codomain_family
        
        super().__init__(
            f"Π({variable}:{domain.name}).{codomain_family.name}({variable})",
            dependency=variable
        )
        
        self.type_id = f"pi_{uuid.uuid4().hex[:8]}"
    
    def instantiate(self, value: Any) -> Optional[Type]:
        """Get B(a) for specific value a"""
        return self.codomain_family.get_type(value)


@dataclass
class SigmaType(DependentType):
    """
    Σ-type (dependent pair type)
    
    Σ(x:A).B(x) - pair type where second component type depends on first
    """
    
    def __init__(self, variable: str, first_type: Type, second_family: TypeFamily):
        self.variable = variable
        self.first_type = first_type
        self.second_family = second_family
        
        super().__init__(
            f"Σ({variable}:{first_type.name}).{second_family.name}({variable})",
            dependency=variable
        )
        
        self.type_id = f"sigma_{uuid.uuid4().hex[:8]}"


@dataclass
class DependentFunction:
    """
    Dependent function
    
    f : Π(x:A).B(x)
    """
    function_id: str
    
    # Name
    name: str
    
    # Type
    pi_type: PiType
    
    # Implementation
    implementation: Optional[Callable] = None
    
    def apply(self, argument: Any) -> Any:
        """Apply function to argument"""
        if self.implementation:
            return self.implementation(argument)
        return None
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.name} : {self.pi_type.name}"


@dataclass
class DependentPair:
    """
    Dependent pair
    
    (a, b) : Σ(x:A).B(x) where b : B(a)
    """
    pair_id: str
    
    # First component
    first: Any
    
    # Second component
    second: Any
    
    # Type
    sigma_type: SigmaType
    
    def project_first(self) -> Any:
        """π₁(p) = a"""
        return self.first
    
    def project_second(self) -> Any:
        """π₂(p) = b"""
        return self.second
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"({self.first}, {self.second}) : {self.sigma_type.name}"
