"""
Generating Functions Module

This module provides ordinary and exponential generating functions,
and their application to solving recurrence relations.
"""

from typing import List, Callable, Dict, Tuple
import math
from functools import lru_cache


class GeneratingFunction:
    """
    Base class for generating functions.
    A generating function is a formal power series representing a sequence.
    """
    
    def __init__(self, coefficients: List[float], gf_type: str = "ordinary"):
        self.coefficients = coefficients
        self.gf_type = gf_type  # "ordinary" or "exponential"
        
    def __len__(self) -> int:
        """Number of coefficients."""
        return len(self.coefficients)
        
    def __getitem__(self, n: int) -> float:
        """Get nth coefficient."""
        if 0 <= n < len(self.coefficients):
            return self.coefficients[n]
        return 0.0
        
    def evaluate(self, x: float, terms: int = None) -> float:
        """Evaluate generating function at x."""
        if terms is None:
            terms = len(self.coefficients)
        result = 0.0
        for n in range(min(terms, len(self.coefficients))):
            if self.gf_type == "ordinary":
                result += self.coefficients[n] * (x ** n)
            elif self.gf_type == "exponential":
                result += self.coefficients[n] * (x ** n) / math.factorial(n)
        return result
        
    def add(self, other: 'GeneratingFunction') -> 'GeneratingFunction':
        """Add two generating functions."""
        max_len = max(len(self.coefficients), len(other.coefficients))
        new_coeffs = []
        for i in range(max_len):
            c1 = self[i] if i < len(self.coefficients) else 0
            c2 = other[i] if i < len(other.coefficients) else 0
            new_coeffs.append(c1 + c2)
        return GeneratingFunction(new_coeffs, self.gf_type)


class OrdinaryGF:
    """
    Ordinary Generating Function (OGF): G(x) = Σ aₙxⁿ
    Used for counting problems without regard to order.
    """
    
    def __init__(self, sequence: List[float]):
        self.sequence = sequence
        
    def coefficient(self, n: int) -> float:
        """Get coefficient of xⁿ."""
        if 0 <= n < len(self.sequence):
            return self.sequence[n]
        return 0.0
        
    @staticmethod
    def from_closed_form(formula: Callable[[int], float], terms: int) -> 'OrdinaryGF':
        """Create OGF from closed-form formula."""
        return OrdinaryGF([formula(n) for n in range(terms)])
        
    def product(self, other: 'OrdinaryGF', terms: int) -> 'OrdinaryGF':
        """
        Convolution product of two OGFs.
        (fg)(x) = f(x)g(x) corresponds to convolution of coefficients.
        """
        result = [0.0] * terms
        for n in range(terms):
            for k in range(n + 1):
                result[n] += self.coefficient(k) * other.coefficient(n - k)
        return OrdinaryGF(result)
        
    @staticmethod
    def geometric_series(r: float, terms: int) -> 'OrdinaryGF':
        """
        Geometric series: 1/(1-rx) = Σ rⁿxⁿ
        """
        return OrdinaryGF([r**n for n in range(terms)])
        
    @staticmethod
    def binomial_series(m: int, terms: int) -> 'OrdinaryGF':
        """
        Binomial series: (1+x)ᵐ = Σ C(m,n)xⁿ
        """
        from ..combinatorics.counting import Combination
        return OrdinaryGF([Combination.count(m, n) for n in range(min(terms, m + 1))])


class ExponentialGF:
    """
    Exponential Generating Function (EGF): G(x) = Σ (aₙ/n!)xⁿ
    Used for labeled structures and permutation problems.
    """
    
    def __init__(self, sequence: List[float]):
        self.sequence = sequence
        
    def coefficient(self, n: int) -> float:
        """Get nth coefficient (before dividing by n!)."""
        if 0 <= n < len(self.sequence):
            return self.sequence[n]
        return 0.0
        
    def evaluate(self, x: float, terms: int = None) -> float:
        """Evaluate EGF at x."""
        if terms is None:
            terms = len(self.sequence)
        result = 0.0
        for n in range(min(terms, len(self.sequence))):
            result += self.sequence[n] * (x ** n) / math.factorial(n)
        return result
        
    def product(self, other: 'ExponentialGF', terms: int) -> 'ExponentialGF':
        """
        Product of two EGFs corresponds to binomial convolution.
        """
        from ..combinatorics.counting import Combination
        result = [0.0] * terms
        for n in range(terms):
            for k in range(n + 1):
                result[n] += (Combination.count(n, k) * 
                              self.coefficient(k) * 
                              other.coefficient(n - k))
        return ExponentialGF(result)
        
    @staticmethod
    def exponential_function(terms: int) -> 'ExponentialGF':
        """
        e^x = Σ xⁿ/n! has coefficients [1,1,1,...]
        """
        return ExponentialGF([1.0] * terms)
        
    @staticmethod
    def permutation_egf(terms: int) -> 'ExponentialGF':
        """
        Permutations: 1/(1-x) = Σ n!xⁿ/n! = Σ xⁿ
        """
        return ExponentialGF([1.0] * terms)


class RecurrenceRelation:
    """
    Solve linear recurrence relations using generating functions.
    """
    
    def __init__(self, coefficients: List[float], initial_conditions: List[float]):
        """
        coefficients: [c₀, c₁, ..., cₖ] for aₙ = c₁aₙ₋₁ + c₂aₙ₋₂ + ... + cₖaₙ₋ₖ + c₀
        initial_conditions: [a₀, a₁, ..., aₖ₋₁]
        """
        self.coefficients = coefficients
        self.initial_conditions = initial_conditions
        
    @lru_cache(maxsize=1024)
    def compute(self, n: int) -> float:
        """Compute nth term using recurrence."""
        if n < len(self.initial_conditions):
            return self.initial_conditions[n]
            
        result = self.coefficients[0]  # constant term
        k = len(self.coefficients) - 1
        for i in range(1, k + 1):
            result += self.coefficients[i] * self.compute(n - i)
        return result
        
    def characteristic_polynomial(self) -> List[float]:
        """
        Get characteristic polynomial coefficients.
        For aₙ = c₁aₙ₋₁ + ... + cₖaₙ₋ₖ,
        characteristic polynomial is xᵏ - c₁xᵏ⁻¹ - ... - cₖ
        """
        k = len(self.coefficients) - 1
        poly = [0.0] * (k + 1)
        poly[k] = 1.0
        for i in range(1, k + 1):
            poly[k - i] = -self.coefficients[i]
        return poly
        
    def generate_sequence(self, terms: int) -> List[float]:
        """Generate sequence up to n terms."""
        return [self.compute(i) for i in range(terms)]
        
    @staticmethod
    def fibonacci(n: int) -> int:
        """Fibonacci sequence: F(n) = F(n-1) + F(n-2), F(0)=0, F(1)=1."""
        fib = RecurrenceRelation([0, 1, 1], [0, 1])
        return int(fib.compute(n))
        
    @staticmethod
    def lucas(n: int) -> int:
        """Lucas sequence: L(n) = L(n-1) + L(n-2), L(0)=2, L(1)=1."""
        lucas = RecurrenceRelation([0, 1, 1], [2, 1])
        return int(lucas.compute(n))


class ConvolutionProduct:
    """
    Convolution of sequences using generating functions.
    """
    
    @staticmethod
    def ordinary_convolution(seq1: List[float], seq2: List[float]) -> List[float]:
        """
        Ordinary convolution: (a*b)ₙ = Σ aₖbₙ₋ₖ
        Corresponds to product of OGFs.
        """
        n = len(seq1) + len(seq2) - 1
        result = [0.0] * n
        for i in range(len(seq1)):
            for j in range(len(seq2)):
                if i + j < n:
                    result[i + j] += seq1[i] * seq2[j]
        return result
        
    @staticmethod
    def binomial_convolution(seq1: List[float], seq2: List[float]) -> List[float]:
        """
        Binomial convolution: (a*b)ₙ = Σ C(n,k)aₖbₙ₋ₖ
        Corresponds to product of EGFs.
        """
        from ..combinatorics.counting import Combination
        n = len(seq1) + len(seq2) - 1
        result = [0.0] * n
        for i in range(n):
            for k in range(min(i + 1, len(seq1))):
                if i - k < len(seq2):
                    result[i] += Combination.count(i, k) * seq1[k] * seq2[i - k]
        return result
        
    @staticmethod
    def dirichlet_convolution(seq1: List[float], seq2: List[float]) -> List[float]:
        """
        Dirichlet convolution: (a*b)ₙ = Σ_{d|n} aₐbₙ/ₐ
        Used in number theory.
        """
        n = max(len(seq1), len(seq2))
        result = [0.0] * n
        for i in range(1, n):
            for d in range(1, i + 1):
                if i % d == 0 and d < len(seq1) and i // d < len(seq2):
                    result[i] += seq1[d] * seq2[i // d]
        return result


class PartitionGF:
    """
    Generating functions for integer partitions.
    """
    
    @staticmethod
    @lru_cache(maxsize=1024)
    def partition_count(n: int, max_part: int = None) -> int:
        """
        Count partitions of n with parts ≤ max_part.
        p(n) = number of partitions of n.
        """
        if max_part is None:
            max_part = n
        if n == 0:
            return 1
        if n < 0 or max_part <= 0:
            return 0
            
        # Use or don't use max_part
        return (PartitionGF.partition_count(n - max_part, max_part) +
                PartitionGF.partition_count(n, max_part - 1))
        
    @staticmethod
    def partition_distinct(n: int) -> int:
        """Count partitions of n into distinct parts."""
        return PartitionGF._partition_distinct_helper(n, n)
        
    @staticmethod
    @lru_cache(maxsize=1024)
    def _partition_distinct_helper(n: int, max_part: int) -> int:
        """Helper for distinct partitions."""
        if n == 0:
            return 1
        if n < 0 or max_part <= 0:
            return 0
        return (PartitionGF._partition_distinct_helper(n - max_part, max_part - 1) +
                PartitionGF._partition_distinct_helper(n, max_part - 1))
        
    @staticmethod
    def pentagonal_number_theorem(n: int, terms: int = 20) -> int:
        """
        Use Euler's pentagonal number theorem for partition function.
        p(n) = p(n-1) + p(n-2) - p(n-5) - p(n-7) + p(n-12) + ...
        """
        if n < 0:
            return 0
        if n == 0:
            return 1
            
        @lru_cache(maxsize=1024)
        def p(n):
            if n < 0:
                return 0
            if n == 0:
                return 1
            result = 0
            for k in range(1, terms):
                pent1 = k * (3 * k - 1) // 2
                pent2 = k * (3 * k + 1) // 2
                sign = (-1) ** (k + 1)
                if n - pent1 >= 0:
                    result += sign * p(n - pent1)
                if n - pent2 >= 0:
                    result += sign * p(n - pent2)
            return result
            
        return p(n)
