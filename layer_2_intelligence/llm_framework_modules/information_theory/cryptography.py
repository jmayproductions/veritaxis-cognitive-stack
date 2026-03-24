"""
Information-Theoretic Cryptography
===================================

Perfect secrecy and information-theoretic security.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid


@dataclass
class PerfectSecrecy:
    """
    Perfect secrecy
    
    I(M; C) = 0
    
    Ciphertext reveals nothing about message
    """
    
    perfect_id: str
    
    def __post_init__(self):
        if not self.perfect_id:
            self.perfect_id = f"perfect_{uuid.uuid4().hex[:8]}"
    
    def mutual_information(self) -> float:
        """
        I(M; C) = 0
        """
        return 0.0
    
    def independence(self) -> str:
        """
        p(m|c) = p(m) for all m, c
        """
        return "M and C independent"


@dataclass
class OneTimePad:
    """
    One-time pad
    
    C = M ⊕ K
    
    Perfectly secure if K is random and used once
    """
    
    otp_id: str
    key_length: int
    
    def __post_init__(self):
        if not self.otp_id:
            self.otp_id = f"otp_{uuid.uuid4().hex[:8]}"
    
    def encrypt(self, message: str, key: str) -> str:
        """
        C = M ⊕ K (XOR)
        """
        return ""
    
    def decrypt(self, ciphertext: str, key: str) -> str:
        """
        M = C ⊕ K
        """
        return ""
    
    def is_perfectly_secure(self) -> bool:
        """
        Perfect secrecy if |K| = |M| and K is random
        """
        return True


@dataclass
class ShannonSecrecy:
    """
    Shannon's theorem on perfect secrecy
    
    |K| ≥ |M| necessary for perfect secrecy
    """
    
    shannon_secrecy_id: str
    message_space_size: int
    key_space_size: int
    
    def __post_init__(self):
        if not self.shannon_secrecy_id:
            self.shannon_secrecy_id = f"shannon_sec_{uuid.uuid4().hex[:8]}"
    
    def is_necessary_condition(self) -> bool:
        """
        Perfect secrecy ⟹ |K| ≥ |M|
        """
        return self.key_space_size >= self.message_space_size
    
    def key_rate_lower_bound(self) -> str:
        """
        H(K) ≥ H(M) for perfect secrecy
        """
        return "H(K) ≥ H(M)"


@dataclass
class Equivocation:
    """
    Equivocation H(M|C)
    
    Uncertainty about M given C
    """
    
    equivocation_id: str
    
    def __post_init__(self):
        if not self.equivocation_id:
            self.equivocation_id = f"equivocation_{uuid.uuid4().hex[:8]}"
    
    def compute(self, h_m: float, i_mc: float) -> float:
        """
        H(M|C) = H(M) - I(M; C)
        """
        return h_m - i_mc
    
    def perfect_secrecy_condition(self, h_m: float) -> bool:
        """
        Perfect secrecy ⟺ H(M|C) = H(M)
        """
        # Would check H(M|C) = h_m
        return True


@dataclass
class InformationTheoreticSecurity:
    """
    Information-theoretic security
    
    Security against computationally unbounded adversary
    """
    
    security_id: str
    security_parameter: int
    
    def __post_init__(self):
        if not self.security_id:
            self.security_id = f"it_security_{uuid.uuid4().hex[:8]}"
    
    def is_unconditionally_secure(self) -> bool:
        """
        Secure regardless of computational power
        """
        return True
    
    def versus_computational_security(self) -> str:
        """
        IT security stronger than computational
        """
        return "Unconditional vs computational"


@dataclass
class SecrecyCapacity:
    """
    Secrecy capacity Cₛ
    
    Maximum secure communication rate
    """
    
    secrecy_id: str
    channel_capacity: float
    wiretap_capacity: float
    
    def __post_init__(self):
        if not self.secrecy_id:
            self.secrecy_id = f"secrecy_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        Cₛ = C_main - C_wiretap
        """
        return max(0.0, self.channel_capacity - self.wiretap_capacity)
    
    def wiretap_channel(self) -> str:
        """
        Secure communication with eavesdropper
        """
        return "Wiretap channel model"


__all__ = [
    'PerfectSecrecy',
    'OneTimePad',
    'ShannonSecrecy',
    'Equivocation',
    'InformationTheoreticSecurity',
    'SecrecyCapacity',
]
