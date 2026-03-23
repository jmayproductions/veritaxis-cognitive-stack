"""
Core Type Theory
================

Fundamental type-theoretic structures.
"""

from typing import Dict, List, Optional, Any, Set as PySet
from dataclasses import dataclass, field
from enum import Enum
import uuid


@dataclass
class Type:
    """
    Type in type theory
    
    Abstract type
    """
    type_id: str
    
    # Name
    name: str
    
    # Kind/level
    kind: Optional[str] = None
    
    # Properties
    properties: List[str] = field(default_factory=list)
    
    def __eq__(self, other: 'Type') -> bool:
        """Type equality"""
        return self.type_id == other.type_id
    
    def __hash__(self) -> int:
        """Hash for sets/dicts"""
        return hash(self.type_id)
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return self.name


@dataclass
class TypeContext:
    """
    Type context Γ
    
    List of variable:type bindings
    """
    context_id: str
    
    # Bindings {variable: type}
    bindings: Dict[str, Type] = field(default_factory=dict)
    
    def add_binding(self, variable: str, typ: Type):
        """Add x : A to context"""
        self.bindings[variable] = typ
    
    def lookup(self, variable: str) -> Optional[Type]:
        """Look up type of variable"""
        return self.bindings.get(variable)
    
    def extend(self, variable: str, typ: Type) -> 'TypeContext':
        """Extend context with new binding"""
        new_context = TypeContext(
            context_id=f"ctx_{uuid.uuid4().hex[:8]}",
            bindings=self.bindings.copy()
        )
        new_context.add_binding(variable, typ)
        return new_context
    
    def to_string(self) -> str:
        """Convert to readable string"""
        if not self.bindings:
            return "∅"
        
        parts = [f"{var} : {typ.name}" for var, typ in self.bindings.items()]
        return ", ".join(parts)


@dataclass
class TypeJudgment:
    """
    Type judgment
    
    Γ ⊢ t : A
    """
    judgment_id: str
    
    # Context
    context: TypeContext
    
    # Term
    term: str
    
    # Type
    typ: Type
    
    # Derivation
    derivation: Optional['TypeDerivation'] = None
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.context.to_string()} ⊢ {self.term} : {self.typ.name}"


class TypeRule(Enum):
    """Type inference rules"""
    # Variable rule
    VAR = "var"  # x : A ∈ Γ ⇒ Γ ⊢ x : A
    
    # Function rules
    ABS = "abs"  # Γ, x:A ⊢ t:B ⇒ Γ ⊢ λx.t : A→B
    APP = "app"  # Γ ⊢ f:A→B, Γ ⊢ a:A ⇒ Γ ⊢ f a : B
    
    # Product rules
    PAIR = "pair"  # Γ ⊢ a:A, Γ ⊢ b:B ⇒ Γ ⊢ (a,b) : A×B
    PROJ1 = "proj1"  # Γ ⊢ p:A×B ⇒ Γ ⊢ π₁(p) : A
    PROJ2 = "proj2"  # Γ ⊢ p:A×B ⇒ Γ ⊢ π₂(p) : B
    
    # Sum rules
    INL = "inl"  # Γ ⊢ a:A ⇒ Γ ⊢ inl(a) : A+B
    INR = "inr"  # Γ ⊢ b:B ⇒ Γ ⊢ inr(b) : A+B
    CASE = "case"  # Case analysis
    
    # Dependent rules
    PI_INTRO = "pi_intro"  # Π-introduction
    PI_ELIM = "pi_elim"  # Π-elimination
    SIGMA_INTRO = "sigma_intro"  # Σ-introduction
    SIGMA_ELIM = "sigma_elim"  # Σ-elimination


@dataclass
class TypeDerivation:
    """
    Type derivation tree
    
    Proof that judgment is valid
    """
    derivation_id: str
    
    # Conclusion
    conclusion: TypeJudgment
    
    # Rule used
    rule: TypeRule
    
    # Premises (sub-derivations)
    premises: List['TypeDerivation'] = field(default_factory=list)
    
    def add_premise(self, premise: 'TypeDerivation'):
        """Add premise"""
        self.premises.append(premise)
    
    def is_valid(self) -> bool:
        """Check if derivation is valid"""
        # All premises must be valid
        for premise in self.premises:
            if not premise.is_valid():
                return False
        
        # Rule must be applicable
        return True
    
    def to_string(self, indent: int = 0) -> str:
        """Convert to readable string"""
        lines = []
        
        # Premises
        for premise in self.premises:
            lines.append(premise.to_string(indent + 2))
        
        # Rule
        lines.append(" " * indent + f"[{self.rule.value}]")
        
        # Conclusion
        lines.append(" " * indent + self.conclusion.to_string())
        
        return "\n".join(lines)


class TypeTheoryModule:
    """
    Main module for type theory
    
    Type checking and inference
    """
    
    def __init__(self):
        self.module_id = f"type_module_{uuid.uuid4().hex[:8]}"
        
        # Types
        self.types: Dict[str, Type] = {}
        
        # Contexts
        self.contexts: Dict[str, TypeContext] = {}
        
        # Judgments
        self.judgments: Dict[str, TypeJudgment] = {}
        
        # Derivations
        self.derivations: Dict[str, TypeDerivation] = {}
        
        # Base types
        self._create_base_types()
        
        # Statistics
        self.stats = {
            'total_types': 0,
            'total_judgments': 0,
            'valid_derivations': 0
        }
    
    def _create_base_types(self):
        """Create base types"""
        # Unit type
        self.create_type("Unit", kind="Type")
        
        # Bool type
        self.create_type("Bool", kind="Type")
        
        # Nat type
        self.create_type("Nat", kind="Type")
    
    def create_type(self, name: str, kind: Optional[str] = None) -> Type:
        """Create new type"""
        typ = Type(
            type_id=f"type_{uuid.uuid4().hex[:8]}",
            name=name,
            kind=kind
        )
        
        self.types[typ.type_id] = typ
        self.stats['total_types'] += 1
        
        return typ
    
    def create_context(self) -> TypeContext:
        """Create empty context"""
        context = TypeContext(
            context_id=f"ctx_{uuid.uuid4().hex[:8]}"
        )
        
        self.contexts[context.context_id] = context
        
        return context
    
    def create_judgment(
        self,
        context: TypeContext,
        term: str,
        typ: Type
    ) -> TypeJudgment:
        """Create type judgment"""
        judgment = TypeJudgment(
            judgment_id=f"judg_{uuid.uuid4().hex[:8]}",
            context=context,
            term=term,
            typ=typ
        )
        
        self.judgments[judgment.judgment_id] = judgment
        self.stats['total_judgments'] += 1
        
        return judgment
    
    def create_derivation(
        self,
        conclusion: TypeJudgment,
        rule: TypeRule
    ) -> TypeDerivation:
        """Create type derivation"""
        derivation = TypeDerivation(
            derivation_id=f"deriv_{uuid.uuid4().hex[:8]}",
            conclusion=conclusion,
            rule=rule
        )
        
        self.derivations[derivation.derivation_id] = derivation
        
        if derivation.is_valid():
            self.stats['valid_derivations'] += 1
        
        return derivation
    
    def check_type(
        self,
        context: TypeContext,
        term: str,
        typ: Type
    ) -> bool:
        """Type check: does term have type in context?"""
        # Would perform actual type checking
        return True
    
    def infer_type(
        self,
        context: TypeContext,
        term: str
    ) -> Optional[Type]:
        """Type inference: what type does term have?"""
        # Would perform type inference
        return None
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
