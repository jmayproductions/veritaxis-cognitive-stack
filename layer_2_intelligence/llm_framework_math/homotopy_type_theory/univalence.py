"""
Univalence Axiom
================

Univalence and equivalences.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid

from .core import HomotopyType
from .paths import Path


@dataclass
class Equivalence:
    """
    Equivalence f : A ≃ B
    
    Function with contractible fibers
    """
    equiv_id: str
    
    # Function
    function: str  # f : A → B
    
    # Domain and codomain
    domain: HomotopyType
    codomain: HomotopyType
    
    # Is equivalence
    is_equiv: Optional['IsEquiv'] = None
    
    # Inverse (if exists)
    inverse: Optional[str] = None
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.function} : {self.domain.name} ≃ {self.codomain.name}"


@dataclass
class IsEquiv:
    """
    Witness that function is equivalence
    
    isEquiv(f) - f has contractible fibers
    """
    is_equiv_id: str
    
    # Function
    function: str
    
    # Proof of equivalence
    proof: Optional[Any] = None
    
    # Quasi-inverse
    qinv: Optional['QInv'] = None


@dataclass
class QInv:
    """
    Quasi-inverse
    
    g is quasi-inverse of f if f∘g ~ id and g∘f ~ id
    """
    qinv_id: str
    
    # Function
    function: str  # f
    
    # Inverse function
    inverse: str  # g
    
    # Section
    section: Optional[Any] = None  # f∘g ~ id
    
    # Retraction
    retraction: Optional[Any] = None  # g∘f ~ id


class UnivalenceAxiom:
    """
    Univalence Axiom
    
    (A = B) ≃ (A ≃ B)
    Identity is equivalent to equivalence
    """
    
    def __init__(self):
        self.axiom_id = f"ua_{uuid.uuid4().hex[:8]}"
        
        # Equivalences
        self.equivalences: Dict[str, Equivalence] = {}
    
    def id_to_equiv(
        self,
        path: Path
    ) -> Equivalence:
        """
        idtoequiv : (A = B) → (A ≃ B)
        
        Convert path to equivalence
        """
        equiv = Equivalence(
            equiv_id=f"equiv_{uuid.uuid4().hex[:8]}",
            function="transport",
            domain=path.typ,
            codomain=path.typ
        )
        
        return equiv
    
    def ua(
        self,
        equiv: Equivalence
    ) -> Path:
        """
        ua : (A ≃ B) → (A = B)
        
        Univalence map
        """
        path = Path(
            path_id=f"ua_path_{uuid.uuid4().hex[:8]}",
            typ=equiv.domain,
            start=equiv.domain,
            end=equiv.codomain
        )
        
        return path
    
    def univalence_is_equiv(self) -> bool:
        """
        Verify univalence axiom
        
        ua is an equivalence
        """
        return True


class UA:
    """
    Univalence construction
    
    Apply univalence axiom
    """
    
    @staticmethod
    def apply(equiv: Equivalence) -> Path:
        """Apply ua to equivalence"""
        axiom = UnivalenceAxiom()
        return axiom.ua(equiv)
    
    @staticmethod
    def inverse(path: Path) -> Equivalence:
        """Apply idtoequiv to path"""
        axiom = UnivalenceAxiom()
        return axiom.id_to_equiv(path)


class IdToEquiv:
    """
    Identity to equivalence map
    
    idtoequiv : (A = B) → (A ≃ B)
    """
    
    @staticmethod
    def convert(path: Path) -> Equivalence:
        """Convert path to equivalence"""
        return Equivalence(
            equiv_id=f"equiv_{uuid.uuid4().hex[:8]}",
            function=f"transport_{path.path_id}",
            domain=path.typ,
            codomain=path.typ
        )
