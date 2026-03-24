"""
Core Combinatorics Module

This module provides fundamental counting principles and basic combinatorial structures.

⚠️  NOTE ⚠️
CountingPrinciple.count() is abstract. CombinatoricsModule methods ARE functional.
"""

import warnings
from typing import List, Set, Dict, Tuple, Optional, Callable
import math
from functools import lru_cache


class CombinatoricsModule:
    """Main combinatorics reasoning module."""
    
    def __init__(self):
        self.name = "Combinatorics"
        self.principles = []
        
    def apply_principle(self, principle_type: str, **kwargs):
        """Apply a specific counting principle."""
        if principle_type == "addition":
            return self._addition_principle(kwargs.get('sets', []))
        elif principle_type == "multiplication":
            return self._multiplication_principle(kwargs.get('choices', []))
        elif principle_type == "pigeonhole":
            return self._pigeonhole_check(kwargs.get('items', 0), kwargs.get('containers', 0))
        elif principle_type == "inclusion_exclusion":
            return self._inclusion_exclusion(kwargs.get('sets', []))
        return None
        
    def _addition_principle(self, sets: List[Set]) -> int:
        """Count disjoint union."""
        total = 0
        for s in sets:
            total += len(s)
        return total
        
    def _multiplication_principle(self, choices: List[int]) -> int:
        """Count sequential independent choices."""
        result = 1
        for c in choices:
            result *= c
        return result
        
    def _pigeonhole_check(self, items: int, containers: int) -> bool:
        """Check if pigeonhole principle applies."""
        return items > containers
        
    def _inclusion_exclusion(self, sets: List[Set]) -> int:
        """Apply inclusion-exclusion for overlapping sets."""
        from itertools import combinations
        n = len(sets)
        total = 0
        
        for k in range(1, n + 1):
            sign = (-1) ** (k + 1)
            for combo in combinations(range(n), k):
                intersection = sets[combo[0]].copy()
                for i in combo[1:]:
                    intersection &= sets[i]
                total += sign * len(intersection)
                
        return total


class CountingPrinciple:
    """Abstract base for counting principles."""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        
    def count(self, *args, **kwargs) -> int:
        """Compute the count."""
        raise NotImplementedError(
            "CountingPrinciple.count() is abstract. "
            "Subclasses must implement counting for their specific principle type."
        )


class PigeonholePrinciple:
    """
    Pigeonhole Principle: If n items are placed into m containers and n > m,
    then at least one container must hold more than one item.
    """
    
    def __init__(self, items: int, containers: int):
        self.items = items
        self.containers = containers
        
    def applies(self) -> bool:
        """Check if principle applies."""
        return self.items > self.containers
        
    def minimum_repetitions(self) -> int:
        """Minimum items in some container."""
        if not self.applies():
            return 1
        return math.ceil(self.items / self.containers)
        
    def generalized_bound(self, min_per_hole: int) -> int:
        """Generalized: min items needed to guarantee min_per_hole in some container."""
        return self.containers * (min_per_hole - 1) + 1


class InclusionExclusion:
    """
    Inclusion-Exclusion Principle for counting unions of overlapping sets.
    |A₁ ∪ A₂ ∪ ... ∪ Aₙ| = Σ|Aᵢ| - Σ|Aᵢ ∩ Aⱼ| + Σ|Aᵢ ∩ Aⱼ ∩ Aₖ| - ...
    """
    
    def __init__(self, sets: List[Set]):
        self.sets = sets
        
    def count_union(self) -> int:
        """Count elements in union using inclusion-exclusion."""
        from itertools import combinations
        n = len(self.sets)
        total = 0
        
        for k in range(1, n + 1):
            sign = (-1) ** (k + 1)
            for combo in combinations(range(n), k):
                intersection = self.sets[combo[0]].copy()
                for i in combo[1:]:
                    intersection &= self.sets[i]
                total += sign * len(intersection)
                
        return total
        
    def count_intersection(self, indices: List[int]) -> int:
        """Count specific intersection."""
        if not indices:
            return 0
        result = self.sets[indices[0]].copy()
        for i in indices[1:]:
            result &= self.sets[i]
        return len(result)


class BinomialCoefficient:
    """
    Binomial coefficient C(n,k) = n!/(k!(n-k)!)
    Number of ways to choose k items from n items.
    """
    
    @staticmethod
    @lru_cache(maxsize=1024)
    def compute(n: int, k: int) -> int:
        """Compute C(n,k) efficiently."""
        if k < 0 or k > n:
            return 0
        if k == 0 or k == n:
            return 1
        if k > n - k:
            k = n - k
            
        result = 1
        for i in range(k):
            result = result * (n - i) // (i + 1)
        return result
        
    @staticmethod
    def pascal_triangle(rows: int) -> List[List[int]]:
        """Generate Pascal's triangle."""
        triangle = [[1]]
        for i in range(1, rows):
            row = [1]
            for j in range(1, i):
                row.append(triangle[i-1][j-1] + triangle[i-1][j])
            row.append(1)
            triangle.append(row)
        return triangle
        
    @staticmethod
    def binomial_identity(n: int, k: int, identity_type: str = "symmetry") -> bool:
        """Verify binomial identities."""
        if identity_type == "symmetry":
            return BinomialCoefficient.compute(n, k) == BinomialCoefficient.compute(n, n - k)
        elif identity_type == "pascal":
            if k == 0 or k == n:
                return True
            return (BinomialCoefficient.compute(n, k) == 
                    BinomialCoefficient.compute(n-1, k-1) + BinomialCoefficient.compute(n-1, k))
        return False


class MultinomialCoefficient:
    """
    Multinomial coefficient: n!/(k₁!k₂!...kₘ!)
    Number of ways to partition n items into groups of sizes k₁, k₂, ..., kₘ.
    """
    
    @staticmethod
    def compute(n: int, partition: List[int]) -> int:
        """Compute multinomial coefficient."""
        if sum(partition) != n:
            return 0
            
        result = math.factorial(n)
        for k in partition:
            result //= math.factorial(k)
        return result
        
    @staticmethod
    def multinomial_theorem(x: List[float], n: int) -> Dict[Tuple, float]:
        """
        Expand (x₁ + x₂ + ... + xₘ)ⁿ using multinomial theorem.
        Returns dict of {exponent_tuple: coefficient}.
        """
        from itertools import combinations_with_replacement
        m = len(x)
        result = {}
        
        # Generate all partitions of n into m parts
        def partitions(n, m):
            if m == 1:
                yield [n]
            else:
                for i in range(n + 1):
                    for p in partitions(n - i, m - 1):
                        yield [i] + p
        
        for partition in partitions(n, m):
            coeff = MultinomialCoefficient.compute(n, partition)
            term = coeff
            for i, exp in enumerate(partition):
                term *= x[i] ** exp
            result[tuple(partition)] = term
            
        return result


class DoubleCounting:
    """
    Double counting: proving combinatorial identities by counting the same set
    in two different ways.
    """
    
    def __init__(self, description: str = ""):
        self.description = description
        self.count1 = None
        self.count2 = None
        
    def set_counts(self, count1: int, count2: int):
        """Set the two counts."""
        self.count1 = count1
        self.count2 = count2
        
    def verify_equality(self) -> bool:
        """Verify both counts are equal."""
        if self.count1 is None or self.count2 is None:
            return False
        return self.count1 == self.count2
        
    @staticmethod
    def handshake_lemma(degrees: List[int]) -> bool:
        """
        Verify handshake lemma: sum of degrees equals twice the number of edges.
        This is a classic double counting argument.
        """
        total_degree = sum(degrees)
        return total_degree % 2 == 0
        
    @staticmethod
    def vandermonde_identity(m: int, n: int, r: int) -> bool:
        """
        Verify Vandermonde's identity: C(m+n,r) = Σ C(m,k)C(n,r-k) for k=0 to r.
        This uses double counting on choosing r items from two groups.
        """
        lhs = BinomialCoefficient.compute(m + n, r)
        rhs = sum(BinomialCoefficient.compute(m, k) * BinomialCoefficient.compute(n, r - k)
                  for k in range(r + 1))
        return lhs == rhs
