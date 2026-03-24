"""
Fibrations
==========

Fibrations and fiber types in HoTT.
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid

from .core import HomotopyType, isContr
from .paths import Path


@dataclass
class Fibration:
    """
    Fibration P over B
    
    Type family P : B → Type
    """
    
    fibration_id: str
    base_type: HomotopyType
    fiber_family: str  # Name of fiber family
    
    # Fibers over points
    fibers: Dict[str, 'FiberType'] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.fibration_id:
            self.fibration_id = f"fibration_{uuid.uuid4().hex[:8]}"
    
    def add_fiber(self, point: str, fiber: 'FiberType'):
        """Add fiber over point"""
        self.fibers[point] = fiber
    
    def get_fiber(self, point: str) -> Optional['FiberType']:
        """Get fiber over point"""
        return self.fibers.get(point)


@dataclass
class FiberType(HomotopyType):
    """
    Fiber P(b) over point b
    
    The type of elements over b
    """
    
    def __init__(self, fibration: Fibration, point: str):
        super().__init__(
            type_id=f"fiber_{uuid.uuid4().hex[:8]}",
            name=f"{fibration.fiber_family}({point})"
        )
        
        self.fibration = fibration
        self.base_point = point
        
        # Elements in fiber
        self.elements: List[str] = []
    
    def add_element(self, element: str):
        """Add element to fiber"""
        self.elements.append(element)


@dataclass
class TotalSpace(HomotopyType):
    """
    Total space Σ(b:B).P(b)
    
    Dependent sum of fibration
    """
    
    def __init__(self, fibration: Fibration):
        super().__init__(
            type_id=f"total_{uuid.uuid4().hex[:8]}",
            name=f"Σ({fibration.base_type.name}).{fibration.fiber_family}"
        )
        
        self.fibration = fibration
        
        # Elements (b, p) where p : P(b)
        self.elements: List[tuple[str, str]] = []
    
    def add_element(self, base_point: str, fiber_element: str):
        """Add element to total space"""
        self.elements.append((base_point, fiber_element))
    
    def project_to_base(self) -> List[str]:
        """Project to base space"""
        return [base for base, _ in self.elements]


@dataclass
class FiberProduct:
    """
    Fiber product P ×_B Q
    
    Pullback of fibrations P, Q over B
    """
    
    product_id: str
    fibration_p: Fibration
    fibration_q: Fibration
    
    # Elements (p, q) where p : P(b), q : Q(b)
    elements: List[tuple[str, str, str]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.product_id:
            self.product_id = f"fiber_product_{uuid.uuid4().hex[:8]}"
        
        # Verify same base
        if self.fibration_p.base_type != self.fibration_q.base_type:
            raise ValueError("Fibrations must have same base")
    
    def add_element(self, base_point: str, p_element: str, q_element: str):
        """Add element to fiber product"""
        self.elements.append((base_point, p_element, q_element))
    
    def project_to_p(self) -> List[tuple[str, str]]:
        """Project to P"""
        return [(b, p) for b, p, _ in self.elements]
    
    def project_to_q(self) -> List[tuple[str, str]]:
        """Project to Q"""
        return [(b, q) for b, _, q in self.elements]


@dataclass
class Pullback:
    """
    Pullback A ×_C B
    
    Universal property for commuting square
    """
    
    pullback_id: str
    type_a: HomotopyType
    type_b: HomotopyType
    type_c: HomotopyType
    map_f: str  # f : A → C
    map_g: str  # g : B → C
    
    # Elements (a, b, p) where p : f(a) = g(b)
    elements: List[tuple[str, str, Path]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.pullback_id:
            self.pullback_id = f"pullback_{uuid.uuid4().hex[:8]}"
    
    def add_element(self, a_element: str, b_element: str, path: Path):
        """Add element to pullback"""
        self.elements.append((a_element, b_element, path))
    
    def project_to_a(self) -> List[str]:
        """Project to A"""
        return [a for a, _, _ in self.elements]
    
    def project_to_b(self) -> List[str]:
        """Project to B"""
        return [b for _, b, _ in self.elements]
    
    def verify_commutativity(self) -> bool:
        """Verify square commutes"""
        # All elements must have path f(a) = g(b)
        return all(
            path.start == f"{self.map_f}({a})" and
            path.end == f"{self.map_g}({b})"
            for a, b, path in self.elements
        )


@dataclass
class ContractibleFiber:
    """
    Contractible fiber
    
    Fiber with unique element up to homotopy
    """
    
    cf_id: str
    fibration: Fibration
    base_point: str
    
    # Contractibility witness
    contractibility: Optional[isContr] = None
    
    def __post_init__(self):
        if not self.cf_id:
            self.cf_id = f"cf_{uuid.uuid4().hex[:8]}"
    
    def prove_contractible(self, center: str, contraction: str):
        """Prove fiber is contractible"""
        fiber = self.fibration.get_fiber(self.base_point)
        if not fiber:
            raise ValueError(f"No fiber over {self.base_point}")
        
        self.contractibility = isContr(
            contr_id=f"contr_{self.cf_id}",
            typ=fiber,
            center=center,
            contraction=contraction
        )
    
    def is_contractible(self) -> bool:
        """Check if contractible"""
        return self.contractibility is not None


__all__ = [
    'Fibration',
    'FiberType',
    'TotalSpace',
    'FiberProduct',
    'Pullback',
    'ContractibleFiber',
]
