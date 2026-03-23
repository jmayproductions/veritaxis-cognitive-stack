"""
Module 188: Tensor Algebra
===========================

Implements tensor operations, contractions, and coordinate transformations.

Mathematical Foundation:
- Tensors: Multilinear maps on vector spaces
- Contravariant tensors: T^{i₁...iₖ}
- Covariant tensors: T_{i₁...iₖ}
- Mixed tensors: T^{i₁...iₖ}_{j₁...jₗ}
- Tensor products: ⊗
- Contractions: Index summation

Key Components:
1. Tensor: General tensor representation
2. TensorOperations: Addition, scalar multiplication, tensor product
3. TensorContraction: Index contraction operations
4. TensorTransform: Coordinate transformations
5. MetricTensor: Raising/lowering indices

Author: Veritaxis Framework
Version: 1.0.0
Date: 2025-11-02
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import List, Tuple, Dict, Callable, Optional
from dataclasses import dataclass
import math
from itertools import product


@dataclass
class TensorShape:
    """Describes the shape of a tensor."""
    contravariant: int  # Number of upper indices
    covariant: int      # Number of lower indices
    dimension: int      # Dimension of each index
    
    def __str__(self) -> str:
        return f"({self.contravariant},{self.covariant}) in R^{self.dimension}"
    
    @property
    def rank(self) -> int:
        """Total tensor rank (order)."""
        return self.contravariant + self.covariant
    
    @property
    def total_components(self) -> int:
        """Total number of components."""
        return self.dimension ** self.rank


class Tensor:
    """
    Represents a general tensor T^{i₁...iₖ}_{j₁...jₗ}.
    
    Components stored as nested lists or flat array.
    Indices: first k are contravariant (upper), next l are covariant (lower).
    """
    
    def __init__(self, shape: TensorShape, components: Optional[List] = None):
        """
        Initialize tensor.
        
        Args:
            shape: Tensor shape specification
            components: Component values (nested list or flat list)
        """
        self.shape = shape
        
        if components is None:
            # Initialize to zero
            self.components = self._create_zero_components()
        else:
            self.components = components
            self._validate_components()
    
    def _create_zero_components(self) -> List:
        """Create zero-initialized nested list structure."""
        def create_nested(depth: int, size: int):
            if depth == 0:
                return 0.0
            return [create_nested(depth - 1, size) for _ in range(size)]
        
        return create_nested(self.shape.rank, self.shape.dimension)
    
    def _validate_components(self):
        """Validate component structure matches shape."""
        def check_depth(obj, depth: int) -> bool:
            if depth == 0:
                return isinstance(obj, (int, float))
            if not isinstance(obj, list):
                return False
            if len(obj) != self.shape.dimension:
                return False
            return all(check_depth(x, depth - 1) for x in obj)
        
        if not check_depth(self.components, self.shape.rank):
            raise ValueError("Component structure doesn't match tensor shape")
    
    def get_component(self, *indices) -> float:
        """
        Get component T^{i₁...iₖ}_{j₁...jₗ}.
        
        Args:
            indices: All indices (contravariant first, then covariant)
        """
        if len(indices) != self.shape.rank:
            raise ValueError(f"Expected {self.shape.rank} indices, got {len(indices)}")
        
        result = self.components
        for idx in indices:
            if not 0 <= idx < self.shape.dimension:
                raise ValueError(f"Index {idx} out of range [0, {self.shape.dimension})")
            result = result[idx]
        
        return float(result)
    
    def set_component(self, *indices_and_value):
        """
        Set component T^{i₁...iₖ}_{j₁...jₗ} = value.
        
        Args:
            indices_and_value: All indices followed by value
        """
        indices = indices_and_value[:-1]
        value = indices_and_value[-1]
        
        if len(indices) != self.shape.rank:
            raise ValueError(f"Expected {self.shape.rank} indices, got {len(indices)}")
        
        # Navigate to position
        result = self.components
        for idx in indices[:-1]:
            result = result[idx]
        
        result[indices[-1]] = float(value)
    
    def __getitem__(self, indices: Tuple[int, ...]) -> float:
        """Shorthand for get_component."""
        if isinstance(indices, int):
            # Single index - wrap in tuple
            return self.get_component(indices)
        else:
            # Multiple indices
            return self.get_component(*indices)
    
    def __setitem__(self, indices: Tuple[int, ...], value: float):
        """Shorthand for set_component."""
        if isinstance(indices, int):
            # Single index - wrap in tuple
            self.set_component(indices, value)
        else:
            # Multiple indices
            self.set_component(*indices, value)
    
    def to_flat(self) -> List[float]:
        """Convert to flat list of components."""
        def flatten(obj):
            if isinstance(obj, (int, float)):
                return [float(obj)]
            result = []
            for item in obj:
                result.extend(flatten(item))
            return result
        
        return flatten(self.components)
    
    @classmethod
    def from_flat(cls, shape: TensorShape, flat_components: List[float]) -> 'Tensor':
        """Create tensor from flat list."""
        if len(flat_components) != shape.total_components:
            raise ValueError(f"Expected {shape.total_components} components, got {len(flat_components)}")
        
        def unflatten(flat_list, depth: int, size: int):
            if depth == 0:
                return flat_list[0], flat_list[1:]
            
            result = []
            remaining = flat_list
            for _ in range(size):
                value, remaining = unflatten(remaining, depth - 1, size)
                result.append(value)
            
            return result, remaining
        
        components, _ = unflatten(flat_components, shape.rank, shape.dimension)
        return cls(shape, components)
    
    def __str__(self) -> str:
        return f"Tensor{self.shape} with {self.shape.total_components} components"
    
    def __repr__(self) -> str:
        return self.__str__()


class TensorOperations:
    """Tensor arithmetic operations."""
    
    @staticmethod
    def add(tensor1: Tensor, tensor2: Tensor) -> Tensor:
        """
        Add two tensors of the same type.
        
        (T + S)^{i₁...iₖ}_{j₁...jₗ} = T^{i₁...iₖ}_{j₁...jₗ} + S^{i₁...iₖ}_{j₁...jₗ}
        """
        if (tensor1.shape.contravariant != tensor2.shape.contravariant or
            tensor1.shape.covariant != tensor2.shape.covariant or
            tensor1.shape.dimension != tensor2.shape.dimension):
            raise ValueError("Tensors must have same shape")
        
        result = Tensor(tensor1.shape)
        
        # Iterate over all indices
        for indices in product(range(tensor1.shape.dimension), repeat=tensor1.shape.rank):
            value = tensor1[indices] + tensor2[indices]
            result[indices] = value
        
        return result
    
    @staticmethod
    def scalar_multiply(tensor: Tensor, scalar: float) -> Tensor:
        """
        Multiply tensor by scalar.
        
        (αT)^{i₁...iₖ}_{j₁...jₗ} = α T^{i₁...iₖ}_{j₁...jₗ}
        """
        result = Tensor(tensor.shape)
        
        for indices in product(range(tensor.shape.dimension), repeat=tensor.shape.rank):
            result[indices] = scalar * tensor[indices]
        
        return result
    
    @staticmethod
    def tensor_product(tensor1: Tensor, tensor2: Tensor) -> Tensor:
        """
        Tensor product T ⊗ S.
        
        (T ⊗ S)^{i₁...iₖ j₁...jₘ}_{l₁...lₙ p₁...pᵣ} = T^{i₁...iₖ}_{l₁...lₙ} S^{j₁...jₘ}_{p₁...pᵣ}
        """
        if tensor1.shape.dimension != tensor2.shape.dimension:
            raise ValueError("Tensors must have same dimension")
        
        # Result shape: concatenate indices
        result_shape = TensorShape(
            contravariant=tensor1.shape.contravariant + tensor2.shape.contravariant,
            covariant=tensor1.shape.covariant + tensor2.shape.covariant,
            dimension=tensor1.shape.dimension
        )
        
        result = Tensor(result_shape)
        
        # Iterate over all index combinations
        n = tensor1.shape.dimension
        rank1 = tensor1.shape.rank
        rank2 = tensor2.shape.rank
        
        for indices in product(range(n), repeat=rank1 + rank2):
            indices1 = indices[:rank1]
            indices2 = indices[rank1:]
            
            value = tensor1[indices1] * tensor2[indices2]
            result[indices] = value
        
        return result
    
    @staticmethod
    def outer_product(vector1: Tensor, vector2: Tensor) -> Tensor:
        """
        Outer product of two vectors: v ⊗ w.
        
        (v ⊗ w)^{ij} = v^i w^j
        """
        if vector1.shape.rank != 1 or vector2.shape.rank != 1:
            raise ValueError("Outer product requires two vectors")
        
        return TensorOperations.tensor_product(vector1, vector2)


class TensorContraction:
    """Tensor contraction operations."""
    
    @staticmethod
    def contract(tensor: Tensor, upper_idx: int, lower_idx: int) -> Tensor:
        """
        Contract tensor on specified indices.
        
        Sums over paired upper and lower index:
        S^{i₁...}_{j₁...} = Σₖ T^{i₁...k...}_{j₁...k...}
        
        Args:
            tensor: Input tensor
            upper_idx: Position of upper index to contract (0-indexed in contravariant)
            lower_idx: Position of lower index to contract (0-indexed in covariant)
        """
        if upper_idx >= tensor.shape.contravariant:
            raise ValueError(f"Upper index {upper_idx} out of range")
        if lower_idx >= tensor.shape.covariant:
            raise ValueError(f"Lower index {lower_idx} out of range")
        
        # Result has one less upper and one less lower index
        result_shape = TensorShape(
            contravariant=tensor.shape.contravariant - 1,
            covariant=tensor.shape.covariant - 1,
            dimension=tensor.shape.dimension
        )
        
        result = Tensor(result_shape)
        n = tensor.shape.dimension
        
        # Build index iterators
        contra_range = list(range(tensor.shape.contravariant))
        cov_range = list(range(tensor.shape.covariant))
        
        # Remove contracted indices from iteration
        result_contra_positions = [i for i in contra_range if i != upper_idx]
        result_cov_positions = [i for i in cov_range if i != lower_idx]
        
        # Iterate over result indices
        result_rank = result_shape.rank
        
        if result_rank == 0:
            # Result is a scalar
            value = 0.0
            for k in range(n):
                full_indices = [0] * tensor.shape.rank
                full_indices[upper_idx] = k
                full_indices[tensor.shape.contravariant + lower_idx] = k
                value += tensor[tuple(full_indices)]
            
            result.components = value
            return result
        
        for result_indices in product(range(n), repeat=result_rank):
            # Build full tensor indices
            full_indices = [0] * tensor.shape.rank
            
            # Fill in result indices
            result_idx_ptr = 0
            for i in result_contra_positions:
                full_indices[i] = result_indices[result_idx_ptr]
                result_idx_ptr += 1
            
            for i in result_cov_positions:
                full_indices[tensor.shape.contravariant + i] = result_indices[result_idx_ptr]
                result_idx_ptr += 1
            
            # Sum over contracted index
            value = 0.0
            for k in range(n):
                full_indices[upper_idx] = k
                full_indices[tensor.shape.contravariant + lower_idx] = k
                value += tensor[tuple(full_indices)]
            
            result[result_indices] = value
        
        return result
    
    @staticmethod
    def trace(tensor: Tensor) -> float:
        """
        Trace of a (1,1) tensor: Tr(T) = Σᵢ T^i_i.
        """
        if tensor.shape.contravariant != 1 or tensor.shape.covariant != 1:
            raise ValueError("Trace requires (1,1) tensor")
        
        trace = 0.0
        for i in range(tensor.shape.dimension):
            trace += tensor[i, i]
        
        return trace
    
    @staticmethod
    def inner_product(vector1: Tensor, vector2: Tensor, metric: Optional[Tensor] = None) -> float:
        """
        Inner product of vectors.
        
        If metric provided: ⟨v,w⟩ = g_{ij} v^i w^j
        Otherwise (Euclidean): ⟨v,w⟩ = Σᵢ vᵢ wᵢ
        """
        if vector1.shape.rank != 1 or vector2.shape.rank != 1:
            raise ValueError("Inner product requires vectors")
        
        if vector1.shape.dimension != vector2.shape.dimension:
            raise ValueError("Vectors must have same dimension")
        
        n = vector1.shape.dimension
        
        if metric is None:
            # Euclidean inner product
            # Convert to covariant if needed
            if vector1.shape.contravariant == 1 and vector2.shape.contravariant == 1:
                # Both contravariant: v^i w^i (coordinate-dependent)
                result = 0.0
                for i in range(n):
                    result += vector1[i] * vector2[i]
                return result
            else:
                raise ValueError("Without metric, need contravariant vectors")
        else:
            # Use metric: g_{ij} v^i w^j
            result = 0.0
            for i in range(n):
                for j in range(n):
                    result += metric[i, j] * vector1[i] * vector2[j]
            return result


class MetricTensor:
    """Operations involving the metric tensor."""
    
    @staticmethod
    def create_euclidean(dimension: int) -> Tensor:
        """
        Create Euclidean metric: g_{ij} = δ_{ij}.
        """
        shape = TensorShape(contravariant=0, covariant=2, dimension=dimension)
        metric = Tensor(shape)
        
        for i in range(dimension):
            metric[i, i] = 1.0
        
        return metric
    
    @staticmethod
    def create_minkowski(dimension: int = 4) -> Tensor:
        """
        Create Minkowski metric: η_{μν} = diag(-1, 1, 1, 1).
        
        Convention: (-,+,+,+) signature.
        """
        shape = TensorShape(contravariant=0, covariant=2, dimension=dimension)
        metric = Tensor(shape)
        
        metric[0, 0] = -1.0  # Time component
        for i in range(1, dimension):
            metric[i, i] = 1.0  # Space components
        
        return metric
    
    @staticmethod
    def inverse(metric: Tensor) -> Tensor:
        """
        Compute inverse metric g^{ij} from g_{ij}.
        
        For small dimensions, uses explicit formulas.
        For 2D: simple matrix inverse.
        """
        if metric.shape.contravariant != 0 or metric.shape.covariant != 2:
            raise ValueError("Metric must be (0,2) tensor")
        
        n = metric.shape.dimension
        shape_inv = TensorShape(contravariant=2, covariant=0, dimension=n)
        
        if n == 2:
            # 2×2 matrix inverse
            det = metric[0, 0] * metric[1, 1] - metric[0, 1] * metric[1, 0]
            
            if abs(det) < 1e-10:
                raise ValueError("Metric is singular")
            
            inv = Tensor(shape_inv)
            inv[0, 0] = metric[1, 1] / det
            inv[0, 1] = -metric[0, 1] / det
            inv[1, 0] = -metric[1, 0] / det
            inv[1, 1] = metric[0, 0] / det
            
            return inv
        
        elif n == 3:
            # 3×3 matrix inverse (cofactor method)
            g = [[metric[i, j] for j in range(3)] for i in range(3)]
            
            det = (g[0][0] * (g[1][1]*g[2][2] - g[1][2]*g[2][1]) -
                   g[0][1] * (g[1][0]*g[2][2] - g[1][2]*g[2][0]) +
                   g[0][2] * (g[1][0]*g[2][1] - g[1][1]*g[2][0]))
            
            if abs(det) < 1e-10:
                raise ValueError("Metric is singular")
            
            inv = Tensor(shape_inv)
            
            # Cofactor matrix
            inv[0, 0] = (g[1][1]*g[2][2] - g[1][2]*g[2][1]) / det
            inv[0, 1] = (g[0][2]*g[2][1] - g[0][1]*g[2][2]) / det
            inv[0, 2] = (g[0][1]*g[1][2] - g[0][2]*g[1][1]) / det
            
            inv[1, 0] = (g[1][2]*g[2][0] - g[1][0]*g[2][2]) / det
            inv[1, 1] = (g[0][0]*g[2][2] - g[0][2]*g[2][0]) / det
            inv[1, 2] = (g[0][2]*g[1][0] - g[0][0]*g[1][2]) / det
            
            inv[2, 0] = (g[1][0]*g[2][1] - g[1][1]*g[2][0]) / det
            inv[2, 1] = (g[0][1]*g[2][0] - g[0][0]*g[2][1]) / det
            inv[2, 2] = (g[0][0]*g[1][1] - g[0][1]*g[1][0]) / det
            
            return inv
        
        else:
            raise NotImplementedError(f"Inverse not implemented for dimension {n}")
    
    @staticmethod
    def lower_index(vector: Tensor, metric: Tensor) -> Tensor:
        """
        Lower index using metric: v_i = g_{ij} v^j.
        
        Converts contravariant vector to covariant.
        """
        if vector.shape.contravariant != 1 or vector.shape.covariant != 0:
            raise ValueError("Expected contravariant vector (1,0)")
        
        n = vector.shape.dimension
        shape_result = TensorShape(contravariant=0, covariant=1, dimension=n)
        result = Tensor(shape_result)
        
        for i in range(n):
            value = 0.0
            for j in range(n):
                value += metric[i, j] * vector[j]
            result[i] = value
        
        return result
    
    @staticmethod
    def raise_index(covector: Tensor, metric_inv: Tensor) -> Tensor:
        """
        Raise index using inverse metric: v^i = g^{ij} v_j.
        
        Converts covariant vector to contravariant.
        """
        if covector.shape.contravariant != 0 or covector.shape.covariant != 1:
            raise ValueError("Expected covariant vector (0,1)")
        
        n = covector.shape.dimension
        shape_result = TensorShape(contravariant=1, covariant=0, dimension=n)
        result = Tensor(shape_result)
        
        for i in range(n):
            value = 0.0
            for j in range(n):
                value += metric_inv[i, j] * covector[j]
            result[i] = value
        
        return result


class TensorTransform:
    """Coordinate transformation of tensors."""
    
    @staticmethod
    def transform_contravariant_vector(
        vector: Tensor,
        jacobian: Tensor
    ) -> Tensor:
        """
        Transform contravariant vector: v'^i = (∂x'^i/∂x^j) v^j.
        
        Args:
            vector: Original vector v^j
            jacobian: Jacobian matrix J^i_j = ∂x'^i/∂x^j
        """
        if vector.shape.contravariant != 1 or vector.shape.covariant != 0:
            raise ValueError("Expected contravariant vector")
        
        n = vector.shape.dimension
        result = Tensor(vector.shape)
        
        for i in range(n):
            value = 0.0
            for j in range(n):
                value += jacobian[i, j] * vector[j]
            result[i] = value
        
        return result
    
    @staticmethod
    def transform_covariant_vector(
        covector: Tensor,
        jacobian_inv: Tensor
    ) -> Tensor:
        """
        Transform covariant vector: ω'_i = (∂x^j/∂x'^i) ω_j.
        
        Args:
            covector: Original covector ω_j
            jacobian_inv: Inverse Jacobian (∂x^j/∂x'^i)
        """
        if covector.shape.contravariant != 0 or covector.shape.covariant != 1:
            raise ValueError("Expected covariant vector")
        
        n = covector.shape.dimension
        result = Tensor(covector.shape)
        
        for i in range(n):
            value = 0.0
            for j in range(n):
                value += jacobian_inv[j, i] * covector[j]
            result[i] = value
        
        return result


# Convenience functions

def create_vector(dimension: int, components: List[float], contravariant: bool = True) -> Tensor:
    """
    Create a vector (contravariant or covariant).
    
    Args:
        dimension: Space dimension
        components: Vector components
        contravariant: If True, creates v^i; if False, creates v_i
    """
    if len(components) != dimension:
        raise ValueError(f"Expected {dimension} components, got {len(components)}")
    
    if contravariant:
        shape = TensorShape(contravariant=1, covariant=0, dimension=dimension)
    else:
        shape = TensorShape(contravariant=0, covariant=1, dimension=dimension)
    
    tensor = Tensor(shape)
    for i, value in enumerate(components):
        tensor[i] = value
    
    return tensor


def create_matrix(dimension: int, components: List[List[float]], 
                 tensor_type: str = "(1,1)") -> Tensor:
    """
    Create a matrix-like (1,1) or (0,2) or (2,0) tensor.
    
    Args:
        dimension: Space dimension
        components: Matrix components (row-major)
        tensor_type: "(1,1)", "(0,2)", or "(2,0)"
    """
    if tensor_type == "(1,1)":
        shape = TensorShape(contravariant=1, covariant=1, dimension=dimension)
    elif tensor_type == "(0,2)":
        shape = TensorShape(contravariant=0, covariant=2, dimension=dimension)
    elif tensor_type == "(2,0)":
        shape = TensorShape(contravariant=2, covariant=0, dimension=dimension)
    else:
        raise ValueError(f"Unknown tensor type: {tensor_type}")
    
    tensor = Tensor(shape)
    
    for i in range(dimension):
        for j in range(dimension):
            tensor[i, j] = components[i][j]
    
    return tensor


if __name__ == "__main__":
    print("Module 188: Tensor Algebra")
    print("=" * 50)
    print("\nTensor algebra implementation ready.")
    print("\nKey features:")
    print("- Tensor: General (k,l) tensor representation")
    print("- TensorOperations: Addition, scalar multiplication, tensor product")
    print("- TensorContraction: Index contraction and trace")
    print("- MetricTensor: Raising/lowering indices")
    print("- TensorTransform: Coordinate transformations")
    print("\nExample usage:")
    
    # Create vector
    v = create_vector(3, [1.0, 2.0, 3.0])
    print(f"\nVector v^i: {v.to_flat()}")
    
    # Create metric
    g = MetricTensor.create_euclidean(3)
    print(f"Euclidean metric g_{{ij}}: diagonal")
    
    # Lower index
    v_lower = MetricTensor.lower_index(v, g)
    print(f"Lowered v_i: {v_lower.to_flat()}")
    
    print("\n✓ Module 188 operational")
