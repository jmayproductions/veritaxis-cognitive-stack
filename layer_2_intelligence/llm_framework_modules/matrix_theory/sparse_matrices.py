"""
Module 184: Sparse Matrix Methods
Advanced Mathematical Analysis System - Matrix Theory Subsystem

This module implements sparse matrix storage formats and operations:
- Storage formats: CSR (Compressed Sparse Row), CSC (Compressed Sparse Column), COO (Coordinate)
- Sparse matrix operations: multiplication, transpose, addition
- Iterative solvers: Conjugate Gradient, BiCGSTAB
- Memory-efficient storage for matrices with many zeros
- Format conversions between different sparse representations

Features:
- Pure Python implementation with zero dependencies
- Multiple sparse formats optimized for different operations
- Efficient memory usage (stores only non-zero elements)
- Iterative solvers for large sparse systems

Mathematical Foundations:
- CSR format: row_ptr, col_indices, values arrays
- CSC format: col_ptr, row_indices, values arrays
- COO format: row_indices, col_indices, values arrays
- Conjugate Gradient: Krylov subspace method for symmetric positive definite
- BiCGSTAB: For general non-symmetric systems

Author: Veritaxis Framework
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.intelligence.matrix_theory.matrix_decompositions import Matrix


@dataclass
class COOMatrix:
    """
    Coordinate (COO) sparse matrix format.
    
    Stores (row, col, value) triples for non-zero elements.
    Good for constructing matrices incrementally.
    """
    m: int  # Number of rows
    n: int  # Number of columns
    row_indices: List[int]
    col_indices: List[int]
    values: List[float]
    
    def nnz(self) -> int:
        """Number of non-zero elements."""
        return len(self.values)
    
    def to_dense(self) -> Matrix:
        """Convert to dense matrix."""
        A = Matrix.zeros(self.m, self.n)
        for i, j, val in zip(self.row_indices, self.col_indices, self.values):
            A.data[i][j] = val
        return A


@dataclass
class CSRMatrix:
    """
    Compressed Sparse Row (CSR) format.
    
    Efficient for row-wise operations and matrix-vector multiplication.
    
    Storage:
    - row_ptr[i] = start index in col_indices/values for row i
    - row_ptr[i+1] = end index (exclusive)
    - col_indices[k] = column index of element k
    - values[k] = value of element k
    """
    m: int  # Number of rows
    n: int  # Number of columns
    row_ptr: List[int]
    col_indices: List[int]
    values: List[float]
    
    def nnz(self) -> int:
        """Number of non-zero elements."""
        return len(self.values)
    
    def to_dense(self) -> Matrix:
        """Convert to dense matrix."""
        A = Matrix.zeros(self.m, self.n)
        for i in range(self.m):
            for k in range(self.row_ptr[i], self.row_ptr[i + 1]):
                j = self.col_indices[k]
                A.data[i][j] = self.values[k]
        return A


@dataclass
class CSCMatrix:
    """
    Compressed Sparse Column (CSC) format.
    
    Efficient for column-wise operations.
    
    Storage:
    - col_ptr[j] = start index in row_indices/values for column j
    - col_ptr[j+1] = end index (exclusive)
    - row_indices[k] = row index of element k
    - values[k] = value of element k
    """
    m: int  # Number of rows
    n: int  # Number of columns
    col_ptr: List[int]
    row_indices: List[int]
    values: List[float]
    
    def nnz(self) -> int:
        """Number of non-zero elements."""
        return len(self.values)
    
    def to_dense(self) -> Matrix:
        """Convert to dense matrix."""
        A = Matrix.zeros(self.m, self.n)
        for j in range(self.n):
            for k in range(self.col_ptr[j], self.col_ptr[j + 1]):
                i = self.row_indices[k]
                A.data[i][j] = self.values[k]
        return A


class SparseMatrixBuilder:
    """
    Build sparse matrices from dense or from incremental updates.
    """
    
    @staticmethod
    def from_dense(A: Matrix, tolerance: float = 1e-10) -> COOMatrix:
        """
        Convert dense matrix to COO format.
        
        Args:
            A: Dense matrix
            tolerance: Elements with |value| < tolerance are considered zero
            
        Returns:
            COO sparse matrix
        """
        row_indices = []
        col_indices = []
        values = []
        
        for i in range(A.m):
            for j in range(A.n):
                val = A[i, j]
                if abs(val) > tolerance:
                    row_indices.append(i)
                    col_indices.append(j)
                    values.append(val)
        
        return COOMatrix(A.m, A.n, row_indices, col_indices, values)
    
    @staticmethod
    def coo_to_csr(coo: COOMatrix) -> CSRMatrix:
        """
        Convert COO to CSR format.
        
        Args:
            coo: COO matrix
            
        Returns:
            CSR matrix
        """
        # Count non-zeros per row
        row_counts = [0] * coo.m
        for i in coo.row_indices:
            row_counts[i] += 1
        
        # Build row_ptr
        row_ptr = [0]
        for count in row_counts:
            row_ptr.append(row_ptr[-1] + count)
        
        # Fill col_indices and values
        col_indices = [0] * coo.nnz()
        values = [0.0] * coo.nnz()
        row_positions = row_ptr[:-1].copy()
        
        for i, j, val in zip(coo.row_indices, coo.col_indices, coo.values):
            pos = row_positions[i]
            col_indices[pos] = j
            values[pos] = val
            row_positions[i] += 1
        
        return CSRMatrix(coo.m, coo.n, row_ptr, col_indices, values)
    
    @staticmethod
    def coo_to_csc(coo: COOMatrix) -> CSCMatrix:
        """
        Convert COO to CSC format.
        
        Args:
            coo: COO matrix
            
        Returns:
            CSC matrix
        """
        # Count non-zeros per column
        col_counts = [0] * coo.n
        for j in coo.col_indices:
            col_counts[j] += 1
        
        # Build col_ptr
        col_ptr = [0]
        for count in col_counts:
            col_ptr.append(col_ptr[-1] + count)
        
        # Fill row_indices and values
        row_indices = [0] * coo.nnz()
        values = [0.0] * coo.nnz()
        col_positions = col_ptr[:-1].copy()
        
        for i, j, val in zip(coo.row_indices, coo.col_indices, coo.values):
            pos = col_positions[j]
            row_indices[pos] = i
            values[pos] = val
            col_positions[j] += 1
        
        return CSCMatrix(coo.m, coo.n, col_ptr, row_indices, values)


class SparseOperations:
    """
    Operations on sparse matrices.
    """
    
    @staticmethod
    def matvec_csr(A: CSRMatrix, x: List[float]) -> List[float]:
        """
        Matrix-vector multiplication: y = A * x (CSR format).
        
        Args:
            A: CSR matrix
            x: Vector (length n)
            
        Returns:
            Result vector (length m)
        """
        if len(x) != A.n:
            raise ValueError(f"Dimension mismatch: {A.n} vs {len(x)}")
        
        y = [0.0] * A.m
        for i in range(A.m):
            for k in range(A.row_ptr[i], A.row_ptr[i + 1]):
                j = A.col_indices[k]
                y[i] += A.values[k] * x[j]
        
        return y
    
    @staticmethod
    def transpose_csr(A: CSRMatrix) -> CSCMatrix:
        """
        Transpose CSR matrix (result is CSC).
        
        Args:
            A: CSR matrix
            
        Returns:
            Transposed matrix in CSC format
        """
        # CSR -> COO -> CSC with swapped dimensions
        coo = COOMatrix(A.n, A.m, [], [], [])
        
        for i in range(A.m):
            for k in range(A.row_ptr[i], A.row_ptr[i + 1]):
                j = A.col_indices[k]
                val = A.values[k]
                coo.row_indices.append(j)
                coo.col_indices.append(i)
                coo.values.append(val)
        
        return SparseMatrixBuilder.coo_to_csc(coo)
    
    @staticmethod
    def add_csr(A: CSRMatrix, B: CSRMatrix) -> CSRMatrix:
        """
        Add two CSR matrices: C = A + B.
        
        Args:
            A, B: CSR matrices
            
        Returns:
            Sum in CSR format
        """
        if A.m != B.m or A.n != B.n:
            raise ValueError("Dimension mismatch")
        
        # Convert to dense (simple but not memory efficient)
        # For production, use proper sparse addition
        A_dense = A.to_dense()
        B_dense = B.to_dense()
        C_dense = Matrix.zeros(A.m, A.n)
        
        for i in range(A.m):
            for j in range(A.n):
                C_dense.data[i][j] = A_dense[i, j] + B_dense[i, j]
        
        coo = SparseMatrixBuilder.from_dense(C_dense)
        return SparseMatrixBuilder.coo_to_csr(coo)


class ConjugateGradient:
    """
    Conjugate Gradient iterative solver.
    
    Solves Ax = b for symmetric positive definite A.
    """
    
    def __init__(self, max_iterations: int = 1000, tolerance: float = 1e-6):
        """
        Initialize CG solver.
        
        Args:
            max_iterations: Maximum iterations
            tolerance: Convergence tolerance
        """
        self.max_iterations = max_iterations
        self.tolerance = tolerance
    
    def solve_csr(self, A: CSRMatrix, b: List[float], x0: Optional[List[float]] = None) -> Tuple[List[float], bool, int]:
        """
        Solve Ax = b using Conjugate Gradient.
        
        Args:
            A: CSR matrix (must be symmetric positive definite)
            b: Right-hand side
            x0: Initial guess (default: zero vector)
            
        Returns:
            (solution, converged, iterations)
        """
        n = A.n
        if A.m != n:
            raise ValueError("Matrix must be square")
        if len(b) != n:
            raise ValueError("Dimension mismatch")
        
        # Initial guess
        x = x0 if x0 is not None else [0.0] * n
        
        # r = b - Ax
        Ax = SparseOperations.matvec_csr(A, x)
        r = [b[i] - Ax[i] for i in range(n)]
        
        # p = r
        p = r.copy()
        
        # rs_old = r^T r
        rs_old = sum(r[i] * r[i] for i in range(n))
        
        for iteration in range(self.max_iterations):
            # Check convergence
            if rs_old ** 0.5 < self.tolerance:
                return x, True, iteration
            
            # Ap = A * p
            Ap = SparseOperations.matvec_csr(A, p)
            
            # alpha = rs_old / (p^T Ap)
            pAp = sum(p[i] * Ap[i] for i in range(n))
            if abs(pAp) < 1e-15:
                return x, False, iteration
            alpha = rs_old / pAp
            
            # x = x + alpha * p
            for i in range(n):
                x[i] += alpha * p[i]
            
            # r = r - alpha * Ap
            for i in range(n):
                r[i] -= alpha * Ap[i]
            
            # rs_new = r^T r
            rs_new = sum(r[i] * r[i] for i in range(n))
            
            # p = r + (rs_new / rs_old) * p
            beta = rs_new / rs_old
            for i in range(n):
                p[i] = r[i] + beta * p[i]
            
            rs_old = rs_new
        
        return x, False, self.max_iterations


class BiCGSTAB:
    """
    BiCGSTAB (Bi-Conjugate Gradient Stabilized) iterative solver.
    
    Solves Ax = b for general non-symmetric matrices.
    """
    
    def __init__(self, max_iterations: int = 1000, tolerance: float = 1e-6):
        """
        Initialize BiCGSTAB solver.
        
        Args:
            max_iterations: Maximum iterations
            tolerance: Convergence tolerance
        """
        self.max_iterations = max_iterations
        self.tolerance = tolerance
    
    def solve_csr(self, A: CSRMatrix, b: List[float], x0: Optional[List[float]] = None) -> Tuple[List[float], bool, int]:
        """
        Solve Ax = b using BiCGSTAB.
        
        Args:
            A: CSR matrix
            b: Right-hand side
            x0: Initial guess (default: zero vector)
            
        Returns:
            (solution, converged, iterations)
        """
        n = A.n
        if A.m != n:
            raise ValueError("Matrix must be square")
        if len(b) != n:
            raise ValueError("Dimension mismatch")
        
        # Initial guess
        x = x0 if x0 is not None else [0.0] * n
        
        # r = b - Ax
        Ax = SparseOperations.matvec_csr(A, x)
        r = [b[i] - Ax[i] for i in range(n)]
        
        # r_hat = r (arbitrary)
        r_hat = r.copy()
        
        # rho_0 = alpha = omega = 1
        rho = 1.0
        alpha = 1.0
        omega = 1.0
        
        # v = p = 0
        v = [0.0] * n
        p = [0.0] * n
        
        for iteration in range(self.max_iterations):
            # Check convergence
            r_norm = sum(r[i] * r[i] for i in range(n)) ** 0.5
            if r_norm < self.tolerance:
                return x, True, iteration
            
            # rho = r_hat^T r
            rho_new = sum(r_hat[i] * r[i] for i in range(n))
            
            if abs(rho_new) < 1e-15:
                return x, False, iteration
            
            # beta = (rho_new / rho) * (alpha / omega)
            beta = (rho_new / rho) * (alpha / omega)
            
            # p = r + beta * (p - omega * v)
            for i in range(n):
                p[i] = r[i] + beta * (p[i] - omega * v[i])
            
            # v = A * p
            v = SparseOperations.matvec_csr(A, p)
            
            # alpha = rho_new / (r_hat^T v)
            r_hat_v = sum(r_hat[i] * v[i] for i in range(n))
            if abs(r_hat_v) < 1e-15:
                return x, False, iteration
            alpha = rho_new / r_hat_v
            
            # s = r - alpha * v
            s = [r[i] - alpha * v[i] for i in range(n)]
            
            # Check if we can stop
            s_norm = sum(s[i] * s[i] for i in range(n)) ** 0.5
            if s_norm < self.tolerance:
                for i in range(n):
                    x[i] += alpha * p[i]
                return x, True, iteration
            
            # t = A * s
            t = SparseOperations.matvec_csr(A, s)
            
            # omega = (t^T s) / (t^T t)
            ts = sum(t[i] * s[i] for i in range(n))
            tt = sum(t[i] * t[i] for i in range(n))
            if abs(tt) < 1e-15:
                return x, False, iteration
            omega = ts / tt
            
            # x = x + alpha * p + omega * s
            for i in range(n):
                x[i] += alpha * p[i] + omega * s[i]
            
            # r = s - omega * t
            for i in range(n):
                r[i] = s[i] - omega * t[i]
            
            rho = rho_new
        
        return x, False, self.max_iterations


class SparseMatrixAnalysis:
    """
    Unified interface for sparse matrix operations.
    """
    
    def __init__(self):
        """Initialize sparse matrix analysis."""
        self.builder = SparseMatrixBuilder()
        self.operations = SparseOperations()
        self.cg = ConjugateGradient()
        self.bicgstab = BiCGSTAB()
    
    def from_dense(self, A: Matrix, tolerance: float = 1e-10) -> COOMatrix:
        """Convert dense to COO format."""
        return self.builder.from_dense(A, tolerance)
    
    def to_csr(self, coo: COOMatrix) -> CSRMatrix:
        """Convert COO to CSR."""
        return self.builder.coo_to_csr(coo)
    
    def to_csc(self, coo: COOMatrix) -> CSCMatrix:
        """Convert COO to CSC."""
        return self.builder.coo_to_csc(coo)
    
    def matvec(self, A: CSRMatrix, x: List[float]) -> List[float]:
        """Matrix-vector multiplication."""
        return self.operations.matvec_csr(A, x)
    
    def transpose(self, A: CSRMatrix) -> CSCMatrix:
        """Transpose CSR matrix."""
        return self.operations.transpose_csr(A)
    
    def solve_cg(self, A: CSRMatrix, b: List[float]) -> Tuple[List[float], bool, int]:
        """Solve using Conjugate Gradient."""
        return self.cg.solve_csr(A, b)
    
    def solve_bicgstab(self, A: CSRMatrix, b: List[float]) -> Tuple[List[float], bool, int]:
        """Solve using BiCGSTAB."""
        return self.bicgstab.solve_csr(A, b)
    
    def sparsity(self, A: CSRMatrix) -> float:
        """
        Compute sparsity ratio.
        
        Returns:
            Fraction of zero elements
        """
        total_elements = A.m * A.n
        if total_elements == 0:
            return 0.0
        return 1.0 - (A.nnz() / total_elements)


# Example usage
if __name__ == "__main__":
    print("Module 184: Sparse Matrix Methods")
    print("=" * 60)
    
    # Create sparse matrix
    A_dense = Matrix.from_list([
        [4.0, 1.0, 0.0],
        [1.0, 3.0, 0.0],
        [0.0, 0.0, 2.0]
    ])
    
    analysis = SparseMatrixAnalysis()
    
    # Convert to sparse
    print("\n1. Sparse Matrix Conversion")
    coo = analysis.from_dense(A_dense)
    print(f"   Dense: 3×3 matrix")
    print(f"   Non-zeros: {coo.nnz()} / 9")
    
    csr = analysis.to_csr(coo)
    print(f"   CSR format: {csr.nnz()} non-zeros")
    print(f"   Sparsity: {analysis.sparsity(csr):.1%}")
    
    # Matrix-vector multiplication
    print("\n2. Matrix-Vector Multiplication")
    x = [1.0, 2.0, 3.0]
    y = analysis.matvec(csr, x)
    print(f"   x = {x}")
    print(f"   y = Ax = {[f'{val:.1f}' for val in y]}")
    
    # Solve system
    print("\n3. Iterative Solver (Conjugate Gradient)")
    b = [1.0, 2.0, 3.0]
    x_sol, converged, iters = analysis.solve_cg(csr, b)
    print(f"   Solving Ax = b")
    print(f"   b = {b}")
    print(f"   Solution: {[f'{val:.6f}' for val in x_sol]}")
    print(f"   Converged: {converged} in {iters} iterations")
    
    print("\n" + "=" * 60)
    print("Module 184 implementation complete!")
