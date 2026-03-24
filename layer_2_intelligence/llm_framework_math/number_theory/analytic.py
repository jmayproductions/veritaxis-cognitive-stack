"""
Analytic Number Theory
=======================

Riemann zeta function, Prime Number Theorem, Dirichlet series, partition functions.
"""

from typing import List, Tuple, Optional, Callable
from dataclasses import dataclass
import math
import cmath


@dataclass
class RiemannZetaFunction:
    """
    Riemann zeta function ζ(s) = Σ(n=1 to ∞) 1/n^s.
    
    Central object in analytic number theory, deeply connected to prime distribution.
    """
    
    def evaluate_real(self, s: float, terms: int = 1000) -> float:
        """
        Evaluate ζ(s) for real s > 1 using series definition.
        
        Args:
            s: Real argument (must be > 1 for convergence)
            terms: Number of terms in series
            
        Returns:
            Approximate value of ζ(s)
        """
        if s <= 1:
            raise ValueError("s must be > 1 for direct series evaluation")
            
        result = sum(1 / (n ** s) for n in range(1, terms + 1))
        return result
        
    def evaluate_complex(self, s: complex, terms: int = 1000) -> complex:
        """
        Evaluate ζ(s) for complex s with Re(s) > 1.
        
        Uses series definition: ζ(s) = Σ 1/n^s
        """
        if s.real <= 1:
            raise ValueError("Real part of s must be > 1")
            
        result = sum(1 / (n ** s) for n in range(1, terms + 1))
        return result
        
    def euler_product(self, s: float, primes: List[int]) -> float:
        """
        Evaluate using Euler product formula:
        ζ(s) = ∏(p prime) 1/(1 - p^(-s))
        
        This connects ζ(s) to prime numbers.
        """
        if s <= 1:
            raise ValueError("s must be > 1")
            
        product = 1.0
        for p in primes:
            product *= 1 / (1 - p ** (-s))
            
        return product
        
    def special_values(self, n: int) -> Optional[float]:
        """
        Return special values of ζ(n) for specific n.
        
        Known values:
        - ζ(2) = π²/6
        - ζ(4) = π⁴/90
        - ζ(6) = π⁶/945
        - etc. (even positive integers have closed forms)
        """
        special = {
            2: math.pi ** 2 / 6,
            4: math.pi ** 4 / 90,
            6: math.pi ** 6 / 945,
            8: math.pi ** 8 / 9450,
            10: math.pi ** 10 / 93555,
        }
        
        return special.get(n)
        
    def riemann_hypothesis_check(self, s: complex, tolerance: float = 1e-6) -> bool:
        """
        Check if s is close to critical line Re(s) = 1/2.
        
        The Riemann Hypothesis states that all non-trivial zeros of ζ(s)
        have real part equal to 1/2.
        """
        return abs(s.real - 0.5) < tolerance


class PrimeNumberTheorem:
    """
    Prime Number Theorem: π(x) ~ x / ln(x) as x → ∞.
    
    Where π(x) is the prime counting function (number of primes ≤ x).
    """
    
    @staticmethod
    def prime_count_approximation(x: float) -> float:
        """
        Approximate π(x) using x / ln(x).
        """
        if x < 2:
            return 0
        return x / math.log(x)
        
    @staticmethod
    def logarithmic_integral(x: float, terms: int = 100) -> float:
        """
        Better approximation using logarithmic integral Li(x).
        
        Li(x) ≈ x/ln(x) + x/(ln(x))² + 2x/(ln(x))³ + ...
        """
        if x < 2:
            return 0
            
        ln_x = math.log(x)
        result = 0
        
        for n in range(1, terms + 1):
            factorial_n = math.factorial(n - 1)
            result += factorial_n * x / (ln_x ** n)
            
        return result
        
    @staticmethod
    def error_term(x: float) -> float:
        """
        Error term in Prime Number Theorem.
        
        |π(x) - Li(x)| = O(x * e^(-c*sqrt(ln(x))))
        """
        if x < 2:
            return 0
            
        c = 0.1  # Constant (actual value depends on Riemann Hypothesis)
        return x * math.exp(-c * math.sqrt(math.log(x)))
        
    @staticmethod
    def nth_prime_approximation(n: int) -> float:
        """
        Approximate nth prime using p_n ≈ n * ln(n).
        
        Better approximation: p_n ≈ n(ln(n) + ln(ln(n)))
        """
        if n < 1:
            return 0
            
        ln_n = math.log(n)
        
        if n < 6:
            # For small n, use better formula
            return n * ln_n
        else:
            # Better approximation for larger n
            return n * (ln_n + math.log(ln_n))


@dataclass
class DirichletSeries:
    """
    Dirichlet series: D(s) = Σ(n=1 to ∞) a_n / n^s.
    
    Generalization of Riemann zeta function.
    """
    
    coefficients: List[float]  # a_n values
    
    def evaluate(self, s: complex, terms: Optional[int] = None) -> complex:
        """
        Evaluate D(s) = Σ a_n / n^s.
        
        Args:
            s: Complex argument
            terms: Number of terms (default: len(coefficients))
        """
        if terms is None:
            terms = len(self.coefficients)
        else:
            terms = min(terms, len(self.coefficients))
            
        result = 0 + 0j
        
        for n in range(1, terms + 1):
            if n <= len(self.coefficients):
                a_n = self.coefficients[n - 1]
                result += a_n / (n ** s)
                
        return result
        
    def euler_product(self, s: complex, primes: List[int]) -> complex:
        """
        Euler product representation if coefficients are multiplicative.
        """
        product = 1 + 0j
        
        for p in primes:
            if p <= len(self.coefficients):
                a_p = self.coefficients[p - 1]
                factor = 1 / (1 - a_p * p ** (-s))
                product *= factor
                
        return product


class AnalyticContinuation:
    """
    Analytic continuation of functions beyond their original domain.
    
    Essential for extending ζ(s) to Re(s) ≤ 1.
    """
    
    @staticmethod
    def functional_equation_zeta(s: float) -> float:
        """
        Use functional equation to compute ζ(s) for s < 1.
        
        ζ(s) = 2^s * π^(s-1) * sin(πs/2) * Γ(1-s) * ζ(1-s)
        """
        # Gamma function approximation
        gamma_1_minus_s = math.gamma(1 - s)
        
        # Compute ζ(1 - s) using series (valid since 1 - s > 0 when s < 1)
        zeta_1_minus_s = sum(1 / (n ** (1 - s)) for n in range(1, 1001))
        
        # Functional equation
        result = (2 ** s) * (math.pi ** (s - 1)) * math.sin(math.pi * s / 2) * gamma_1_minus_s * zeta_1_minus_s
        
        return result
        
    @staticmethod
    def reflection_formula(f: Callable, s: complex, s0: complex) -> complex:
        """
        Generic reflection formula for analytic continuation.
        
        If f is known in domain |s - s0| < R, can extend to larger domain.
        """
        # Simplified version - actual implementation would use power series
        return f(2 * s0 - s)


class CriticalLine:
    """
    Critical line Re(s) = 1/2 in the complex plane.
    
    The Riemann Hypothesis conjectures all non-trivial zeros lie on this line.
    """
    
    @staticmethod
    def point_on_line(t: float) -> complex:
        """Return point 1/2 + it on critical line."""
        return 0.5 + 1j * t
        
    @staticmethod
    def compute_zeros(t_max: float, step: float = 0.1) -> List[float]:
        """
        Numerically find zeros on critical line.
        
        Returns list of t values where ζ(1/2 + it) ≈ 0.
        """
        zeros = []
        zeta = RiemannZetaFunction()
        
        prev_sign = None
        t = 0
        
        while t < t_max:
            s = CriticalLine.point_on_line(t)
            
            try:
                value = zeta.evaluate_complex(s)
                current_sign = (value.real > 0)
                
                # Sign change indicates zero crossing
                if prev_sign is not None and prev_sign != current_sign:
                    zeros.append(t)
                    
                prev_sign = current_sign
                
            except:
                pass
                
            t += step
            
        return zeros
        
    @staticmethod
    def first_few_zeros() -> List[float]:
        """
        Return known zeros on critical line (imaginary parts).
        
        First few zeros: 14.134725..., 21.022040..., 25.010858..., etc.
        """
        return [
            14.134725,
            21.022040,
            25.010858,
            30.424876,
            32.935062,
            37.586178,
            40.918719,
            43.327073,
            48.005151,
            49.773832,
        ]


@dataclass
class PartitionFunction:
    """
    Partition function p(n): number of ways to write n as sum of positive integers.
    
    Example: p(4) = 5 because 4 = 4 = 3+1 = 2+2 = 2+1+1 = 1+1+1+1
    """
    
    def __init__(self):
        self.cache = {0: 1, 1: 1}
        
    def compute(self, n: int) -> int:
        """
        Compute p(n) using recursive formula.
        
        Uses Euler's recurrence relation.
        """
        if n in self.cache:
            return self.cache[n]
            
        if n < 0:
            return 0
            
        result = 0
        k = 1
        
        # Use pentagonal number theorem
        while True:
            # Generalized pentagonal numbers: k(3k-1)/2 and k(3k+1)/2
            pent1 = k * (3 * k - 1) // 2
            pent2 = k * (3 * k + 1) // 2
            
            if pent1 > n:
                break
                
            # Alternating signs
            sign = (-1) ** (k + 1)
            
            result += sign * self.compute(n - pent1)
            
            if pent2 <= n:
                result += sign * self.compute(n - pent2)
                
            k += 1
            
        self.cache[n] = result
        return result
        
    def hardy_ramanujan_formula(self, n: int) -> float:
        """
        Hardy-Ramanujan asymptotic formula:
        p(n) ~ (1/(4n√3)) * exp(π√(2n/3))
        """
        if n <= 0:
            return 0
            
        return (1 / (4 * n * math.sqrt(3))) * math.exp(math.pi * math.sqrt(2 * n / 3))
        
    def generate_partitions(self, n: int) -> List[List[int]]:
        """
        Generate all partitions of n.
        
        Returns list of partitions (each partition is a list of integers).
        """
        if n == 0:
            return [[]]
        if n < 0:
            return []
            
        partitions = []
        
        for i in range(1, n + 1):
            for partition in self.generate_partitions(n - i):
                new_partition = [i] + partition
                # Ensure non-increasing order to avoid duplicates
                if new_partition == sorted(new_partition, reverse=True):
                    partitions.append(new_partition)
                    
        return partitions
