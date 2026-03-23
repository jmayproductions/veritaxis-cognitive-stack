"""
Module 168: Probability & Distributions

Provides probability distribution functions including:
- Normal (Gaussian) distribution
- Binomial distribution
- Poisson distribution
- Uniform distribution
- Exponential distribution
- PDF, CDF, quantile, and random sampling functions

Clinical-grade implementation for statistical analysis.
"""

from typing import List, Union, Optional, Callable
from enum import Enum
import math
import random
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_manipulation.data_structures import Series


# ============================================================================
# ENUMERATIONS
# ============================================================================

class DistributionType(Enum):
    """Supported probability distributions"""
    NORMAL = "normal"
    BINOMIAL = "binomial"
    POISSON = "poisson"
    UNIFORM = "uniform"
    EXPONENTIAL = "exponential"


# ============================================================================
# MATHEMATICAL CONSTANTS AND HELPERS
# ============================================================================

PI = math.pi
E = math.e
SQRT_2PI = math.sqrt(2 * PI)


class MathHelpers:
    """Mathematical helper functions"""
    
    @staticmethod
    def factorial(n: int) -> int:
        """Calculate factorial"""
        if n < 0:
            raise ValueError("Factorial undefined for negative numbers")
        if n == 0 or n == 1:
            return 1
        result = 1
        for i in range(2, n + 1):
            result *= i
        return result
    
    @staticmethod
    def combination(n: int, k: int) -> int:
        """Calculate binomial coefficient (n choose k)"""
        if k > n or k < 0:
            return 0
        if k == 0 or k == n:
            return 1
        
        # Use symmetry property
        k = min(k, n - k)
        
        result = 1
        for i in range(k):
            result = result * (n - i) // (i + 1)
        
        return result
    
    @staticmethod
    def erf(x: float) -> float:
        """
        Error function approximation using Abramowitz and Stegun formula
        
        Maximum error: 1.5e-7
        """
        # Constants
        a1 = 0.254829592
        a2 = -0.284496736
        a3 = 1.421413741
        a4 = -1.453152027
        a5 = 1.061405429
        p = 0.3275911
        
        # Save sign
        sign = 1 if x >= 0 else -1
        x = abs(x)
        
        # A&S formula
        t = 1.0 / (1.0 + p * x)
        y = 1.0 - (((((a5 * t + a4) * t) + a3) * t + a2) * t + a1) * t * math.exp(-x * x)
        
        return sign * y


# ============================================================================
# NORMAL DISTRIBUTION
# ============================================================================

class NormalDistribution:
    """
    Normal (Gaussian) distribution.
    
    Parameters:
        mu: Mean (location parameter)
        sigma: Standard deviation (scale parameter)
    """
    
    def __init__(self, mu: float = 0.0, sigma: float = 1.0):
        """
        Initialize normal distribution
        
        Args:
            mu: Mean
            sigma: Standard deviation (must be > 0)
        """
        if sigma <= 0:
            raise ValueError("Standard deviation must be positive")
        
        self.mu = mu
        self.sigma = sigma
    
    def pdf(self, x: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Probability density function
        
        Args:
            x: Value(s) to evaluate
            
        Returns:
            PDF value(s)
        """
        if isinstance(x, (list, tuple)):
            return [self._pdf_single(xi) for xi in x]
        else:
            return self._pdf_single(x)
    
    def _pdf_single(self, x: float) -> float:
        """PDF for single value"""
        z = (x - self.mu) / self.sigma
        return (1.0 / (self.sigma * SQRT_2PI)) * math.exp(-0.5 * z * z)
    
    def cdf(self, x: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Cumulative distribution function
        
        Args:
            x: Value(s) to evaluate
            
        Returns:
            CDF value(s)
        """
        if isinstance(x, (list, tuple)):
            return [self._cdf_single(xi) for xi in x]
        else:
            return self._cdf_single(x)
    
    def _cdf_single(self, x: float) -> float:
        """CDF for single value"""
        z = (x - self.mu) / (self.sigma * math.sqrt(2))
        return 0.5 * (1.0 + MathHelpers.erf(z))
    
    def quantile(self, p: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Quantile function (inverse CDF)
        
        Args:
            p: Probability value(s) (0 to 1)
            
        Returns:
            Quantile value(s)
        """
        if isinstance(p, (list, tuple)):
            return [self._quantile_single(pi) for pi in p]
        else:
            return self._quantile_single(p)
    
    def _quantile_single(self, p: float) -> float:
        """Quantile for single probability using rational approximation"""
        if p <= 0:
            return float('-inf')
        if p >= 1:
            return float('inf')
        
        # Rational approximation for standard normal quantile
        # Coefficients from Peter J. Acklam's algorithm
        a = [
            -3.969683028665376e+01,
             2.209460984245205e+02,
            -2.759285104469687e+02,
             1.383577518672690e+02,
            -3.066479806614716e+01,
             2.506628277459239e+00
        ]
        
        b = [
            -5.447609879822406e+01,
             1.615858368580409e+02,
            -1.556989798598866e+02,
             6.680131188771972e+01,
            -1.328068155288572e+01
        ]
        
        c = [
            -7.784894002430293e-03,
            -3.223964580411365e-01,
            -2.400758277161838e+00,
            -2.549732539343734e+00,
             4.374664141464968e+00,
             2.938163982698783e+00
        ]
        
        d = [
             7.784695709041462e-03,
             3.224671290700398e-01,
             2.445134137142996e+00,
             3.754408661907416e+00
        ]
        
        # Define breakpoints
        p_low = 0.02425
        p_high = 1 - p_low
        
        if p < p_low:
            # Rational approximation for lower region
            q = math.sqrt(-2.0 * math.log(p))
            x = (((((c[0]*q + c[1])*q + c[2])*q + c[3])*q + c[4])*q + c[5]) / \
                ((((d[0]*q + d[1])*q + d[2])*q + d[3])*q + 1.0)
        elif p <= p_high:
            # Rational approximation for central region
            q = p - 0.5
            r = q * q
            x = (((((a[0]*r + a[1])*r + a[2])*r + a[3])*r + a[4])*r + a[5]) * q / \
                (((((b[0]*r + b[1])*r + b[2])*r + b[3])*r + b[4])*r + 1.0)
        else:
            # Rational approximation for upper region
            q = math.sqrt(-2.0 * math.log(1.0 - p))
            x = -(((((c[0]*q + c[1])*q + c[2])*q + c[3])*q + c[4])*q + c[5]) / \
                 ((((d[0]*q + d[1])*q + d[2])*q + d[3])*q + 1.0)
        
        # Transform to desired distribution
        return self.mu + self.sigma * x
    
    def sample(self, size: int = 1) -> Union[float, List[float]]:
        """
        Generate random samples
        
        Args:
            size: Number of samples
            
        Returns:
            Random sample(s)
        """
        samples = [random.gauss(self.mu, self.sigma) for _ in range(size)]
        return samples[0] if size == 1 else samples


# ============================================================================
# BINOMIAL DISTRIBUTION
# ============================================================================

class BinomialDistribution:
    """
    Binomial distribution.
    
    Parameters:
        n: Number of trials
        p: Probability of success
    """
    
    def __init__(self, n: int, p: float):
        """
        Initialize binomial distribution
        
        Args:
            n: Number of trials (must be > 0)
            p: Probability of success (0 <= p <= 1)
        """
        if n <= 0:
            raise ValueError("Number of trials must be positive")
        if not 0 <= p <= 1:
            raise ValueError("Probability must be between 0 and 1")
        
        self.n = n
        self.p = p
    
    def pmf(self, k: Union[int, List[int]]) -> Union[float, List[float]]:
        """
        Probability mass function
        
        Args:
            k: Number of successes
            
        Returns:
            Probability of k successes
        """
        if isinstance(k, (list, tuple)):
            return [self._pmf_single(ki) for ki in k]
        else:
            return self._pmf_single(k)
    
    def _pmf_single(self, k: int) -> float:
        """PMF for single value"""
        if k < 0 or k > self.n:
            return 0.0
        
        # P(X = k) = C(n,k) * p^k * (1-p)^(n-k)
        coef = MathHelpers.combination(self.n, k)
        return coef * (self.p ** k) * ((1 - self.p) ** (self.n - k))
    
    def cdf(self, k: Union[int, List[int]]) -> Union[float, List[float]]:
        """
        Cumulative distribution function
        
        Args:
            k: Number of successes
            
        Returns:
            P(X <= k)
        """
        if isinstance(k, (list, tuple)):
            return [self._cdf_single(ki) for ki in k]
        else:
            return self._cdf_single(k)
    
    def _cdf_single(self, k: int) -> float:
        """CDF for single value"""
        if k < 0:
            return 0.0
        if k >= self.n:
            return 1.0
        
        # Sum PMF values from 0 to k
        return sum(self._pmf_single(i) for i in range(int(k) + 1))
    
    def mean(self) -> float:
        """Expected value"""
        return self.n * self.p
    
    def variance(self) -> float:
        """Variance"""
        return self.n * self.p * (1 - self.p)
    
    def sample(self, size: int = 1) -> Union[int, List[int]]:
        """
        Generate random samples
        
        Args:
            size: Number of samples
            
        Returns:
            Random sample(s)
        """
        samples = []
        for _ in range(size):
            # Count successes in n trials
            successes = sum(1 for _ in range(self.n) if random.random() < self.p)
            samples.append(successes)
        
        return samples[0] if size == 1 else samples


# ============================================================================
# POISSON DISTRIBUTION
# ============================================================================

class PoissonDistribution:
    """
    Poisson distribution.
    
    Parameters:
        lambda_: Average rate of occurrences
    """
    
    def __init__(self, lambda_: float):
        """
        Initialize Poisson distribution
        
        Args:
            lambda_: Rate parameter (must be > 0)
        """
        if lambda_ <= 0:
            raise ValueError("Lambda must be positive")
        
        self.lambda_ = lambda_
    
    def pmf(self, k: Union[int, List[int]]) -> Union[float, List[float]]:
        """
        Probability mass function
        
        Args:
            k: Number of occurrences
            
        Returns:
            Probability of k occurrences
        """
        if isinstance(k, (list, tuple)):
            return [self._pmf_single(ki) for ki in k]
        else:
            return self._pmf_single(k)
    
    def _pmf_single(self, k: int) -> float:
        """PMF for single value"""
        if k < 0:
            return 0.0
        
        # P(X = k) = (lambda^k * e^-lambda) / k!
        return (self.lambda_ ** k) * math.exp(-self.lambda_) / MathHelpers.factorial(k)
    
    def cdf(self, k: Union[int, List[int]]) -> Union[float, List[float]]:
        """
        Cumulative distribution function
        
        Args:
            k: Number of occurrences
            
        Returns:
            P(X <= k)
        """
        if isinstance(k, (list, tuple)):
            return [self._cdf_single(ki) for ki in k]
        else:
            return self._cdf_single(k)
    
    def _cdf_single(self, k: int) -> float:
        """CDF for single value"""
        if k < 0:
            return 0.0
        
        # Sum PMF values from 0 to k
        return sum(self._pmf_single(i) for i in range(int(k) + 1))
    
    def mean(self) -> float:
        """Expected value"""
        return self.lambda_
    
    def variance(self) -> float:
        """Variance"""
        return self.lambda_
    
    def sample(self, size: int = 1) -> Union[int, List[int]]:
        """
        Generate random samples using Knuth's algorithm
        
        Args:
            size: Number of samples
            
        Returns:
            Random sample(s)
        """
        samples = []
        L = math.exp(-self.lambda_)
        
        for _ in range(size):
            k = 0
            p = 1.0
            
            while p > L:
                k += 1
                p *= random.random()
            
            samples.append(k - 1)
        
        return samples[0] if size == 1 else samples


# ============================================================================
# UNIFORM DISTRIBUTION
# ============================================================================

class UniformDistribution:
    """
    Uniform distribution.
    
    Parameters:
        a: Lower bound
        b: Upper bound
    """
    
    def __init__(self, a: float = 0.0, b: float = 1.0):
        """
        Initialize uniform distribution
        
        Args:
            a: Lower bound
            b: Upper bound (must be > a)
        """
        if b <= a:
            raise ValueError("Upper bound must be greater than lower bound")
        
        self.a = a
        self.b = b
    
    def pdf(self, x: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Probability density function
        
        Args:
            x: Value(s) to evaluate
            
        Returns:
            PDF value(s)
        """
        if isinstance(x, (list, tuple)):
            return [self._pdf_single(xi) for xi in x]
        else:
            return self._pdf_single(x)
    
    def _pdf_single(self, x: float) -> float:
        """PDF for single value"""
        if self.a <= x <= self.b:
            return 1.0 / (self.b - self.a)
        else:
            return 0.0
    
    def cdf(self, x: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Cumulative distribution function
        
        Args:
            x: Value(s) to evaluate
            
        Returns:
            CDF value(s)
        """
        if isinstance(x, (list, tuple)):
            return [self._cdf_single(xi) for xi in x]
        else:
            return self._cdf_single(x)
    
    def _cdf_single(self, x: float) -> float:
        """CDF for single value"""
        if x < self.a:
            return 0.0
        elif x > self.b:
            return 1.0
        else:
            return (x - self.a) / (self.b - self.a)
    
    def quantile(self, p: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Quantile function
        
        Args:
            p: Probability value(s)
            
        Returns:
            Quantile value(s)
        """
        if isinstance(p, (list, tuple)):
            return [self._quantile_single(pi) for pi in p]
        else:
            return self._quantile_single(p)
    
    def _quantile_single(self, p: float) -> float:
        """Quantile for single probability"""
        if not 0 <= p <= 1:
            raise ValueError("Probability must be between 0 and 1")
        
        return self.a + p * (self.b - self.a)
    
    def mean(self) -> float:
        """Expected value"""
        return (self.a + self.b) / 2.0
    
    def variance(self) -> float:
        """Variance"""
        return ((self.b - self.a) ** 2) / 12.0
    
    def sample(self, size: int = 1) -> Union[float, List[float]]:
        """
        Generate random samples
        
        Args:
            size: Number of samples
            
        Returns:
            Random sample(s)
        """
        samples = [random.uniform(self.a, self.b) for _ in range(size)]
        return samples[0] if size == 1 else samples


# ============================================================================
# EXPONENTIAL DISTRIBUTION
# ============================================================================

class ExponentialDistribution:
    """
    Exponential distribution.
    
    Parameters:
        lambda_: Rate parameter
    """
    
    def __init__(self, lambda_: float = 1.0):
        """
        Initialize exponential distribution
        
        Args:
            lambda_: Rate parameter (must be > 0)
        """
        if lambda_ <= 0:
            raise ValueError("Lambda must be positive")
        
        self.lambda_ = lambda_
    
    def pdf(self, x: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Probability density function
        
        Args:
            x: Value(s) to evaluate
            
        Returns:
            PDF value(s)
        """
        if isinstance(x, (list, tuple)):
            return [self._pdf_single(xi) for xi in x]
        else:
            return self._pdf_single(x)
    
    def _pdf_single(self, x: float) -> float:
        """PDF for single value"""
        if x < 0:
            return 0.0
        
        return self.lambda_ * math.exp(-self.lambda_ * x)
    
    def cdf(self, x: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Cumulative distribution function
        
        Args:
            x: Value(s) to evaluate
            
        Returns:
            CDF value(s)
        """
        if isinstance(x, (list, tuple)):
            return [self._cdf_single(xi) for xi in x]
        else:
            return self._cdf_single(x)
    
    def _cdf_single(self, x: float) -> float:
        """CDF for single value"""
        if x < 0:
            return 0.0
        
        return 1.0 - math.exp(-self.lambda_ * x)
    
    def quantile(self, p: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Quantile function
        
        Args:
            p: Probability value(s)
            
        Returns:
            Quantile value(s)
        """
        if isinstance(p, (list, tuple)):
            return [self._quantile_single(pi) for pi in p]
        else:
            return self._quantile_single(p)
    
    def _quantile_single(self, p: float) -> float:
        """Quantile for single probability"""
        if not 0 <= p <= 1:
            raise ValueError("Probability must be between 0 and 1")
        
        if p == 0:
            return 0.0
        if p == 1:
            return float('inf')
        
        return -math.log(1.0 - p) / self.lambda_
    
    def mean(self) -> float:
        """Expected value"""
        return 1.0 / self.lambda_
    
    def variance(self) -> float:
        """Variance"""
        return 1.0 / (self.lambda_ ** 2)
    
    def sample(self, size: int = 1) -> Union[float, List[float]]:
        """
        Generate random samples
        
        Args:
            size: Number of samples
            
        Returns:
            Random sample(s)
        """
        samples = [random.expovariate(self.lambda_) for _ in range(size)]
        return samples[0] if size == 1 else samples


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def norm(mu: float = 0.0, sigma: float = 1.0) -> NormalDistribution:
    """Create normal distribution"""
    return NormalDistribution(mu, sigma)


def binom(n: int, p: float) -> BinomialDistribution:
    """Create binomial distribution"""
    return BinomialDistribution(n, p)


def poisson(lambda_: float) -> PoissonDistribution:
    """Create Poisson distribution"""
    return PoissonDistribution(lambda_)


def uniform(a: float = 0.0, b: float = 1.0) -> UniformDistribution:
    """Create uniform distribution"""
    return UniformDistribution(a, b)


def expon(lambda_: float = 1.0) -> ExponentialDistribution:
    """Create exponential distribution"""
    return ExponentialDistribution(lambda_)
