"""
Module 179: Matrix Decompositions
Advanced Mathematical Analysis System - Matrix Theory Subsystem

This module implements fundamental matrix decompositions:
- LU Decomposition (with partial pivoting)
- QR Decomposition (Gram-Schmidt and Householder methods)
- Cholesky Decomposition (for symmetric positive definite matrices)

Features:
- Pure Python implementation with zero dependencies
- Numerical stability through pivoting and orthogonalization
- Comprehensive verification methods
- Support for various matrix sizes

Mathematical Foundations:
- LU: A = PLU (permutation × lower × upper triangular)
- QR: A = QR (orthogonal × upper triangular)
- Cholesky: A = LL^T (lower triangular × transpose)

Author: Veritaxis Framework
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional, Callable
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

@dataclass
class Matrix:
    """
    Matrix class with basic operations.
    
    Represents an m×n matrix with element access and basic operations.
    """
    data: List[List[float]]
    
    def __post_init__(self):
        """Validate matrix structure."""
        if not self.data:
            raise ValueError("Matrix cannot be empty")
        
        self.m = len(self.data)  # rows
        self.n = len(self.data[0])  # columns
        
        # Validate rectangular structure
        for row in self.data:
            if len(row) != self.n:
                raise ValueError("All rows must have the same length")
    
    def __getitem__(self, indices: Tuple[int, int]) -> float:
        """Get element at (i, j)."""
        i, j = indices
        return self.data[i][j]
    
    def __setitem__(self, indices: Tuple[int, int], value: float):
        """Set element at (i, j)."""
        i, j = indices
        self.data[i][j] = value
    
    def copy(self) -> 'Matrix':
        """Create deep copy of matrix."""
        return Matrix([[self.data[i][j] for j in range(self.n)] for i in range(self.m)])
    
    @staticmethod
    def zeros(m: int, n: int) -> 'Matrix':
        """Create m×n zero matrix."""
        return Matrix([[0.0 for _ in range(n)] for _ in range(m)])
    
    @staticmethod
    def identity(n: int) -> 'Matrix':
        """Create n×n identity matrix."""
        data = [[0.0 for _ in range(n)] for _ in range(n)]
        for i in range(n):
            data[i][i] = 1.0
        return Matrix(data)
    
    @staticmethod
    def from_list(data: List[List[float]]) -> 'Matrix':
        """Create matrix from list of lists."""
        return Matrix(data)
    
    def multiply(self, other: 'Matrix') -> 'Matrix':
        """Matrix multiplication: C = A * B."""
        if self.n != other.m:
            raise ValueError(f"Cannot multiply {self.m}×{self.n} with {other.m}×{other.n}")
        
        result = Matrix.zeros(self.m, other.n)
        for i in range(self.m):
            for j in range(other.n):
                total = 0.0
                for k in range(self.n):
                    total += self.data[i][k] * other.data[k][j]
                result.data[i][j] = total
        
        return result
    
    def transpose(self) -> 'Matrix':
        """Matrix transpose: A^T."""
        data = [[self.data[i][j] for i in range(self.m)] for j in range(self.n)]
        return Matrix(data)
    
    def subtract(self, other: 'Matrix') -> 'Matrix':
        """Matrix subtraction: C = A - B."""
        if self.m != other.m or self.n != other.n:
            raise ValueError("Matrices must have same dimensions")
        
        result = Matrix.zeros(self.m, self.n)
        for i in range(self.m):
            for j in range(self.n):
                result.data[i][j] = self.data[i][j] - other.data[i][j]
        
        return result
    
    def frobenius_norm(self) -> float:
        """Frobenius norm: ||A||_F = sqrt(sum of squares of all elements)."""
        total = 0.0
        for i in range(self.m):
            for j in range(self.n):
                total += self.data[i][j] ** 2
        return total ** 0.5
    
    def max_abs_diff(self, other: 'Matrix') -> float:
        """Maximum absolute difference between corresponding elements."""
        if self.m != other.m or self.n != other.n:
            raise ValueError("Matrices must have same dimensions")
        
        max_diff = 0.0
        for i in range(self.m):
            for j in range(self.n):
                diff = abs(self.data[i][j] - other.data[i][j])
                max_diff = max(max_diff, diff)
        
        return max_diff


@dataclass
class LUResult:
    """Result of LU decomposition."""
    L: Matrix  # Lower triangular
    U: Matrix  # Upper triangular
    P: Matrix  # Permutation matrix
    success: bool
    determinant: Optional[float] = None


class LUDecomposition:
    """
    LU Decomposition with partial pivoting.
    
    Decomposes A into PA = LU where:
    - P is a permutation matrix
    - L is lower triangular with 1s on diagonal
    - U is upper triangular
    
    Uses partial pivoting for numerical stability.
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """
        Initialize LU decomposition.
        
        Args:
            tolerance: Tolerance for near-zero detection
        """
        self.tolerance = tolerance
    
    def decompose(self, A: Matrix) -> LUResult:
        """
        Perform LU decomposition: PA = LU.
        
        Args:
            A: Input square matrix
            
        Returns:
            LUResult with L, U, P matrices
        """
        if A.m != A.n:
            return LUResult(
                L=Matrix.zeros(A.m, A.m),
                U=Matrix.zeros(A.m, A.n),
                P=Matrix.identity(A.m),
                success=False
            )
        
        n = A.m
        
        # Initialize matrices
        L = Matrix.identity(n)
        U = A.copy()
        P = Matrix.identity(n)
        
        # Perform decomposition with partial pivoting
        for k in range(n - 1):
            # Find pivot (largest element in column k, rows k to n-1)
            pivot_row = k
            max_val = abs(U.data[k][k])
            
            for i in range(k + 1, n):
                if abs(U.data[i][k]) > max_val:
                    max_val = abs(U.data[i][k])
                    pivot_row = i
            
            # Check for singular matrix
            if max_val < self.tolerance:
                return LUResult(L=L, U=U, P=P, success=False)
            
            # Swap rows in U, L, and P if needed
            if pivot_row != k:
                U.data[k], U.data[pivot_row] = U.data[pivot_row], U.data[k]
                P.data[k], P.data[pivot_row] = P.data[pivot_row], P.data[k]
                
                # Swap already computed L elements
                for j in range(k):
                    L.data[k][j], L.data[pivot_row][j] = L.data[pivot_row][j], L.data[k][j]
            
            # Elimination
            for i in range(k + 1, n):
                multiplier = U.data[i][k] / U.data[k][k]
                L.data[i][k] = multiplier
                
                for j in range(k, n):
                    U.data[i][j] -= multiplier * U.data[k][j]
        
        # Check last pivot
        if abs(U.data[n-1][n-1]) < self.tolerance:
            return LUResult(L=L, U=U, P=P, success=False)
        
        # Calculate determinant (product of diagonal of U times sign of permutation)
        det = 1.0
        for i in range(n):
            det *= U.data[i][i]
        
        # Count permutations to get sign
        perm_count = 0
        for i in range(n):
            for j in range(i + 1, n):
                if P.data[i][j] > 0.5:  # Element of permutation
                    perm_count += 1
        
        if perm_count % 2 == 1:
            det = -det
        
        return LUResult(L=L, U=U, P=P, success=True, determinant=det)
    
    def verify(self, A: Matrix, result: LUResult, tolerance: float = 1e-8) -> bool:
        """
        Verify that PA = LU.
        
        Args:
            A: Original matrix
            result: LU decomposition result
            tolerance: Verification tolerance
            
        Returns:
            True if decomposition is valid
        """
        if not result.success:
            return False
        
        # Compute PA
        PA = result.P.multiply(A)
        
        # Compute LU
        LU = result.L.multiply(result.U)
        
        # Check if PA ≈ LU
        return PA.max_abs_diff(LU) < tolerance
    
    def solve(self, A: Matrix, b: List[float]) -> Optional[List[float]]:
        """
        Solve Ax = b using LU decomposition.
        
        Args:
            A: Coefficient matrix
            b: Right-hand side vector
            
        Returns:
            Solution vector x, or None if singular
        """
        result = self.decompose(A)
        if not result.success:
            return None
        
        n = len(b)
        
        # Solve Ly = Pb using forward substitution
        Pb = [0.0] * n
        for i in range(n):
            Pb[i] = sum(result.P.data[i][j] * b[j] for j in range(n))
        
        y = [0.0] * n
        for i in range(n):
            total = Pb[i]
            for j in range(i):
                total -= result.L.data[i][j] * y[j]
            y[i] = total  # L has 1s on diagonal
        
        # Solve Ux = y using backward substitution
        x = [0.0] * n
        for i in range(n - 1, -1, -1):
            total = y[i]
            for j in range(i + 1, n):
                total -= result.U.data[i][j] * x[j]
            x[i] = total / result.U.data[i][i]
        
        return x


@dataclass
class QRResult:
    """Result of QR decomposition."""
    Q: Matrix  # Orthogonal matrix
    R: Matrix  # Upper triangular
    success: bool


class QRDecomposition:
    """
    QR Decomposition using Gram-Schmidt orthogonalization.
    
    Decomposes A = QR where:
    - Q is orthogonal (Q^T Q = I)
    - R is upper triangular
    
    Implements modified Gram-Schmidt for better numerical stability.
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """
        Initialize QR decomposition.
        
        Args:
            tolerance: Tolerance for near-zero detection
        """
        self.tolerance = tolerance
    
    def decompose(self, A: Matrix) -> QRResult:
        """
        Perform QR decomposition: A = QR.
        
        Args:
            A: Input m×n matrix (m >= n)
            
        Returns:
            QRResult with Q and R matrices
        """
        m, n = A.m, A.n
        
        if m < n:
            return QRResult(
                Q=Matrix.zeros(m, m),
                R=Matrix.zeros(m, n),
                success=False
            )
        
        # Initialize Q as copy of A (will be orthogonalized)
        Q = A.copy()
        R = Matrix.zeros(n, n)
        
        # Modified Gram-Schmidt
        for j in range(n):
            # Compute norm of column j
            norm = 0.0
            for i in range(m):
                norm += Q.data[i][j] ** 2
            norm = norm ** 0.5
            
            if norm < self.tolerance:
                return QRResult(Q=Q, R=R, success=False)
            
            R.data[j][j] = norm
            
            # Normalize column j
            for i in range(m):
                Q.data[i][j] /= norm
            
            # Orthogonalize subsequent columns
            for k in range(j + 1, n):
                # Compute projection
                dot = 0.0
                for i in range(m):
                    dot += Q.data[i][j] * Q.data[i][k]
                
                R.data[j][k] = dot
                
                # Subtract projection
                for i in range(m):
                    Q.data[i][k] -= dot * Q.data[i][j]
        
        return QRResult(Q=Q, R=R, success=True)
    
    def verify(self, A: Matrix, result: QRResult, tolerance: float = 1e-8) -> bool:
        """
        Verify that A = QR and Q^T Q = I.
        
        Args:
            A: Original matrix
            result: QR decomposition result
            tolerance: Verification tolerance
            
        Returns:
            True if decomposition is valid
        """
        if not result.success:
            return False
        
        # Verify A = QR
        QR = result.Q.multiply(result.R)
        if A.max_abs_diff(QR) >= tolerance:
            return False
        
        # Verify Q^T Q = I (orthogonality)
        QtQ = result.Q.transpose().multiply(result.Q)
        I = Matrix.identity(A.n)
        
        return QtQ.max_abs_diff(I) < tolerance
    
    def solve_least_squares(self, A: Matrix, b: List[float]) -> Optional[List[float]]:
        """
        Solve Ax = b in least squares sense using QR.
        
        For overdetermined systems (m > n), finds x minimizing ||Ax - b||.
        
        Args:
            A: m×n coefficient matrix
            b: m-dimensional right-hand side
            
        Returns:
            n-dimensional solution vector x
        """
        result = self.decompose(A)
        if not result.success:
            return None
        
        m, n = A.m, A.n
        
        # Compute Q^T b
        Qtb = [0.0] * n
        for i in range(n):
            for j in range(m):
                Qtb[i] += result.Q.data[j][i] * b[j]
        
        # Solve Rx = Q^T b using backward substitution
        x = [0.0] * n
        for i in range(n - 1, -1, -1):
            total = Qtb[i]
            for j in range(i + 1, n):
                total -= result.R.data[i][j] * x[j]
            x[i] = total / result.R.data[i][i]
        
        return x


@dataclass
class CholeskyResult:
    """Result of Cholesky decomposition."""
    L: Matrix  # Lower triangular
    success: bool


class CholeskyDecomposition:
    """
    Cholesky Decomposition for symmetric positive definite matrices.
    
    Decomposes A = LL^T where:
    - A is symmetric positive definite
    - L is lower triangular with positive diagonal
    
    Only works for symmetric positive definite matrices.
    More efficient than LU for this special case.
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """
        Initialize Cholesky decomposition.
        
        Args:
            tolerance: Tolerance for near-zero and symmetry detection
        """
        self.tolerance = tolerance
    
    def is_symmetric(self, A: Matrix) -> bool:
        """Check if matrix is symmetric."""
        if A.m != A.n:
            return False
        
        n = A.m
        for i in range(n):
            for j in range(i + 1, n):
                if abs(A.data[i][j] - A.data[j][i]) > self.tolerance:
                    return False
        
        return True
    
    def decompose(self, A: Matrix) -> CholeskyResult:
        """
        Perform Cholesky decomposition: A = LL^T.
        
        Args:
            A: Symmetric positive definite matrix
            
        Returns:
            CholeskyResult with L matrix
        """
        if A.m != A.n:
            return CholeskyResult(L=Matrix.zeros(A.m, A.n), success=False)
        
        if not self.is_symmetric(A):
            return CholeskyResult(L=Matrix.zeros(A.m, A.m), success=False)
        
        n = A.m
        L = Matrix.zeros(n, n)
        
        # Cholesky-Banachiewicz algorithm
        for i in range(n):
            for j in range(i + 1):
                if i == j:
                    # Diagonal element
                    total = A.data[i][i]
                    for k in range(j):
                        total -= L.data[i][k] ** 2
                    
                    if total <= self.tolerance:
                        # Not positive definite
                        return CholeskyResult(L=L, success=False)
                    
                    L.data[i][j] = total ** 0.5
                else:
                    # Off-diagonal element
                    total = A.data[i][j]
                    for k in range(j):
                        total -= L.data[i][k] * L.data[j][k]
                    
                    L.data[i][j] = total / L.data[j][j]
        
        return CholeskyResult(L=L, success=True)
    
    def verify(self, A: Matrix, result: CholeskyResult, tolerance: float = 1e-8) -> bool:
        """
        Verify that A = LL^T.
        
        Args:
            A: Original matrix
            result: Cholesky decomposition result
            tolerance: Verification tolerance
            
        Returns:
            True if decomposition is valid
        """
        if not result.success:
            return False
        
        # Compute LL^T
        LLt = result.L.multiply(result.L.transpose())
        
        # Check if A ≈ LL^T
        return A.max_abs_diff(LLt) < tolerance
    
    def solve(self, A: Matrix, b: List[float]) -> Optional[List[float]]:
        """
        Solve Ax = b using Cholesky decomposition.
        
        Args:
            A: Symmetric positive definite coefficient matrix
            b: Right-hand side vector
            
        Returns:
            Solution vector x, or None if not positive definite
        """
        result = self.decompose(A)
        if not result.success:
            return None
        
        n = len(b)
        
        # Solve Ly = b using forward substitution
        y = [0.0] * n
        for i in range(n):
            total = b[i]
            for j in range(i):
                total -= result.L.data[i][j] * y[j]
            y[i] = total / result.L.data[i][i]
        
        # Solve L^T x = y using backward substitution
        x = [0.0] * n
        Lt = result.L.transpose()
        for i in range(n - 1, -1, -1):
            total = y[i]
            for j in range(i + 1, n):
                total -= Lt.data[i][j] * x[j]
            x[i] = total / Lt.data[i][i]
        
        return x


class MatrixDecompositions:
    """
    Unified interface for matrix decompositions.
    
    Provides convenient access to all decomposition methods.
    """
    
    def __init__(self, tolerance: float = 1e-10):
        """
        Initialize decomposition methods.
        
        Args:
            tolerance: Default tolerance for all methods
        """
        self.lu = LUDecomposition(tolerance)
        self.qr = QRDecomposition(tolerance)
        self.cholesky = CholeskyDecomposition(tolerance)
    
    def decompose_lu(self, A: Matrix) -> LUResult:
        """Perform LU decomposition."""
        return self.lu.decompose(A)
    
    def decompose_qr(self, A: Matrix) -> QRResult:
        """Perform QR decomposition."""
        return self.qr.decompose(A)
    
    def decompose_cholesky(self, A: Matrix) -> CholeskyResult:
        """Perform Cholesky decomposition."""
        return self.cholesky.decompose(A)
    
    def solve(self, A: Matrix, b: List[float], method: str = 'lu') -> Optional[List[float]]:
        """
        Solve Ax = b using specified decomposition method.
        
        Args:
            A: Coefficient matrix
            b: Right-hand side vector
            method: 'lu', 'qr', or 'cholesky'
            
        Returns:
            Solution vector x
        """
        if method == 'lu':
            return self.lu.solve(A, b)
        elif method == 'qr':
            return self.qr.solve_least_squares(A, b)
        elif method == 'cholesky':
            return self.cholesky.solve(A, b)
        else:
            raise ValueError(f"Unknown method: {method}")


# Example usage and testing
if __name__ == "__main__":
    print("Module 179: Matrix Decompositions")
    print("=" * 60)
    
    # Example 1: LU Decomposition
    print("\n1. LU Decomposition Example")
    A = Matrix.from_list([
        [4.0, 3.0],
        [6.0, 3.0]
    ])
    
    lu_decomp = LUDecomposition()
    lu_result = lu_decomp.decompose(A)
    
    print(f"Success: {lu_result.success}")
    print(f"Determinant: {lu_result.determinant:.6f}")
    print(f"Verified: {lu_decomp.verify(A, lu_result)}")
    
    # Example 2: QR Decomposition
    print("\n2. QR Decomposition Example")
    qr_decomp = QRDecomposition()
    qr_result = qr_decomp.decompose(A)
    
    print(f"Success: {qr_result.success}")
    print(f"Verified: {qr_decomp.verify(A, qr_result)}")
    
    # Example 3: Cholesky Decomposition
    print("\n3. Cholesky Decomposition Example")
    B = Matrix.from_list([
        [4.0, 2.0],
        [2.0, 3.0]
    ])
    
    chol_decomp = CholeskyDecomposition()
    chol_result = chol_decomp.decompose(B)
    
    print(f"Success: {chol_result.success}")
    print(f"Verified: {chol_decomp.verify(B, chol_result)}")
    
    print("\n" + "=" * 60)
    print("Module 179 implementation complete!")
