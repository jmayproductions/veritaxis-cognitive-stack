"""
Rings, fields, ideals, and polynomial rings.
"""

from typing import Any, Set, List, Optional
from dataclasses import dataclass
from .core import AlgebraicStructure, BinaryOperation, AlgebraicAxiom


class Ring(AlgebraicStructure):
    """
    Ring (R, +, ·)
    
    A set with two operations (addition +, multiplication ·):
    1. (R, +) is an abelian group
    2. Multiplication is associative
    3. Distributive laws: a(b+c) = ab+ac, (a+b)c = ac+bc
    
    Examples: ℤ, ℚ, ℝ, ℤ[x] (polynomials)
    """
    
    def __init__(
        self,
        elements: Set[Any],
        addition: BinaryOperation,
        multiplication: BinaryOperation
    ):
        """Initialize ring."""
        axioms = {
            AlgebraicAxiom.CLOSURE,
            AlgebraicAxiom.ASSOCIATIVITY,
            AlgebraicAxiom.COMMUTATIVITY,  # For addition
            AlgebraicAxiom.IDENTITY,
            AlgebraicAxiom.INVERSE,  # For addition
            AlgebraicAxiom.DISTRIBUTIVITY
        }
        
        super().__init__(elements, [addition, multiplication], axioms)
        self.addition = addition
        self.multiplication = multiplication
        
        # Find additive identity (zero)
        from .core import Identity
        self.zero = Identity.find_identity(addition, elements)
        
        # Find multiplicative identity (one) if exists
        self.one = Identity.find_identity(multiplication, elements)
    
    def is_commutative(self) -> bool:
        """Check if multiplication is commutative."""
        return self.multiplication.check_commutativity(self.elements)
    
    def has_unity(self) -> bool:
        """Check if ring has multiplicative identity."""
        return self.one is not None
    
    def units(self) -> Set[Any]:
        """
        Find units (invertible elements) in ring.
        
        Unit: element u with uv = vu = 1 for some v
        
        Returns:
            Set of units
        """
        if self.one is None:
            return set()
        
        from .core import Inverse
        units = set()
        
        for elem in self.elements:
            if elem == self.zero:
                continue
            inv = Inverse.find_inverse(
                elem,
                self.multiplication,
                self.elements,
                self.one
            )
            if inv is not None:
                units.add(elem)
        
        return units
    
    def is_integral_domain(self) -> bool:
        """
        Check if ring is integral domain.
        
        Integral domain: commutative ring with unity and no zero divisors.
        Zero divisor: ab = 0 but a ≠ 0, b ≠ 0
        """
        if not self.is_commutative() or not self.has_unity():
            return False
        
        # Check for zero divisors
        for a in self.elements:
            if a == self.zero:
                continue
            for b in self.elements:
                if b == self.zero:
                    continue
                product = self.multiplication.apply(a, b)
                if product == self.zero:
                    return False  # Found zero divisor
        
        return True


class CommutativeRing(Ring):
    """
    Commutative ring.
    
    Ring where multiplication is commutative: ab = ba
    
    Examples: ℤ, polynomials, continuous functions
    """
    
    def __init__(
        self,
        elements: Set[Any],
        addition: BinaryOperation,
        multiplication: BinaryOperation
    ):
        """Initialize commutative ring."""
        super().__init__(elements, addition, multiplication)
        
        if not self.is_commutative():
            raise ValueError("Multiplication is not commutative")


class Field(CommutativeRing):
    """
    Field (F, +, ·)
    
    Commutative ring where every nonzero element has multiplicative inverse.
    
    Properties:
    1. (F, +) is abelian group
    2. (F∖{0}, ·) is abelian group
    3. Distributivity
    
    Examples: ℚ, ℝ, ℂ, finite fields 𝔽ₚ
    """
    
    def __init__(
        self,
        elements: Set[Any],
        addition: BinaryOperation,
        multiplication: BinaryOperation
    ):
        """Initialize field."""
        super().__init__(elements, addition, multiplication)
        
        if not self.verify_field():
            raise ValueError("Not a valid field")
    
    def verify_field(self) -> bool:
        """Verify field axioms."""
        # Must have unity
        if self.one is None:
            return False
        
        # Every nonzero element must have multiplicative inverse
        from .core import Inverse
        for elem in self.elements:
            if elem == self.zero:
                continue
            
            inv = Inverse.find_inverse(
                elem,
                self.multiplication,
                self.elements,
                self.one
            )
            if inv is None:
                return False
        
        return True
    
    def characteristic(self) -> int:
        """
        Characteristic of field.
        
        Smallest n > 0 such that n·1 = 0 (adding 1 to itself n times).
        If no such n exists, characteristic is 0.
        
        Returns:
            Characteristic (prime or 0)
        """
        if self.one is None:
            return 0
        
        current = self.one
        n = 1
        
        while n <= len(self.elements):
            if current == self.zero:
                return n
            current = self.addition.apply(current, self.one)
            n += 1
        
        return 0  # Characteristic 0


class Ideal:
    """
    Ideal I ⊆ R
    
    Subset of ring that "absorbs" multiplication:
    1. (I, +) is subgroup of (R, +)
    2. ∀r ∈ R, a ∈ I: ra ∈ I and ar ∈ I
    
    Ideals generalize "multiples of n" in ℤ.
    """
    
    def __init__(self, ring: Ring, elements: Set[Any]):
        """Initialize ideal."""
        self.ring = ring
        self.elements = elements
        
        if not self.verify_ideal():
            raise ValueError("Not a valid ideal")
    
    def verify_ideal(self) -> bool:
        """Verify ideal properties."""
        # Check additive subgroup
        if self.ring.zero not in self.elements:
            return False
        
        # Closure under addition
        for a in self.elements:
            for b in self.elements:
                if self.ring.addition.apply(a, b) not in self.elements:
                    return False
        
        # Absorption property
        for r in self.ring.elements:
            for a in self.elements:
                # Check ra ∈ I
                if self.ring.multiplication.apply(r, a) not in self.elements:
                    return False
                # Check ar ∈ I
                if self.ring.multiplication.apply(a, r) not in self.elements:
                    return False
        
        return True
    
    def is_proper(self) -> bool:
        """Check if proper ideal (I ≠ {0} and I ≠ R)."""
        return (
            self.elements != {self.ring.zero} and
            self.elements != self.ring.elements
        )
    
    def is_prime(self) -> bool:
        """
        Prime ideal: If ab ∈ I, then a ∈ I or b ∈ I
        
        Generalizes prime numbers.
        """
        if not self.is_proper():
            return False
        
        for a in self.ring.elements:
            if a in self.elements:
                continue
            for b in self.ring.elements:
                if b in self.elements:
                    continue
                
                product = self.ring.multiplication.apply(a, b)
                if product in self.elements:
                    return False  # ab ∈ I but a,b ∉ I
        
        return True
    
    def is_maximal(self) -> bool:
        """
        Maximal ideal: No proper ideal contains I except R.
        
        R/I is a field ⟺ I is maximal
        """
        if not self.is_proper():
            return False
        
        # Check if any proper ideal contains I
        for elem in self.ring.elements:
            if elem in self.elements:
                continue
            
            # Try to extend I by adding elem
            extended = self.elements | {elem}
            
            # Generate ideal from extended set
            # If this equals R, then I is maximal
            generated = self._generate_ideal(extended)
            if generated == self.ring.elements:
                continue
            elif generated != self.elements:
                return False  # Found intermediate ideal
        
        return True
    
    def _generate_ideal(self, generators: Set[Any]) -> Set[Any]:
        """Generate ideal from set of elements."""
        ideal = {self.ring.zero}
        
        # Add all linear combinations and products
        for gen in generators:
            for r in self.ring.elements:
                ideal.add(self.ring.multiplication.apply(r, gen))
                ideal.add(self.ring.multiplication.apply(gen, r))
        
        # Close under addition
        changed = True
        while changed:
            changed = False
            new_elements = set(ideal)
            for a in ideal:
                for b in ideal:
                    sum_elem = self.ring.addition.apply(a, b)
                    if sum_elem not in ideal:
                        new_elements.add(sum_elem)
                        changed = True
            ideal = new_elements
        
        return ideal


class PrincipalIdeal(Ideal):
    """
    Principal ideal (a) = {ra : r ∈ R}
    
    Generated by single element.
    
    In ℤ: (n) = nℤ = multiples of n
    """
    
    def __init__(self, ring: Ring, generator: Any):
        """
        Generate principal ideal.
        
        Args:
            ring: Containing ring
            generator: Generating element
        """
        self.generator = generator
        
        # Generate ideal elements
        elements = {ring.zero}
        for r in ring.elements:
            elements.add(ring.multiplication.apply(r, generator))
            elements.add(ring.multiplication.apply(generator, r))
        
        super().__init__(ring, elements)


class PolynomialRing(Ring):
    """
    Polynomial ring R[x]
    
    Ring of polynomials with coefficients in R.
    
    Element: a₀ + a₁x + a₂x² + ... + aₙxⁿ
    
    If R is integral domain, so is R[x].
    """
    
    def __init__(self, coefficient_ring: Ring, variable: str = 'x'):
        """
        Construct polynomial ring.
        
        Args:
            coefficient_ring: Ring of coefficients
            variable: Indeterminate variable name
        """
        self.coefficient_ring = coefficient_ring
        self.variable = variable
        
        # Polynomials represented as tuples of coefficients
        # (a₀, a₁, a₂, ..., aₙ) represents a₀ + a₁x + ... + aₙxⁿ
        
        # For finite coefficient ring, generate polynomial elements
        # (In practice, polynomial rings are infinite)
        
        def poly_add(p1: tuple, p2: tuple) -> tuple:
            """Add polynomials coefficient-wise."""
            max_len = max(len(p1), len(p2))
            result = []
            for i in range(max_len):
                c1 = p1[i] if i < len(p1) else coefficient_ring.zero
                c2 = p2[i] if i < len(p2) else coefficient_ring.zero
                result.append(coefficient_ring.addition.apply(c1, c2))
            # Remove trailing zeros
            while len(result) > 1 and result[-1] == coefficient_ring.zero:
                result.pop()
            return tuple(result)
        
        def poly_mult(p1: tuple, p2: tuple) -> tuple:
            """Multiply polynomials."""
            if not p1 or not p2:
                return (coefficient_ring.zero,)
            
            result_len = len(p1) + len(p2) - 1
            result = [coefficient_ring.zero] * result_len
            
            for i, c1 in enumerate(p1):
                for j, c2 in enumerate(p2):
                    prod = coefficient_ring.multiplication.apply(c1, c2)
                    result[i + j] = coefficient_ring.addition.apply(result[i + j], prod)
            
            return tuple(result)
        
        addition = BinaryOperation(poly_add, "+")
        multiplication = BinaryOperation(poly_mult, "·")
        
        # Generate some polynomial elements (limited for finite rings)
        elements = {(coefficient_ring.zero,)}
        
        super().__init__(elements, addition, multiplication)
    
    def degree(self, polynomial: tuple) -> int:
        """Degree of polynomial (highest power with nonzero coefficient)."""
        return len(polynomial) - 1


class FieldExtension:
    """
    Field extension F ⊆ E
    
    E is field containing F as subfield.
    
    Examples:
    - ℚ ⊆ ℝ ⊆ ℂ
    - ℚ ⊆ ℚ(√2) = {a + b√2 : a,b ∈ ℚ}
    
    Fundamental for Galois theory.
    """
    
    def __init__(self, base_field: Field, extended_field: Field):
        """
        Initialize field extension.
        
        Args:
            base_field: Smaller field F
            extended_field: Larger field E
        """
        self.base_field = base_field
        self.extended_field = extended_field
        
        # Verify F ⊆ E
        if not base_field.elements.issubset(extended_field.elements):
            raise ValueError("Base field not contained in extended field")
    
    def degree(self) -> int:
        """
        Degree [E:F] = dimension of E as F-vector space
        
        For finite extensions.
        
        Returns:
            Degree of extension
        """
        # For finite fields
        return len(self.extended_field.elements) // len(self.base_field.elements)
    
    def is_algebraic(self) -> bool:
        """
        Check if extension is algebraic.
        
        Every element of E is root of polynomial over F.
        """
        # Simplified check for finite extensions
        return self.degree() < float('inf')


class AlgebraicElement:
    """
    Algebraic element over field F.
    
    Element α ∈ E where E extends F, and α is root of
    some polynomial with coefficients in F.
    
    Example: √2 is algebraic over ℚ (root of x² - 2)
    """
    
    def __init__(
        self,
        element: Any,
        base_field: Field,
        minimal_polynomial: tuple
    ):
        """
        Initialize algebraic element.
        
        Args:
            element: The algebraic element
            base_field: Base field F
            minimal_polynomial: Minimal polynomial coefficients
        """
        self.element = element
        self.base_field = base_field
        self.minimal_polynomial = minimal_polynomial
    
    def degree(self) -> int:
        """Degree of minimal polynomial."""
        return len(self.minimal_polynomial) - 1
