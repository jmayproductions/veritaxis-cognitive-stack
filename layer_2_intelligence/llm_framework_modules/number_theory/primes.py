"""
Prime Numbers
=============

Prime number theory including primality testing, prime generation, and prime distribution.
"""

from typing import List, Iterator, Optional, Set
from dataclasses import dataclass
import math
import random


@dataclass
class PrimeNumber:
    """Represents a prime number with its properties."""
    
    value: int
    
    def __post_init__(self):
        if not self.is_prime():
            raise ValueError(f"{self.value} is not prime")
            
    def is_prime(self) -> bool:
        """Check if value is prime."""
        if self.value < 2:
            return False
        if self.value == 2:
            return True
        if self.value % 2 == 0:
            return False
            
        for i in range(3, int(math.sqrt(self.value)) + 1, 2):
            if self.value % i == 0:
                return False
                
        return True
        
    def next_prime(self) -> 'PrimeNumber':
        """Find the next prime after this one."""
        candidate = self.value + (1 if self.value == 2 else 2)
        
        while True:
            if PrimalityTest.is_prime(candidate):
                return PrimeNumber(candidate)
            candidate += 2
            
    def previous_prime(self) -> Optional['PrimeNumber']:
        """Find the previous prime before this one."""
        if self.value <= 2:
            return None
            
        candidate = self.value - 2
        
        while candidate >= 2:
            if PrimalityTest.is_prime(candidate):
                return PrimeNumber(candidate)
            candidate -= 2 if candidate > 2 else 1
            
        return None


class PrimalityTest:
    """Various primality testing algorithms."""
    
    @staticmethod
    def is_prime(n: int) -> bool:
        """Simple trial division primality test."""
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
            
        for i in range(3, int(math.sqrt(n)) + 1, 2):
            if n % i == 0:
                return False
                
        return True
        
    @staticmethod
    def miller_rabin(n: int, k: int = 5) -> bool:
        """
        Miller-Rabin probabilistic primality test.
        
        Args:
            n: Number to test
            k: Number of rounds (higher = more accurate)
            
        Returns:
            True if n is probably prime, False if definitely composite
        """
        if n < 2:
            return False
        if n == 2 or n == 3:
            return True
        if n % 2 == 0:
            return False
            
        # Write n-1 as 2^r * d
        r, d = 0, n - 1
        while d % 2 == 0:
            r += 1
            d //= 2
            
        # Witness loop
        for _ in range(k):
            a = random.randint(2, n - 2)
            x = pow(a, d, n)
            
            if x == 1 or x == n - 1:
                continue
                
            for _ in range(r - 1):
                x = pow(x, 2, n)
                if x == n - 1:
                    break
            else:
                return False
                
        return True
        
    @staticmethod
    def fermat_test(n: int, k: int = 5) -> bool:
        """
        Fermat primality test (probabilistic).
        
        Based on Fermat's Little Theorem: if p is prime, then a^(p-1) ≡ 1 (mod p)
        """
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
            
        for _ in range(k):
            a = random.randint(2, n - 2)
            if pow(a, n - 1, n) != 1:
                return False
                
        return True


class SieveOfEratosthenes:
    """
    Sieve of Eratosthenes for generating primes up to n.
    
    Time complexity: O(n log log n)
    """
    
    def __init__(self, limit: int):
        self.limit = limit
        self.primes = []
        
    def generate(self) -> List[int]:
        """Generate all primes up to limit."""
        if self.limit < 2:
            return []
            
        # Initialize sieve
        is_prime = [True] * (self.limit + 1)
        is_prime[0] = is_prime[1] = False
        
        # Sieve
        for i in range(2, int(math.sqrt(self.limit)) + 1):
            if is_prime[i]:
                # Mark multiples as composite
                for j in range(i * i, self.limit + 1, i):
                    is_prime[j] = False
                    
        # Collect primes
        self.primes = [i for i in range(self.limit + 1) if is_prime[i]]
        return self.primes
        
    def count(self) -> int:
        """Count primes up to limit (π(n))."""
        if not self.primes:
            self.generate()
        return len(self.primes)


class PrimeDistribution:
    """
    Prime distribution and density functions.
    
    Includes approximations like π(n) ≈ n / ln(n) (Prime Number Theorem).
    """
    
    @staticmethod
    def prime_counting_function(n: int) -> int:
        """
        Exact prime counting function π(n).
        
        Returns the number of primes ≤ n.
        """
        sieve = SieveOfEratosthenes(n)
        return sieve.count()
        
    @staticmethod
    def prime_counting_approximation(n: int) -> float:
        """
        Approximate π(n) using n / ln(n).
        
        This is the Prime Number Theorem approximation.
        """
        if n < 2:
            return 0
        return n / math.log(n)
        
    @staticmethod
    def logarithmic_integral(n: int) -> float:
        """
        Better approximation: Li(n) = ∫₂ⁿ dt/ln(t)
        
        Approximated using li(n) ≈ n/ln(n) + n/(ln(n))² + 2n/(ln(n))³
        """
        if n < 2:
            return 0
            
        ln_n = math.log(n)
        return n / ln_n + n / (ln_n ** 2) + 2 * n / (ln_n ** 3)
        
    @staticmethod
    def nth_prime_approximation(n: int) -> float:
        """
        Approximate the nth prime using p_n ≈ n ln(n).
        """
        if n < 1:
            return 0
        return n * math.log(n)


@dataclass
class TwinPrimes:
    """
    Twin primes: pairs of primes that differ by 2.
    
    Examples: (3, 5), (5, 7), (11, 13), (17, 19), (29, 31), ...
    """
    
    p1: int
    p2: int
    
    def __post_init__(self):
        if not (PrimalityTest.is_prime(self.p1) and PrimalityTest.is_prime(self.p2)):
            raise ValueError("Both numbers must be prime")
        if abs(self.p2 - self.p1) != 2:
            raise ValueError("Twin primes must differ by 2")
            
    @staticmethod
    def find_twins(limit: int) -> List['TwinPrimes']:
        """Find all twin prime pairs up to limit."""
        sieve = SieveOfEratosthenes(limit)
        primes = sieve.generate()
        
        twins = []
        for i in range(len(primes) - 1):
            if primes[i + 1] - primes[i] == 2:
                twins.append(TwinPrimes(primes[i], primes[i + 1]))
                
        return twins


@dataclass
class MersennePrime:
    """
    Mersenne prime: prime of the form 2^p - 1 where p is prime.
    
    Examples: M₂ = 3, M₃ = 7, M₅ = 31, M₇ = 127
    """
    
    exponent: int  # p in 2^p - 1
    value: int     # 2^p - 1
    
    def __post_init__(self):
        expected = 2 ** self.exponent - 1
        if self.value != expected:
            raise ValueError(f"Value should be 2^{self.exponent} - 1 = {expected}")
        if not PrimalityTest.is_prime(self.value):
            raise ValueError(f"{self.value} is not prime")
            
    @staticmethod
    def is_mersenne(n: int) -> bool:
        """Check if n is a Mersenne number (2^p - 1 form)."""
        if n < 1:
            return False
        # Check if n + 1 is a power of 2
        return (n + 1) & n == 0
        
    @staticmethod
    def lucas_lehmer_test(p: int) -> bool:
        """
        Lucas-Lehmer test for Mersenne primality.
        
        Tests if M_p = 2^p - 1 is prime.
        """
        if p == 2:
            return True
            
        if not PrimalityTest.is_prime(p):
            return False
            
        m = 2 ** p - 1
        s = 4
        
        for _ in range(p - 2):
            s = (s * s - 2) % m
            
        return s == 0


class PrimeGenerator:
    """Generator for infinite sequence of primes."""
    
    def __init__(self):
        self.primes = [2]
        self.index = 0
        
    def __iter__(self) -> Iterator[int]:
        """Iterate over primes indefinitely."""
        # Yield cached primes
        for p in self.primes:
            yield p
            
        # Generate new primes
        candidate = self.primes[-1] + 2
        
        while True:
            if self._is_prime(candidate):
                self.primes.append(candidate)
                yield candidate
                
            candidate += 2
            
    def _is_prime(self, n: int) -> bool:
        """Check primality using only primes up to sqrt(n)."""
        sqrt_n = int(math.sqrt(n))
        
        for p in self.primes:
            if p > sqrt_n:
                break
            if n % p == 0:
                return False
                
        return True
        
    def nth_prime(self, n: int) -> int:
        """Get the nth prime (1-indexed)."""
        while len(self.primes) < n:
            # Generate more primes
            candidate = self.primes[-1] + 2
            while not self._is_prime(candidate):
                candidate += 2
            self.primes.append(candidate)
            
        return self.primes[n - 1]
