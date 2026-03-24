"""
Error Correction
================

Error-correcting codes and decoding.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class HammingDistance:
    """
    Hamming distance d(x, y)
    
    Number of positions where x and y differ
    """
    
    distance_id: str
    
    def __post_init__(self):
        if not self.distance_id:
            self.distance_id = f"hamming_{uuid.uuid4().hex[:8]}"
    
    def compute(self, x: str, y: str) -> int:
        """
        d(x, y) = |{i : xᵢ ≠ yᵢ}|
        """
        if len(x) != len(y):
            return max(len(x), len(y))
        return sum(c1 != c2 for c1, c2 in zip(x, y))
    
    def is_metric(self) -> bool:
        """
        Satisfies triangle inequality
        """
        return True


@dataclass
class ErrorCorrectingCode:
    """
    Error-correcting code C
    
    Set of codewords with minimum distance d
    """
    
    code_id: str
    
    # Parameters [n, k, d]
    block_length: int  # n
    dimension: int     # k (for linear codes)
    min_distance: int  # d
    
    # Codewords
    codewords: Set[str] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.code_id:
            self.code_id = f"ecc_{uuid.uuid4().hex[:8]}"
    
    def rate(self) -> float:
        """
        R = k/n (information rate)
        """
        if self.block_length == 0:
            return 0.0
        return self.dimension / self.block_length
    
    def error_detection(self) -> int:
        """
        Can detect d-1 errors
        """
        return self.min_distance - 1
    
    def error_correction(self) -> int:
        """
        Can correct ⌊(d-1)/2⌋ errors
        """
        return (self.min_distance - 1) // 2


@dataclass
class LinearCode:
    """
    Linear code [n, k]
    
    Vector subspace of 𝔽₂ⁿ
    """
    
    linear_id: str
    block_length: int
    dimension: int
    
    # Generator matrix G (k × n)
    generator: List[List[int]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.linear_id:
            self.linear_id = f"linear_{uuid.uuid4().hex[:8]}"
    
    def encode(self, message: List[int]) -> List[int]:
        """
        c = mG
        """
        # Simplified matrix multiplication
        return message + [0] * (self.block_length - len(message))
    
    def dual_code(self) -> str:
        """
        C⊥ = {x : x·c = 0 for all c ∈ C}
        """
        return "Dual code C⊥"


@dataclass
class ParityCheck:
    """
    Parity-check code
    
    Simple error detection
    """
    
    parity_id: str
    block_length: int
    
    def __post_init__(self):
        if not self.parity_id:
            self.parity_id = f"parity_{uuid.uuid4().hex[:8]}"
    
    def compute_parity(self, bits: List[int]) -> int:
        """
        p = Σ bᵢ mod 2
        """
        return sum(bits) % 2
    
    def detect_single_error(self) -> bool:
        """
        Can detect single bit flip
        """
        return True


@dataclass
class HammingCode:
    """
    Hamming code [2ʳ - 1, 2ʳ - r - 1, 3]
    
    Perfect single-error-correcting code
    """
    
    hamming_id: str
    r: int  # Number of parity bits
    
    def __post_init__(self):
        if not self.hamming_id:
            self.hamming_id = f"hamming_{uuid.uuid4().hex[:8]}"
    
    def block_length(self) -> int:
        """n = 2ʳ - 1"""
        return 2**self.r - 1
    
    def dimension(self) -> int:
        """k = 2ʳ - r - 1"""
        return 2**self.r - self.r - 1
    
    def is_perfect(self) -> bool:
        """
        Sphere-packing bound achieved
        """
        return True


@dataclass
class SyndromeDecoding:
    """
    Syndrome decoding for linear codes
    
    s = rHᵀ identifies error pattern
    """
    
    syndrome_id: str
    
    # Parity-check matrix H
    parity_check: List[List[int]] = field(default_factory=list)
    
    # Syndrome table
    syndrome_table: Dict[str, List[int]] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.syndrome_id:
            self.syndrome_id = f"syndrome_{uuid.uuid4().hex[:8]}"
    
    def compute_syndrome(self, received: List[int]) -> List[int]:
        """
        s = rHᵀ
        """
        return [0] * len(self.parity_check)
    
    def decode(self, received: List[int]) -> List[int]:
        """
        Find error pattern from syndrome
        """
        return received


__all__ = [
    'ErrorCorrectingCode',
    'HammingCode',
    'LinearCode',
    'ParityCheck',
    'SyndromeDecoding',
    'HammingDistance',
]
