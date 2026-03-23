"""
Homomorphisms, isomorphisms, and fundamental theorems.
"""

from typing import Any, Set, Callable, Optional
from dataclasses import dataclass
from .core import AlgebraicStructure, BinaryOperation
from .groups import Group, NormalSubgroup, QuotientGroup


class Homomorphism:
    """
    Homomorphism φ: G → H
    
    Structure-preserving map between algebraic structures.
    
    For groups: φ(ab) = φ(a)φ(b)
    For rings: φ(a+b) = φ(a)+φ(b) and φ(ab) = φ(a)φ(b)
    
    Properties:
    - φ(e_G) = e_H (maps identity to identity)
    - φ(a⁻¹) = φ(a)⁻¹ (preserves inverses)
    """
    
    def __init__(
        self,
        source: AlgebraicStructure,
        target: AlgebraicStructure,
        mapping: Callable[[Any], Any]
    ):
        """
        Initialize homomorphism.
        
        Args:
            source: Domain structure
            target: Codomain structure
            mapping: Function from source to target
        """
        self.source = source
        self.target = target
        self.mapping = mapping
        
    def apply(self, element: Any) -> Any:
        """Apply homomorphism to element."""
        if element not in self.source.elements:
            raise ValueError("Element not in source structure")
        return self.mapping(element)
    
    def verify_homomorphism(self) -> bool:
        """
        Verify homomorphism property.
        
        For each operation, check φ(a ∗ b) = φ(a) ∗ φ(b)
        """
        if len(self.source.operations) != len(self.target.operations):
            return False
        
        for source_op, target_op in zip(self.source.operations, self.target.operations):
            for a in self.source.elements:
                for b in self.source.elements:
                    # Compute φ(a ∗ b)
                    source_result = source_op.apply(a, b)
                    mapped_result = self.mapping(source_result)
                    
                    # Compute φ(a) ∗ φ(b)
                    mapped_a = self.mapping(a)
                    mapped_b = self.mapping(b)
                    target_result = target_op.apply(mapped_a, mapped_b)
                    
                    if mapped_result != target_result:
                        return False
        
        return True
    
    def is_monomorphism(self) -> bool:
        """
        Check if injective (one-to-one).
        
        ker(φ) = {e} ⟺ φ is injective
        """
        kernel = self.compute_kernel()
        # For groups, check if kernel is trivial
        if hasattr(self.source, 'identity'):
            return kernel == {self.source.identity}
        return len(kernel) == 1
    
    def is_epimorphism(self) -> bool:
        """Check if surjective (onto)."""
        image = self.compute_image()
        return image == self.target.elements
    
    def is_isomorphism(self) -> bool:
        """Check if bijective homomorphism."""
        return self.is_monomorphism() and self.is_epimorphism()
    
    def compute_kernel(self) -> Set[Any]:
        """
        Kernel ker(φ) = {g ∈ G : φ(g) = e_H}
        
        Elements mapped to identity in target.
        For groups, ker(φ) is always normal subgroup.
        """
        if not hasattr(self.target, 'identity'):
            return set()
        
        kernel = set()
        target_identity = self.target.identity
        
        for elem in self.source.elements:
            if self.mapping(elem) == target_identity:
                kernel.add(elem)
        
        return kernel
    
    def compute_image(self) -> Set[Any]:
        """
        Image im(φ) = {φ(g) : g ∈ G}
        
        All elements in target that are mapped to.
        For groups, im(φ) is subgroup of H.
        """
        image = set()
        for elem in self.source.elements:
            image.add(self.mapping(elem))
        return image


class Isomorphism(Homomorphism):
    """
    Isomorphism φ: G ≅ H
    
    Bijective homomorphism (one-to-one and onto).
    
    Isomorphic structures are "essentially the same":
    - Same order
    - Same structure
    - Properties preserved
    
    G ≅ H means they have identical algebraic structure.
    """
    
    def __init__(
        self,
        source: AlgebraicStructure,
        target: AlgebraicStructure,
        mapping: Callable[[Any], Any]
    ):
        """Initialize isomorphism."""
        super().__init__(source, target, mapping)
        
        if not self.is_isomorphism():
            raise ValueError("Mapping is not an isomorphism")
    
    def compute_inverse(self) -> 'Isomorphism':
        """
        Compute inverse isomorphism φ⁻¹: H → G
        
        Since bijective, inverse exists.
        """
        # Build inverse mapping
        inverse_map = {}
        for elem in self.source.elements:
            image = self.mapping(elem)
            inverse_map[image] = elem
        
        def inverse_mapping(h: Any) -> Any:
            return inverse_map[h]
        
        return Isomorphism(self.target, self.source, inverse_mapping)


class Kernel:
    """
    Kernel of homomorphism.
    
    ker(φ) = {g ∈ G : φ(g) = e_H}
    
    For group homomorphism φ: G → H:
    - ker(φ) ⊴ G (normal subgroup)
    - φ injective ⟺ ker(φ) = {e}
    """
    
    def __init__(self, homomorphism: Homomorphism):
        """Initialize kernel from homomorphism."""
        self.homomorphism = homomorphism
        self.elements = homomorphism.compute_kernel()
    
    def is_normal(self) -> bool:
        """Kernel is always normal subgroup."""
        # For group homomorphisms, this is always true
        return True
    
    def as_normal_subgroup(self) -> Optional[NormalSubgroup]:
        """Convert kernel to normal subgroup (for groups)."""
        if not isinstance(self.homomorphism.source, Group):
            return None
        
        return NormalSubgroup(
            self.homomorphism.source,
            self.elements
        )


class Image:
    """
    Image of homomorphism.
    
    im(φ) = {φ(g) : g ∈ G} = φ(G)
    
    For group homomorphism φ: G → H:
    - im(φ) ≤ H (subgroup)
    - |G| = |ker(φ)| · |im(φ)| (for finite groups)
    """
    
    def __init__(self, homomorphism: Homomorphism):
        """Initialize image from homomorphism."""
        self.homomorphism = homomorphism
        self.elements = homomorphism.compute_image()
    
    def order(self) -> int:
        """Order of image."""
        return len(self.elements)


class FirstIsomorphismTheorem:
    """
    First Isomorphism Theorem
    
    For homomorphism φ: G → H:
        G/ker(φ) ≅ im(φ)
    
    The quotient by kernel is isomorphic to image.
    
    Fundamental theorem connecting:
    - Kernels (normal subgroups)
    - Images (subgroups)
    - Quotient groups
    """
    
    def __init__(self, homomorphism: Homomorphism):
        """
        Initialize from homomorphism.
        
        Args:
            homomorphism: φ: G → H
        """
        self.homomorphism = homomorphism
        
        if not isinstance(homomorphism.source, Group):
            raise ValueError("First isomorphism theorem requires group homomorphism")
        
        self.kernel = Kernel(homomorphism)
        self.image = Image(homomorphism)
    
    def construct_isomorphism(self) -> Isomorphism:
        """
        Construct isomorphism G/ker(φ) ≅ im(φ)
        
        The isomorphism is given by:
            ψ(g · ker(φ)) = φ(g)
        """
        # Get kernel as normal subgroup
        kernel_subgroup = self.kernel.as_normal_subgroup()
        if kernel_subgroup is None:
            raise ValueError("Cannot construct kernel as normal subgroup")
        
        # Construct quotient group
        quotient = QuotientGroup(self.homomorphism.source, kernel_subgroup)
        
        # Build image as group
        from .groups import Group
        image_group = Group(
            self.image.elements,
            self.homomorphism.target.operations[0]
        )
        
        # Define isomorphism ψ: G/ker(φ) → im(φ)
        def quotient_to_image(coset: tuple) -> Any:
            # Pick representative from coset
            representative = coset[0]
            # Apply original homomorphism
            return self.homomorphism.mapping(representative)
        
        return Isomorphism(quotient, image_group, quotient_to_image)
    
    def verify_theorem(self) -> bool:
        """Verify the isomorphism holds."""
        try:
            iso = self.construct_isomorphism()
            return iso.verify_homomorphism()
        except:
            return False


class ExactSequence:
    """
    Exact sequence of homomorphisms.
    
    Sequence: ... → Aᵢ₋₁ →^{φᵢ₋₁} Aᵢ →^{φᵢ} Aᵢ₊₁ → ...
    
    Exact at Aᵢ means: im(φᵢ₋₁) = ker(φᵢ)
    
    Exact at all positions = exact sequence.
    
    Special cases:
    - Short exact: 0 → A → B → C → 0
    - Split exact: B ≅ A ⊕ C
    """
    
    def __init__(self, structures: list, homomorphisms: list):
        """
        Initialize exact sequence.
        
        Args:
            structures: List of algebraic structures [A₀, A₁, ..., Aₙ]
            homomorphisms: List of homomorphisms [φ₀, φ₁, ..., φₙ₋₁]
                          where φᵢ: Aᵢ → Aᵢ₊₁
        """
        if len(homomorphisms) != len(structures) - 1:
            raise ValueError("Number of homomorphisms must be one less than structures")
        
        self.structures = structures
        self.homomorphisms = homomorphisms
    
    def is_exact_at(self, index: int) -> bool:
        """
        Check exactness at position index.
        
        Exact at Aᵢ means: im(φᵢ₋₁) = ker(φᵢ)
        
        Args:
            index: Position to check (1 to n-1)
        """
        if index == 0 or index >= len(self.structures):
            return False
        
        prev_hom = self.homomorphisms[index - 1]
        curr_hom = self.homomorphisms[index]
        
        image = prev_hom.compute_image()
        kernel = curr_hom.compute_kernel()
        
        return image == kernel
    
    def is_exact(self) -> bool:
        """Check if sequence is exact at all interior points."""
        for i in range(1, len(self.structures) - 1):
            if not self.is_exact_at(i):
                return False
        return True
    
    def is_short_exact(self) -> bool:
        """
        Check if short exact sequence.
        
        Form: 0 → A → B → C → 0
        
        Means:
        - First map is injective
        - Last map is surjective
        - Exact in middle
        """
        if len(self.structures) != 3:
            return False
        
        first_hom = self.homomorphisms[0]
        second_hom = self.homomorphisms[1]
        
        return (
            first_hom.is_monomorphism() and
            second_hom.is_epimorphism() and
            self.is_exact()
        )
