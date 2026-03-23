"""
Channel Theory
==============

Channel capacity and coding theorems.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid
import math


@dataclass
class Channel:
    """
    Communication channel
    
    p(y|x): transition probabilities
    """
    
    channel_id: str
    
    # Input and output alphabets
    input_alphabet: List[str] = field(default_factory=list)
    output_alphabet: List[str] = field(default_factory=list)
    
    # Transition probabilities p(y|x)
    transition: Dict[tuple[str, str], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.channel_id:
            self.channel_id = f"channel_{uuid.uuid4().hex[:8]}"
    
    def get_transition(self, x: str, y: str) -> float:
        """p(y|x)"""
        return self.transition.get((x, y), 0.0)
    
    def is_deterministic(self) -> bool:
        """
        For each x, p(y|x) ∈ {0, 1}
        """
        for prob in self.transition.values():
            if 0 < prob < 1:
                return False
        return True


@dataclass
class BinarySymmetricChannel:
    """
    Binary symmetric channel (BSC)
    
    Flips bit with probability p
    """
    
    bsc_id: str
    crossover_probability: float  # p
    
    def __post_init__(self):
        if not self.bsc_id:
            self.bsc_id = f"bsc_{uuid.uuid4().hex[:8]}"
    
    def capacity(self) -> float:
        """
        C = 1 - H(p)
        where H(p) = -p log₂ p - (1-p) log₂(1-p)
        """
        p = self.crossover_probability
        if p <= 0 or p >= 1:
            return 0.0
        h_p = -p * math.log2(p) - (1-p) * math.log2(1-p)
        return 1 - h_p
    
    def error_probability(self) -> float:
        """Probability of bit flip"""
        return self.crossover_probability


@dataclass
class ChannelCapacity:
    """
    Channel capacity C
    
    C = max I(X; Y)
    
    Maximum mutual information
    """
    
    capacity_id: str
    channel: Channel
    
    # Capacity value
    value: Optional[float] = None
    
    def __post_init__(self):
        if not self.capacity_id:
            self.capacity_id = f"capacity_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        C = max_{p(x)} I(X; Y)
        """
        if self.value is not None:
            return self.value
        return 0.0
    
    def units(self) -> str:
        """Bits per channel use"""
        return "bits/channel use"


@dataclass
class NoisyChannel:
    """
    Noisy channel with errors
    
    Models real communication systems
    """
    
    noisy_id: str
    channel: Channel
    noise_level: float
    
    def __post_init__(self):
        if not self.noisy_id:
            self.noisy_id = f"noisy_{uuid.uuid4().hex[:8]}"
    
    def error_rate(self) -> float:
        """Average error probability"""
        return self.noise_level
    
    def reliability(self) -> float:
        """1 - error_rate"""
        return 1.0 - self.noise_level


@dataclass
class ShannonTheorem:
    """
    Shannon's channel coding theorem
    
    Reliable communication at rate R < C
    """
    
    theorem_id: str
    capacity: float
    rate: float
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"shannon_theorem_{uuid.uuid4().hex[:8]}"
    
    def is_achievable(self) -> bool:
        """
        R < C ⟹ arbitrarily reliable communication
        """
        return self.rate < self.capacity
    
    def converse(self) -> str:
        """
        R > C ⟹ error probability bounded away from 0
        """
        return "R > C ⟹ Pe > 0"


@dataclass
class ChannelCodingTheorem:
    """
    Channel coding theorem details
    
    Existence of good codes
    """
    
    coding_theorem_id: str
    capacity: float
    block_length: int
    
    def __post_init__(self):
        if not self.coding_theorem_id:
            self.coding_theorem_id = f"coding_theorem_{uuid.uuid4().hex[:8]}"
    
    def achievable_rate(self) -> str:
        """
        For any R < C and any ε > 0,
        ∃ code with Pe < ε for large n
        """
        return "Achievable rate R < C"
    
    def random_coding(self) -> str:
        """
        Random codes achieve capacity
        """
        return "Random coding argument"


__all__ = [
    'Channel',
    'BinarySymmetricChannel',
    'ChannelCapacity',
    'ShannonTheorem',
    'NoisyChannel',
    'ChannelCodingTheorem',
]
