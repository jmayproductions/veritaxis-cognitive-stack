"""
Representation theory: group representations and character theory.
"""

from typing import Any, Set, List, Callable, Optional
from dataclasses import dataclass
import numpy as np
from .groups import Group
from .homomorphisms import Homomorphism


class GroupRepresentation:
    """
    Representation ρ: G → GL(V)
    
    Homomorphism from group to general linear group.
    Represents group elements as matrices/linear transformations.
    
    Properties:
    - ρ(gh) = ρ(g)ρ(h) (preserves multiplication)
    - ρ(e) = I (identity mapped to identity matrix)
    - ρ(g⁻¹) = ρ(g)⁻¹ (inverses mapped to inverse matrices)
    
    Examples:
    - Trivial representation: ρ(g) = 1 for all g
    - Regular representation
    - Permutation representations
    """
    
    def __init__(
        self,
        group: Group,
        dimension: int,
        representation_map: Callable[[Any], np.ndarray]
    ):
        """
        Initialize group representation.
        
        Args:
            group: Group G
            dimension: Dimension of vector space V
            representation_map: Function g ↦ ρ(g) matrix
        """
        self.group = group
        self.dimension = dimension
        self.representation_map = representation_map
        
    def apply(self, g: Any) -> np.ndarray:
        """Get matrix representing group element."""
        if g not in self.group.elements:
            raise ValueError("Element not in group")
        return self.representation_map(g)
    
    def verify_representation(self) -> bool:
        """
        Verify representation property.
        
        Check ρ(gh) = ρ(g)ρ(h) for all g,h ∈ G
        """
        for g in self.group.elements:
            for h in self.group.elements:
                # Compute ρ(gh)
                gh = self.group.operation.apply(g, h)
                rho_gh = self.apply(gh)
                
                # Compute ρ(g)ρ(h)
                rho_g = self.apply(g)
                rho_h = self.apply(h)
                rho_g_rho_h = np.matmul(rho_g, rho_h)
                
                if not np.allclose(rho_gh, rho_g_rho_h):
                    return False
        
        return True
    
    def is_unitary(self) -> bool:
        """
        Check if representation is unitary.
        
        Unitary: ρ(g)† = ρ(g)⁻¹ for all g
        (Matrices are unitary)
        """
        for g in self.group.elements:
            matrix = self.apply(g)
            matrix_dagger = np.conjugate(matrix.T)
            matrix_inv = np.linalg.inv(matrix)
            
            if not np.allclose(matrix_dagger, matrix_inv):
                return False
        
        return True
    
    def is_faithful(self) -> bool:
        """
        Check if representation is faithful (injective).
        
        Only identity mapped to identity matrix.
        """
        identity_matrix = np.eye(self.dimension)
        
        for g in self.group.elements:
            matrix = self.apply(g)
            if np.allclose(matrix, identity_matrix):
                if g != self.group.identity:
                    return False
        
        return True
    
    def character(self, g: Any) -> complex:
        """
        Character χ(g) = tr(ρ(g))
        
        Trace of representation matrix.
        Characters completely determine representation (up to equivalence).
        """
        matrix = self.apply(g)
        return np.trace(matrix)


class Character:
    """
    Character of representation.
    
    Function χ: G → ℂ defined by χ(g) = tr(ρ(g))
    
    Properties:
    - Class function: χ(hgh⁻¹) = χ(g) (constant on conjugacy classes)
    - χ(e) = dim(V) (degree of representation)
    - χ(g⁻¹) = χ̄(g) (complex conjugate)
    
    Characters form orthogonal basis for class functions.
    """
    
    def __init__(self, representation: GroupRepresentation):
        """Initialize character from representation."""
        self.representation = representation
        self.group = representation.group
        
        # Compute character table
        self.values = {}
        for g in self.group.elements:
            self.values[g] = representation.character(g)
    
    def __call__(self, g: Any) -> complex:
        """Evaluate character at group element."""
        return self.values[g]
    
    def degree(self) -> int:
        """Degree of character (dimension of representation)."""
        return int(self.values[self.group.identity].real)
    
    def is_irreducible(self) -> bool:
        """
        Check if character is irreducible.
        
        Use inner product <χ, χ> = 1
        """
        inner_product = self.inner_product(self)
        return abs(inner_product - 1.0) < 1e-10
    
    def inner_product(self, other: 'Character') -> complex:
        """
        Inner product of characters.
        
        <χ, ψ> = (1/|G|) Σ χ(g)ψ̄(g)
        
        Irreducible characters form orthonormal basis.
        """
        if self.group != other.group:
            raise ValueError("Characters from different groups")
        
        total = 0.0
        for g in self.group.elements:
            total += self.values[g] * np.conjugate(other.values[g])
        
        return total / self.group.order()
    
    def decompose(self, irreducible_characters: List['Character']) -> dict:
        """
        Decompose character into irreducible characters.
        
        χ = Σ mᵢχᵢ where χᵢ are irreducible
        Multiplicity: mᵢ = <χ, χᵢ>
        
        Args:
            irreducible_characters: List of irreducible characters
            
        Returns:
            Dictionary {χᵢ: multiplicity}
        """
        decomposition = {}
        
        for irr_char in irreducible_characters:
            multiplicity = self.inner_product(irr_char)
            if abs(multiplicity) > 1e-10:
                decomposition[irr_char] = int(round(multiplicity.real))
        
        return decomposition


class CharacterTable:
    """
    Character table of finite group.
    
    Table showing values of irreducible characters on conjugacy classes.
    
    Rows: Irreducible characters
    Columns: Conjugacy classes
    
    Properties:
    - Square table (# irreducible reps = # conjugacy classes)
    - Orthogonality relations
    - Contains complete information about representations
    
    Example for ℤ/3ℤ:
           | e  | g  | g² |
        ---|----|----|----| 
        χ₀ | 1  | 1  | 1  | (trivial)
        χ₁ | 1  | ω  | ω² |
        χ₂ | 1  | ω² | ω  |
    """
    
    def __init__(
        self,
        group: Group,
        irreducible_characters: List[Character]
    ):
        """
        Initialize character table.
        
        Args:
            group: Finite group
            irreducible_characters: Complete list of irreducible characters
        """
        self.group = group
        self.irreducible_characters = irreducible_characters
        
        # Compute conjugacy classes
        self.conjugacy_classes = self._compute_conjugacy_classes()
        
        # Build table
        self.table = self._build_table()
    
    def _compute_conjugacy_classes(self) -> List[Set[Any]]:
        """
        Compute conjugacy classes.
        
        Class of g: {hgh⁻¹ : h ∈ G}
        """
        from .core import Inverse
        
        classes = []
        remaining = set(self.group.elements)
        
        while remaining:
            g = remaining.pop()
            conjugacy_class = {g}
            
            for h in self.group.elements:
                h_inv = Inverse.find_inverse(
                    h,
                    self.group.operation,
                    self.group.elements,
                    self.group.identity
                )
                
                # Compute hgh⁻¹
                hg = self.group.operation.apply(h, g)
                hgh_inv = self.group.operation.apply(hg, h_inv)
                
                conjugacy_class.add(hgh_inv)
            
            classes.append(conjugacy_class)
            remaining -= conjugacy_class
        
        return classes
    
    def _build_table(self) -> List[List[complex]]:
        """Build character table matrix."""
        table = []
        
        for char in self.irreducible_characters:
            row = []
            for conj_class in self.conjugacy_classes:
                # Pick representative
                rep = next(iter(conj_class))
                row.append(char(rep))
            table.append(row)
        
        return table
    
    def verify_orthogonality(self) -> bool:
        """
        Verify orthogonality relations.
        
        <χᵢ, χⱼ> = δᵢⱼ
        """
        for i, chi_i in enumerate(self.irreducible_characters):
            for j, chi_j in enumerate(self.irreducible_characters):
                inner_prod = chi_i.inner_product(chi_j)
                
                if i == j:
                    if abs(inner_prod - 1.0) > 1e-10:
                        return False
                else:
                    if abs(inner_prod) > 1e-10:
                        return False
        
        return True


class IrreducibleRepresentation(GroupRepresentation):
    """
    Irreducible representation.
    
    Representation with no nontrivial invariant subspaces.
    
    Every representation decomposes into irreducibles:
        V ≅ V₁^{⊕m₁} ⊕ V₂^{⊕m₂} ⊕ ...
    
    Properties:
    - <χ, χ> = 1 (character inner product)
    - Schur's lemma: morphisms between irreducibles are scalar multiples
    """
    
    def __init__(
        self,
        group: Group,
        dimension: int,
        representation_map: Callable[[Any], np.ndarray]
    ):
        """Initialize irreducible representation."""
        super().__init__(group, dimension, representation_map)
        
        # Verify irreducibility
        char = Character(self)
        if not char.is_irreducible():
            raise ValueError("Representation is not irreducible")


class Module:
    """
    Module over ring.
    
    Generalization of vector space where scalars come from ring R.
    
    R-module M:
    - (M, +) is abelian group
    - Scalar multiplication: R × M → M
    - Distributive and associative laws
    
    Examples:
    - Vector spaces (R = field)
    - Abelian groups (ℤ-modules)
    - Group representations (R[G]-modules)
    """
    
    def __init__(
        self,
        elements: Set[Any],
        ring_elements: Set[Any],
        addition: Callable[[Any, Any], Any],
        scalar_mult: Callable[[Any, Any], Any]
    ):
        """
        Initialize module.
        
        Args:
            elements: Module elements
            ring_elements: Ring R
            addition: Module addition
            scalar_mult: Scalar multiplication R × M → M
        """
        self.elements = elements
        self.ring = ring_elements
        self.addition = addition
        self.scalar_mult = scalar_mult


class ModuleHomomorphism:
    """
    Module homomorphism φ: M → N
    
    Linear map between R-modules.
    
    Properties:
    - φ(m₁ + m₂) = φ(m₁) + φ(m₂)
    - φ(r·m) = r·φ(m)
    
    Kernel, image, and isomorphism theorems apply.
    """
    
    def __init__(
        self,
        source: Module,
        target: Module,
        mapping: Callable[[Any], Any]
    ):
        """
        Initialize module homomorphism.
        
        Args:
            source: Domain module
            target: Codomain module
            mapping: Linear map
        """
        self.source = source
        self.target = target
        self.mapping = mapping
    
    def verify_linearity(self) -> bool:
        """
        Verify module homomorphism properties.
        
        Check:
        1. φ(m₁ + m₂) = φ(m₁) + φ(m₂)
        2. φ(r·m) = r·φ(m)
        """
        # Check additivity
        for m1 in self.source.elements:
            for m2 in self.source.elements:
                sum_source = self.source.addition(m1, m2)
                phi_sum = self.mapping(sum_source)
                
                phi_m1 = self.mapping(m1)
                phi_m2 = self.mapping(m2)
                sum_target = self.target.addition(phi_m1, phi_m2)
                
                if phi_sum != sum_target:
                    return False
        
        # Check scalar multiplication
        for r in self.source.ring:
            for m in self.source.elements:
                rm = self.source.scalar_mult(r, m)
                phi_rm = self.mapping(rm)
                
                phi_m = self.mapping(m)
                r_phi_m = self.target.scalar_mult(r, phi_m)
                
                if phi_rm != r_phi_m:
                    return False
        
        return True
