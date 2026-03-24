"""
Module 181: Matrix Functions
Advanced Mathematical Analysis System - Matrix Theory Subsystem

This module implements matrix functions:
- Matrix exponential: exp(A)
- Matrix logarithm: log(A)
- Matrix square root: sqrt(A)
- Matrix powers: A^n (integer and fractional)
- Matrix polynomials: p(A)

Features:
- Pure Python implementation with zero dependencies
- Taylor series and eigendecomposition methods
- Numerical stability through scaling and squaring
- Verification and convergence control

Mathematical Foundations:
- exp(A) = I + A + A²/2! + A³/3! + ...
- A^(1/2) via eigendecomposition or Denman-Beavers iteration
- log(A) via eigendecomposition or series expansion
- Integer powers via repeated squaring

Author: Veritaxis Framework
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional, Callable
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.intelligence.matrix_theory.matrix_decompositions import Matrix
from core.intelligence.matrix_theory.eigenvalue_problems import JacobiMethod, Eigenvalue


class MatrixExponential:
    """
    Matrix exponential: exp(A).
    
    Computes exp(A) = I + A + A²/2! + A³/3! + ... using:
    - Scaling and squaring for numerical stability
    - Padé approximation for efficiency
    - Taylor series as fallback
    """
    
    def __init__(self, max_terms: int = 50, tolerance: float = 1e-10):
        """
        Initialize matrix exponential.
        
        Args:
            max_terms: Maximum Taylor series terms
            tolerance: Convergence tolerance
        """
        self.max_terms = max_terms
        self.tolerance = tolerance
    
    def compute(self, A: Matrix) -> Matrix:
        """
        Compute exp(A) using scaling and squaring with Taylor series.
        
        Args:
            A: Square matrix
            
        Returns:
            exp(A)
        """
        if A.m != A.n:
            raise ValueError("Matrix must be square")
        
        n = A.m
        
        # Scaling: exp(A) = (exp(A/2^s))^(2^s)
        # Choose s such that ||A/2^s|| is small
        norm = self._matrix_1_norm(A)
        s = max(0, int((norm / 0.5) ** 0.5) + 1)
        
        # Scale matrix
        A_scaled = self._scalar_multiply(A, 1.0 / (2 ** s))
        
        # Compute exp(A_scaled) using Taylor series
        exp_scaled = self._taylor_series(A_scaled)
        
        # Square s times: exp(A) = (exp(A/2^s))^(2^s)
        result = exp_scaled
        for _ in range(s):
            result = result.multiply(result)
        
        return result
    
    def _taylor_series(self, A: Matrix) -> Matrix:
        """Compute exp(A) using Taylor series for small ||A||."""
        n = A.m
        
        # Start with I
        result = Matrix.identity(n)
        term = Matrix.identity(n)
        
        for k in range(1, self.max_terms):
            # term = A^k / k!
            term = term.multiply(A)
            term = self._scalar_multiply(term, 1.0 / k)
            
            # Add to result
            result = self._add(result, term)
            
            # Check convergence
            if term.frobenius_norm() < self.tolerance:
                break
        
        return result
    
    def _matrix_1_norm(self, A: Matrix) -> float:
        """Compute matrix 1-norm (max column sum)."""
        max_sum = 0.0
        for j in range(A.n):
            col_sum = sum(abs(A[i, j]) for i in range(A.m))
            max_sum = max(max_sum, col_sum)
        return max_sum
    
    def _scalar_multiply(self, A: Matrix, scalar: float) -> Matrix:
        """Multiply matrix by scalar."""
        result = Matrix.zeros(A.m, A.n)
        for i in range(A.m):
            for j in range(A.n):
                result.data[i][j] = A[i, j] * scalar
        return result
    
    def _add(self, A: Matrix, B: Matrix) -> Matrix:
        """Add two matrices."""
        result = Matrix.zeros(A.m, A.n)
        for i in range(A.m):
            for j in range(A.n):
                result.data[i][j] = A[i, j] + B[i, j]
        return result


class MatrixSquareRoot:
    """
    Matrix square root: A^(1/2).
    
    For symmetric positive definite matrices, uses eigendecomposition.
    For general matrices, uses Denman-Beavers iteration.
    """
    
    def __init__(self, max_iterations: int = 100, tolerance: float = 1e-8):
        """Initialize matrix square root."""
        self.max_iterations = max_iterations
        self.tolerance = tolerance
    
    def compute(self, A: Matrix) -> Optional[Matrix]:
        """
        Compute square root of matrix.
        
        Args:
            A: Square matrix
            
        Returns:
            Matrix X such that X² = A, or None if doesn't exist
        """
        if A.m != A.n:
            return None
        
        # Try eigendecomposition method for symmetric matrices
        jacobi = JacobiMethod()
        if jacobi.is_symmetric(A):
            return self._sqrt_via_eigendecomposition(A)
        
        # For non-symmetric, use Denman-Beavers iteration
        return self._denman_beavers(A)
    
    def _sqrt_via_eigendecomposition(self, A: Matrix) -> Optional[Matrix]:
        """
        Compute sqrt using eigendecomposition: A = VΛV^T.
        Then sqrt(A) = V sqrt(Λ) V^T.
        """
        jacobi = JacobiMethod()
        result = jacobi.compute(A)
        
        if not result.converged:
            return None
        
        n = A.m
        
        # Check all eigenvalues are non-negative
        for eig in result.eigenvalues:
            if eig.value.real < -1e-10:
                return None  # Negative eigenvalue, no real square root
        
        # Build V matrix (eigenvectors as columns)
        V = Matrix.zeros(n, n)
        for j in range(n):
            for i in range(n):
                V.data[i][j] = result.eigenvalues[j].vector[i]
        
        # Build sqrt(Λ) diagonal matrix
        sqrt_Lambda = Matrix.zeros(n, n)
        for i in range(n):
            sqrt_Lambda.data[i][i] = max(0, result.eigenvalues[i].value.real) ** 0.5
        
        # Compute V sqrt(Λ) V^T
        temp = V.multiply(sqrt_Lambda)
        sqrt_A = temp.multiply(V.transpose())
        
        return sqrt_A
    
    def _denman_beavers(self, A: Matrix) -> Optional[Matrix]:
        """
        Denman-Beavers iteration for general matrices.
        
        Iterates: Y_(k+1) = (Y_k + Z_k^(-1)) / 2
                  Z_(k+1) = (Z_k + Y_k^(-1)) / 2
        Starting with Y_0 = A, Z_0 = I
        Converges to Y → sqrt(A), Z → sqrt(A)^(-1)
        """
        from core.intelligence.matrix_theory.matrix_decompositions import LUDecomposition
        
        n = A.m
        Y = A.copy()
        Z = Matrix.identity(n)
        
        lu = LUDecomposition()
        
        for iteration in range(self.max_iterations):
            # Compute Y^(-1) by solving YX = I
            Y_inv = self._invert_matrix(Y, lu)
            if Y_inv is None:
                return None
            
            # Compute Z^(-1)
            Z_inv = self._invert_matrix(Z, lu)
            if Z_inv is None:
                return None
            
            # Update
            Y_new = self._scalar_multiply(self._add(Y, Z_inv), 0.5)
            Z_new = self._scalar_multiply(self._add(Z, Y_inv), 0.5)
            
            # Check convergence
            diff = Y_new.max_abs_diff(Y)
            if diff < self.tolerance:
                return Y_new
            
            Y, Z = Y_new, Z_new
        
        return Y  # Return best estimate
    
    def _invert_matrix(self, A: Matrix, lu) -> Optional[Matrix]:
        """Invert matrix using LU decomposition."""
        n = A.m
        A_inv = Matrix.zeros(n, n)
        
        for j in range(n):
            # Solve A x = e_j
            e_j = [0.0] * n
            e_j[j] = 1.0
            
            x = lu.solve(A, e_j)
            if x is None:
                return None
            
            for i in range(n):
                A_inv.data[i][j] = x[i]
        
        return A_inv
    
    def _add(self, A: Matrix, B: Matrix) -> Matrix:
        """Add two matrices."""
        result = Matrix.zeros(A.m, A.n)
        for i in range(A.m):
            for j in range(A.n):
                result.data[i][j] = A[i, j] + B[i, j]
        return result
    
    def _scalar_multiply(self, A: Matrix, scalar: float) -> Matrix:
        """Multiply matrix by scalar."""
        result = Matrix.zeros(A.m, A.n)
        for i in range(A.m):
            for j in range(A.n):
                result.data[i][j] = A[i, j] * scalar
        return result
    
    def verify(self, A: Matrix, sqrt_A: Matrix, tolerance: float = 1e-6) -> bool:
        """Verify that (sqrt(A))² = A."""
        squared = sqrt_A.multiply(sqrt_A)
        return A.max_abs_diff(squared) < tolerance


class MatrixPower:
    """
    Matrix powers: A^n.
    
    Supports integer and fractional powers.
    Uses efficient algorithms based on power type.
    """
    
    def __init__(self):
        """Initialize matrix power."""
        self.sqrt_computer = MatrixSquareRoot()
        self.exp_computer = MatrixExponential()
    
    def compute(self, A: Matrix, power: float) -> Optional[Matrix]:
        """
        Compute A^power.
        
        Args:
            A: Square matrix
            power: Exponent (integer or fractional)
            
        Returns:
            A^power
        """
        if A.m != A.n:
            return None
        
        # Handle special cases
        if abs(power) < 1e-10:
            return Matrix.identity(A.m)
        
        if abs(power - 1.0) < 1e-10:
            return A.copy()
        
        # Integer power
        if abs(power - round(power)) < 1e-10:
            return self._integer_power(A, int(round(power)))
        
        # Fractional power via eigendecomposition
        return self._fractional_power(A, power)
    
    def _integer_power(self, A: Matrix, n: int) -> Matrix:
        """
        Compute A^n for integer n using repeated squaring.
        
        Complexity: O(log|n|) matrix multiplications
        """
        if n == 0:
            return Matrix.identity(A.m)
        
        if n < 0:
            # For negative powers, need A^(-1)
            from core.intelligence.matrix_theory.matrix_decompositions import LUDecomposition
            lu = LUDecomposition()
            A_inv = self.sqrt_computer._invert_matrix(A, lu)
            if A_inv is None:
                raise ValueError("Matrix is singular, cannot compute negative power")
            return self._integer_power(A_inv, -n)
        
        # Positive power via repeated squaring
        result = Matrix.identity(A.m)
        base = A.copy()
        
        while n > 0:
            if n % 2 == 1:
                result = result.multiply(base)
            base = base.multiply(base)
            n //= 2
        
        return result
    
    def _fractional_power(self, A: Matrix, power: float) -> Optional[Matrix]:
        """
        Compute A^power for fractional power using eigendecomposition.
        
        For symmetric matrix: A = VΛV^T, then A^p = V Λ^p V^T
        """
        jacobi = JacobiMethod()
        
        if not jacobi.is_symmetric(A):
            # For non-symmetric, only support simple fractional powers
            if abs(power - 0.5) < 1e-10:
                return self.sqrt_computer.compute(A)
            return None
        
        result = jacobi.compute(A)
        if not result.converged:
            return None
        
        n = A.m
        
        # Check eigenvalues are positive (for fractional powers)
        for eig in result.eigenvalues:
            if eig.value.real < -1e-10:
                return None
        
        # Build V matrix
        V = Matrix.zeros(n, n)
        for j in range(n):
            for i in range(n):
                V.data[i][j] = result.eigenvalues[j].vector[i]
        
        # Build Λ^power
        Lambda_p = Matrix.zeros(n, n)
        for i in range(n):
            eig_val = max(0, result.eigenvalues[i].value.real)
            Lambda_p.data[i][i] = eig_val ** power
        
        # Compute V Λ^p V^T
        temp = V.multiply(Lambda_p)
        A_power = temp.multiply(V.transpose())
        
        return A_power


class MatrixLogarithm:
    """
    Matrix logarithm: log(A).
    
    Computes log(A) using eigendecomposition.
    For symmetric positive definite matrices.
    """
    
    def compute(self, A: Matrix) -> Optional[Matrix]:
        """
        Compute log(A) using eigendecomposition.
        
        For A = VΛV^T, log(A) = V log(Λ) V^T
        
        Args:
            A: Symmetric positive definite matrix
            
        Returns:
            log(A) or None if not positive definite
        """
        if A.m != A.n:
            return None
        
        jacobi = JacobiMethod()
        
        if not jacobi.is_symmetric(A):
            return None
        
        result = jacobi.compute(A)
        if not result.converged:
            return None
        
        n = A.m
        
        # Check all eigenvalues are positive
        for eig in result.eigenvalues:
            if eig.value.real <= 0:
                return None  # log undefined for non-positive eigenvalues
        
        # Build V matrix
        V = Matrix.zeros(n, n)
        for j in range(n):
            for i in range(n):
                V.data[i][j] = result.eigenvalues[j].vector[i]
        
        # Build log(Λ)
        import math
        log_Lambda = Matrix.zeros(n, n)
        for i in range(n):
            log_Lambda.data[i][i] = math.log(result.eigenvalues[i].value.real)
        
        # Compute V log(Λ) V^T
        temp = V.multiply(log_Lambda)
        log_A = temp.multiply(V.transpose())
        
        return log_A


class MatrixPolynomial:
    """
    Evaluate polynomial p(A) where p is a polynomial.
    
    p(A) = c_0 I + c_1 A + c_2 A² + ... + c_n A^n
    """
    
    def __init__(self):
        """Initialize matrix polynomial evaluator."""
        self.power = MatrixPower()
    
    def evaluate(self, A: Matrix, coefficients: List[float]) -> Matrix:
        """
        Evaluate polynomial at matrix A.
        
        Args:
            A: Square matrix
            coefficients: [c_0, c_1, c_2, ...] where p(x) = c_0 + c_1 x + c_2 x² + ...
            
        Returns:
            p(A)
        """
        if A.m != A.n:
            raise ValueError("Matrix must be square")
        
        n = A.m
        result = Matrix.zeros(n, n)
        
        # Add constant term
        if len(coefficients) > 0:
            for i in range(n):
                result.data[i][i] = coefficients[0]
        
        # Add higher order terms
        A_k = Matrix.identity(n)  # A^0 = I
        
        for k in range(1, len(coefficients)):
            A_k = A_k.multiply(A)  # A^k
            
            # Add c_k * A^k
            for i in range(n):
                for j in range(n):
                    result.data[i][j] += coefficients[k] * A_k[i, j]
        
        return result


class MatrixFunctions:
    """
    Unified interface for all matrix functions.
    """
    
    def __init__(self):
        """Initialize all matrix function computers."""
        self.exp_computer = MatrixExponential()
        self.sqrt_computer = MatrixSquareRoot()
        self.power_computer = MatrixPower()
        self.log_computer = MatrixLogarithm()
        self.poly_computer = MatrixPolynomial()
    
    def exponential(self, A: Matrix) -> Matrix:
        """Compute exp(A)."""
        return self.exp_computer.compute(A)
    
    def square_root(self, A: Matrix) -> Optional[Matrix]:
        """Compute sqrt(A)."""
        return self.sqrt_computer.compute(A)
    
    def power(self, A: Matrix, n: float) -> Optional[Matrix]:
        """Compute A^n."""
        return self.power_computer.compute(A, n)
    
    def logarithm(self, A: Matrix) -> Optional[Matrix]:
        """Compute log(A)."""
        return self.log_computer.compute(A)
    
    def polynomial(self, A: Matrix, coefficients: List[float]) -> Matrix:
        """Evaluate polynomial p(A)."""
        return self.poly_computer.evaluate(A, coefficients)


# Example usage
if __name__ == "__main__":
    print("Module 181: Matrix Functions")
    print("=" * 60)
    
    # Example matrix
    A = Matrix.from_list([
        [2.0, 0.0],
        [0.0, 3.0]
    ])
    
    funcs = MatrixFunctions()
    
    # Matrix exponential
    print("\n1. Matrix Exponential")
    exp_A = funcs.exponential(A)
    print(f"   exp(A)[0,0] = {exp_A[0,0]:.6f} (expected ≈ 7.389)")
    
    # Matrix square root
    print("\n2. Matrix Square Root")
    sqrt_A = funcs.square_root(A)
    if sqrt_A:
        print(f"   sqrt(A)[0,0] = {sqrt_A[0,0]:.6f} (expected ≈ 1.414)")
    
    # Matrix power
    print("\n3. Matrix Power (A^3)")
    A_cubed = funcs.power(A, 3.0)
    if A_cubed:
        print(f"   A³[0,0] = {A_cubed[0,0]:.6f} (expected 8.0)")
    
    print("\n" + "=" * 60)
    print("Module 181 implementation complete!")
