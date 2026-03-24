"""
Combinatorial Designs Module

This module provides block designs, Latin squares, and related structures.
"""

from typing import List, Set, Tuple, Optional, Dict
from itertools import combinations


class BlockDesign:
    """
    Block design: collection of subsets (blocks) of a set with specific properties.
    """
    
    def __init__(self, points: int, blocks: List[Set[int]]):
        """
        points: number of points (elements)
        blocks: list of blocks (subsets)
        """
        self.points = points
        self.blocks = blocks
        
    def is_design(self, v: int, k: int, lambda_param: int) -> bool:
        """
        Check if this is a (v,k,λ)-design:
        - v points
        - each block has k points
        - each pair of points appears in exactly λ blocks
        """
        if self.points != v:
            return False
            
        # Check block sizes
        for block in self.blocks:
            if len(block) != k:
                return False
                
        # Check pair coverage
        pair_count = {}
        for block in self.blocks:
            for pair in combinations(block, 2):
                pair_count[pair] = pair_count.get(pair, 0) + 1
                
        # All pairs should appear λ times
        for i in range(v):
            for j in range(i + 1, v):
                if pair_count.get((i, j), 0) != lambda_param:
                    return False
                    
        return True
        
    def parameters(self) -> Tuple[int, int, int, int]:
        """
        Compute (v, b, r, k) parameters:
        v = number of points
        b = number of blocks
        r = replication number (points per block)
        k = block size
        """
        v = self.points
        b = len(self.blocks)
        
        if b == 0:
            return (v, 0, 0, 0)
            
        k = len(self.blocks[0]) if self.blocks else 0
        
        # Count point occurrences
        point_counts = [0] * v
        for block in self.blocks:
            for point in block:
                point_counts[point] += 1
        r = point_counts[0] if point_counts else 0
        
        return (v, b, r, k)
        
    def is_balanced(self) -> bool:
        """Check if design is balanced (each point appears equally often)."""
        point_counts = [0] * self.points
        for block in self.blocks:
            for point in block:
                point_counts[point] += 1
        return len(set(point_counts)) == 1


class SteinerSystem:
    """
    Steiner system S(t,k,v): a t-(v,k,1) design.
    Every t-subset of points appears in exactly one block of size k.
    """
    
    def __init__(self, t: int, k: int, v: int, blocks: List[Set[int]] = None):
        self.t = t
        self.k = k
        self.v = v
        self.blocks = blocks if blocks is not None else []
        
    def is_steiner_system(self) -> bool:
        """Verify this is a valid Steiner system."""
        # Check all blocks have size k
        for block in self.blocks:
            if len(block) != self.k:
                return False
                
        # Check each t-subset appears exactly once
        t_subset_count = {}
        for block in self.blocks:
            for t_subset in combinations(block, self.t):
                t_subset_count[t_subset] = t_subset_count.get(t_subset, 0) + 1
                
        # All t-subsets from v points should appear exactly once
        for t_subset in combinations(range(self.v), self.t):
            if t_subset_count.get(t_subset, 0) != 1:
                return False
                
        return True
        
    @staticmethod
    def fano_plane() -> 'SteinerSystem':
        """
        Construct the Fano plane: S(2,3,7).
        The smallest non-trivial Steiner system.
        """
        blocks = [
            {0, 1, 2}, {0, 3, 4}, {0, 5, 6},
            {1, 3, 5}, {1, 4, 6}, {2, 3, 6}, {2, 4, 5}
        ]
        return SteinerSystem(2, 3, 7, blocks)
        
    def number_of_blocks(self) -> int:
        """
        Compute number of blocks in S(t,k,v).
        b = C(v,t) / C(k,t)
        """
        from ..combinatorics.counting import Combination
        return Combination.count(self.v, self.t) // Combination.count(self.k, self.t)


class LatinSquare:
    """
    Latin square: n×n array with n symbols, each appearing exactly once per row and column.
    """
    
    def __init__(self, n: int, square: List[List[int]] = None):
        self.n = n
        self.square = square if square is not None else [[0]*n for _ in range(n)]
        
    def is_valid(self) -> bool:
        """Check if this is a valid Latin square."""
        # Check dimensions
        if len(self.square) != self.n:
            return False
        for row in self.square:
            if len(row) != self.n:
                return False
                
        # Check rows
        for row in self.square:
            if set(row) != set(range(self.n)):
                return False
                
        # Check columns
        for col in range(self.n):
            column = [self.square[row][col] for row in range(self.n)]
            if set(column) != set(range(self.n)):
                return False
                
        return True
        
    def is_orthogonal(self, other: 'LatinSquare') -> bool:
        """
        Check if two Latin squares are orthogonal.
        When superimposed, all n² ordered pairs appear exactly once.
        """
        if self.n != other.n:
            return False
            
        pairs = set()
        for i in range(self.n):
            for j in range(self.n):
                pair = (self.square[i][j], other.square[i][j])
                if pair in pairs:
                    return False
                pairs.add(pair)
                
        return len(pairs) == self.n * self.n
        
    @staticmethod
    def cyclic_latin_square(n: int) -> 'LatinSquare':
        """Generate cyclic Latin square of order n."""
        square = [[(i + j) % n for j in range(n)] for i in range(n)]
        return LatinSquare(n, square)


class OrthogonalArray:
    """
    Orthogonal array OA(t, k, v):
    v^t × k array where every v^t t-tuple appears in some row.
    """
    
    def __init__(self, t: int, k: int, v: int, array: List[List[int]] = None):
        self.t = t
        self.k = k
        self.v = v
        self.array = array if array is not None else []
        
    def is_valid(self) -> bool:
        """Check if this is a valid orthogonal array."""
        # Should have v^t rows and k columns
        if len(self.array) != self.v ** self.t:
            return False
            
        for row in self.array:
            if len(row) != self.k:
                return False
                
        # Check every t-tuple appears in each t columns
        from itertools import combinations
        for cols in combinations(range(self.k), self.t):
            tuples = set()
            for row in self.array:
                t_tuple = tuple(row[c] for c in cols)
                tuples.add(t_tuple)
            # Should have all v^t possible tuples
            if len(tuples) != self.v ** self.t:
                return False
                
        return True
        
    def strength(self) -> int:
        """Return the strength t of the orthogonal array."""
        return self.t


class BalancedIncomplete:
    """
    Balanced Incomplete Block Design (BIBD):
    A (v,b,r,k,λ)-design where:
    - v points
    - b blocks
    - each point in r blocks
    - each block has k points (k < v)
    - each pair in λ blocks
    """
    
    def __init__(self, v: int, blocks: List[Set[int]]):
        self.v = v
        self.blocks = blocks
        
    def parameters(self) -> Tuple[int, int, int, int, int]:
        """Compute (v, b, r, k, λ)."""
        v = self.v
        b = len(self.blocks)
        
        # Count point occurrences (r)
        point_counts = [0] * v
        for block in self.blocks:
            for point in block:
                point_counts[point] += 1
        r = point_counts[0] if point_counts else 0
        
        # Block size (k)
        k = len(self.blocks[0]) if self.blocks else 0
        
        # Pair occurrences (λ)
        pair_count = {}
        for block in self.blocks:
            for pair in combinations(block, 2):
                pair_count[pair] = pair_count.get(pair, 0) + 1
        lambda_val = list(pair_count.values())[0] if pair_count else 0
        
        return (v, b, r, k, lambda_val)
        
    def check_fishers_inequality(self) -> bool:
        """
        Fisher's inequality: For a BIBD, if k < v then b ≥ v.
        """
        v, b, r, k, lambda_val = self.parameters()
        if k < v:
            return b >= v
        return True
        
    def is_symmetric(self) -> bool:
        """Check if design is symmetric (b = v)."""
        v, b, r, k, lambda_val = self.parameters()
        return b == v


class ResolvableDesign:
    """
    Resolvable design: blocks can be partitioned into parallel classes,
    where each parallel class partitions all points.
    """
    
    def __init__(self, points: int, blocks: List[Set[int]]):
        self.points = points
        self.blocks = blocks
        
    def find_parallel_class(self, available_blocks: Set[int]) -> Optional[List[int]]:
        """Find a parallel class from available blocks."""
        points_covered = set()
        parallel_class = []
        
        for block_idx in available_blocks:
            block = self.blocks[block_idx]
            if not (block & points_covered):  # No overlap
                parallel_class.append(block_idx)
                points_covered |= block
                if len(points_covered) == self.points:
                    return parallel_class
                    
        return None if len(points_covered) != self.points else parallel_class
        
    def is_resolvable(self) -> bool:
        """Check if design is resolvable."""
        available = set(range(len(self.blocks)))
        
        while available:
            parallel_class = self.find_parallel_class(available)
            if parallel_class is None:
                return False
            available -= set(parallel_class)
            
        return True
        
    def resolution(self) -> List[List[int]]:
        """Find a resolution (partition into parallel classes)."""
        available = set(range(len(self.blocks)))
        resolution = []
        
        while available:
            parallel_class = self.find_parallel_class(available)
            if parallel_class is None:
                break
            resolution.append(parallel_class)
            available -= set(parallel_class)
            
        return resolution if not available else []
