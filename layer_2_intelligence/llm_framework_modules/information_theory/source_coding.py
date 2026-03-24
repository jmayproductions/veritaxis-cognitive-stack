"""
Source Coding
=============

Source coding theorems and algorithms.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid
import math


@dataclass
class SourceCoding:
    """
    Source coding (data compression)
    
    Map source symbols to codewords
    """
    
    coding_id: str
    
    # Source alphabet and probabilities
    source: Dict[str, float] = field(default_factory=dict)
    
    # Codebook: symbol -> codeword
    codebook: Dict[str, str] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.coding_id:
            self.coding_id = f"source_{uuid.uuid4().hex[:8]}"
    
    def average_length(self) -> float:
        """
        L = Σ p(x) |c(x)|
        """
        avg_len = 0.0
        for symbol, prob in self.source.items():
            codeword = self.codebook.get(symbol, "")
            avg_len += prob * len(codeword)
        return avg_len
    
    def is_uniquely_decodable(self) -> bool:
        """
        No codeword is prefix of another (prefix-free)
        """
        codewords = list(self.codebook.values())
        for i, c1 in enumerate(codewords):
            for c2 in codewords[i+1:]:
                if c1.startswith(c2) or c2.startswith(c1):
                    return False
        return True


@dataclass
class KraftInequality:
    """
    Kraft inequality
    
    Σ 2^{-ℓᵢ} ≤ 1
    
    Necessary and sufficient for prefix-free codes
    """
    
    kraft_id: str
    lengths: List[int] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.kraft_id:
            self.kraft_id = f"kraft_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        Σ 2^{-ℓᵢ}
        """
        return sum(2**(-length) for length in self.lengths)
    
    def is_satisfied(self) -> bool:
        """
        Σ 2^{-ℓᵢ} ≤ 1
        """
        return self.compute() <= 1.0 + 1e-10


@dataclass
class HuffmanCode:
    """
    Huffman coding
    
    Optimal prefix-free code
    """
    
    huffman_id: str
    
    # Source distribution
    probabilities: Dict[str, float] = field(default_factory=dict)
    
    # Generated code
    codebook: Dict[str, str] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.huffman_id:
            self.huffman_id = f"huffman_{uuid.uuid4().hex[:8]}"
    
    def build_tree(self) -> None:
        """
        Build Huffman tree bottom-up
        """
        # Simplified - would build actual tree
        pass
    
    def is_optimal(self) -> bool:
        """
        Huffman code is optimal prefix-free code
        """
        return True
    
    def average_length_bound(self, entropy: float) -> str:
        """
        H(X) ≤ L < H(X) + 1
        """
        return f"H ≤ L < H + 1"


@dataclass
class ShannonCode:
    """
    Shannon coding
    
    Simple but not always optimal
    """
    
    shannon_id: str
    probabilities: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.shannon_id:
            self.shannon_id = f"shannon_{uuid.uuid4().hex[:8]}"
    
    def codeword_length(self, symbol: str) -> int:
        """
        ℓᵢ = ⌈-log₂ pᵢ⌉
        """
        p = self.probabilities.get(symbol, 1.0)
        if p <= 0:
            return 1
        return math.ceil(-math.log2(p))
    
    def average_length_bound(self) -> str:
        """
        H(X) ≤ L < H(X) + 1
        """
        return "H ≤ L < H + 1"


@dataclass
class ArithmeticCoding:
    """
    Arithmetic coding
    
    Encodes entire message as single number
    """
    
    arithmetic_id: str
    probabilities: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.arithmetic_id:
            self.arithmetic_id = f"arithmetic_{uuid.uuid4().hex[:8]}"
    
    def encode_interval(self, message: List[str]) -> tuple[float, float]:
        """
        Narrow interval [low, high) based on message
        """
        return (0.0, 1.0)
    
    def asymptotic_optimality(self) -> str:
        """
        Approaches entropy rate for long messages
        """
        return "L/n → H as n → ∞"


@dataclass
class SourceCodingTheorem:
    """
    Shannon's source coding theorem
    
    Minimum average codeword length is H(X)
    """
    
    theorem_id: str
    entropy: float
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"source_theorem_{uuid.uuid4().hex[:8]}"
    
    def lower_bound(self) -> float:
        """
        L ≥ H(X)
        """
        return self.entropy
    
    def achievability(self) -> str:
        """
        Can achieve L arbitrarily close to H(X)
        """
        return "∃ code with L < H + ε"


__all__ = [
    'SourceCoding',
    'HuffmanCode',
    'ArithmeticCoding',
    'ShannonCode',
    'KraftInequality',
    'SourceCodingTheorem',
]
