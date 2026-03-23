"""
Common Probability Distributions
=================================

Standard discrete and continuous distributions.
"""

from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
import math
import uuid


@dataclass
class BernoulliDistribution:
    """
    Bernoulli distribution Ber(p)
    
    P(X = 1) = p, P(X = 0) = 1-p
    """
    
    dist_id: str
    p: float = 0.5  # Success probability
    
    def __post_init__(self):
        if not self.dist_id:
            self.dist_id = f"bernoulli_{uuid.uuid4().hex[:8]}"
        if not (0 <= self.p <= 1):
            raise ValueError("p must be in [0,1]")
    
    def pmf(self, x: int) -> float:
        """
        P(X = x) = p^x(1-p)^{1-x} for x ∈ {0,1}
        """
        if x == 1:
            return self.p
        elif x == 0:
            return 1 - self.p
        return 0.0
    
    def mean(self) -> float:
        """E[X] = p"""
        return self.p
    
    def variance(self) -> float:
        """Var(X) = p(1-p)"""
        return self.p * (1 - self.p)


@dataclass
class BinomialDistribution:
    """
    Binomial distribution Bin(n, p)
    
    Number of successes in n independent Bernoulli trials
    """
    
    dist_id: str
    n: int = 1  # Number of trials
    p: float = 0.5  # Success probability
    
    def __post_init__(self):
        if not self.dist_id:
            self.dist_id = f"binomial_{uuid.uuid4().hex[:8]}"
        if self.n < 0:
            raise ValueError("n must be non-negative")
        if not (0 <= self.p <= 1):
            raise ValueError("p must be in [0,1]")
    
    def pmf(self, k: int) -> float:
        """
        P(X = k) = C(n,k) p^k (1-p)^{n-k}
        """
        if k < 0 or k > self.n:
            return 0.0
        
        # Binomial coefficient C(n,k)
        coefficient = math.comb(self.n, k)
        return coefficient * (self.p ** k) * ((1 - self.p) ** (self.n - k))
    
    def mean(self) -> float:
        """E[X] = np"""
        return self.n * self.p
    
    def variance(self) -> float:
        """Var(X) = np(1-p)"""
        return self.n * self.p * (1 - self.p)


@dataclass
class PoissonDistribution:
    """
    Poisson distribution Pois(λ)
    
    Number of events in fixed time interval
    """
    
    dist_id: str
    lambda_rate: float = 1.0  # Rate parameter λ
    
    def __post_init__(self):
        if not self.dist_id:
            self.dist_id = f"poisson_{uuid.uuid4().hex[:8]}"
        if self.lambda_rate <= 0:
            raise ValueError("λ must be positive")
    
    def pmf(self, k: int) -> float:
        """
        P(X = k) = (λ^k e^{-λ}) / k!
        """
        if k < 0:
            return 0.0
        
        return (self.lambda_rate ** k) * math.exp(-self.lambda_rate) / math.factorial(k)
    
    def mean(self) -> float:
        """E[X] = λ"""
        return self.lambda_rate
    
    def variance(self) -> float:
        """Var(X) = λ"""
        return self.lambda_rate


@dataclass
class UniformDistribution:
    """
    Uniform distribution U(a, b)
    
    Constant density on interval [a,b]
    """
    
    dist_id: str
    a: float = 0.0  # Lower bound
    b: float = 1.0  # Upper bound
    
    def __post_init__(self):
        if not self.dist_id:
            self.dist_id = f"uniform_{uuid.uuid4().hex[:8]}"
        if self.a >= self.b:
            raise ValueError("a must be less than b")
    
    def pdf(self, x: float) -> float:
        """
        f(x) = 1/(b-a) for x ∈ [a,b], 0 otherwise
        """
        if self.a <= x <= self.b:
            return 1.0 / (self.b - self.a)
        return 0.0
    
    def cdf(self, x: float) -> float:
        """
        F(x) = (x-a)/(b-a) for x ∈ [a,b]
        """
        if x < self.a:
            return 0.0
        elif x > self.b:
            return 1.0
        return (x - self.a) / (self.b - self.a)
    
    def mean(self) -> float:
        """E[X] = (a+b)/2"""
        return (self.a + self.b) / 2.0
    
    def variance(self) -> float:
        """Var(X) = (b-a)²/12"""
        return ((self.b - self.a) ** 2) / 12.0


@dataclass
class NormalDistribution:
    """
    Normal distribution N(μ, σ²)
    
    Gaussian distribution
    """
    
    dist_id: str
    mu: float = 0.0  # Mean
    sigma: float = 1.0  # Standard deviation
    
    def __post_init__(self):
        if not self.dist_id:
            self.dist_id = f"normal_{uuid.uuid4().hex[:8]}"
        if self.sigma <= 0:
            raise ValueError("σ must be positive")
    
    def pdf(self, x: float) -> float:
        """
        f(x) = (1/(σ√(2π))) exp(-(x-μ)²/(2σ²))
        """
        coefficient = 1.0 / (self.sigma * math.sqrt(2 * math.pi))
        exponent = -((x - self.mu) ** 2) / (2 * self.sigma ** 2)
        return coefficient * math.exp(exponent)
    
    def mean(self) -> float:
        """E[X] = μ"""
        return self.mu
    
    def variance(self) -> float:
        """Var(X) = σ²"""
        return self.sigma ** 2
    
    def standard_normal(self) -> 'NormalDistribution':
        """
        Z = (X - μ)/σ ~ N(0,1)
        """
        return NormalDistribution(dist_id="", mu=0.0, sigma=1.0)


@dataclass
class ExponentialDistribution:
    """
    Exponential distribution Exp(λ)
    
    Time until first event in Poisson process
    """
    
    dist_id: str
    lambda_rate: float = 1.0  # Rate parameter
    
    def __post_init__(self):
        if not self.dist_id:
            self.dist_id = f"exponential_{uuid.uuid4().hex[:8]}"
        if self.lambda_rate <= 0:
            raise ValueError("λ must be positive")
    
    def pdf(self, x: float) -> float:
        """
        f(x) = λe^{-λx} for x ≥ 0
        """
        if x < 0:
            return 0.0
        return self.lambda_rate * math.exp(-self.lambda_rate * x)
    
    def cdf(self, x: float) -> float:
        """
        F(x) = 1 - e^{-λx} for x ≥ 0
        """
        if x < 0:
            return 0.0
        return 1 - math.exp(-self.lambda_rate * x)
    
    def mean(self) -> float:
        """E[X] = 1/λ"""
        return 1.0 / self.lambda_rate
    
    def variance(self) -> float:
        """Var(X) = 1/λ²"""
        return 1.0 / (self.lambda_rate ** 2)
    
    def memoryless_property(self) -> str:
        """
        P(X > s+t | X > s) = P(X > t)
        """
        return "Exponential distribution is memoryless"


__all__ = [
    'BernoulliDistribution',
    'BinomialDistribution',
    'PoissonDistribution',
    'UniformDistribution',
    'NormalDistribution',
    'ExponentialDistribution',
]
