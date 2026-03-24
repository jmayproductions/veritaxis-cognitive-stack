"""
Simple Type Systems
===================

Simply-typed lambda calculus and basic type constructors.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid

from .core import Type, TypeContext, TypeJudgment


@dataclass
class SimpleType(Type):
    """Simple type"""
    
    def __init__(self, name: str):
        super().__init__(
            type_id=f"simple_{uuid.uuid4().hex[:8]}",
            name=name,
            kind="Type"
        )


class BaseType(SimpleType):
    """
    Base type
    
    Atomic type like Bool, Nat, etc.
    """
    
    def __init__(self, name: str):
        super().__init__(name)


@dataclass
class FunctionType(SimpleType):
    """
    Function type A → B
    
    Type of functions from A to B
    """
    
    def __init__(self, domain: Type, codomain: Type):
        self.domain = domain
        self.codomain = codomain
        
        super().__init__(f"{domain.name} → {codomain.name}")
        
        self.type_id = f"fun_{uuid.uuid4().hex[:8]}"


@dataclass
class ProductType(SimpleType):
    """
    Product type A × B
    
    Type of pairs
    """
    
    def __init__(self, type_a: Type, type_b: Type):
        self.type_a = type_a
        self.type_b = type_b
        
        super().__init__(f"{type_a.name} × {type_b.name}")
        
        self.type_id = f"prod_{uuid.uuid4().hex[:8]}"


@dataclass
class SumType(SimpleType):
    """
    Sum type A + B
    
    Type of tagged unions
    """
    
    def __init__(self, type_a: Type, type_b: Type):
        self.type_a = type_a
        self.type_b = type_b
        
        super().__init__(f"{type_a.name} + {type_b.name}")
        
        self.type_id = f"sum_{uuid.uuid4().hex[:8]}"


class TypeInference:
    """
    Type inference for simply-typed lambda calculus
    
    Infer types of terms
    """
    
    def __init__(self):
        self.inference_id = f"infer_{uuid.uuid4().hex[:8]}"
        
        # Inference results
        self.inferred_types: Dict[str, Type] = {}
        
        # Constraints
        self.constraints: List[tuple] = []
    
    def infer(
        self,
        context: TypeContext,
        term: str
    ) -> Optional[Type]:
        """Infer type of term"""
        # Variable
        if term in context.bindings:
            return context.bindings[term]
        
        # Abstraction λx.t
        if term.startswith("λ"):
            # Would infer function type
            return None
        
        # Application f a
        if " " in term:
            parts = term.split()
            if len(parts) == 2:
                f_type = self.infer(context, parts[0])
                a_type = self.infer(context, parts[1])
                
                if isinstance(f_type, FunctionType):
                    # Check domain matches
                    if f_type.domain == a_type:
                        return f_type.codomain
        
        return None
    
    def add_constraint(self, type1: Type, type2: Type):
        """Add type equality constraint"""
        self.constraints.append((type1, type2))
    
    def solve_constraints(self) -> bool:
        """Solve type constraints"""
        # Would perform unification
        return True
    
    def principal_type(
        self,
        context: TypeContext,
        term: str
    ) -> Optional[Type]:
        """Find principal (most general) type"""
        # Would compute principal type
        return self.infer(context, term)
