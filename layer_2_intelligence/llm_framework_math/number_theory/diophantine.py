"""
Diophantine Equations
=====================

Integer solutions to polynomial equations.
"""

from typing import List, Tuple, Optional, Set
from dataclasses import dataclass
import math
from .core import GCD, ExtendedEuclidean


@dataclass
class DiophantineEquation:
    """
    Base class for Diophantine equations (polynomial equations with integer solutions).
    
    Named after Diophantus of Alexandria (c. 200-284 AD).
    """
    
    def has_integer_solutions(self) -> bool:
        """Check if the equation has integer solutions."""
        raise NotImplementedError(
            "DiophantineEquation.has_integer_solutions() is abstract. Subclasses MUST implement solvability test. "
            "Should return True if the equation has at least one integer solution, False otherwise. "
            "Example: LinearDiophantine(2, 3, 1).has_integer_solutions() → True (gcd(2,3)=1 divides 1)"
        )
        
    def find_solutions(self, limit: int = 100) -> List[Tuple[int, ...]]:
        """Find integer solutions within given limit."""
        raise NotImplementedError(
            "DiophantineEquation.find_solutions() is abstract. Subclasses MUST implement solution search. "
            "Returns list of tuples representing all solutions found within limit. "
            "Limit parameter typically controls search range or maximum number of solutions."
        )


@dataclass
class LinearDiophantine:
    """
    Linear Diophantine equation: ax + by = c.
    
    Has integer solutions iff gcd(a, b) divides c.
    """
    
    a: int
    b: int
    c: int
    
    def has_integer_solutions(self) -> bool:
        """Check if ax + by = c has integer solutions."""
        gcd = GCD.compute(self.a, self.b)
        return self.c % gcd == 0
        
    def particular_solution(self) -> Optional[Tuple[int, int]]:
        """
        Find a particular solution (x₀, y₀).
        
        Returns None if no solutions exist.
        """
        if not self.has_integer_solutions():
            return None
            
        gcd = GCD.compute(self.a, self.b)
        
        # Use extended Euclidean algorithm
        ext_euclid = ExtendedEuclidean(self.a, self.b)
        g, x, y = ext_euclid.compute()
        
        # Scale to get solution to ax + by = c
        factor = self.c // gcd
        x0 = x * factor
        y0 = y * factor
        
        return (x0, y0)
        
    def general_solution(self, x0: int, y0: int, k: int) -> Tuple[int, int]:
        """
        General solution given particular solution (x0, y0) and parameter k.
        
        If (x₀, y₀) is a solution, then all solutions are:
            x = x₀ + k(b/gcd)
            y = y₀ - k(a/gcd)
        """
        gcd = GCD.compute(self.a, self.b)
        
        x = x0 + k * (self.b // gcd)
        y = y0 - k * (self.a // gcd)
        
        return (x, y)
        
    def all_solutions(self, x_min: int, x_max: int) -> List[Tuple[int, int]]:
        """Find all solutions with x in [x_min, x_max]."""
        particular = self.particular_solution()
        if particular is None:
            return []
            
        x0, y0 = particular
        gcd = GCD.compute(self.a, self.b)
        b_gcd = self.b // gcd
        
        solutions = []
        
        # Find range of k values
        if b_gcd > 0:
            k_min = math.ceil((x_min - x0) / b_gcd)
            k_max = math.floor((x_max - x0) / b_gcd)
        elif b_gcd < 0:
            k_min = math.ceil((x_max - x0) / b_gcd)
            k_max = math.floor((x_min - x0) / b_gcd)
        else:
            # b_gcd = 0, only one solution
            if x_min <= x0 <= x_max:
                return [(x0, y0)]
            return []
            
        for k in range(k_min, k_max + 1):
            solutions.append(self.general_solution(x0, y0, k))
            
        return solutions


@dataclass
class PellEquation:
    """
    Pell's equation: x² - Dy² = 1, where D is a non-square positive integer.
    
    Always has infinitely many positive integer solutions.
    """
    
    D: int
    
    def __post_init__(self):
        if self.D <= 0:
            raise ValueError("D must be positive")
        if self._is_perfect_square(self.D):
            raise ValueError("D must not be a perfect square")
            
    @staticmethod
    def _is_perfect_square(n: int) -> bool:
        """Check if n is a perfect square."""
        if n < 0:
            return False
        sqrt = int(math.sqrt(n))
        return sqrt * sqrt == n
        
    def verify_solution(self, x: int, y: int) -> bool:
        """Check if (x, y) is a solution."""
        return x * x - self.D * y * y == 1
        
    def fundamental_solution(self) -> Tuple[int, int]:
        """
        Find the fundamental (minimal) solution using continued fractions.
        
        Returns (x₁, y₁) where x₁² - Dy₁² = 1 and x₁ is minimal.
        """
        # Use continued fraction expansion of sqrt(D)
        m, d, a0 = 0, 1, int(math.sqrt(self.D))
        
        # Convergents
        p_prev, p = 1, a0
        q_prev, q = 0, 1
        
        a = a0
        
        while True:
            m = d * a - m
            d = (self.D - m * m) // d
            a = (a0 + m) // d
            
            p_prev, p = p, a * p + p_prev
            q_prev, q = q, a * q + q_prev
            
            if p * p - self.D * q * q == 1:
                return (p, q)
                
    def generate_solutions(self, n: int) -> List[Tuple[int, int]]:
        """
        Generate first n solutions.
        
        If (x₁, y₁) is fundamental solution, then all solutions are given by:
            xₙ + yₙ√D = (x₁ + y₁√D)ⁿ
        """
        x1, y1 = self.fundamental_solution()
        
        solutions = [(x1, y1)]
        
        for i in range(2, n + 1):
            x_prev, y_prev = solutions[-1]
            
            # (xₖ + yₖ√D)(x₁ + y₁√D) = (xₖx₁ + yₖy₁D) + (xₖy₁ + yₖx₁)√D
            x_new = x_prev * x1 + y_prev * y1 * self.D
            y_new = x_prev * y1 + y_prev * x1
            
            solutions.append((x_new, y_new))
            
        return solutions


@dataclass
class PythagoreanTriples:
    """
    Pythagorean triples: (a, b, c) where a² + b² = c².
    
    Primitive triples (gcd(a,b,c) = 1) are given by:
        a = m² - n², b = 2mn, c = m² + n²
    where m > n > 0, gcd(m, n) = 1, and m - n is odd.
    """
    
    a: int
    b: int
    c: int
    
    def __post_init__(self):
        if not self.verify():
            raise ValueError(f"({self.a}, {self.b}, {self.c}) is not a Pythagorean triple")
            
    def verify(self) -> bool:
        """Verify that a² + b² = c²."""
        return self.a * self.a + self.b * self.b == self.c * self.c
        
    def is_primitive(self) -> bool:
        """Check if triple is primitive (gcd(a, b, c) = 1)."""
        return GCD.compute_multiple([self.a, self.b, self.c]) == 1
        
    @staticmethod
    def generate_primitive(m: int, n: int) -> 'PythagoreanTriples':
        """
        Generate primitive Pythagorean triple from parameters m, n.
        
        Args:
            m, n: Parameters where m > n > 0, gcd(m,n) = 1, m - n odd
        """
        if m <= n or n <= 0:
            raise ValueError("Require m > n > 0")
        if GCD.compute(m, n) != 1:
            raise ValueError("m and n must be coprime")
        if (m - n) % 2 == 0:
            raise ValueError("m - n must be odd")
            
        a = m * m - n * n
        b = 2 * m * n
        c = m * m + n * n
        
        return PythagoreanTriples(a, b, c)
        
    @staticmethod
    def find_all_primitive(limit: int) -> List['PythagoreanTriples']:
        """Find all primitive Pythagorean triples with c ≤ limit."""
        triples = []
        
        # m² + n² ≤ limit
        max_m = int(math.sqrt(limit))
        
        for m in range(2, max_m + 1):
            for n in range(1, m):
                if (m - n) % 2 == 0:  # m - n must be odd
                    continue
                if GCD.compute(m, n) != 1:  # m, n must be coprime
                    continue
                    
                c = m * m + n * n
                if c > limit:
                    break
                    
                a = m * m - n * n
                b = 2 * m * n
                
                triples.append(PythagoreanTriples(a, b, c))
                
        return triples


class FermatsLastTheorem:
    """
    Fermat's Last Theorem (proved by Andrew Wiles in 1995).
    
    There are no three positive integers a, b, c satisfying:
        aⁿ + bⁿ = cⁿ  for any integer n > 2
    """
    
    @staticmethod
    def verify_no_solutions(n: int, limit: int = 1000) -> bool:
        """
        Verify no solutions exist up to given limit.
        
        Note: This is just a verification tool, not a proof.
        The actual theorem was proved by Andrew Wiles.
        """
        if n <= 2:
            return False  # n=1 trivial, n=2 has Pythagorean triples
            
        for a in range(1, limit):
            for b in range(a, limit):
                c_n = a**n + b**n
                c = round(c_n ** (1/n))
                
                # Check if c is an integer solution
                if c**n == c_n:
                    return False  # Found a solution!
                    
        return True  # No solutions found up to limit
        
    @staticmethod
    def historical_context() -> str:
        """Return historical context of Fermat's Last Theorem."""
        return """
        Fermat's Last Theorem:
        - Conjectured by Pierre de Fermat in 1637
        - Stated in margin of his copy of Arithmetica by Diophantus
        - Fermat claimed to have a proof, but it was never found
        - Finally proved by Andrew Wiles in 1995 (358 years later)
        - Proof uses sophisticated modern mathematics:
          * Modular forms
          * Elliptic curves
          * Galois representations
        - One of the most famous theorems in mathematics
        """


class IntegerSolutions:
    """General utilities for finding integer solutions to equations."""
    
    @staticmethod
    def brute_force_search(equation_check, vars_count: int, limit: int) -> List[Tuple[int, ...]]:
        """
        Brute force search for integer solutions.
        
        Args:
            equation_check: Function that takes tuple of integers and returns True if solution
            vars_count: Number of variables
            limit: Search range [-limit, limit] for each variable
            
        Returns:
            List of solution tuples
        """
        solutions = []
        
        def search(current: List[int]):
            if len(current) == vars_count:
                if equation_check(tuple(current)):
                    solutions.append(tuple(current))
                return
                
            for val in range(-limit, limit + 1):
                search(current + [val])
                
        search([])
        return solutions
        
    @staticmethod
    def parametric_solution(generator, param_limit: int) -> List[Tuple[int, ...]]:
        """
        Generate solutions using parametric representation.
        
        Args:
            generator: Function that takes parameters and returns solution tuple
            param_limit: Range of parameters to try
            
        Returns:
            List of generated solutions
        """
        solutions = []
        
        for param in range(1, param_limit + 1):
            try:
                sol = generator(param)
                if sol is not None:
                    solutions.append(sol)
            except:
                continue
                
        return solutions
