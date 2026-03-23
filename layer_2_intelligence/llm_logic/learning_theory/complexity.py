"""
Computational Complexity of Learning
=====================================

Complexity and hardness of learning problems.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
import uuid


@dataclass
class ComputationalComplexity:
    """
    Computational complexity of learning
    
    Time and space requirements
    """
    
    complexity_id: str
    
    def __post_init__(self):
        if not self.complexity_id:
            self.complexity_id = f"complexity_{uuid.uuid4().hex[:8]}"
    
    def efficient_learning(self) -> str:
        """
        Efficiently PAC learnable
        
        PAC learnable in polynomial time
        """
        return "Efficient: polynomial time PAC learning"


@dataclass
class TimeComplexity:
    """
    Time complexity of learning algorithm
    
    T(m, n) where m = samples, n = dimension
    """
    
    time_id: str
    
    # Complexity function
    complexity: str = "O(m·n)"
    
    def __post_init__(self):
        if not self.time_id:
            self.time_id = f"time_{uuid.uuid4().hex[:8]}"
    
    def is_polynomial(self) -> bool:
        """Check if polynomial time"""
        # Simplified check
        return "poly" in self.complexity.lower() or "^" in self.complexity
    
    def is_efficient(self) -> bool:
        """
        Efficient if polynomial in m, n, 1/ε, 1/δ
        """
        return self.is_polynomial()


@dataclass
class SpaceComplexity:
    """
    Space complexity
    
    Memory requirements
    """
    
    space_id: str
    
    # Space complexity
    complexity: str = "O(m + n)"
    
    def __post_init__(self):
        if not self.space_id:
            self.space_id = f"space_{uuid.uuid4().hex[:8]}"


@dataclass
class LearnabilityComplexity:
    """
    Learnability complexity classes
    
    Analogous to P, NP for learning
    """
    
    learn_comp_id: str
    
    def __post_init__(self):
        if not self.learn_comp_id:
            self.learn_comp_id = f"learn_comp_{uuid.uuid4().hex[:8]}"
    
    def pac_class(self) -> str:
        """
        PAC
        
        Learnable with polynomial samples
        """
        return "PAC: poly sample complexity"
    
    def efficient_pac_class(self) -> str:
        """
        Efficient PAC
        
        PAC + polynomial time
        """
        return "Efficient PAC: poly samples + poly time"
    
    def representation_independence(self) -> str:
        """
        Representation-independent learning
        
        Learn without knowing representation
        """
        return "Rep-independent: learn any representation of concept"


@dataclass
class HardnessOfLearning:
    """
    Hardness of learning
    
    Computational intractability
    """
    
    hardness_id: str
    
    def __post_init__(self):
        if not self.hardness_id:
            self.hardness_id = f"hardness_{uuid.uuid4().hex[:8]}"
    
    def np_hardness(self) -> str:
        """
        NP-hard learning problems
        
        Learning as hard as NP-complete problems
        """
        return "NP-hard: learning DNF, neural nets with few nodes"
    
    def improper_learning(self) -> str:
        """
        Improper learning
        
        Learner can use different hypothesis class
        """
        return "Improper: learn H using different class H'"
    
    def proper_vs_improper(self) -> str:
        """
        Proper vs improper learning
        
        Some classes easier with improper learning
        """
        return "Improper can be easier: DNF learnable by CNF"


@dataclass
class CryptographicHardness:
    """
    Cryptographic hardness assumptions
    
    Learning hardness from cryptography
    """
    
    crypto_id: str
    
    def __post_init__(self):
        if not self.crypto_id:
            self.crypto_id = f"crypto_{uuid.uuid4().hex[:8]}"
    
    def one_way_functions(self) -> str:
        """
        One-way functions
        
        Easy to compute, hard to invert
        """
        return "OWF: f easy, f^(-1) hard"
    
    def learning_parities_with_noise(self) -> str:
        """
        Learning parity with noise (LPN)
        
        Hard problem for learning
        """
        return "LPN: learn parity function with noise"
    
    def hardness_of_learning_from_crypto(self) -> str:
        """
        Learning hardness from crypto
        
        If OWF exist, some classes not efficiently learnable
        """
        return "OWF ⇒ ∃ classes not efficiently PAC learnable"


__all__ = [
    'ComputationalComplexity',
    'TimeComplexity',
    'SpaceComplexity',
    'LearnabilityComplexity',
    'HardnessOfLearning',
    'CryptographicHardness',
]
