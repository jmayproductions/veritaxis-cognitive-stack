"""
Core Number Theory
==================

Fundamental number theory concepts including divisibility, GCD, LCM, and the
Euclidean algorithm.
"""

from typing import List, Tuple, Optional, Set
from dataclasses import dataclass
from enum import Enum
import math


class NumberTheoryModule:
    """Main module for number theory operations."""
    
    def __init__(self):
        self.factorization_cache = {}
        
    def prime_factorization(self, n: int) -> List[Tuple[int, int]]:
        """
        Return prime factorization as list of (prime, exponent) pairs.
        
        Args:
            n: Integer to factorize
            
        Returns:
            List of (prime, power) tuples
        """
        if n in self.factorization_cache:
            return self.factorization_cache[n]
            
        if n < 2:
            return []
            
        factors = []
        d = 2
        while d * d <= n:
            power = 0
            while n % d == 0:
                power += 1
                n //= d
            if power > 0:
                factors.append((d, power))
            d += 1
            
        if n > 1:
            factors.append((n, 1))
            
        self.factorization_cache[n] = factors
        return factors
        
    def divisors(self, n: int) -> List[int]:
        """Return all divisors of n."""
        if n <= 0:
            return []
            
        divs = []
        for i in range(1, int(math.sqrt(n)) + 1):
            if n % i == 0:
                divs.append(i)
                if i != n // i:
                    divs.append(n // i)
                    
        return sorted(divs)
        
    def is_perfect(self, n: int) -> bool:
        """Check if n is a perfect number (sum of proper divisors = n)."""
        if n < 2:
            return False
        divs = self.divisors(n)
        return sum(divs[:-1]) == n
        
    def is_abundant(self, n: int) -> bool:
        """Check if n is abundant (sum of proper divisors > n)."""
        if n < 2:
            return False
        divs = self.divisors(n)
        return sum(divs[:-1]) > n


@dataclass
class IntegerDivisibility:
    """
    Represents divisibility properties between integers.
    
    For integers a, b, we say a divides b (a|b) if there exists k such that b = ka.
    """
    
    divisor: int
    dividend: int
    
    def __post_init__(self):
        if self.divisor == 0:
            raise ValueError("Divisor cannot be zero")
            
    def divides(self) -> bool:
        """Check if divisor divides dividend."""
        return self.dividend % self.divisor == 0
        
    def quotient(self) -> Optional[int]:
        """Return quotient if divisible, None otherwise."""
        if self.divides():
            return self.dividend // self.divisor
        return None
        
    def is_proper_divisor(self) -> bool:
        """Check if divisor is a proper divisor (not 1 or n itself)."""
        return 1 < self.divisor < abs(self.dividend)


class GCD:
    """
    Greatest Common Divisor computations.
    
    The GCD of a, b is the largest positive integer that divides both a and b.
    """
    
    @staticmethod
    def compute(a: int, b: int) -> int:
        """Compute GCD using Euclidean algorithm."""
        a, b = abs(a), abs(b)
        while b:
            a, b = b, a % b
        return a
        
    @staticmethod
    def compute_multiple(numbers: List[int]) -> int:
        """Compute GCD of multiple numbers."""
        if not numbers:
            return 0
            
        result = abs(numbers[0])
        for num in numbers[1:]:
            result = GCD.compute(result, num)
            if result == 1:
                break
                
        return result
        
    @staticmethod
    def are_coprime(a: int, b: int) -> bool:
        """Check if a and b are coprime (GCD = 1)."""
        return GCD.compute(a, b) == 1


class LCM:
    """
    Least Common Multiple computations.
    
    The LCM of a, b is the smallest positive integer divisible by both a and b.
    """
    
    @staticmethod
    def compute(a: int, b: int) -> int:
        """Compute LCM using relationship with GCD: lcm(a,b) = |ab|/gcd(a,b)."""
        if a == 0 or b == 0:
            return 0
            
        return abs(a * b) // GCD.compute(a, b)
        
    @staticmethod
    def compute_multiple(numbers: List[int]) -> int:
        """Compute LCM of multiple numbers."""
        if not numbers:
            return 0
            
        result = abs(numbers[0])
        for num in numbers[1:]:
            result = LCM.compute(result, num)
            
        return result


class EuclideanAlgorithm:
    """
    Euclidean algorithm for computing GCD.
    
    Based on the principle: gcd(a, b) = gcd(b, a mod b)
    """
    
    def __init__(self, a: int, b: int):
        self.a = abs(a)
        self.b = abs(b)
        self.steps = []
        
    def compute(self) -> int:
        """Execute Euclidean algorithm and record steps."""
        a, b = self.a, self.b
        self.steps = []
        
        while b != 0:
            q, r = divmod(a, b)
            self.steps.append({
                'dividend': a,
                'divisor': b,
                'quotient': q,
                'remainder': r
            })
            a, b = b, r
            
        return a
        
    def get_steps(self) -> List[dict]:
        """Return the steps taken in the algorithm."""
        return self.steps


class ExtendedEuclidean:
    """
    Extended Euclidean Algorithm.
    
    Finds integers x, y such that ax + by = gcd(a, b) (Bézout's identity).
    """
    
    def __init__(self, a: int, b: int):
        self.a = a
        self.b = b
        
    def compute(self) -> Tuple[int, int, int]:
        """
        Compute extended GCD.
        
        Returns:
            (gcd, x, y) where ax + by = gcd
        """
        if self.b == 0:
            return (self.a, 1, 0)
            
        old_r, r = self.a, self.b
        old_s, s = 1, 0
        old_t, t = 0, 1
        
        while r != 0:
            quotient = old_r // r
            old_r, r = r, old_r - quotient * r
            old_s, s = s, old_s - quotient * s
            old_t, t = t, old_t - quotient * t
            
        # old_r is the GCD
        # old_s, old_t are the Bézout coefficients
        return (old_r, old_s, old_t)
        
    def modular_inverse(self, mod: int) -> Optional[int]:
        """
        Find modular inverse of a modulo mod if it exists.
        
        Returns x such that ax ≡ 1 (mod m), or None if no inverse exists.
        """
        gcd, x, _ = self.compute()
        
        if gcd != 1:
            return None  # No inverse exists
            
        return x % mod


class FundamentalTheoremArithmetic:
    """
    Fundamental Theorem of Arithmetic.
    
    Every integer n > 1 can be uniquely represented as a product of prime powers:
    n = p₁^a₁ * p₂^a₂ * ... * pₖ^aₖ
    """
    
    @staticmethod
    def factorize(n: int) -> List[Tuple[int, int]]:
        """
        Return unique prime factorization.
        
        Returns:
            List of (prime, exponent) pairs in ascending order
        """
        if n < 2:
            return []
            
        factors = []
        d = 2
        
        while d * d <= n:
            exp = 0
            while n % d == 0:
                exp += 1
                n //= d
                
            if exp > 0:
                factors.append((d, exp))
                
            d += 1
            
        if n > 1:
            factors.append((n, 1))
            
        return factors
        
    @staticmethod
    def reconstruct(factors: List[Tuple[int, int]]) -> int:
        """Reconstruct integer from prime factorization."""
        result = 1
        for prime, exp in factors:
            result *= prime ** exp
        return result
        
    @staticmethod
    def verify_uniqueness(n: int) -> bool:
        """
        Verify that factorization is unique by factorizing and reconstructing.
        """
        if n < 2:
            return True
            
        factors = FundamentalTheoremArithmetic.factorize(n)
        reconstructed = FundamentalTheoremArithmetic.reconstruct(factors)
        
        return reconstructed == n
