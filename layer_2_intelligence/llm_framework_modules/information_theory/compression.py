"""
Data Compression
================

Compression algorithms and rate-distortion theory.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class DataCompression:
    """
    Data compression
    
    Reduce size while preserving information
    """
    
    compression_id: str
    
    # Original and compressed sizes
    original_size: int = 0
    compressed_size: int = 0
    
    def __post_init__(self):
        if not self.compression_id:
            self.compression_id = f"compression_{uuid.uuid4().hex[:8]}"
    
    def compression_ratio(self) -> float:
        """
        original / compressed
        """
        if self.compressed_size == 0:
            return 1.0
        return self.original_size / self.compressed_size
    
    def space_savings(self) -> float:
        """
        (original - compressed) / original
        """
        if self.original_size == 0:
            return 0.0
        return (self.original_size - self.compressed_size) / self.original_size


@dataclass
class LosslessCompression:
    """
    Lossless compression
    
    Perfect reconstruction
    """
    
    lossless_id: str
    entropy: float
    
    def __post_init__(self):
        if not self.lossless_id:
            self.lossless_id = f"lossless_{uuid.uuid4().hex[:8]}"
    
    def minimum_rate(self) -> float:
        """
        R ≥ H(X)
        """
        return self.entropy
    
    def is_reversible(self) -> bool:
        """Perfect reconstruction"""
        return True


@dataclass
class LossyCompression:
    """
    Lossy compression
    
    Allow distortion for better compression
    """
    
    lossy_id: str
    distortion_threshold: float
    
    def __post_init__(self):
        if not self.lossy_id:
            self.lossy_id = f"lossy_{uuid.uuid4().hex[:8]}"
    
    def rate_distortion_tradeoff(self) -> str:
        """
        Lower rate ⟹ higher distortion
        """
        return "R(D) = min I(X; X̂)"


@dataclass
class RateDistortion:
    """
    Rate-distortion theory
    
    R(D) = minimum rate for distortion ≤ D
    """
    
    rate_distortion_id: str
    distortion_measure: str
    
    def __post_init__(self):
        if not self.rate_distortion_id:
            self.rate_distortion_id = f"rate_dist_{uuid.uuid4().hex[:8]}"
    
    def rate_function(self, distortion: float) -> float:
        """
        R(D) = min_{p(x̂|x): E[d(X,X̂)]≤D} I(X; X̂)
        """
        return 0.0
    
    def is_convex(self) -> bool:
        """R(D) is convex in D"""
        return True
    
    def is_decreasing(self) -> bool:
        """R(D) decreases with D"""
        return True


@dataclass
class UniversalCoding:
    """
    Universal source coding
    
    Works well without knowing distribution
    """
    
    universal_id: str
    
    def __post_init__(self):
        if not self.universal_id:
            self.universal_id = f"universal_{uuid.uuid4().hex[:8]}"
    
    def asymptotic_optimality(self) -> str:
        """
        L/n → H as n → ∞
        """
        return "Asymptotically optimal"


@dataclass
class LempelZiv:
    """
    Lempel-Ziv compression
    
    Dictionary-based compression
    """
    
    lz_id: str
    
    # Dictionary of patterns
    dictionary: Dict[str, int] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.lz_id:
            self.lz_id = f"lz_{uuid.uuid4().hex[:8]}"
    
    def build_dictionary(self, data: str) -> None:
        """
        Build dictionary of repeated patterns
        """
        pass
    
    def compress(self, data: str) -> List[int]:
        """
        Replace patterns with dictionary indices
        """
        return []
    
    def is_universal(self) -> bool:
        """
        Universal for stationary ergodic sources
        """
        return True


__all__ = [
    'DataCompression',
    'LosslessCompression',
    'LossyCompression',
    'RateDistortion',
    'UniversalCoding',
    'LempelZiv',
]
