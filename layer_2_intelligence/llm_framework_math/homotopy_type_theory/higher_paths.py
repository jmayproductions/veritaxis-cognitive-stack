"""
Higher Paths and Homotopies
============================

Higher-dimensional paths and homotopies.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid

from .core import HomotopyType, HomotopyLevel
from .paths import Path


@dataclass
class HigherPath:
    """
    Higher path (n-path)
    
    Path between paths
    """
    higher_path_id: str
    
    # Dimension
    dimension: int
    
    # Type
    typ: HomotopyType
    
    # Endpoints (lower-dimensional paths)
    start_path: Optional[Path] = None
    end_path: Optional[Path] = None
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.dimension}-path in {self.typ.name}"


@dataclass
class TwoPath:
    """
    2-path (path between paths)
    
    α : p =_{a=b} q for p, q : a = b
    """
    two_path_id: str
    
    # Type
    typ: HomotopyType
    
    # 1-paths
    path_p: Path
    path_q: Path
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.path_p.to_string()} = {self.path_q.to_string()}"


@dataclass
class Homotopy:
    """
    Homotopy between functions
    
    H : f ~ g for f, g : A → B
    """
    homotopy_id: str
    
    # Functions
    function_f: str
    function_g: str
    
    # Domain and codomain types
    domain: HomotopyType
    codomain: HomotopyType
    
    # Pointwise paths
    pointwise_paths: Dict[Any, Path] = field(default_factory=dict)
    
    def add_pointwise_path(self, point: Any, path: Path):
        """Add path H(x) : f(x) = g(x)"""
        self.pointwise_paths[point] = path
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{self.function_f} ~ {self.function_g}"


@dataclass
class HigherHomotopy:
    """
    Higher homotopy (homotopy between homotopies)
    
    K : H ≃ H' for H, H' : f ~ g
    """
    higher_homotopy_id: str
    
    # Dimension
    dimension: int
    
    # Base homotopies
    homotopy_h: Optional[Homotopy] = None
    homotopy_h_prime: Optional[Homotopy] = None


@dataclass
class Contractible:
    """
    Contractible type
    
    Type with unique element up to homotopy
    """
    contractible_id: str
    
    # Type
    typ: HomotopyType
    
    # Center
    center: Any
    
    # Contracting homotopy
    contraction: Optional[Homotopy] = None
    
    def verify_contractible(self) -> bool:
        """Verify contractibility"""
        # Type should have h-level -2
        return self.typ.h_level == HomotopyLevel.MINUS_TWO


@dataclass
class Truncation:
    """
    n-truncation ||A||_n
    
    Universal n-type approximation
    """
    truncation_id: str
    
    # Original type
    original_type: HomotopyType
    
    # Truncation level
    level: int
    
    # Truncated type
    truncated_type: Optional[HomotopyType] = None
    
    def __post_init__(self):
        """Create truncated type"""
        if self.truncated_type is None:
            # Determine h-level
            h_level_map = {
                -2: HomotopyLevel.MINUS_TWO,
                -1: HomotopyLevel.MINUS_ONE,
                0: HomotopyLevel.ZERO,
                1: HomotopyLevel.ONE,
                2: HomotopyLevel.TWO
            }
            
            h_level = h_level_map.get(self.level, HomotopyLevel.INFINITY)
            
            self.truncated_type = HomotopyType(
                type_id=f"trunc_{uuid.uuid4().hex[:8]}",
                name=f"||{self.original_type.name}||_{self.level}",
                h_level=h_level,
                is_truncated=True
            )
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"||{self.original_type.name}||_{self.level}"
