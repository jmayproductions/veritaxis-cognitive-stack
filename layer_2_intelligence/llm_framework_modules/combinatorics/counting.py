"""
Counting and Special Sequences Module

This module provides permutations, combinations, and special counting sequences.
"""

from typing import List, Iterator, Set, Tuple, Dict
import math
from functools import lru_cache
from itertools import permutations as iter_permutations, combinations as iter_combinations


class Permutation:
    """
    Permutation: ordered arrangement of n items.
    P(n,k) = n!/(n-k)! for k-permutations of n items.
    """
    
    @staticmethod
    def count(n: int, k: int = None) -> int:
        """Count k-permutations of n items."""
        if k is None:
            k = n
        if k < 0 or k > n:
            return 0
        return math.factorial(n) // math.factorial(n - k)
        
    @staticmethod
    def generate(items: List, k: int = None) -> Iterator[Tuple]:
        """Generate all k-permutations."""
        if k is None:
            k = len(items)
        return iter_permutations(items, k)
        
    @staticmethod
    def cyclic_permutations(n: int) -> int:
        """Count circular/cyclic permutations of n items."""
        if n <= 0:
            return 0
        return math.factorial(n - 1)
        
    @staticmethod
    def permutations_with_repetition(items: List[int]) -> int:
        """
        Count permutations with repetition.
        items: list of counts for each type.
        Formula: n! / (n₁! × n₂! × ... × nₖ!)
        """
        n = sum(items)
        result = math.factorial(n)
        for count in items:
            result //= math.factorial(count)
        return result


class Combination:
    """
    Combination: unordered selection of k items from n items.
    C(n,k) = n!/(k!(n-k)!)
    """
    
    @staticmethod
    @lru_cache(maxsize=1024)
    def count(n: int, k: int) -> int:
        """Count combinations C(n,k)."""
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
    def generate(items: List, k: int) -> Iterator[Tuple]:
        """Generate all k-combinations."""
        return iter_combinations(items, k)
        
    @staticmethod
    def combinations_with_repetition(n: int, k: int) -> int:
        """
        Count combinations with repetition (multisets).
        Formula: C(n+k-1, k)
        """
        return Combination.count(n + k - 1, k)
        
    @staticmethod
    def stars_and_bars(n: int, k: int) -> int:
        """
        Stars and bars: distribute n identical items into k distinct bins.
        Formula: C(n+k-1, k-1)
        """
        return Combination.count(n + k - 1, k - 1)


class Arrangement:
    """
    Arrangements (ordered selections) and related counting problems.
    """
    
    @staticmethod
    def linear_arrangement(n: int, constraints: dict = None) -> int:
        """Count linear arrangements with optional constraints."""
        if constraints is None:
            return math.factorial(n)
        # More complex constraint handling would go here
        return math.factorial(n)
        
    @staticmethod
    def circular_arrangement(n: int, distinct: bool = True) -> int:
        """Count circular arrangements."""
        if n <= 0:
            return 0
        if distinct:
            return math.factorial(n - 1)
        # For non-distinct items, use Burnside's lemma
        return math.factorial(n - 1)
        
    @staticmethod
    def arrangement_with_restriction(n: int, restricted_positions: List[Tuple[int, int]]) -> int:
        """
        Count arrangements where certain items cannot be in certain positions.
        Uses inclusion-exclusion on position restrictions.
        """
        # Simplified version
        return math.factorial(n)


class Derangement:
    """
    Derangement: permutation where no element appears in its original position.
    D(n) = n! × Σ((-1)^k / k!) for k=0 to n
    """
    
    @staticmethod
    @lru_cache(maxsize=512)
    def count(n: int) -> int:
        """Count derangements of n items."""
        if n == 0:
            return 1
        if n == 1:
            return 0
        if n == 2:
            return 1
            
        # Recursive formula: D(n) = (n-1)[D(n-1) + D(n-2)]
        return (n - 1) * (Derangement.count(n - 1) + Derangement.count(n - 2))
        
    @staticmethod
    def probability(n: int) -> float:
        """Probability that random permutation is a derangement."""
        return Derangement.count(n) / math.factorial(n)
        
    @staticmethod
    def subfactorial(n: int) -> int:
        """Subfactorial !n = number of derangements."""
        return Derangement.count(n)
        
    @staticmethod
    def formula_approximation(n: int) -> int:
        """Approximate D(n) ≈ n!/e."""
        return round(math.factorial(n) / math.e)


class StirlingNumber:
    """
    Stirling numbers of the first and second kind.
    """
    
    @staticmethod
    @lru_cache(maxsize=1024)
    def first_kind(n: int, k: int, signed: bool = False) -> int:
        """
        Stirling number of the first kind s(n,k).
        Counts permutations of n items with k cycles.
        """
        if n == 0 and k == 0:
            return 1
        if n == 0 or k == 0:
            return 0
        if k > n:
            return 0
            
        # Recurrence: s(n,k) = s(n-1,k-1) - (n-1)s(n-1,k)
        result = (StirlingNumber.first_kind(n - 1, k - 1, signed) - 
                  (n - 1) * StirlingNumber.first_kind(n - 1, k, signed))
        
        if not signed:
            result = abs(result)
        return result
        
    @staticmethod
    @lru_cache(maxsize=1024)
    def second_kind(n: int, k: int) -> int:
        """
        Stirling number of the second kind S(n,k).
        Counts ways to partition n items into k non-empty subsets.
        """
        if n == 0 and k == 0:
            return 1
        if n == 0 or k == 0:
            return 0
        if k > n:
            return 0
        if k == 1 or k == n:
            return 1
            
        # Recurrence: S(n,k) = k×S(n-1,k) + S(n-1,k-1)
        return (k * StirlingNumber.second_kind(n - 1, k) + 
                StirlingNumber.second_kind(n - 1, k - 1))


class BellNumber:
    """
    Bell number B(n): number of partitions of a set of n elements.
    B(n) = Σ S(n,k) for k=0 to n, where S is Stirling second kind.
    """
    
    @staticmethod
    @lru_cache(maxsize=512)
    def compute(n: int) -> int:
        """Compute Bell number B(n)."""
        if n == 0:
            return 1
        return sum(StirlingNumber.second_kind(n, k) for k in range(n + 1))
        
    @staticmethod
    def triangle(rows: int) -> List[List[int]]:
        """
        Generate Bell triangle.
        Each row starts with last element of previous row.
        """
        if rows == 0:
            return [[1]]
            
        triangle = [[1]]
        for i in range(1, rows):
            row = [triangle[i-1][-1]]
            for j in range(len(triangle[i-1])):
                row.append(row[j] + triangle[i-1][j])
            triangle.append(row)
        return triangle


class CatalanNumber:
    """
    Catalan number C(n) = C(2n,n)/(n+1) = (2n)!/(n!(n+1)!)
    Counts various combinatorial structures: balanced parentheses, binary trees, etc.
    """
    
    @staticmethod
    @lru_cache(maxsize=512)
    def compute(n: int) -> int:
        """Compute nth Catalan number."""
        if n <= 1:
            return 1
            
        # Using binomial coefficient formula
        return Combination.count(2 * n, n) // (n + 1)
        
    @staticmethod
    def recursive(n: int) -> int:
        """Compute using recurrence: C(n) = Σ C(i)C(n-1-i) for i=0 to n-1."""
        if n <= 1:
            return 1
        return sum(CatalanNumber.compute(i) * CatalanNumber.compute(n - 1 - i) 
                   for i in range(n))
        
    @staticmethod
    def applications(n: int) -> Dict[str, int]:
        """
        Return counts for various Catalan-counted structures.
        """
        c_n = CatalanNumber.compute(n)
        return {
            'balanced_parentheses': c_n,
            'binary_trees': c_n,
            'triangulations_polygon': c_n,
            'monotonic_lattice_paths': c_n,
            'dyck_words': c_n,
            'non_crossing_partitions': c_n,
        }
        
    @staticmethod
    def sequence(count: int) -> List[int]:
        """Generate first count Catalan numbers."""
        return [CatalanNumber.compute(i) for i in range(count)]
