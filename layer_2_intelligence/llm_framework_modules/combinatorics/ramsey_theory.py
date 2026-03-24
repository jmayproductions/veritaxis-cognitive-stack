"""
Ramsey Theory Module

This module provides Ramsey numbers, extremal combinatorics, and related concepts.
"""

from typing import List, Set, Tuple, Optional, Dict
from itertools import combinations
import math


class RamseyNumber:
    """
    Ramsey number R(s,t): minimum n such that any 2-coloring of Kₙ
    contains a monochromatic Kₛ in color 1 or Kₜ in color 2.
    """
    
    # Known Ramsey numbers (small values)
    KNOWN_VALUES = {
        (1, 1): 1, (1, 2): 1, (2, 1): 1,
        (2, 2): 2, (2, 3): 3, (3, 2): 3,
        (2, 4): 4, (4, 2): 4, (2, 5): 5, (5, 2): 5,
        (3, 3): 6, (3, 4): 9, (4, 3): 9,
        (3, 5): 14, (5, 3): 14, (4, 4): 18,
    }
    
    @staticmethod
    def get_known(s: int, t: int) -> Optional[int]:
        """Get known Ramsey number R(s,t)."""
        return RamseyNumber.KNOWN_VALUES.get((s, t))
        
    @staticmethod
    def upper_bound(s: int, t: int) -> int:
        """
        Upper bound: R(s,t) ≤ C(s+t-2, s-1)
        This is the Erdős-Szekeres bound.
        """
        from ..combinatorics.counting import Combination
        return Combination.count(s + t - 2, s - 1)
        
    @staticmethod
    def lower_bound_probabilistic(s: int) -> int:
        """
        Diagonal lower bound using probabilistic method:
        R(s,s) > 2^(s/2) / e√2
        """
        return int(2 ** (s / 2) / (math.e * math.sqrt(2)))
        
    @staticmethod
    def symmetry(s: int, t: int) -> bool:
        """Verify R(s,t) = R(t,s)."""
        known_s_t = RamseyNumber.get_known(s, t)
        known_t_s = RamseyNumber.get_known(t, s)
        if known_s_t is not None and known_t_s is not None:
            return known_s_t == known_t_s
        return True  # Assumed true


class RamseyTheorem:
    """
    Ramsey's theorem: for any r (number of colors) and s (clique size),
    there exists N such that any r-coloring of Kₙ (n ≥ N) contains
    a monochromatic Kₛ.
    """
    
    def __init__(self, colors: int, clique_size: int):
        self.colors = colors
        self.clique_size = clique_size
        
    def finite_version_bound(self) -> int:
        """
        Bound on N for finite Ramsey theorem.
        Very loose bound using tower function.
        """
        # Extremely loose bound
        return self.colors ** self.clique_size
        
    def check_coloring(self, n: int, coloring: Dict[Tuple[int, int], int]) -> Optional[Set[int]]:
        """
        Check if a coloring of Kₙ has a monochromatic clique of size s.
        Returns the clique if found, None otherwise.
        """
        # Check all possible cliques
        for clique in combinations(range(n), self.clique_size):
            # Check if this clique is monochromatic
            edges_colors = set()
            for i in range(len(clique)):
                for j in range(i + 1, len(clique)):
                    edge = (min(clique[i], clique[j]), max(clique[i], clique[j]))
                    edges_colors.add(coloring.get(edge, 0))
                    
            if len(edges_colors) == 1:
                return set(clique)
                
        return None
        
    def infinite_version(self) -> str:
        """
        Statement of infinite Ramsey theorem.
        """
        return (f"For any {self.colors}-coloring of edges of the complete graph on ℕ, "
                f"there exists an infinite monochromatic complete subgraph.")


class VanDerWaerdenNumber:
    """
    Van der Waerden number W(r,k): minimum n such that any r-coloring
    of {1,2,...,n} contains a monochromatic arithmetic progression of length k.
    """
    
    # Known small values
    KNOWN_VALUES = {
        (2, 3): 9, (2, 4): 35, (2, 5): 178,
        (3, 3): 27, (4, 3): 76,
    }
    
    @staticmethod
    def get_known(r: int, k: int) -> Optional[int]:
        """Get known van der Waerden number."""
        return VanDerWaerdenNumber.KNOWN_VALUES.get((r, k))
        
    @staticmethod
    def check_progression(coloring: List[int], k: int) -> Optional[Tuple[int, int, int]]:
        """
        Check if coloring contains monochromatic AP of length k.
        Returns (start, difference, color) if found.
        """
        n = len(coloring)
        for start in range(n):
            for diff in range(1, n):
                if start + (k - 1) * diff >= n:
                    break
                    
                # Check if AP is monochromatic
                color = coloring[start]
                is_mono = all(coloring[start + i * diff] == color for i in range(k))
                
                if is_mono:
                    return (start, diff, color)
                    
        return None
        
    def van_der_waerden_theorem(self, r: int, k: int) -> str:
        """Statement of van der Waerden's theorem."""
        return (f"For any {r}-coloring of positive integers, "
                f"there exists a monochromatic arithmetic progression of length {k}.")


class SchurNumber:
    """
    Schur number S(r): maximum n such that {1,2,...,n} can be r-colored
    without a monochromatic solution to x + y = z.
    """
    
    # Known values
    KNOWN_VALUES = {
        1: 1, 2: 4, 3: 13, 4: 44, 5: 160,
    }
    
    @staticmethod
    def get_known(r: int) -> Optional[int]:
        """Get known Schur number."""
        return SchurNumber.KNOWN_VALUES.get(r)
        
    @staticmethod
    def check_schur_triple(coloring: List[int]) -> Optional[Tuple[int, int, int, int]]:
        """
        Check if coloring has monochromatic x + y = z.
        Returns (x, y, z, color) if found.
        """
        n = len(coloring)
        for x in range(1, n + 1):
            for y in range(x, n + 1):
                z = x + y
                if z <= n:
                    if coloring[x-1] == coloring[y-1] == coloring[z-1]:
                        return (x, y, z, coloring[x-1])
        return None
        
    @staticmethod
    def lower_bound(r: int) -> int:
        """Lower bound: S(r) ≥ 3^r - 1."""
        return 3 ** r - 1


class ExtremalCombinatorics:
    """
    Extremal combinatorics: study of maximum/minimum size of structures
    with given properties.
    """
    
    @staticmethod
    def turan_edge_count(n: int, r: int) -> int:
        """
        Turán's theorem: maximum edges in Kᵣ-free graph on n vertices.
        t(n,r) = (1 - 1/(r-1)) * n²/2
        """
        return int((1 - 1 / (r - 1)) * n * n / 2)
        
    @staticmethod
    def mantel_theorem(n: int) -> int:
        """
        Mantel's theorem: maximum edges in triangle-free graph.
        Special case of Turán with r=3.
        """
        return n * n // 4
        
    @staticmethod
    def sperner_theorem(n: int) -> int:
        """
        Sperner's theorem: maximum size of antichain in 2^[n].
        Answer: C(n, n//2)
        """
        from ..combinatorics.counting import Combination
        return Combination.count(n, n // 2)
        
    @staticmethod
    def erdos_ko_rado_bound(n: int, k: int) -> int:
        """
        Erdős-Ko-Rado theorem: maximum size of intersecting k-uniform family.
        For n ≥ 2k: C(n-1, k-1)
        """
        from ..combinatorics.counting import Combination
        if n >= 2 * k:
            return Combination.count(n - 1, k - 1)
        return 0


class TuranTheorem:
    """
    Turán's theorem: extremal results for Kᵣ-free graphs.
    """
    
    def __init__(self, n: int, r: int):
        """
        n: number of vertices
        r: forbidden clique size (Kᵣ-free)
        """
        self.n = n
        self.r = r
        
    def turan_number(self) -> int:
        """
        ex(n, Kᵣ): maximum edges in Kᵣ-free graph on n vertices.
        """
        if self.r <= 1:
            return 0
        return int((1 - 1 / (self.r - 1)) * self.n * self.n / 2)
        
    def turan_graph_partitions(self) -> List[int]:
        """
        Partition sizes for Turán graph T(n,r-1).
        Divide n vertices into r-1 parts as evenly as possible.
        """
        parts = self.r - 1
        base_size = self.n // parts
        remainder = self.n % parts
        
        partition = [base_size + 1] * remainder + [base_size] * (parts - remainder)
        return partition
        
    def density(self) -> float:
        """Edge density of Turán graph."""
        max_edges = self.n * (self.n - 1) // 2
        if max_edges == 0:
            return 0.0
        return self.turan_number() / max_edges


class ErdosKoRado:
    """
    Erdős-Ko-Rado theorem: extremal results for intersecting families.
    """
    
    def __init__(self, n: int, k: int):
        """
        n: size of ground set
        k: size of subsets
        """
        self.n = n
        self.k = k
        
    def maximum_family_size(self) -> int:
        """
        Maximum size of intersecting k-uniform family on n elements.
        For n ≥ 2k: C(n-1, k-1)
        """
        from ..combinatorics.counting import Combination
        if self.n >= 2 * self.k:
            return Combination.count(self.n - 1, self.k - 1)
        # For n < 2k, all k-subsets form an intersecting family
        return Combination.count(self.n, self.k)
        
    def is_intersecting_family(self, family: List[Set[int]]) -> bool:
        """Check if family is intersecting (any two sets share an element)."""
        for i in range(len(family)):
            for j in range(i + 1, len(family)):
                if not (family[i] & family[j]):
                    return False
        return True
        
    def is_uniform(self, family: List[Set[int]]) -> bool:
        """Check if family is k-uniform (all sets have size k)."""
        return all(len(s) == self.k for s in family)
        
    def canonical_example(self) -> List[Set[int]]:
        """
        Canonical intersecting family: all k-subsets containing element 0.
        This achieves the maximum size.
        """
        family = []
        for subset in combinations(range(1, self.n), self.k - 1):
            family.append({0} | set(subset))
        return family
