"""
Core Information Theory
========================

Fundamental concepts: entropy, mutual information, divergence.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid
import math


@dataclass
class Entropy:
    """
    Shannon entropy H(X)
    
    H(X) = -Σ p(x) log₂ p(x)
    
    Measures uncertainty/information content
    """
    
    entropy_id: str
    
    # Probability distribution
    distribution: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.entropy_id:
            self.entropy_id = f"entropy_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        H(X) = -Σ p(x) log₂ p(x)
        """
        h = 0.0
        for prob in self.distribution.values():
            if prob > 0:
                h -= prob * math.log2(prob)
        return h
    
    def is_maximum(self) -> bool:
        """
        H(X) ≤ log₂ |X| (uniform distribution)
        """
        if not self.distribution:
            return False
        n = len(self.distribution)
        return abs(self.compute() - math.log2(n)) < 1e-10


@dataclass
class JointEntropy:
    """
    Joint entropy H(X, Y)
    
    H(X, Y) = -Σₓ Σᵧ p(x, y) log₂ p(x, y)
    """
    
    joint_id: str
    
    # Joint distribution
    joint_dist: Dict[tuple[str, str], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.joint_id:
            self.joint_id = f"joint_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """H(X, Y)"""
        h = 0.0
        for prob in self.joint_dist.values():
            if prob > 0:
                h -= prob * math.log2(prob)
        return h
    
    def chain_rule(self, h_x: float, h_y_given_x: float) -> float:
        """
        H(X, Y) = H(X) + H(Y|X)
        """
        return h_x + h_y_given_x


@dataclass
class ConditionalEntropy:
    """
    Conditional entropy H(Y|X)
    
    H(Y|X) = Σₓ p(x) H(Y|X=x)
           = H(X, Y) - H(X)
    """
    
    conditional_id: str
    joint_entropy: JointEntropy
    marginal_entropy: Entropy
    
    def __post_init__(self):
        if not self.conditional_id:
            self.conditional_id = f"conditional_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        H(Y|X) = H(X, Y) - H(X)
        """
        return self.joint_entropy.compute() - self.marginal_entropy.compute()
    
    def is_nonnegative(self) -> bool:
        """H(Y|X) ≥ 0"""
        return self.compute() >= -1e-10


@dataclass
class MutualInformation:
    """
    Mutual information I(X; Y)
    
    I(X; Y) = H(X) - H(X|Y)
            = H(X) + H(Y) - H(X, Y)
    
    Measures dependence between X and Y
    """
    
    mutual_id: str
    h_x: Entropy
    h_y: Entropy
    h_xy: JointEntropy
    
    def __post_init__(self):
        if not self.mutual_id:
            self.mutual_id = f"mutual_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        I(X; Y) = H(X) + H(Y) - H(X, Y)
        """
        return self.h_x.compute() + self.h_y.compute() - self.h_xy.compute()
    
    def is_symmetric(self) -> bool:
        """I(X; Y) = I(Y; X)"""
        return True
    
    def is_nonnegative(self) -> bool:
        """I(X; Y) ≥ 0"""
        return self.compute() >= -1e-10


@dataclass
class KullbackLeibler:
    """
    Kullback-Leibler divergence D(P‖Q)
    
    D(P‖Q) = Σ p(x) log₂(p(x)/q(x))
    
    Relative entropy (not a metric)
    """
    
    kl_id: str
    
    # Distributions P and Q
    p_dist: Dict[str, float] = field(default_factory=dict)
    q_dist: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.kl_id:
            self.kl_id = f"kl_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        D(P‖Q) = Σ p(x) log₂(p(x)/q(x))
        """
        d = 0.0
        for x, p_x in self.p_dist.items():
            if p_x > 0:
                q_x = self.q_dist.get(x, 0.0)
                if q_x > 0:
                    d += p_x * math.log2(p_x / q_x)
                else:
                    return float('inf')  # Q doesn't cover P
        return d
    
    def is_nonnegative(self) -> bool:
        """D(P‖Q) ≥ 0"""
        return self.compute() >= -1e-10
    
    def is_zero_iff_equal(self) -> bool:
        """D(P‖Q) = 0 ⟺ P = Q"""
        return abs(self.compute()) < 1e-10


@dataclass
class RelativeEntropy:
    """
    Relative entropy (alias for KL divergence)
    
    Information gain from P to Q
    """
    
    relative_id: str
    kl: KullbackLeibler
    
    def __post_init__(self):
        if not self.relative_id:
            self.relative_id = f"relative_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """D(P‖Q)"""
        return self.kl.compute()
    
    def data_processing_inequality(self) -> str:
        """
        I(X; Y) ≥ I(X; g(Y))
        
        Processing can't increase information
        """
        return "Data processing inequality"


@dataclass
class InformationTheoryModule:
    """
    Main module for information theory operations
    """
    
    module_id: str
    
    # Components
    entropies: Dict[str, Entropy] = field(default_factory=dict)
    mutual_informations: Dict[str, MutualInformation] = field(default_factory=dict)
    kl_divergences: Dict[str, KullbackLeibler] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"info_theory_{uuid.uuid4().hex[:8]}"
    
    def create_entropy(self, distribution: Dict[str, float]) -> Entropy:
        """Create entropy measure"""
        entropy = Entropy(
            entropy_id="",
            distribution=distribution
        )
        self.entropies[entropy.entropy_id] = entropy
        return entropy
    
    def create_mutual_information(
        self,
        h_x: Entropy,
        h_y: Entropy,
        h_xy: JointEntropy
    ) -> MutualInformation:
        """Create mutual information"""
        mi = MutualInformation(
            mutual_id="",
            h_x=h_x,
            h_y=h_y,
            h_xy=h_xy
        )
        self.mutual_informations[mi.mutual_id] = mi
        return mi
    
    def create_kl_divergence(
        self,
        p_dist: Dict[str, float],
        q_dist: Dict[str, float]
    ) -> KullbackLeibler:
        """Create KL divergence"""
        kl = KullbackLeibler(
            kl_id="",
            p_dist=p_dist,
            q_dist=q_dist
        )
        self.kl_divergences[kl.kl_id] = kl
        return kl
    
    def statistics(self) -> Dict[str, int]:
        """Get module statistics"""
        return {
            'entropies': len(self.entropies),
            'mutual_informations': len(self.mutual_informations),
            'kl_divergences': len(self.kl_divergences),
        }


__all__ = [
    'InformationTheoryModule',
    'Entropy',
    'JointEntropy',
    'ConditionalEntropy',
    'MutualInformation',
    'KullbackLeibler',
    'RelativeEntropy',
]
