"""
Module 180: Eigenvalue Problems
Advanced Mathematical Analysis System - Matrix Theory Subsystem

This module implements eigenvalue and eigenvector computation methods:
- Power Method (largest eigenvalue)
- Inverse Power Method (smallest eigenvalue)
- QR Algorithm (all eigenvalues)
- Jacobi Method (symmetric matrices)
- Characteristic polynomial

Features:
- Pure Python implementation with zero dependencies
- Multiple algorithms for different matrix types
- Eigenvector computation and verification
- Convergence control and iteration limits

Mathematical Foundations:
- Eigenvalue equation: Av = λv
- Power method: v^(k+1) = Av^(k) / ||Av^(k)||
- QR iteration: A_k = Q_k R_k, A_(k+1) = R_k Q_k
- Jacobi rotation: Eliminate off-diagonal elements

Author: Veritaxis Framework
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional, Callable
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.intelligence.matrix_theory.matrix_decompositions import Matrix, QRDecomposition


@dataclass
class Eigenvalue:
    """Single eigenvalue with optional eigenvector."""
    value: complex  # Eigenvalue (can be complex)
    vector: Optional[List[float]] = None  # Eigenvector (real)
    

@dataclass
class EigenResult:
    """Result of eigenvalue computation."""
    eigenvalues: List[Eigenvalue]
    converged: bool
    iterations: int


class PowerMethod:
    """
    Power Method for finding largest eigenvalue.
    
    Iteratively computes the dominant eigenvalue (largest magnitude)
    and corresponding eigenvector.
    
    Converges to the eigenvalue with largest absolute value.
    """
    
    def __init__(self, max_iterations: int = 1000, tolerance: float = 1e-8):
        """
        Initialize power method.
        
        Args:
            max_iterations: Maximum iterations
            tolerance: Convergence tolerance
        """
        self.max_iterations = max_iterations
        self.tolerance = tolerance
    
    def compute(self, A: Matrix, initial_vector: Optional[List[float]] = None) -> Eigenvalue:
        """
        Compute dominant eigenvalue and eigenvector.
        
        Args:
            A: Square matrix
            initial_vector: Starting vector (default: [1, 1, ..., 1])
            
        Returns:
            Eigenvalue with eigenvector
        """
        if A.m != A.n:
            raise ValueError("Matrix must be square")
        
        n = A.m
        
        # Initialize vector
        if initial_vector is None:
            v = [1.0] * n
        else:
            v = initial_vector.copy()
        
        # Normalize
        norm = sum(x**2 for x in v) ** 0.5
        v = [x / norm for x in v]
        
        lambda_old = 0.0
        
        for iteration in range(self.max_iterations):
            # Multiply: w = Av
            w = [0.0] * n
            for i in range(n):
                for j in range(n):
                    w[i] += A[i, j] * v[j]
            
            # Compute eigenvalue estimate (Rayleigh quotient)
            lambda_new = sum(v[i] * w[i] for i in range(n))
            
            # Normalize
            norm = sum(x**2 for x in w) ** 0.5
            v = [x / norm for x in w]
            
            # Check convergence
            if abs(lambda_new - lambda_old) < self.tolerance:
                return Eigenvalue(value=complex(lambda_new, 0), vector=v)
            
            lambda_old = lambda_new
        
        # Return best estimate even if not converged
        return Eigenvalue(value=complex(lambda_old, 0), vector=v)
    
    def verify(self, A: Matrix, result: Eigenvalue, tolerance: float = 1e-4) -> bool:
        """
        Verify that Av = λv.
        
        Args:
            A: Original matrix
            result: Eigenvalue result
            tolerance: Verification tolerance
            
        Returns:
            True if eigenvalue equation satisfied
        """
        if result.vector is None:
            return False
        
        n = A.m
        v = result.vector
        lam = result.value.real
        
        # Compute Av
        Av = [0.0] * n
        for i in range(n):
            for j in range(n):
                Av[i] += A[i, j] * v[j]
        
        # Compute λv
        lam_v = [lam * v[i] for i in range(n)]
        
        # Check ||Av - λv||
        diff = sum((Av[i] - lam_v[i])**2 for i in range(n)) ** 0.5
        
        return diff < tolerance


class InversePowerMethod:
    """
    Inverse Power Method for smallest eigenvalue.
    
    Applies power method to A^(-1) to find smallest eigenvalue.
    """
    
    def __init__(self, max_iterations: int = 1000, tolerance: float = 1e-8):
        """Initialize inverse power method."""
        self.max_iterations = max_iterations
        self.tolerance = tolerance
    
    def compute(self, A: Matrix, initial_vector: Optional[List[float]] = None) -> Eigenvalue:
        """
        Compute smallest eigenvalue and eigenvector.
        
        Uses LU decomposition to solve linear systems instead of
        explicitly computing inverse.
        
        Args:
            A: Square matrix
            initial_vector: Starting vector
            
        Returns:
            Smallest eigenvalue with eigenvector
        """
        from core.intelligence.matrix_theory.matrix_decompositions import LUDecomposition
        
        if A.m != A.n:
            raise ValueError("Matrix must be square")
        
        n = A.m
        
        # Initialize vector
        if initial_vector is None:
            v = [1.0] * n
        else:
            v = initial_vector.copy()
        
        # Normalize
        norm = sum(x**2 for x in v) ** 0.5
        v = [x / norm for x in v]
        
        lu = LUDecomposition()
        lambda_old = 0.0
        
        for iteration in range(self.max_iterations):
            # Solve Aw = v (equivalent to w = A^(-1)v)
            w = lu.solve(A, v)
            if w is None:
                raise ValueError("Matrix is singular")
            
            # Compute eigenvalue estimate
            lambda_inv = sum(v[i] * w[i] for i in range(n))
            lambda_new = 1.0 / lambda_inv if abs(lambda_inv) > 1e-10 else 0.0
            
            # Normalize
            norm = sum(x**2 for x in w) ** 0.5
            v = [x / norm for x in w]
            
            # Check convergence
            if abs(lambda_new - lambda_old) < self.tolerance:
                return Eigenvalue(value=complex(lambda_new, 0), vector=v)
            
            lambda_old = lambda_new
        
        return Eigenvalue(value=complex(lambda_old, 0), vector=v)


class QRAlgorithm:
    """
    QR Algorithm for computing all eigenvalues.
    
    Iteratively applies QR decomposition:
    A_k = Q_k R_k
    A_(k+1) = R_k Q_k
    
    Converges to upper triangular form with eigenvalues on diagonal.
    """
    
    def __init__(self, max_iterations: int = 1000, tolerance: float = 1e-8):
        """Initialize QR algorithm."""
        self.max_iterations = max_iterations
        self.tolerance = tolerance
    
    def compute(self, A: Matrix) -> EigenResult:
        """
        Compute all eigenvalues using QR iteration.
        
        Args:
            A: Square matrix
            
        Returns:
            EigenResult with all eigenvalues
        """
        if A.m != A.n:
            raise ValueError("Matrix must be square")
        
        n = A.m
        A_k = A.copy()
        qr = QRDecomposition()
        
        for iteration in range(self.max_iterations):
            # QR decomposition
            result = qr.decompose(A_k)
            if not result.success:
                break
            
            # Form A_(k+1) = R_k Q_k
            A_next = result.R.multiply(result.Q)
            
            # Check convergence (off-diagonal elements → 0)
            max_off_diag = 0.0
            for i in range(n):
                for j in range(n):
                    if i != j:
                        max_off_diag = max(max_off_diag, abs(A_next[i, j]))
            
            if max_off_diag < self.tolerance:
                # Extract eigenvalues from diagonal
                eigenvalues = []
                for i in range(n):
                    eigenvalues.append(Eigenvalue(value=complex(A_next[i, i], 0)))
                
                return EigenResult(
                    eigenvalues=eigenvalues,
                    converged=True,
                    iterations=iteration + 1
                )
            
            A_k = A_next
        
        # Extract eigenvalues even if not fully converged
        eigenvalues = []
        for i in range(n):
            eigenvalues.append(Eigenvalue(value=complex(A_k[i, i], 0)))
        
        return EigenResult(
            eigenvalues=eigenvalues,
            converged=False,
            iterations=self.max_iterations
        )


class JacobiMethod:
    """
    Jacobi Method for symmetric matrices.
    
    Uses Givens rotations to iteratively zero out off-diagonal elements.
    Converges to diagonal form with eigenvalues on diagonal.
    
    Only works for symmetric matrices but provides eigenvectors.
    """
    
    def __init__(self, max_iterations: int = 1000, tolerance: float = 1e-8):
        """Initialize Jacobi method."""
        self.max_iterations = max_iterations
        self.tolerance = tolerance
    
    def is_symmetric(self, A: Matrix) -> bool:
        """Check if matrix is symmetric."""
        if A.m != A.n:
            return False
        
        n = A.m
        for i in range(n):
            for j in range(i + 1, n):
                if abs(A[i, j] - A[j, i]) > 1e-10:
                    return False
        
        return True
    
    def compute(self, A: Matrix) -> EigenResult:
        """
        Compute eigenvalues and eigenvectors for symmetric matrix.
        
        Args:
            A: Symmetric square matrix
            
        Returns:
            EigenResult with eigenvalues and eigenvectors
        """
        if not self.is_symmetric(A):
            raise ValueError("Jacobi method requires symmetric matrix")
        
        n = A.m
        
        # Initialize D = A and V = I
        D = A.copy()
        V = Matrix.identity(n)
        
        for iteration in range(self.max_iterations):
            # Find largest off-diagonal element
            max_val = 0.0
            p, q = 0, 1
            
            for i in range(n):
                for j in range(i + 1, n):
                    if abs(D[i, j]) > max_val:
                        max_val = abs(D[i, j])
                        p, q = i, j
            
            # Check convergence
            if max_val < self.tolerance:
                # Extract eigenvalues and eigenvectors
                eigenvalues = []
                for i in range(n):
                    eigvec = [V[j, i] for j in range(n)]
                    eigenvalues.append(Eigenvalue(
                        value=complex(D[i, i], 0),
                        vector=eigvec
                    ))
                
                return EigenResult(
                    eigenvalues=eigenvalues,
                    converged=True,
                    iterations=iteration + 1
                )
            
            # Compute rotation angle using stable formula
            if abs(D[p, p] - D[q, q]) < 1e-10:
                # Nearly equal diagonal elements
                c = s = 0.7071067811865476  # 1/sqrt(2)
            else:
                # Standard Jacobi rotation
                tau = (D[q, q] - D[p, p]) / (2.0 * D[p, q])
                if tau >= 0:
                    t = 1.0 / (tau + (1.0 + tau * tau) ** 0.5)
                else:
                    t = -1.0 / (-tau + (1.0 + tau * tau) ** 0.5)
                c = 1.0 / (1.0 + t * t) ** 0.5
                s = t * c
            
            # Apply Givens rotation to D
            D_new = D.copy()
            
            # Update rows/columns p and q
            for k in range(n):
                if k != p and k != q:
                    D_new[p, k] = c * D[p, k] - s * D[q, k]
                    D_new[k, p] = D_new[p, k]
                    D_new[q, k] = s * D[p, k] + c * D[q, k]
                    D_new[k, q] = D_new[q, k]
            
            # Update diagonal
            D_new[p, p] = c*c*D[p, p] + s*s*D[q, q] - 2*s*c*D[p, q]
            D_new[q, q] = s*s*D[p, p] + c*c*D[q, q] + 2*s*c*D[p, q]
            D_new[p, q] = 0.0
            D_new[q, p] = 0.0
            
            D = D_new
            
            # Update eigenvectors
            V_new = V.copy()
            for k in range(n):
                V_new[k, p] = c * V[k, p] - s * V[k, q]
                V_new[k, q] = s * V[k, p] + c * V[k, q]
            V = V_new
        
        # Extract results even if not converged
        eigenvalues = []
        for i in range(n):
            eigvec = [V[j, i] for j in range(n)]
            eigenvalues.append(Eigenvalue(
                value=complex(D[i, i], 0),
                vector=eigvec
            ))
        
        return EigenResult(
            eigenvalues=eigenvalues,
            converged=False,
            iterations=self.max_iterations
        )


class CharacteristicPolynomial:
    """
    Compute characteristic polynomial det(A - λI) = 0.
    
    Uses Faddeev-LeVerrier algorithm for small matrices.
    """
    
    def compute_coefficients(self, A: Matrix) -> List[float]:
        """
        Compute coefficients of characteristic polynomial.
        
        For n×n matrix, returns [c_n, c_(n-1), ..., c_1, c_0] where
        det(A - λI) = c_n λ^n + c_(n-1) λ^(n-1) + ... + c_1 λ + c_0
        
        Args:
            A: Square matrix
            
        Returns:
            Polynomial coefficients (highest degree first)
        """
        if A.m != A.n:
            raise ValueError("Matrix must be square")
        
        n = A.m
        
        # For small matrices, use direct computation
        if n == 1:
            return [1.0, -A[0, 0]]
        
        elif n == 2:
            # det(A - λI) = λ² - tr(A)λ + det(A)
            trace = A[0, 0] + A[1, 1]
            det = A[0, 0] * A[1, 1] - A[0, 1] * A[1, 0]
            return [1.0, -trace, det]
        
        elif n == 3:
            # Use cofactor expansion
            trace = A[0, 0] + A[1, 1] + A[2, 2]
            
            # Sum of principal 2×2 minors
            minor_sum = (A[0, 0]*A[1, 1] - A[0, 1]*A[1, 0] +
                        A[0, 0]*A[2, 2] - A[0, 2]*A[2, 0] +
                        A[1, 1]*A[2, 2] - A[1, 2]*A[2, 1])
            
            # Determinant (3×3)
            det = (A[0, 0]*(A[1, 1]*A[2, 2] - A[1, 2]*A[2, 1]) -
                   A[0, 1]*(A[1, 0]*A[2, 2] - A[1, 2]*A[2, 0]) +
                   A[0, 2]*(A[1, 0]*A[2, 1] - A[1, 1]*A[2, 0]))
            
            return [1.0, -trace, minor_sum, -det]
        
        else:
            # For larger matrices, use Faddeev-LeVerrier
            # (computationally expensive for large n)
            coeffs = [1.0]
            M = Matrix.identity(n)
            
            for k in range(1, n + 1):
                M = A.multiply(M)
                
                # Compute trace
                trace = sum(M[i, i] for i in range(n))
                c_k = -trace / k
                coeffs.append(c_k)
                
                # Add c_k * I to M
                for i in range(n):
                    M.data[i][i] += c_k
            
            return coeffs


class EigenvalueSolver:
    """
    Unified interface for eigenvalue computations.
    
    Automatically selects appropriate method based on matrix properties.
    """
    
    def __init__(self):
        """Initialize all eigenvalue methods."""
        self.power = PowerMethod()
        self.inverse_power = InversePowerMethod()
        self.qr = QRAlgorithm()
        self.jacobi = JacobiMethod()
        self.char_poly = CharacteristicPolynomial()
    
    def largest_eigenvalue(self, A: Matrix) -> Eigenvalue:
        """Compute largest eigenvalue using power method."""
        return self.power.compute(A)
    
    def smallest_eigenvalue(self, A: Matrix) -> Eigenvalue:
        """Compute smallest eigenvalue using inverse power method."""
        return self.inverse_power.compute(A)
    
    def all_eigenvalues(self, A: Matrix, method: str = 'auto') -> EigenResult:
        """
        Compute all eigenvalues.
        
        Args:
            A: Square matrix
            method: 'qr', 'jacobi', or 'auto'
            
        Returns:
            EigenResult with all eigenvalues
        """
        if method == 'auto':
            # Use Jacobi for symmetric, QR otherwise
            if self.jacobi.is_symmetric(A):
                method = 'jacobi'
            else:
                method = 'qr'
        
        if method == 'jacobi':
            return self.jacobi.compute(A)
        elif method == 'qr':
            return self.qr.compute(A)
        else:
            raise ValueError(f"Unknown method: {method}")


# Example usage
if __name__ == "__main__":
    print("Module 180: Eigenvalue Problems")
    print("=" * 60)
    
    # Example matrix
    A = Matrix.from_list([
        [4.0, 1.0],
        [1.0, 3.0]
    ])
    
    solver = EigenvalueSolver()
    
    # Largest eigenvalue
    print("\n1. Largest Eigenvalue (Power Method)")
    largest = solver.largest_eigenvalue(A)
    print(f"   λ_max = {largest.value.real:.6f}")
    
    # All eigenvalues
    print("\n2. All Eigenvalues (Jacobi Method)")
    result = solver.all_eigenvalues(A, method='jacobi')
    print(f"   Converged: {result.converged}")
    print(f"   Iterations: {result.iterations}")
    for i, eig in enumerate(result.eigenvalues):
        print(f"   λ_{i+1} = {eig.value.real:.6f}")
    
    print("\n" + "=" * 60)
    print("Module 180 implementation complete!")
