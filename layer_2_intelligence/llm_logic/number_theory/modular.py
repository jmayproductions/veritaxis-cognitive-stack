"""
Modular Arithmetic
==================

Congruences, modular arithmetic operations, Chinese Remainder Theorem, Euler's totient function.
"""

from typing import List, Tuple, Optional
from dataclasses import dataclass
import math
from .core import GCD, ExtendedEuclidean


@dataclass
class Congruence:
    """
    Represents a congruence relation: a ≡ b (mod m).
    
    Two integers a and b are congruent modulo m if m divides (a - b).
    """
    
    a: int
    b: int
    modulus: int
    
    def __post_init__(self):
        if self.modulus <= 0:
            raise ValueError("Modulus must be positive")
            
    def holds(self) -> bool:
        """Check if the congruence relation holds."""
        return (self.a - self.b) % self.modulus == 0
        
    def residue(self) -> int:
        """Return the residue of a modulo m."""
        return self.a % self.modulus
        
    @staticmethod
    def are_congruent(a: int, b: int, mod: int) -> bool:
        """Check if a ≡ b (mod m)."""
        return (a - b) % mod == 0


class ModularArithmetic:
    """Modular arithmetic operations."""
    
    def __init__(self, modulus: int):
        if modulus <= 0:
            raise ValueError("Modulus must be positive")
        self.modulus = modulus
        
    def add(self, a: int, b: int) -> int:
        """Modular addition: (a + b) mod m."""
        return (a + b) % self.modulus
        
    def subtract(self, a: int, b: int) -> int:
        """Modular subtraction: (a - b) mod m."""
        return (a - b) % self.modulus
        
    def multiply(self, a: int, b: int) -> int:
        """Modular multiplication: (a * b) mod m."""
        return (a * b) % self.modulus
        
    def power(self, base: int, exp: int) -> int:
        """
        Modular exponentiation: base^exp mod m.
        
        Uses fast exponentiation (square-and-multiply).
        """
        return pow(base, exp, self.modulus)
        
    def inverse(self, a: int) -> Optional[int]:
        """
        Modular multiplicative inverse: find x such that ax ≡ 1 (mod m).
        
        Returns None if inverse doesn't exist (when gcd(a, m) ≠ 1).
        """
        ext_euclid = ExtendedEuclidean(a, self.modulus)
        gcd, x, _ = ext_euclid.compute()
        
        if gcd != 1:
            return None
            
        return x % self.modulus
        
    def divide(self, a: int, b: int) -> Optional[int]:
        """
        Modular division: a / b mod m.
        
        Equivalent to a * b^(-1) mod m.
        """
        b_inv = self.inverse(b)
        if b_inv is None:
            return None
            
        return self.multiply(a, b_inv)


class ChineseRemainderTheorem:
    """
    Chinese Remainder Theorem.
    
    Solves system of congruences:
        x ≡ a₁ (mod m₁)
        x ≡ a₂ (mod m₂)
        ...
        x ≡ aₖ (mod mₖ)
        
    where m₁, m₂, ..., mₖ are pairwise coprime.
    """
    
    def __init__(self, remainders: List[int], moduli: List[int]):
        if len(remainders) != len(moduli):
            raise ValueError("Number of remainders must match number of moduli")
            
        if not self._are_pairwise_coprime(moduli):
            raise ValueError("Moduli must be pairwise coprime")
            
        self.remainders = remainders
        self.moduli = moduli
        
    @staticmethod
    def _are_pairwise_coprime(moduli: List[int]) -> bool:
        """Check if all moduli are pairwise coprime."""
        for i in range(len(moduli)):
            for j in range(i + 1, len(moduli)):
                if GCD.compute(moduli[i], moduli[j]) != 1:
                    return False
        return True
        
    def solve(self) -> int:
        """
        Solve the system of congruences.
        
        Returns:
            x such that x ≡ aᵢ (mod mᵢ) for all i
        """
        # Product of all moduli
        M = 1
        for m in self.moduli:
            M *= m
            
        x = 0
        
        for a, m in zip(self.remainders, self.moduli):
            M_i = M // m  # Product of all moduli except m
            
            # Find modular inverse of M_i modulo m
            ext_euclid = ExtendedEuclidean(M_i, m)
            _, inv, _ = ext_euclid.compute()
            
            x += a * M_i * inv
            
        return x % M


class FermatsLittleTheorem:
    """
    Fermat's Little Theorem.
    
    If p is prime and a is not divisible by p, then:
        a^(p-1) ≡ 1 (mod p)
        
    Equivalently: a^p ≡ a (mod p) for all a.
    """
    
    @staticmethod
    def verify(a: int, p: int) -> bool:
        """
        Verify Fermat's Little Theorem for given a and prime p.
        
        Returns True if a^(p-1) ≡ 1 (mod p).
        """
        if p < 2:
            return False
            
        if a % p == 0:
            # If a divisible by p, check a^p ≡ a (mod p)
            return pow(a, p, p) == a % p
        else:
            # Otherwise check a^(p-1) ≡ 1 (mod p)
            return pow(a, p - 1, p) == 1
            
    @staticmethod
    def compute_power(a: int, p: int) -> int:
        """Compute a^(p-1) mod p efficiently."""
        return pow(a, p - 1, p)


class EulerTotient:
    """
    Euler's totient function φ(n).
    
    φ(n) = count of integers k in range 1 ≤ k ≤ n such that gcd(k, n) = 1.
    """
    
    @staticmethod
    def compute(n: int) -> int:
        """
        Compute φ(n).
        
        Uses the formula: φ(n) = n * ∏(1 - 1/p) for all prime divisors p of n.
        """
        if n == 1:
            return 1
            
        result = n
        
        # Find all prime factors
        p = 2
        while p * p <= n:
            if n % p == 0:
                # Remove all factors of p
                while n % p == 0:
                    n //= p
                    
                # Multiply by (1 - 1/p) = (p - 1)/p
                result -= result // p
                
            p += 1
            
        # If n > 1, then it's a prime factor
        if n > 1:
            result -= result // n
            
        return result
        
    @staticmethod
    def euler_theorem(a: int, n: int) -> int:
        """
        Euler's theorem: if gcd(a, n) = 1, then a^φ(n) ≡ 1 (mod n).
        
        Returns a^φ(n) mod n.
        """
        if GCD.compute(a, n) != 1:
            raise ValueError("a and n must be coprime")
            
        phi = EulerTotient.compute(n)
        return pow(a, phi, n)


class PrimitiveRoot:
    """
    Primitive root modulo n.
    
    g is a primitive root modulo n if the powers g^1, g^2, ..., g^φ(n)
    are all distinct modulo n (i.e., g generates the multiplicative group mod n).
    """
    
    def __init__(self, g: int, n: int):
        self.g = g
        self.n = n
        
    def is_primitive_root(self) -> bool:
        """Check if g is a primitive root modulo n."""
        if GCD.compute(self.g, self.n) != 1:
            return False
            
        phi = EulerTotient.compute(self.n)
        
        # Check that g^(phi/p) ≢ 1 (mod n) for all prime divisors p of phi
        prime_factors = self._prime_factors(phi)
        
        for p in prime_factors:
            if pow(self.g, phi // p, self.n) == 1:
                return False
                
        return True
        
    @staticmethod
    def _prime_factors(n: int) -> List[int]:
        """Return list of distinct prime factors of n."""
        factors = set()
        d = 2
        
        while d * d <= n:
            while n % d == 0:
                factors.add(d)
                n //= d
            d += 1
            
        if n > 1:
            factors.add(n)
            
        return list(factors)
        
    @staticmethod
    def find_primitive_root(n: int) -> Optional[int]:
        """Find a primitive root modulo n, if one exists."""
        if n == 1:
            return None
            
        phi = EulerTotient.compute(n)
        
        for g in range(2, n):
            if GCD.compute(g, n) != 1:
                continue
                
            root = PrimitiveRoot(g, n)
            if root.is_primitive_root():
                return g
                
        return None


class QuadraticResidue:
    """
    Quadratic residue modulo n.
    
    a is a quadratic residue modulo n if there exists x such that x² ≡ a (mod n).
    """
    
    def __init__(self, a: int, n: int):
        self.a = a % n
        self.n = n
        
    def is_residue(self) -> bool:
        """Check if a is a quadratic residue modulo n."""
        if self.n == 2:
            return True
            
        # Check all possible squares
        for x in range(self.n):
            if (x * x) % self.n == self.a:
                return True
                
        return False
        
    def legendre_symbol(self, p: int) -> int:
        """
        Compute Legendre symbol (a/p).
        
        Returns:
            1 if a is a quadratic residue modulo p and a ≢ 0 (mod p)
            -1 if a is not a quadratic residue modulo p
            0 if a ≡ 0 (mod p)
        """
        if self.a % p == 0:
            return 0
            
        # Use Euler's criterion: (a/p) ≡ a^((p-1)/2) (mod p)
        result = pow(self.a, (p - 1) // 2, p)
        
        return -1 if result == p - 1 else result
        
    def tonelli_shanks(self, p: int) -> Optional[Tuple[int, int]]:
        """
        Tonelli-Shanks algorithm for finding square roots modulo prime p.
        
        Returns (r, -r) where r² ≡ a (mod p), or None if no solution.
        """
        if self.legendre_symbol(p) != 1:
            return None
            
        # Simple case
        if p % 4 == 3:
            r = pow(self.a, (p + 1) // 4, p)
            return (r, p - r)
            
        # General Tonelli-Shanks algorithm
        # Find Q and S such that p - 1 = Q * 2^S
        Q = p - 1
        S = 0
        while Q % 2 == 0:
            Q //= 2
            S += 1
            
        # Find a quadratic non-residue
        z = 2
        while QuadraticResidue(z, p).legendre_symbol(p) != -1:
            z += 1
            
        M = S
        c = pow(z, Q, p)
        t = pow(self.a, Q, p)
        R = pow(self.a, (Q + 1) // 2, p)
        
        while True:
            if t == 0:
                return (0, 0)
            if t == 1:
                return (R, p - R)
                
            # Find least i such that t^(2^i) = 1
            i = 1
            temp = (t * t) % p
            while temp != 1:
                temp = (temp * temp) % p
                i += 1
                
            b = pow(c, 1 << (M - i - 1), p)
            M = i
            c = (b * b) % p
            t = (t * c) % p
            R = (R * b) % p
