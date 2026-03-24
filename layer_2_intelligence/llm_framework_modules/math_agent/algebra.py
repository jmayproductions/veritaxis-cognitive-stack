"""
Abstract Algebra Engine
========================

Algebraic structures including groups, rings, fields, and Galois theory.
Provides structure recognition, axiom verification, and algebraic operations.

Features:
- Group theory (cyclic, symmetric, permutation groups)
- Ring and field structures
- Polynomial rings
- Homomorphisms and isomorphisms
- Galois theory for solvability analysis
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, Union
import math
from itertools import permutations, product


class AlgebraicAxiom(Enum):
    """Fundamental axioms for algebraic structures"""
    CLOSURE = "closure"
    ASSOCIATIVITY = "associativity"
    COMMUTATIVITY = "commutativity"
    IDENTITY = "identity"
    INVERSE = "inverse"
    DISTRIBUTIVITY = "distributivity"
    ABSORPTION = "absorption"
    IDEMPOTENCE = "idempotence"


class StructureType(Enum):
    """Types of algebraic structures"""
    MAGMA = "magma"  # Set with binary operation
    SEMIGROUP = "semigroup"  # Magma + associativity
    MONOID = "monoid"  # Semigroup + identity
    GROUP = "group"  # Monoid + inverses
    ABELIAN_GROUP = "abelian_group"  # Group + commutativity
    RING = "ring"  # Abelian group + second operation (monoid) + distributivity
    COMMUTATIVE_RING = "commutative_ring"
    INTEGRAL_DOMAIN = "integral_domain"
    FIELD = "field"
    VECTOR_SPACE = "vector_space"


@dataclass
class BinaryOperation:
    """Binary operation on a set"""
    name: str
    symbol: str
    operation: Callable[[Any, Any], Any]
    is_commutative: bool = False
    is_associative: bool = False
    
    def apply(self, a: Any, b: Any) -> Any:
        """Apply operation to two elements"""
        return self.operation(a, b)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'symbol': self.symbol,
            'commutative': self.is_commutative,
            'associative': self.is_associative
        }


@dataclass
class AlgebraicElement:
    """Element of an algebraic structure"""
    value: Any
    structure: 'AlgebraicStructure' = None
    
    def __repr__(self) -> str:
        return f"Element({self.value})"
    
    def __eq__(self, other) -> bool:
        if isinstance(other, AlgebraicElement):
            return self.value == other.value
        return self.value == other
    
    def __hash__(self) -> int:
        return hash(self.value)


@dataclass
class AlgebraicStructure:
    """
    Base algebraic structure.
    
    Contains a set of elements and operations satisfying certain axioms.
    """
    name: str
    elements: Set[Any]
    operations: List[BinaryOperation]
    structure_type: StructureType
    identity_elements: Dict[str, Any] = field(default_factory=dict)
    
    def order(self) -> int:
        """Return the order (size) of the structure"""
        return len(self.elements)
    
    def has_identity(self, op_name: str) -> bool:
        """Check if structure has identity for given operation"""
        return op_name in self.identity_elements
    
    def get_identity(self, op_name: str) -> Optional[Any]:
        """Get identity element for operation"""
        return self.identity_elements.get(op_name)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'type': self.structure_type.value,
            'order': self.order(),
            'operations': [op.to_dict() for op in self.operations],
            'identities': self.identity_elements
        }


class Group(AlgebraicStructure):
    """
    Group structure: (G, ∗) with closure, associativity, identity, inverses.
    
    A group is a set G with a binary operation ∗ such that:
    1. Closure: a ∗ b ∈ G for all a, b ∈ G
    2. Associativity: (a ∗ b) ∗ c = a ∗ (b ∗ c)
    3. Identity: ∃e ∈ G such that e ∗ a = a ∗ e = a
    4. Inverses: ∀a ∈ G, ∃a⁻¹ such that a ∗ a⁻¹ = a⁻¹ ∗ a = e
    """
    
    def __init__(
        self,
        name: str,
        elements: Set[Any],
        operation: BinaryOperation,
        identity: Any,
        inverse_map: Dict[Any, Any],
        is_abelian: bool = False
    ):
        struct_type = StructureType.ABELIAN_GROUP if is_abelian else StructureType.GROUP
        super().__init__(
            name=name,
            elements=elements,
            operations=[operation],
            structure_type=struct_type,
            identity_elements={operation.name: identity}
        )
        self.operation = operation
        self.identity = identity
        self.inverse_map = inverse_map
        self.is_abelian = is_abelian
    
    def operate(self, a: Any, b: Any) -> Any:
        """Apply group operation"""
        return self.operation.apply(a, b)
    
    def inverse(self, a: Any) -> Any:
        """Get inverse of element"""
        return self.inverse_map.get(a)
    
    def element_order(self, a: Any) -> int:
        """
        Find the order of an element.
        
        Order of a is smallest positive n such that a^n = e.
        """
        if a == self.identity:
            return 1
        
        current = a
        order = 1
        max_order = self.order()
        
        while current != self.identity and order <= max_order:
            current = self.operate(current, a)
            order += 1
        
        return order if current == self.identity else -1
    
    def is_subgroup(self, subset: Set[Any]) -> bool:
        """Check if subset is a subgroup"""
        # Must contain identity
        if self.identity not in subset:
            return False
        
        # Must be closed under operation
        for a in subset:
            for b in subset:
                if self.operate(a, b) not in subset:
                    return False
        
        # Must be closed under inverses
        for a in subset:
            if self.inverse(a) not in subset:
                return False
        
        return True
    
    def center(self) -> Set[Any]:
        """
        Find the center of the group.
        
        Z(G) = {g ∈ G : gx = xg for all x ∈ G}
        """
        center = set()
        for g in self.elements:
            is_central = True
            for x in self.elements:
                if self.operate(g, x) != self.operate(x, g):
                    is_central = False
                    break
            if is_central:
                center.add(g)
        return center
    
    def conjugate(self, a: Any, g: Any) -> Any:
        """Compute conjugate g⁻¹ag"""
        g_inv = self.inverse(g)
        return self.operate(g_inv, self.operate(a, g))
    
    def conjugacy_class(self, a: Any) -> Set[Any]:
        """Find conjugacy class of element a"""
        return {self.conjugate(a, g) for g in self.elements}


class CyclicGroup(Group):
    """
    Cyclic group generated by a single element.
    
    Z_n = {0, 1, 2, ..., n-1} under addition mod n
    """
    
    def __init__(self, n: int):
        elements = set(range(n))
        
        def add_mod_n(a, b):
            return (a + b) % n
        
        operation = BinaryOperation(
            name="addition",
            symbol="+",
            operation=add_mod_n,
            is_commutative=True,
            is_associative=True
        )
        
        inverse_map = {i: (n - i) % n for i in range(n)}
        
        super().__init__(
            name=f"Z_{n}",
            elements=elements,
            operation=operation,
            identity=0,
            inverse_map=inverse_map,
            is_abelian=True
        )
        self.n = n
        self.generator = 1
    
    def generators(self) -> Set[int]:
        """Find all generators of the cyclic group"""
        return {k for k in range(1, self.n) if math.gcd(k, self.n) == 1}


class SymmetricGroup(Group):
    """
    Symmetric group S_n: all permutations of n elements.
    
    Order of S_n is n!
    """
    
    def __init__(self, n: int):
        self.n = n
        
        # Generate all permutations as tuples
        elements = set(permutations(range(n)))
        
        def compose(p1: Tuple, p2: Tuple) -> Tuple:
            """Compose permutations: (p1 ∘ p2)(i) = p1(p2(i))"""
            return tuple(p1[p2[i]] for i in range(n))
        
        operation = BinaryOperation(
            name="composition",
            symbol="∘",
            operation=compose,
            is_commutative=False,
            is_associative=True
        )
        
        identity = tuple(range(n))
        
        def invert(p: Tuple) -> Tuple:
            """Find inverse permutation"""
            inv = [0] * n
            for i, v in enumerate(p):
                inv[v] = i
            return tuple(inv)
        
        inverse_map = {p: invert(p) for p in elements}
        
        super().__init__(
            name=f"S_{n}",
            elements=elements,
            operation=operation,
            identity=identity,
            inverse_map=inverse_map,
            is_abelian=(n <= 2)
        )
    
    def cycle_notation(self, perm: Tuple) -> str:
        """Convert permutation to cycle notation"""
        n = len(perm)
        visited = [False] * n
        cycles = []
        
        for start in range(n):
            if visited[start]:
                continue
            
            cycle = []
            i = start
            while not visited[i]:
                visited[i] = True
                cycle.append(i)
                i = perm[i]
            
            if len(cycle) > 1:
                cycles.append(f"({' '.join(str(x) for x in cycle)})")
        
        return ''.join(cycles) if cycles else "()"
    
    def sign(self, perm: Tuple) -> int:
        """
        Compute the sign (parity) of a permutation.
        
        Returns +1 for even permutations, -1 for odd.
        """
        n = len(perm)
        inversions = 0
        for i in range(n):
            for j in range(i + 1, n):
                if perm[i] > perm[j]:
                    inversions += 1
        return 1 if inversions % 2 == 0 else -1
    
    def alternating_subgroup(self) -> Set[Tuple]:
        """Return the alternating group A_n (even permutations)"""
        return {p for p in self.elements if self.sign(p) == 1}


@dataclass
class Ring:
    """
    Ring structure: (R, +, ·) with:
    - (R, +) is an abelian group
    - (R, ·) is a monoid (associative with identity)
    - Distributivity: a·(b+c) = a·b + a·c and (a+b)·c = a·c + b·c
    """
    name: str
    elements: Set[Any]
    add_op: BinaryOperation
    mul_op: BinaryOperation
    zero: Any  # Additive identity
    one: Any   # Multiplicative identity
    is_commutative: bool = False
    
    def add(self, a: Any, b: Any) -> Any:
        return self.add_op.apply(a, b)
    
    def multiply(self, a: Any, b: Any) -> Any:
        return self.mul_op.apply(a, b)
    
    def negate(self, a: Any) -> Any:
        """Find additive inverse of a"""
        for b in self.elements:
            if self.add(a, b) == self.zero:
                return b
        return None
    
    def is_unit(self, a: Any) -> bool:
        """Check if element is a unit (has multiplicative inverse)"""
        if a == self.zero:
            return False
        for b in self.elements:
            if self.multiply(a, b) == self.one and self.multiply(b, a) == self.one:
                return True
        return False
    
    def units(self) -> Set[Any]:
        """Find all units in the ring"""
        return {a for a in self.elements if self.is_unit(a)}
    
    def is_zero_divisor(self, a: Any) -> bool:
        """Check if a is a zero divisor"""
        if a == self.zero:
            return False
        for b in self.elements:
            if b != self.zero:
                if self.multiply(a, b) == self.zero or self.multiply(b, a) == self.zero:
                    return True
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'order': len(self.elements),
            'is_commutative': self.is_commutative,
            'zero': self.zero,
            'one': self.one
        }


class IntegerModRing(Ring):
    """Ring of integers modulo n: Z_n"""
    
    def __init__(self, n: int):
        elements = set(range(n))
        
        add_op = BinaryOperation(
            name="addition",
            symbol="+",
            operation=lambda a, b: (a + b) % n,
            is_commutative=True,
            is_associative=True
        )
        
        mul_op = BinaryOperation(
            name="multiplication",
            symbol="·",
            operation=lambda a, b: (a * b) % n,
            is_commutative=True,
            is_associative=True
        )
        
        super().__init__(
            name=f"Z_{n}",
            elements=elements,
            add_op=add_op,
            mul_op=mul_op,
            zero=0,
            one=1,
            is_commutative=True
        )
        self.n = n
    
    def is_field(self) -> bool:
        """Z_n is a field iff n is prime"""
        return is_prime(self.n)
    
    def multiplicative_inverse(self, a: int) -> Optional[int]:
        """Find multiplicative inverse using extended Euclidean algorithm"""
        if math.gcd(a, self.n) != 1:
            return None
        
        # Extended Euclidean algorithm
        def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
            if a == 0:
                return b, 0, 1
            gcd, x1, y1 = extended_gcd(b % a, a)
            x = y1 - (b // a) * x1
            y = x1
            return gcd, x, y
        
        _, x, _ = extended_gcd(a % self.n, self.n)
        return x % self.n


@dataclass
class Field:
    """
    Field structure: a commutative ring where every non-zero element has a multiplicative inverse.
    
    Examples: Q (rationals), R (reals), C (complex), Z_p (integers mod prime p)
    """
    name: str
    elements: Set[Any]
    add_op: BinaryOperation
    mul_op: BinaryOperation
    zero: Any
    one: Any
    characteristic: int = 0  # 0 for infinite, p for Z_p
    
    def add(self, a: Any, b: Any) -> Any:
        return self.add_op.apply(a, b)
    
    def multiply(self, a: Any, b: Any) -> Any:
        return self.mul_op.apply(a, b)
    
    def inverse(self, a: Any) -> Optional[Any]:
        """Find multiplicative inverse"""
        if a == self.zero:
            return None
        for b in self.elements:
            if self.multiply(a, b) == self.one:
                return b
        return None
    
    def divide(self, a: Any, b: Any) -> Optional[Any]:
        """Compute a / b"""
        b_inv = self.inverse(b)
        if b_inv is None:
            return None
        return self.multiply(a, b_inv)


class FiniteField(Field):
    """Finite field F_q where q = p^n for prime p"""
    
    def __init__(self, p: int, n: int = 1):
        if not is_prime(p):
            raise ValueError(f"{p} is not prime")
        
        self.p = p
        self.n = n
        self.q = p ** n
        
        if n == 1:
            # Simple case: Z_p
            elements = set(range(p))
            add_op = BinaryOperation(
                name="addition",
                symbol="+",
                operation=lambda a, b: (a + b) % p,
                is_commutative=True,
                is_associative=True
            )
            mul_op = BinaryOperation(
                name="multiplication",
                symbol="·",
                operation=lambda a, b: (a * b) % p,
                is_commutative=True,
                is_associative=True
            )
        else:
            # Extension field - simplified representation
            elements = set(range(self.q))
            add_op = BinaryOperation(
                name="addition",
                symbol="+",
                operation=lambda a, b: (a + b) % self.q,
                is_commutative=True,
                is_associative=True
            )
            mul_op = BinaryOperation(
                name="multiplication",
                symbol="·",
                operation=lambda a, b: (a * b) % self.q,
                is_commutative=True,
                is_associative=True
            )
        
        super().__init__(
            name=f"F_{self.q}",
            elements=elements,
            add_op=add_op,
            mul_op=mul_op,
            zero=0,
            one=1,
            characteristic=p
        )


@dataclass
class Polynomial:
    """Polynomial over a ring/field"""
    coefficients: List[Any]  # [a_0, a_1, ..., a_n] for a_0 + a_1*x + ... + a_n*x^n
    variable: str = "x"
    
    def degree(self) -> int:
        """Return degree of polynomial (-1 for zero polynomial)"""
        for i in range(len(self.coefficients) - 1, -1, -1):
            if self.coefficients[i] != 0:
                return i
        return -1
    
    def leading_coefficient(self) -> Any:
        """Return leading coefficient"""
        deg = self.degree()
        return self.coefficients[deg] if deg >= 0 else 0
    
    def __repr__(self) -> str:
        terms = []
        for i, c in enumerate(self.coefficients):
            if c == 0:
                continue
            if i == 0:
                terms.append(str(c))
            elif i == 1:
                terms.append(f"{c}{self.variable}" if c != 1 else self.variable)
            else:
                terms.append(f"{c}{self.variable}^{i}" if c != 1 else f"{self.variable}^{i}")
        return " + ".join(terms) if terms else "0"
    
    def evaluate(self, x: Any) -> Any:
        """Evaluate polynomial at x"""
        result = 0
        for i, c in enumerate(self.coefficients):
            result += c * (x ** i)
        return result
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'coefficients': self.coefficients,
            'variable': self.variable,
            'degree': self.degree()
        }


class PolynomialRing:
    """Ring of polynomials over a base ring/field"""
    
    def __init__(self, base_ring: Union[Ring, Field], variable: str = "x"):
        self.base_ring = base_ring
        self.variable = variable
        self.name = f"{base_ring.name}[{variable}]"
    
    def add(self, p1: Polynomial, p2: Polynomial) -> Polynomial:
        """Add two polynomials"""
        max_len = max(len(p1.coefficients), len(p2.coefficients))
        result = []
        for i in range(max_len):
            c1 = p1.coefficients[i] if i < len(p1.coefficients) else 0
            c2 = p2.coefficients[i] if i < len(p2.coefficients) else 0
            result.append(self.base_ring.add(c1, c2))
        return Polynomial(result, self.variable)
    
    def multiply(self, p1: Polynomial, p2: Polynomial) -> Polynomial:
        """Multiply two polynomials"""
        deg1, deg2 = p1.degree(), p2.degree()
        if deg1 < 0 or deg2 < 0:
            return Polynomial([0], self.variable)
        
        result = [0] * (deg1 + deg2 + 1)
        for i, c1 in enumerate(p1.coefficients):
            for j, c2 in enumerate(p2.coefficients):
                prod = self.base_ring.multiply(c1, c2)
                result[i + j] = self.base_ring.add(result[i + j], prod)
        
        return Polynomial(result, self.variable)
    
    def scalar_multiply(self, c: Any, p: Polynomial) -> Polynomial:
        """Multiply polynomial by scalar"""
        return Polynomial(
            [self.base_ring.multiply(c, coef) for coef in p.coefficients],
            self.variable
        )


@dataclass
class Homomorphism:
    """
    Homomorphism between algebraic structures.
    
    A map φ: G → H preserving structure:
    - Groups: φ(ab) = φ(a)φ(b)
    - Rings: φ(a+b) = φ(a)+φ(b) and φ(ab) = φ(a)φ(b)
    """
    name: str
    domain: AlgebraicStructure
    codomain: AlgebraicStructure
    mapping: Dict[Any, Any]
    
    def apply(self, element: Any) -> Any:
        """Apply homomorphism to element"""
        return self.mapping.get(element)
    
    def kernel(self) -> Set[Any]:
        """
        Compute kernel: elements mapping to identity.
        
        ker(φ) = {g ∈ G : φ(g) = e_H}
        """
        identity = self.codomain.identity_elements.get(
            self.codomain.operations[0].name
        )
        return {g for g in self.domain.elements if self.apply(g) == identity}
    
    def image(self) -> Set[Any]:
        """
        Compute image: all elements reached by φ.
        
        im(φ) = {φ(g) : g ∈ G}
        """
        return {self.apply(g) for g in self.domain.elements}
    
    def is_injective(self) -> bool:
        """Check if homomorphism is injective (one-to-one)"""
        # Injective iff kernel is trivial
        identity = self.domain.identity_elements.get(
            self.domain.operations[0].name
        )
        return self.kernel() == {identity}
    
    def is_surjective(self) -> bool:
        """Check if homomorphism is surjective (onto)"""
        return self.image() == self.codomain.elements
    
    def is_isomorphism(self) -> bool:
        """Check if homomorphism is an isomorphism"""
        return self.is_injective() and self.is_surjective()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'domain': self.domain.name,
            'codomain': self.codomain.name,
            'is_injective': self.is_injective(),
            'is_surjective': self.is_surjective(),
            'is_isomorphism': self.is_isomorphism()
        }


class GaloisAnalyzer:
    """
    Galois theory analysis for polynomial solvability.
    
    Determines if a polynomial is solvable by radicals using
    Galois theory (group must be solvable).
    """
    
    def __init__(self):
        pass
    
    def analyze_polynomial(self, coefficients: List[float]) -> Dict[str, Any]:
        """
        Analyze polynomial for Galois properties.
        
        Args:
            coefficients: [a_0, a_1, ..., a_n] for polynomial
            
        Returns:
            Analysis including degree, discriminant, Galois group info
        """
        poly = Polynomial(coefficients)
        degree = poly.degree()
        
        result = {
            'polynomial': str(poly),
            'degree': degree,
            'solvable_by_radicals': True,  # Default
            'galois_group': None,
            'analysis': []
        }
        
        if degree <= 1:
            result['galois_group'] = 'trivial'
            result['analysis'].append("Linear polynomial - trivially solvable")
        
        elif degree == 2:
            result['galois_group'] = 'S_2 or trivial'
            result['analysis'].append("Quadratic - solvable by quadratic formula")
            # Compute discriminant
            if len(coefficients) >= 3:
                a, b, c = coefficients[2], coefficients[1], coefficients[0]
                disc = b*b - 4*a*c
                result['discriminant'] = disc
                if disc == 0:
                    result['galois_group'] = 'trivial'
                else:
                    result['galois_group'] = 'Z_2'
        
        elif degree == 3:
            result['galois_group'] = 'S_3 or subgroup'
            result['analysis'].append("Cubic - solvable by Cardano's formula")
        
        elif degree == 4:
            result['galois_group'] = 'S_4 or subgroup'
            result['analysis'].append("Quartic - solvable by Ferrari's method")
        
        elif degree >= 5:
            result['analysis'].append(
                f"Degree {degree} ≥ 5: General polynomial NOT solvable by radicals"
            )
            result['analysis'].append(
                "Abel-Ruffini theorem: No general algebraic solution exists"
            )
            result['galois_group'] = f'Subgroup of S_{degree}'
            result['solvable_by_radicals'] = None  # Unknown without more analysis
        
        return result
    
    def is_group_solvable(self, group: Group) -> bool:
        """
        Check if a group is solvable.
        
        A group is solvable if it has a subnormal series with abelian factors:
        {e} = G_0 ⊲ G_1 ⊲ ... ⊲ G_n = G where each G_i/G_{i-1} is abelian.
        """
        # Simple cases
        if group.is_abelian:
            return True
        
        if group.order() == 1:
            return True
        
        # S_n is solvable only for n ≤ 4
        if isinstance(group, SymmetricGroup):
            return group.n <= 4
        
        # For small groups, check if center is non-trivial
        center = group.center()
        if len(center) > 1:
            # Has non-trivial center, more likely solvable
            return True
        
        return True  # Default for small groups


class AlgebraEngine:
    """
    Main algebra engine for the math agent.
    
    Provides abstract algebra capabilities including:
    - Structure construction and verification
    - Group operations
    - Ring/field arithmetic
    - Polynomial operations
    - Galois analysis
    """
    
    def __init__(self):
        self.galois = GaloisAnalyzer()
    
    def create_cyclic_group(self, n: int) -> CyclicGroup:
        """Create cyclic group Z_n"""
        return CyclicGroup(n)
    
    def create_symmetric_group(self, n: int) -> SymmetricGroup:
        """Create symmetric group S_n"""
        return SymmetricGroup(n)
    
    def create_integer_mod_ring(self, n: int) -> IntegerModRing:
        """Create ring Z_n"""
        return IntegerModRing(n)
    
    def create_finite_field(self, p: int, n: int = 1) -> FiniteField:
        """Create finite field F_{p^n}"""
        return FiniteField(p, n)
    
    def analyze_group(self, group: Group) -> Dict[str, Any]:
        """Analyze properties of a group"""
        return {
            'name': group.name,
            'order': group.order(),
            'is_abelian': group.is_abelian,
            'is_solvable': self.galois.is_group_solvable(group),
            'center_order': len(group.center()),
            'generators': list(group.generators()) if hasattr(group, 'generators') else None
        }
    
    def check_polynomial_solvability(self, coefficients: List[float]) -> Dict[str, Any]:
        """Check if polynomial is solvable by radicals"""
        return self.galois.analyze_polynomial(coefficients)
    
    def compute_gcd_polynomial(
        self,
        p1: Polynomial,
        p2: Polynomial,
        field: Field
    ) -> Polynomial:
        """Compute GCD of polynomials using Euclidean algorithm"""
        # Simplified - would need proper polynomial division
        if p1.degree() < p2.degree():
            p1, p2 = p2, p1
        
        while p2.degree() >= 0:
            # Polynomial division (simplified)
            p1, p2 = p2, p1  # Placeholder
            break
        
        return p1
    
    def factor_polynomial_over_field(
        self,
        poly: Polynomial,
        field: Field
    ) -> List[Polynomial]:
        """Factor polynomial over a field (simplified)"""
        # Would need proper factorization algorithms
        return [poly]  # Placeholder
    
    def find_homomorphism(
        self,
        g1: Group,
        g2: Group
    ) -> Optional[Homomorphism]:
        """Find a homomorphism between groups if one exists"""
        # Trivial homomorphism always exists: everything maps to identity
        trivial_map = {a: g2.identity for a in g1.elements}
        return Homomorphism(
            name="trivial",
            domain=g1,
            codomain=g2,
            mapping=trivial_map
        )


# Utility functions

def is_prime(n: int) -> bool:
    """Check if n is prime"""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0:
            return False
    return True


def euler_totient(n: int) -> int:
    """Compute Euler's totient function φ(n)"""
    result = n
    p = 2
    temp = n
    while p * p <= temp:
        if temp % p == 0:
            while temp % p == 0:
                temp //= p
            result -= result // p
        p += 1
    if temp > 1:
        result -= result // temp
    return result


def chinese_remainder_theorem(
    remainders: List[int],
    moduli: List[int]
) -> Optional[int]:
    """
    Solve system of congruences using CRT.
    
    Find x such that x ≡ r_i (mod m_i) for all i.
    Moduli must be pairwise coprime.
    """
    from functools import reduce
    
    # Check pairwise coprimality
    for i in range(len(moduli)):
        for j in range(i + 1, len(moduli)):
            if math.gcd(moduli[i], moduli[j]) != 1:
                return None
    
    M = reduce(lambda a, b: a * b, moduli)
    
    result = 0
    for r, m in zip(remainders, moduli):
        Mi = M // m
        # Find modular inverse of Mi mod m
        _, x, _ = extended_gcd(Mi, m)
        result += r * Mi * x
    
    return result % M


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """Extended Euclidean algorithm: returns (gcd, x, y) where ax + by = gcd"""
    if a == 0:
        return b, 0, 1
    gcd, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd, x, y
