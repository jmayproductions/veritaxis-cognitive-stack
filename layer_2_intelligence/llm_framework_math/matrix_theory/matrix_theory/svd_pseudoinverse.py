"""
Module 182: SVD & Pseudoinverse
Advanced Mathematical Analysis System - Matrix Theory Subsystem

This module implements Singular Value Decomposition and related operations:
- Singular Value Decomposition (SVD): A = UΣV^T
- Moore-Penrose Pseudoinverse: A⁺
- Low-rank approximation
- Matrix rank computation
- Condition number estimation

Features:
- Pure Python implementation with zero dependencies
- Two-sided Jacobi method for SVD
- Pseudoinverse for overdetermined/underdetermined systems
- Optimal low-rank approximations

Mathematical Foundations:
- SVD: A = UΣV^T where U, V orthogonal, Σ diagonal
- Pseudoinverse: A⁺ = VΣ⁺U^T where Σ⁺[i,i] = 1/σᵢ if σᵢ ≠ 0
- Rank: Number of non-zero singular values
- Low-rank: A_k = Σᵢ₌₁ᵏ σᵢ uᵢ vᵢ^T

Author: Veritaxis Framework
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional, Callable
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.intelligence.matrix_theory.matrix_decompositions import Matrix
from core.intelligence.matrix_theory.eigenvalue_problems import JacobiMethod


@dataclass
class SVDResult:
    """Result of Singular Value Decomposition."""
    U: Matrix  # Left singular vectors (m×m)
    Sigma: List[float]  # Singular values (min(m,n))
    V: Matrix  # Right singular vectors (n×n)
    converged: bool
    rank: int


class SingularValueDecomposition:
    """
    Singular Value Decomposition using two-sided Jacobi method.
    
    Decomposes A = UΣV^T where:
    - U is m×m orthogonal (left singular vectors)
    - Σ is m×n diagonal (singular values, non-negative, descending)
    - V is n×n orthogonal (right singular vectors)
    
    Uses eigendecomposition of A^T A and A A^T.
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """
        Initialize SVD.
        
        Args:
            tolerance: Tolerance for zero singular values
        """
        self.tolerance = tolerance
    
    def decompose(self, A: Matrix) -> SVDResult:
        """
        Compute SVD: A = UΣV^T.
        
        Uses eigendecomposition approach:
        - V from eigenvectors of A^T A
        - U from eigenvectors of A A^T
        - Σ from sqrt of eigenvalues
        
        Args:
            A: m×n matrix
            
        Returns:
            SVDResult with U, Sigma, V
        """
        m, n = A.m, A.n
        
        # Compute A^T A (n×n)
        AT = A.transpose()
        ATA = AT.multiply(A)
        
        # Eigendecomposition of A^T A gives V and σ²
        jacobi = JacobiMethod()
        result_V = jacobi.compute(ATA)
        
        if not result_V.converged:
            return SVDResult(
                U=Matrix.identity(m),
                Sigma=[0.0] * min(m, n),
                V=Matrix.identity(n),
                converged=False,
                rank=0
            )
        
        # Extract singular values (sqrt of eigenvalues)
        # Sort in descending order
        eig_pairs = [(abs(e.value.real), e.vector) for e in result_V.eigenvalues]
        eig_pairs.sort(reverse=True, key=lambda x: x[0])
        
        singular_values = [pair[0] ** 0.5 for pair in eig_pairs]
        
        # Build V matrix (eigenvectors as columns, sorted by singular value)
        V = Matrix.zeros(n, n)
        for j in range(n):
            for i in range(n):
                V.data[i][j] = eig_pairs[j][1][i]
        
        # Compute U from A V Σ⁻¹
        # U = A V Σ⁻¹
        U = Matrix.zeros(m, m)
        
        rank = 0
        for j in range(min(m, n)):
            if singular_values[j] > self.tolerance:
                rank += 1
                # u_j = A v_j / σ_j
                v_j = [V.data[i][j] for i in range(n)]
                
                # Compute A v_j
                Av_j = [0.0] * m
                for i in range(m):
                    for k in range(n):
                        Av_j[i] += A.data[i][k] * v_j[k]
                
                # Normalize by σ_j
                for i in range(m):
                    U.data[i][j] = Av_j[i] / singular_values[j]
        
        # Fill remaining columns of U with orthonormal vectors
        # (not needed for many applications, just use partial U)
        if m > rank:
            # Use Gram-Schmidt to fill in remaining columns
            for j in range(rank, m):
                # Start with random vector
                u_j = [1.0 if i == j else 0.0 for i in range(m)]
                
                # Orthogonalize against previous columns
                for k in range(j):
                    dot = sum(U.data[i][k] * u_j[i] for i in range(m))
                    for i in range(m):
                        u_j[i] -= dot * U.data[i][k]
                
                # Normalize
                norm = sum(x**2 for x in u_j) ** 0.5
                if norm > self.tolerance:
                    for i in range(m):
                        U.data[i][j] = u_j[i] / norm
        
        return SVDResult(
            U=U,
            Sigma=singular_values,
            V=V,
            converged=True,
            rank=rank
        )
    
    def verify(self, A: Matrix, result: SVDResult, tolerance: float = 1e-6) -> bool:
        """
        Verify that A = UΣV^T.
        
        Args:
            A: Original matrix
            result: SVD result
            tolerance: Verification tolerance
            
        Returns:
            True if decomposition is valid
        """
        if not result.converged:
            return False
        
        m, n = A.m, A.n
        
        # Build Σ matrix
        Sigma = Matrix.zeros(m, n)
        for i in range(min(m, n)):
            if i < len(result.Sigma):
                Sigma.data[i][i] = result.Sigma[i]
        
        # Compute UΣV^T
        temp = result.U.multiply(Sigma)
        reconstructed = temp.multiply(result.V.transpose())
        
        # Check ||A - UΣV^T||
        return A.max_abs_diff(reconstructed) < tolerance


class Pseudoinverse:
    """
    Moore-Penrose Pseudoinverse.
    
    Computes A⁺ such that:
    - A A⁺ A = A
    - A⁺ A A⁺ = A⁺
    - (A A⁺)^T = A A⁺
    - (A⁺ A)^T = A⁺ A
    
    Uses SVD: A⁺ = V Σ⁺ U^T where Σ⁺[i,i] = 1/σᵢ if σᵢ ≠ 0
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """Initialize pseudoinverse."""
        self.tolerance = tolerance
        self.svd = SingularValueDecomposition(tolerance)
    
    def compute(self, A: Matrix) -> Matrix:
        """
        Compute Moore-Penrose pseudoinverse A⁺.
        
        Args:
            A: m×n matrix
            
        Returns:
            A⁺ (n×m matrix)
        """
        result = self.svd.decompose(A)
        
        m, n = A.m, A.n
        
        # Build Σ⁺ (n×m, transpose of Σ with reciprocals)
        Sigma_plus = Matrix.zeros(n, m)
        for i in range(min(m, n)):
            if i < len(result.Sigma) and result.Sigma[i] > self.tolerance:
                Sigma_plus.data[i][i] = 1.0 / result.Sigma[i]
        
        # A⁺ = V Σ⁺ U^T
        temp = result.V.multiply(Sigma_plus)
        A_plus = temp.multiply(result.U.transpose())
        
        return A_plus
    
    def solve_least_squares(self, A: Matrix, b: List[float]) -> List[float]:
        """
        Solve Ax = b in least squares sense using pseudoinverse.
        
        Solution: x = A⁺ b minimizes ||Ax - b||
        
        Args:
            A: m×n coefficient matrix
            b: m-dimensional right-hand side
            
        Returns:
            n-dimensional solution x
        """
        A_plus = self.compute(A)
        
        # x = A⁺ b
        n = A_plus.m
        x = [0.0] * n
        for i in range(n):
            for j in range(len(b)):
                x[i] += A_plus.data[i][j] * b[j]
        
        return x


class LowRankApproximation:
    """
    Low-rank matrix approximation using SVD.
    
    Best rank-k approximation: A_k = Σᵢ₌₁ᵏ σᵢ uᵢ vᵢ^T
    """
    
    def __init__(self):
        """Initialize low-rank approximation."""
        self.svd = SingularValueDecomposition()
    
    def approximate(self, A: Matrix, rank: int) -> Matrix:
        """
        Compute best rank-k approximation of A.
        
        Uses SVD truncation: keeps only k largest singular values.
        
        Args:
            A: m×n matrix
            rank: Target rank (k)
            
        Returns:
            A_k (best rank-k approximation)
        """
        result = self.svd.decompose(A)
        
        if not result.converged:
            return A.copy()
        
        m, n = A.m, A.n
        k = min(rank, result.rank, min(m, n))
        
        # Build truncated Σ_k
        Sigma_k = Matrix.zeros(m, n)
        for i in range(k):
            if i < len(result.Sigma):
                Sigma_k.data[i][i] = result.Sigma[i]
        
        # A_k = U Σ_k V^T
        temp = result.U.multiply(Sigma_k)
        A_k = temp.multiply(result.V.transpose())
        
        return A_k
    
    def approximation_error(self, A: Matrix, rank: int) -> float:
        """
        Compute Frobenius norm error of rank-k approximation.
        
        ||A - A_k||_F = sqrt(σ²_(k+1) + σ²_(k+2) + ... + σ²_r)
        
        Args:
            A: Original matrix
            rank: Approximation rank
            
        Returns:
            Frobenius norm of error
        """
        result = self.svd.decompose(A)
        
        if not result.converged:
            return float('inf')
        
        # Sum of squares of singular values beyond rank k
        error_sq = 0.0
        for i in range(rank, len(result.Sigma)):
            error_sq += result.Sigma[i] ** 2
        
        return error_sq ** 0.5


class MatrixRank:
    """
    Compute numerical rank of matrix using SVD.
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """Initialize rank computation."""
        self.tolerance = tolerance
        self.svd = SingularValueDecomposition(tolerance)
    
    def compute(self, A: Matrix) -> int:
        """
        Compute numerical rank.
        
        Rank = number of singular values > tolerance
        
        Args:
            A: Input matrix
            
        Returns:
            Numerical rank
        """
        result = self.svd.decompose(A)
        return result.rank
    
    def is_full_rank(self, A: Matrix) -> bool:
        """Check if matrix has full rank."""
        rank = self.compute(A)
        return rank == min(A.m, A.n)


class ConditionNumber:
    """
    Compute condition number using SVD.
    
    κ(A) = σ_max / σ_min
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """Initialize condition number computation."""
        self.tolerance = tolerance
        self.svd = SingularValueDecomposition(tolerance)
    
    def compute(self, A: Matrix) -> float:
        """
        Compute 2-norm condition number.
        
        Args:
            A: Input matrix
            
        Returns:
            Condition number (∞ if singular)
        """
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


class SVDAnalysis:
    """
    Unified interface for SVD-based analysis.
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """Initialize SVD analysis tools."""
        self.svd = SingularValueDecomposition(tolerance)
        self.pseudoinv = Pseudoinverse(tolerance)
        self.low_rank = LowRankApproximation()
        self.rank = MatrixRank(tolerance)
        self.condition = ConditionNumber(tolerance)
    
    def decompose(self, A: Matrix) -> SVDResult:
        """Compute SVD."""
        return self.svd.decompose(A)
    
    def pseudoinverse(self, A: Matrix) -> Matrix:
        """Compute pseudoinverse."""
        return self.pseudoinv.compute(A)
    
    def approximate(self, A: Matrix, rank: int) -> Matrix:
        """Compute low-rank approximation."""
        return self.low_rank.approximate(A, rank)
    
    def matrix_rank(self, A: Matrix) -> int:
        """Compute matrix rank."""
        return self.rank.compute(A)
    
    def condition_number(self, A: Matrix) -> float:
        """Compute condition number."""
        return self.condition.compute(A)
    
    def solve_least_squares(self, A: Matrix, b: List[float]) -> List[float]:
        """Solve least squares problem."""
        return self.pseudoinv.solve_least_squares(A, b)


# Example usage
if __name__ == "__main__":
    print("Module 182: SVD & Pseudoinverse")
    print("=" * 60)
    
    # Example matrix
    A = Matrix.from_list([
        [3.0, 2.0, 2.0],
        [2.0, 3.0, -2.0]
    ])
    
    analysis = SVDAnalysis()
    
    # SVD
    print("\n1. Singular Value Decomposition")
    result = analysis.decompose(A)
    print(f"   Singular values: {[f'{s:.4f}' for s in result.Sigma[:3]]}")
    print(f"   Rank: {result.rank}")
    
    # Pseudoinverse
    print("\n2. Pseudoinverse")
    A_plus = analysis.pseudoinverse(A)
    print(f"   A⁺ shape: {A_plus.m}×{A_plus.n}")
    
    # Condition number
    print("\n3. Condition Number")
    kappa = analysis.condition_number(A)
    print(f"   κ(A) = {kappa:.4f}")
    
    print("\n" + "=" * 60)
    print("Module 182 implementation complete!")
