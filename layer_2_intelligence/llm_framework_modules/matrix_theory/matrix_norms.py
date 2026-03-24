"""
Module 183: Matrix Norms & Conditioning
Advanced Mathematical Analysis System - Matrix Theory Subsystem

This module implements matrix norms and conditioning analysis:
- Matrix norms: Frobenius, 1-norm, infinity-norm, spectral (2-norm)
- Vector norms: 1-norm, 2-norm, infinity-norm, p-norm
- Condition numbers: 1-norm, 2-norm, infinity-norm
- Stability analysis and error bounds
- Relative error estimation

Features:
- Pure Python implementation with zero dependencies
- Multiple norm types for different applications
- Condition number computation via various methods
- Error propagation analysis

Mathematical Foundations:
- Frobenius: ||A||_F = sqrt(Σᵢⱼ |aᵢⱼ|²)
- Spectral: ||A||₂ = σ_max (largest singular value)
- 1-norm: ||A||₁ = max_j Σᵢ |aᵢⱼ| (max column sum)
- ∞-norm: ||A||_∞ = max_i Σⱼ |aᵢⱼ| (max row sum)
- Condition: κ(A) = ||A|| ||A⁻¹||

Author: Veritaxis Framework
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional, Callable
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.intelligence.matrix_theory.matrix_decompositions import Matrix, LUDecomposition
from core.intelligence.matrix_theory.svd_pseudoinverse import SingularValueDecomposition


@dataclass
class NormResult:
    """Result of norm computation."""
    value: float
    norm_type: str


class VectorNorms:
    """
    Vector norm computations.
    
    Supports p-norms for vectors.
    """
    
    @staticmethod
    def norm_1(v: List[float]) -> float:
        """
        1-norm: ||v||₁ = Σᵢ |vᵢ|
        
        Args:
            v: Vector
            
        Returns:
            1-norm
        """
        return sum(abs(x) for x in v)
    
    @staticmethod
    def norm_2(v: List[float]) -> float:
        """
        2-norm (Euclidean): ||v||₂ = sqrt(Σᵢ vᵢ²)
        
        Args:
            v: Vector
            
        Returns:
            2-norm
        """
        return sum(x**2 for x in v) ** 0.5
    
    @staticmethod
    def norm_inf(v: List[float]) -> float:
        """
        ∞-norm (max): ||v||_∞ = max_i |vᵢ|
        
        Args:
            v: Vector
            
        Returns:
            ∞-norm
        """
        return max(abs(x) for x in v)
    
    @staticmethod
    def norm_p(v: List[float], p: float) -> float:
        """
        p-norm: ||v||_p = (Σᵢ |vᵢ|^p)^(1/p)
        
        Args:
            v: Vector
            p: Norm parameter (p ≥ 1)
            
        Returns:
            p-norm
        """
        if p == float('inf'):
            return VectorNorms.norm_inf(v)
        elif p == 1:
            return VectorNorms.norm_1(v)
        elif p == 2:
            return VectorNorms.norm_2(v)
        else:
            return sum(abs(x)**p for x in v) ** (1.0/p)


class MatrixNorms:
    """
    Matrix norm computations.
    
    Implements induced norms and Frobenius norm.
    """
    
    @staticmethod
    def frobenius(A: Matrix) -> float:
        """
        Frobenius norm: ||A||_F = sqrt(Σᵢⱼ |aᵢⱼ|²)
        
        Args:
            A: Matrix
            
        Returns:
            Frobenius norm
        """
        total = 0.0
        for i in range(A.m):
            for j in range(A.n):
                total += A[i, j] ** 2
        return total ** 0.5
    
    @staticmethod
    def norm_1(A: Matrix) -> float:
        """
        1-norm (max column sum): ||A||₁ = max_j Σᵢ |aᵢⱼ|
        
        Args:
            A: Matrix
            
        Returns:
            1-norm
        """
        max_sum = 0.0
        for j in range(A.n):
            col_sum = sum(abs(A[i, j]) for i in range(A.m))
            max_sum = max(max_sum, col_sum)
        return max_sum
    
    @staticmethod
    def norm_inf(A: Matrix) -> float:
        """
        ∞-norm (max row sum): ||A||_∞ = max_i Σⱼ |aᵢⱼ|
        
        Args:
            A: Matrix
            
        Returns:
            ∞-norm
        """
        max_sum = 0.0
        for i in range(A.m):
            row_sum = sum(abs(A[i, j]) for j in range(A.n))
            max_sum = max(max_sum, row_sum)
        return max_sum
    
    @staticmethod
    def spectral(A: Matrix) -> float:
        """
        Spectral norm (2-norm): ||A||₂ = σ_max (largest singular value)
        
        Args:
            A: Matrix
            
        Returns:
            Spectral norm
        """
        svd = SingularValueDecomposition()
        result = svd.decompose(A)
        
        if not result.converged or len(result.Sigma) == 0:
            return 0.0
        
        return result.Sigma[0]  # Largest singular value
    
    @staticmethod
    def max_norm(A: Matrix) -> float:
        """
        Max norm: ||A||_max = max_ij |aᵢⱼ|
        
        Not an induced norm, but useful for error bounds.
        
        Args:
            A: Matrix
            
        Returns:
            Max norm
        """
        max_val = 0.0
        for i in range(A.m):
            for j in range(A.n):
                max_val = max(max_val, abs(A[i, j]))
        return max_val


class ConditionNumbers:
    """
    Matrix condition number computations.
    
    κ(A) = ||A|| ||A⁻¹|| measures sensitivity to perturbations.
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """Initialize condition number computer."""
        self.tolerance = tolerance
        self.svd = SingularValueDecomposition(tolerance)
        self.lu = LUDecomposition(tolerance)
    
    def condition_2(self, A: Matrix) -> float:
        """
        2-norm condition number: κ₂(A) = σ_max/σ_min
        
        Uses SVD to compute ratio of largest to smallest singular value.
        
        Args:
            A: Square matrix
            
        Returns:
            Condition number (∞ if singular)
        """
        if A.m != A.n:
            raise ValueError("Condition number requires square matrix")
        
        result = self.svd.decompose(A)
        
        if not result.converged or result.rank == 0:
            return float('inf')
        
        sigma_max = result.Sigma[0]
        
        # Find smallest non-zero singular value
        sigma_min = None
        for sigma in reversed(result.Sigma):
            if sigma > self.tolerance:
                sigma_min = sigma
                break
        
        if sigma_min is None or sigma_min < self.tolerance:
            return float('inf')
        
        return sigma_max / sigma_min
    
    def condition_1(self, A: Matrix) -> float:
        """
        1-norm condition number: κ₁(A) = ||A||₁ ||A⁻¹||₁
        
        Args:
            A: Square matrix
            
        Returns:
            1-norm condition number
        """
        if A.m != A.n:
            raise ValueError("Condition number requires square matrix")
        
        norm_A = MatrixNorms.norm_1(A)
        
        # Compute A⁻¹
        A_inv = self._invert_matrix(A)
        if A_inv is None:
            return float('inf')
        
        norm_A_inv = MatrixNorms.norm_1(A_inv)
        
        return norm_A * norm_A_inv
    
    def condition_inf(self, A: Matrix) -> float:
        """
        ∞-norm condition number: κ_∞(A) = ||A||_∞ ||A⁻¹||_∞
        
        Args:
            A: Square matrix
            
        Returns:
            ∞-norm condition number
        """
        if A.m != A.n:
            raise ValueError("Condition number requires square matrix")
        
        norm_A = MatrixNorms.norm_inf(A)
        
        # Compute A⁻¹
        A_inv = self._invert_matrix(A)
        if A_inv is None:
            return float('inf')
        
        norm_A_inv = MatrixNorms.norm_inf(A_inv)
        
        return norm_A * norm_A_inv
    
    def _invert_matrix(self, A: Matrix) -> Optional[Matrix]:
        """Invert matrix using LU decomposition."""
        n = A.m
        A_inv = Matrix.zeros(n, n)
        
        for j in range(n):
            # Solve A x = e_j
            e_j = [0.0] * n
            e_j[j] = 1.0
            
            x = self.lu.solve(A, e_j)
            if x is None:
                return None
            
            for i in range(n):
                A_inv.data[i][j] = x[i]
        
        return A_inv


class StabilityAnalysis:
    """
    Stability and error analysis for numerical linear algebra.
    
    Analyzes error propagation and numerical stability.
    """
    
    def __init__(self):
        """Initialize stability analysis."""
        self.cond = ConditionNumbers()
    
    def relative_error_bound(self, A: Matrix, delta_A: Matrix, norm_type: str = '2') -> float:
        """
        Compute relative error bound for perturbation.
        
        ||δx||/||x|| ≤ κ(A) ||δA||/||A||
        
        Args:
            A: Original matrix
            delta_A: Perturbation
            norm_type: Norm to use ('1', '2', 'inf', 'F')
            
        Returns:
            Relative error bound
        """
        if norm_type == '1':
            norm_A = MatrixNorms.norm_1(A)
            norm_delta = MatrixNorms.norm_1(delta_A)
            kappa = self.cond.condition_1(A)
        elif norm_type == '2':
            norm_A = MatrixNorms.spectral(A)
            norm_delta = MatrixNorms.spectral(delta_A)
            kappa = self.cond.condition_2(A)
        elif norm_type == 'inf':
            norm_A = MatrixNorms.norm_inf(A)
            norm_delta = MatrixNorms.norm_inf(delta_A)
            kappa = self.cond.condition_inf(A)
        elif norm_type == 'F':
            norm_A = MatrixNorms.frobenius(A)
            norm_delta = MatrixNorms.frobenius(delta_A)
            kappa = self.cond.condition_2(A)  # Use 2-norm condition
        else:
            raise ValueError(f"Unknown norm type: {norm_type}")
        
        if norm_A < 1e-10:
            return float('inf')
        
        return kappa * (norm_delta / norm_A)
    
    def is_well_conditioned(self, A: Matrix, threshold: float = 100.0) -> bool:
        """
        Check if matrix is well-conditioned.
        
        Args:
            A: Matrix
            threshold: Threshold for well-conditioning
            
        Returns:
            True if κ(A) < threshold
        """
        kappa = self.cond.condition_2(A)
        return kappa < threshold
    
    def is_ill_conditioned(self, A: Matrix, threshold: float = 1000.0) -> bool:
        """
        Check if matrix is ill-conditioned.
        
        Args:
            A: Matrix
            threshold: Threshold for ill-conditioning
            
        Returns:
            True if κ(A) > threshold
        """
        kappa = self.cond.condition_2(A)
        return kappa > threshold
    
    def numerical_rank_threshold(self, A: Matrix, relative_threshold: float = 1e-10) -> int:
        """
        Compute numerical rank with relative threshold.
        
        Counts singular values σᵢ > relative_threshold * σ_max
        
        Args:
            A: Matrix
            relative_threshold: Relative threshold
            
        Returns:
            Numerical rank
        """
        svd = SingularValueDecomposition()
        result = svd.decompose(A)
        
        if not result.converged or len(result.Sigma) == 0:
            return 0
        
        threshold = relative_threshold * result.Sigma[0]
        rank = 0
        
        for sigma in result.Sigma:
            if sigma > threshold:
                rank += 1
        
        return rank


class MatrixNormAnalysis:
    """
    Unified interface for norm and conditioning analysis.
    """
    
    def __init__(self):
        """Initialize norm analysis tools."""
        self.vector_norms = VectorNorms()
        self.matrix_norms = MatrixNorms()
        self.conditions = ConditionNumbers()
        self.stability = StabilityAnalysis()
    
    # Vector norms
    def vector_norm(self, v: List[float], p: float = 2) -> float:
        """Compute vector p-norm."""
        return self.vector_norms.norm_p(v, p)
    
    # Matrix norms
    def frobenius_norm(self, A: Matrix) -> float:
        """Compute Frobenius norm."""
        return self.matrix_norms.frobenius(A)
    
    def spectral_norm(self, A: Matrix) -> float:
        """Compute spectral (2-norm)."""
        return self.matrix_norms.spectral(A)
    
    def norm_1(self, A: Matrix) -> float:
        """Compute 1-norm."""
        return self.matrix_norms.norm_1(A)
    
    def norm_inf(self, A: Matrix) -> float:
        """Compute ∞-norm."""
        return self.matrix_norms.norm_inf(A)
    
    # Condition numbers
    def condition_number(self, A: Matrix, norm_type: str = '2') -> float:
        """
        Compute condition number.
        
        Args:
            A: Matrix
            norm_type: '1', '2', or 'inf'
            
        Returns:
            Condition number
        """
        if norm_type == '1':
            return self.conditions.condition_1(A)
        elif norm_type == '2':
            return self.conditions.condition_2(A)
        elif norm_type == 'inf':
            return self.conditions.condition_inf(A)
        else:
            raise ValueError(f"Unknown norm type: {norm_type}")
    
    # Stability analysis
    def is_well_conditioned(self, A: Matrix, threshold: float = 100.0) -> bool:
        """Check if matrix is well-conditioned."""
        return self.stability.is_well_conditioned(A, threshold)
    
    def is_ill_conditioned(self, A: Matrix, threshold: float = 1000.0) -> bool:
        """Check if matrix is ill-conditioned."""
        return self.stability.is_ill_conditioned(A, threshold)
    
    def error_bound(self, A: Matrix, delta_A: Matrix, norm_type: str = '2') -> float:
        """Compute relative error bound."""
        return self.stability.relative_error_bound(A, delta_A, norm_type)


# Example usage
if __name__ == "__main__":
    print("Module 183: Matrix Norms & Conditioning")
    print("=" * 60)
    
    # Example matrix
    A = Matrix.from_list([
        [4.0, 1.0],
        [1.0, 3.0]
    ])
    
    analysis = MatrixNormAnalysis()
    
    # Norms
    print("\n1. Matrix Norms")
    print(f"   Frobenius: {analysis.frobenius_norm(A):.6f}")
    print(f"   Spectral:  {analysis.spectral_norm(A):.6f}")
    print(f"   1-norm:    {analysis.norm_1(A):.6f}")
    print(f"   ∞-norm:    {analysis.norm_inf(A):.6f}")
    
    # Condition numbers
    print("\n2. Condition Numbers")
    print(f"   κ₁(A) = {analysis.condition_number(A, '1'):.6f}")
    print(f"   κ₂(A) = {analysis.condition_number(A, '2'):.6f}")
    print(f"   κ_∞(A) = {analysis.condition_number(A, 'inf'):.6f}")
    
    # Stability
    print("\n3. Stability Analysis")
    print(f"   Well-conditioned: {analysis.is_well_conditioned(A)}")
    print(f"   Ill-conditioned:  {analysis.is_ill_conditioned(A)}")
    
    print("\n" + "=" * 60)
    print("Module 183 implementation complete!")
