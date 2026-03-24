"""
Matrix Operations Module

Comprehensive linear algebra operations including matrix multiplication,
solving linear systems, and matrix decompositions.

Based on NumPy-style linear algebra without external dependencies.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple, Union
import math

from .array_operations import NumericalArray, DType, ArrayCreator

# Enumerations

class MatrixOperation(Enum):
    """Matrix operations"""
    DOT = "dot"
    MATMUL = "matmul"
    TRANSPOSE = "transpose"
    CONJUGATE = "conjugate"
    TRACE = "trace"
    DIAGONAL = "diagonal"
    OUTER = "outer"
    INNER = "inner"
    KRONECKER = "kronecker"

class DecompositionMethod(Enum):
    """Matrix decomposition methods"""
    LU = "lu"
    QR = "qr"
    SVD = "svd"
    EIGENVALUE = "eigenvalue"
    CHOLESKY = "cholesky"

class SolverMethod(Enum):
    """Linear system solving methods"""
    GAUSSIAN_ELIMINATION = "gaussian_elimination"
    LU_DECOMPOSITION = "lu_decomposition"
    ITERATIVE = "iterative"

# Classes

@dataclass
class MatrixOperator:
    """
    Matrix operations and products
    
    Provides matrix multiplication, transpose, and related operations
    """
    
    def dot(self, arr1: NumericalArray, arr2: NumericalArray) -> NumericalArray:
        """
        Dot product (matrix multiplication)
        
        For 2D arrays: standard matrix multiplication
        For 1D arrays: inner product
        
        Args:
            arr1: First array
            arr2: Second array
            
        Returns:
            Dot product result
        """
        # 1D dot product (inner product)
        if arr1.ndim == 1 and arr2.ndim == 1:
            if arr1.shape[0] != arr2.shape[0]:
                raise ValueError("Arrays must have same length for inner product")
            
            result = sum(a * b for a, b in zip(arr1.data, arr2.data))
            return NumericalArray(data=[result], shape=(1,), dtype=arr1.dtype)
        
        # 2D matrix multiplication
        if arr1.ndim == 2 and arr2.ndim == 2:
            return self._matmul_2d(arr1, arr2)
        
        # Matrix-vector multiplication
        if arr1.ndim == 2 and arr2.ndim == 1:
            if arr1.shape[1] != arr2.shape[0]:
                raise ValueError(f"Incompatible shapes: {arr1.shape} and {arr2.shape}")
            
            result = []
            for row in arr1.data:
                result.append(sum(r * v for r, v in zip(row, arr2.data)))
            
            return NumericalArray(data=result, shape=(arr1.shape[0],), dtype=arr1.dtype)
        
        raise ValueError("Unsupported array dimensions for dot product")
    
    def matmul(self, arr1: NumericalArray, arr2: NumericalArray) -> NumericalArray:
        """
        Matrix multiplication (@ operator)
        
        Args:
            arr1: First matrix
            arr2: Second matrix
            
        Returns:
            Matrix product
        """
        return self._matmul_2d(arr1, arr2)
    
    def _matmul_2d(self, arr1: NumericalArray, arr2: NumericalArray) -> NumericalArray:
        """2D matrix multiplication implementation"""
        if arr1.shape[1] != arr2.shape[0]:
            raise ValueError(f"Incompatible shapes: {arr1.shape} and {arr2.shape}")
        
        m, n = arr1.shape[0], arr2.shape[1]
        result = [[0 for _ in range(n)] for _ in range(m)]
        
        for i in range(m):
            for j in range(n):
                for k in range(arr1.shape[1]):
                    result[i][j] += arr1.data[i][k] * arr2.data[k][j]
        
        return NumericalArray(data=result, shape=(m, n), dtype=arr1.dtype)
    
    def transpose(self, arr: NumericalArray) -> NumericalArray:
        """
        Transpose matrix
        
        Args:
            arr: Input matrix
            
        Returns:
            Transposed matrix
        """
        if arr.ndim == 1:
            # 1D array becomes column vector
            return NumericalArray(data=[[x] for x in arr.data], 
                                shape=(arr.shape[0], 1), dtype=arr.dtype)
        
        if arr.ndim == 2:
            rows, cols = arr.shape
            transposed = [[arr.data[r][c] for r in range(rows)] for c in range(cols)]
            return NumericalArray(data=transposed, shape=(cols, rows), dtype=arr.dtype)
        
        raise ValueError("Transpose only supported for 1D and 2D arrays")
    
    def trace(self, arr: NumericalArray) -> float:
        """
        Calculate trace (sum of diagonal elements)
        
        Args:
            arr: Square matrix
            
        Returns:
            Trace value
        """
        if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
            raise ValueError("Trace requires square matrix")
        
        return sum(arr.data[i][i] for i in range(arr.shape[0]))
    
    def diagonal(self, arr: NumericalArray) -> NumericalArray:
        """
        Extract diagonal elements
        
        Args:
            arr: Input matrix
            
        Returns:
            Array of diagonal elements
        """
        if arr.ndim != 2:
            raise ValueError("Diagonal extraction requires 2D array")
        
        n = min(arr.shape[0], arr.shape[1])
        diag = [arr.data[i][i] for i in range(n)]
        
        return NumericalArray(data=diag, shape=(n,), dtype=arr.dtype)
    
    def outer(self, arr1: NumericalArray, arr2: NumericalArray) -> NumericalArray:
        """
        Outer product of two vectors
        
        Args:
            arr1: First vector
            arr2: Second vector
            
        Returns:
            Outer product matrix
        """
        if arr1.ndim != 1 or arr2.ndim != 1:
            raise ValueError("Outer product requires 1D arrays")
        
        result = [[a * b for b in arr2.data] for a in arr1.data]
        
        return NumericalArray(data=result, shape=(arr1.shape[0], arr2.shape[0]), 
                            dtype=arr1.dtype)
    
    def inner(self, arr1: NumericalArray, arr2: NumericalArray) -> float:
        """
        Inner product of two vectors
        
        Args:
            arr1: First vector
            arr2: Second vector
            
        Returns:
            Inner product (scalar)
        """
        if arr1.ndim != 1 or arr2.ndim != 1:
            raise ValueError("Inner product requires 1D arrays")
        
        if arr1.shape[0] != arr2.shape[0]:
            raise ValueError("Arrays must have same length")
        
        return sum(a * b for a, b in zip(arr1.data, arr2.data))

@dataclass
class LinearAlgebraSolver:
    """
    Linear algebra solver
    
    Solves linear systems, computes inverse, determinant
    """
    
    def solve(self, A: NumericalArray, b: NumericalArray) -> NumericalArray:
        """
        Solve linear system Ax = b
        
        Uses Gaussian elimination with partial pivoting
        
        Args:
            A: Coefficient matrix (n x n)
            b: Right-hand side vector (n,) or matrix (n x m)
            
        Returns:
            Solution vector x
        """
        if A.ndim != 2 or A.shape[0] != A.shape[1]:
            raise ValueError("A must be square matrix")
        
        n = A.shape[0]
        
        # Handle vector b
        if b.ndim == 1:
            if b.shape[0] != n:
                raise ValueError("Incompatible dimensions")
            
            # Create augmented matrix [A|b]
            aug = [A.data[i][:] + [b.data[i]] for i in range(n)]
            
            # Gaussian elimination with partial pivoting
            aug = self._gaussian_elimination(aug)
            
            # Back substitution
            x = self._back_substitution(aug)
            
            return NumericalArray(data=x, shape=(n,), dtype=A.dtype)
        
        raise ValueError("b must be 1D vector")
    
    def _gaussian_elimination(self, aug: List[List[float]]) -> List[List[float]]:
        """Gaussian elimination with partial pivoting"""
        n = len(aug)
        
        for i in range(n):
            # Partial pivoting
            max_row = i
            for k in range(i + 1, n):
                if abs(aug[k][i]) > abs(aug[max_row][i]):
                    max_row = k
            
            aug[i], aug[max_row] = aug[max_row], aug[i]
            
            # Check for singular matrix
            if abs(aug[i][i]) < 1e-10:
                raise ValueError("Matrix is singular or nearly singular")
            
            # Eliminate column
            for k in range(i + 1, n):
                factor = aug[k][i] / aug[i][i]
                for j in range(i, n + 1):
                    aug[k][j] -= factor * aug[i][j]
        
        return aug
    
    def _back_substitution(self, aug: List[List[float]]) -> List[float]:
        """Back substitution for upper triangular system"""
        n = len(aug)
        x = [0] * n
        
        for i in range(n - 1, -1, -1):
            x[i] = aug[i][n]
            for j in range(i + 1, n):
                x[i] -= aug[i][j] * x[j]
            x[i] /= aug[i][i]
        
        return x
    
    def inverse(self, A: NumericalArray) -> NumericalArray:
        """
        Compute matrix inverse
        
        Args:
            A: Square matrix
            
        Returns:
            Inverse matrix A^(-1)
        """
        if A.ndim != 2 or A.shape[0] != A.shape[1]:
            raise ValueError("Inverse requires square matrix")
        
        n = A.shape[0]
        
        # Create augmented matrix [A|I]
        identity = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
        aug = [A.data[i][:] + identity[i] for i in range(n)]
        
        # Gaussian elimination
        for i in range(n):
            # Partial pivoting
            max_row = i
            for k in range(i + 1, n):
                if abs(aug[k][i]) > abs(aug[max_row][i]):
                    max_row = k
            
            aug[i], aug[max_row] = aug[max_row], aug[i]
            
            # Check for singular matrix
            if abs(aug[i][i]) < 1e-10:
                raise ValueError("Matrix is singular")
            
            # Scale pivot row
            pivot = aug[i][i]
            for j in range(2 * n):
                aug[i][j] /= pivot
            
            # Eliminate column (above and below)
            for k in range(n):
                if k != i:
                    factor = aug[k][i]
                    for j in range(2 * n):
                        aug[k][j] -= factor * aug[i][j]
        
        # Extract inverse from augmented matrix
        inv = [row[n:] for row in aug]
        
        return NumericalArray(data=inv, shape=(n, n), dtype=A.dtype)
    
    def determinant(self, A: NumericalArray) -> float:
        """
        Compute determinant
        
        Args:
            A: Square matrix
            
        Returns:
            Determinant value
        """
        if A.ndim != 2 or A.shape[0] != A.shape[1]:
            raise ValueError("Determinant requires square matrix")
        
        n = A.shape[0]
        
        # Special cases
        if n == 1:
            return A.data[0][0]
        
        if n == 2:
            return A.data[0][0] * A.data[1][1] - A.data[0][1] * A.data[1][0]
        
        # LU decomposition method
        # Copy matrix
        mat = [row[:] for row in A.data]
        det = 1.0
        
        for i in range(n):
            # Partial pivoting
            max_row = i
            for k in range(i + 1, n):
                if abs(mat[k][i]) > abs(mat[max_row][i]):
                    max_row = k
            
            if max_row != i:
                mat[i], mat[max_row] = mat[max_row], mat[i]
                det *= -1  # Row swap changes sign
            
            # Check for singular matrix
            if abs(mat[i][i]) < 1e-10:
                return 0.0
            
            det *= mat[i][i]
            
            # Eliminate below
            for k in range(i + 1, n):
                factor = mat[k][i] / mat[i][i]
                for j in range(i, n):
                    mat[k][j] -= factor * mat[i][j]
        
        return det
    
    def rank(self, A: NumericalArray, tol: float = 1e-10) -> int:
        """
        Compute matrix rank
        
        Args:
            A: Input matrix
            tol: Tolerance for zero
            
        Returns:
            Rank of matrix
        """
        # Row reduction to echelon form
        mat = [row[:] for row in A.data]
        rows, cols = A.shape
        
        rank = 0
        for col in range(cols):
            # Find pivot
            pivot_row = None
            for row in range(rank, rows):
                if abs(mat[row][col]) > tol:
                    pivot_row = row
                    break
            
            if pivot_row is None:
                continue
            
            # Swap rows
            mat[rank], mat[pivot_row] = mat[pivot_row], mat[rank]
            
            # Eliminate below
            for row in range(rank + 1, rows):
                if abs(mat[row][col]) > tol:
                    factor = mat[row][col] / mat[rank][col]
                    for c in range(cols):
                        mat[row][c] -= factor * mat[rank][c]
            
            rank += 1
        
        return rank

@dataclass
class MatrixDecomposition:
    """
    Matrix decomposition methods
    
    Provides LU, QR, SVD, and eigenvalue decompositions
    """
    
    def lu_decomposition(self, A: NumericalArray) -> Tuple[NumericalArray, NumericalArray]:
        """
        LU decomposition: A = LU
        
        Args:
            A: Square matrix
            
        Returns:
            Tuple of (L, U) lower and upper triangular matrices
        """
        if A.ndim != 2 or A.shape[0] != A.shape[1]:
            raise ValueError("LU decomposition requires square matrix")
        
        n = A.shape[0]
        L = [[0.0 for _ in range(n)] for _ in range(n)]
        U = [row[:] for row in A.data]
        
        for i in range(n):
            L[i][i] = 1.0
            
            for k in range(i + 1, n):
                if abs(U[i][i]) < 1e-10:
                    raise ValueError("Matrix is singular")
                
                factor = U[k][i] / U[i][i]
                L[k][i] = factor
                
                for j in range(i, n):
                    U[k][j] -= factor * U[i][j]
        
        L_arr = NumericalArray(data=L, shape=(n, n), dtype=A.dtype)
        U_arr = NumericalArray(data=U, shape=(n, n), dtype=A.dtype)
        
        return L_arr, U_arr
    
    def qr_decomposition(self, A: NumericalArray) -> Tuple[NumericalArray, NumericalArray]:
        """
        QR decomposition: A = QR (Gram-Schmidt process)
        
        Args:
            A: Matrix to decompose
            
        Returns:
            Tuple of (Q, R) orthogonal and upper triangular matrices
        """
        if A.ndim != 2:
            raise ValueError("QR decomposition requires 2D matrix")
        
        m, n = A.shape
        Q = [[0.0 for _ in range(m)] for _ in range(m)]
        R = [[0.0 for _ in range(n)] for _ in range(m)]
        
        # Extract columns
        a_cols = [[A.data[i][j] for i in range(m)] for j in range(n)]
        q_cols = []
        
        for j in range(n):
            # Start with a_j
            q = a_cols[j][:]
            
            # Subtract projections onto previous q vectors
            for i in range(len(q_cols)):
                # R[i][j] = q_i · a_j
                R[i][j] = sum(q_cols[i][k] * a_cols[j][k] for k in range(m))
                
                # q = q - R[i][j] * q_i
                for k in range(m):
                    q[k] -= R[i][j] * q_cols[i][k]
            
            # Normalize q
            norm = math.sqrt(sum(x**2 for x in q))
            if norm > 1e-10:
                R[j][j] = norm
                q = [x / norm for x in q]
            else:
                R[j][j] = 0
                q = [0] * m
            
            q_cols.append(q)
        
        # Fill remaining Q columns with zeros
        for j in range(len(q_cols), m):
            q_cols.append([0] * m)
        
        # Convert to matrix form
        for i in range(m):
            for j in range(m):
                if j < len(q_cols):
                    Q[i][j] = q_cols[j][i]
        
        Q_arr = NumericalArray(data=Q, shape=(m, m), dtype=A.dtype)
        R_arr = NumericalArray(data=R, shape=(m, n), dtype=A.dtype)
        
        return Q_arr, R_arr
    
    def eigenvalues_2x2(self, A: NumericalArray) -> Tuple[complex, complex]:
        """
        Compute eigenvalues for 2x2 matrix
        
        Args:
            A: 2x2 matrix
            
        Returns:
            Tuple of two eigenvalues
        """
        if A.shape != (2, 2):
            raise ValueError("Only 2x2 matrices supported")
        
        a = A.data[0][0]
        b = A.data[0][1]
        c = A.data[1][0]
        d = A.data[1][1]
        
        # Characteristic equation: λ² - (a+d)λ + (ad-bc) = 0
        trace = a + d
        det = a * d - b * c
        
        # Quadratic formula
        discriminant = trace**2 - 4*det
        
        if discriminant >= 0:
            sqrt_disc = math.sqrt(discriminant)
            lambda1 = (trace + sqrt_disc) / 2
            lambda2 = (trace - sqrt_disc) / 2
        else:
            sqrt_disc = math.sqrt(-discriminant)
            lambda1 = complex(trace / 2, sqrt_disc / 2)
            lambda2 = complex(trace / 2, -sqrt_disc / 2)
        
        return lambda1, lambda2
    
    def cholesky_decomposition(self, A: NumericalArray) -> NumericalArray:
        """
        Cholesky decomposition: A = LL^T
        
        For positive definite matrices
        
        Args:
            A: Symmetric positive definite matrix
            
        Returns:
            Lower triangular matrix L
        """
        if A.ndim != 2 or A.shape[0] != A.shape[1]:
            raise ValueError("Cholesky requires square matrix")
        
        n = A.shape[0]
        L = [[0.0 for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            for j in range(i + 1):
                if i == j:
                    # Diagonal element
                    sum_sq = sum(L[i][k]**2 for k in range(j))
                    val = A.data[i][i] - sum_sq
                    
                    if val <= 0:
                        raise ValueError("Matrix is not positive definite")
                    
                    L[i][j] = math.sqrt(val)
                else:
                    # Off-diagonal element
                    sum_prod = sum(L[i][k] * L[j][k] for k in range(j))
                    L[i][j] = (A.data[i][j] - sum_prod) / L[j][j]
        
        return NumericalArray(data=L, shape=(n, n), dtype=A.dtype)

# Helper functions

def dot(arr1: NumericalArray, arr2: NumericalArray) -> NumericalArray:
    """Matrix dot product"""
    op = MatrixOperator()
    return op.dot(arr1, arr2)

def transpose(arr: NumericalArray) -> NumericalArray:
    """Transpose matrix"""
    op = MatrixOperator()
    return op.transpose(arr)

def solve(A: NumericalArray, b: NumericalArray) -> NumericalArray:
    """Solve linear system Ax = b"""
    solver = LinearAlgebraSolver()
    return solver.solve(A, b)

def inv(A: NumericalArray) -> NumericalArray:
    """Matrix inverse"""
    solver = LinearAlgebraSolver()
    return solver.inverse(A)

def det(A: NumericalArray) -> float:
    """Matrix determinant"""
    solver = LinearAlgebraSolver()
    return solver.determinant(A)
