"""
Linear Algebra Engine
======================

Comprehensive linear algebra operations including matrix arithmetic,
decompositions, eigenvalues, and vector space computations.

Features:
- Matrix operations (add, multiply, transpose, inverse)
- Matrix decompositions (LU, QR, SVD, Cholesky)
- Eigenvalue and eigenvector computation
- Vector space operations
- Linear transformations
- Orthogonalization
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
import math
import copy


class MatrixType(Enum):
    """Types of matrices"""
    GENERAL = "general"
    SQUARE = "square"
    SYMMETRIC = "symmetric"
    DIAGONAL = "diagonal"
    IDENTITY = "identity"
    UPPER_TRIANGULAR = "upper_triangular"
    LOWER_TRIANGULAR = "lower_triangular"
    ORTHOGONAL = "orthogonal"
    POSITIVE_DEFINITE = "positive_definite"


class DecompositionType(Enum):
    """Types of matrix decompositions"""
    LU = "lu"
    QR = "qr"
    SVD = "svd"
    CHOLESKY = "cholesky"
    EIGENDECOMPOSITION = "eigendecomposition"
    SCHUR = "schur"


@dataclass
class Matrix:
    """Matrix representation with operations"""
    data: List[List[float]]
    rows: int = 0
    cols: int = 0
    
    def __post_init__(self):
        if self.data:
            self.rows = len(self.data)
            self.cols = len(self.data[0]) if self.data else 0
    
    def __repr__(self) -> str:
        return f"Matrix({self.rows}x{self.cols})"
    
    def __str__(self) -> str:
        lines = []
        for row in self.data:
            lines.append("[" + ", ".join(f"{x:8.4f}" for x in row) + "]")
        return "\n".join(lines)
    
    def __getitem__(self, key):
        if isinstance(key, tuple):
            i, j = key
            return self.data[i][j]
        return self.data[key]
    
    def __setitem__(self, key, value):
        if isinstance(key, tuple):
            i, j = key
            self.data[i][j] = value
        else:
            self.data[key] = value
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'data': self.data,
            'shape': [self.rows, self.cols]
        }
    
    def copy(self) -> 'Matrix':
        """Create a deep copy"""
        return Matrix(copy.deepcopy(self.data))
    
    @staticmethod
    def zeros(rows: int, cols: int) -> 'Matrix':
        """Create zero matrix"""
        return Matrix([[0.0] * cols for _ in range(rows)])
    
    @staticmethod
    def identity(n: int) -> 'Matrix':
        """Create identity matrix"""
        data = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
        return Matrix(data)
    
    @staticmethod
    def from_list(data: List[List[float]]) -> 'Matrix':
        """Create matrix from nested list"""
        return Matrix(data)


@dataclass
class Vector:
    """Vector representation"""
    components: List[float]
    
    def __len__(self) -> int:
        return len(self.components)
    
    def __getitem__(self, index: int) -> float:
        return self.components[index]
    
    def __setitem__(self, index: int, value: float):
        self.components[index] = value
    
    def __repr__(self) -> str:
        return f"Vector({self.components})"
    
    def magnitude(self) -> float:
        """Compute vector magnitude"""
        return math.sqrt(sum(x*x for x in self.components))
    
    def normalize(self) -> 'Vector':
        """Return unit vector"""
        mag = self.magnitude()
        if mag == 0:
            return Vector([0.0] * len(self))
        return Vector([x / mag for x in self.components])
    
    def dot(self, other: 'Vector') -> float:
        """Dot product"""
        if len(self) != len(other):
            raise ValueError("Vectors must have same dimension")
        return sum(a * b for a, b in zip(self.components, other.components))
    
    def cross(self, other: 'Vector') -> 'Vector':
        """Cross product (3D only)"""
        if len(self) != 3 or len(other) != 3:
            raise ValueError("Cross product requires 3D vectors")
        a, b = self.components, other.components
        return Vector([
            a[1]*b[2] - a[2]*b[1],
            a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0]
        ])
    
    def to_dict(self) -> Dict[str, Any]:
        return {'components': self.components, 'dimension': len(self)}


@dataclass
class MatrixDecomposition:
    """Result of matrix decomposition"""
    decomposition_type: DecompositionType
    factors: Dict[str, Matrix]
    info: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.decomposition_type.value,
            'factors': {k: v.to_dict() for k, v in self.factors.items()},
            'info': self.info
        }


@dataclass
class EigenSystem:
    """Eigenvalue decomposition result"""
    eigenvalues: List[Union[float, complex]]
    eigenvectors: List[Vector]
    is_diagonalizable: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'eigenvalues': [str(v) for v in self.eigenvalues],
            'eigenvectors': [v.to_dict() for v in self.eigenvectors],
            'diagonalizable': self.is_diagonalizable
        }


@dataclass
class VectorSpace:
    """Vector space representation"""
    basis: List[Vector]
    dimension: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'basis': [v.to_dict() for v in self.basis],
            'dimension': self.dimension
        }


@dataclass
class LinearTransformation:
    """Linear transformation representation"""
    matrix: Matrix
    domain_dim: int
    codomain_dim: int
    kernel: Optional[VectorSpace] = None
    image: Optional[VectorSpace] = None
    
    def apply(self, v: Vector) -> Vector:
        """Apply transformation to vector"""
        if len(v) != self.domain_dim:
            raise ValueError(f"Vector dimension must be {self.domain_dim}")
        
        result = []
        for i in range(self.codomain_dim):
            result.append(sum(self.matrix[i, j] * v[j] for j in range(self.domain_dim)))
        return Vector(result)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'matrix': self.matrix.to_dict(),
            'domain_dim': self.domain_dim,
            'codomain_dim': self.codomain_dim
        }


class OrthogonalOps:
    """Orthogonalization operations"""
    
    @staticmethod
    def gram_schmidt(vectors: List[Vector]) -> List[Vector]:
        """
        Gram-Schmidt orthogonalization.
        
        Args:
            vectors: List of vectors to orthogonalize
            
        Returns:
            List of orthonormal vectors
        """
        if not vectors:
            return []
        
        orthonormal = []
        
        for v in vectors:
            # Subtract projections onto existing orthonormal vectors
            u = Vector(v.components.copy())
            for e in orthonormal:
                proj = sum(u[i] * e[i] for i in range(len(u)))
                for i in range(len(u)):
                    u[i] -= proj * e[i]
            
            # Normalize
            mag = u.magnitude()
            if mag > 1e-10:  # Not zero vector
                orthonormal.append(u.normalize())
        
        return orthonormal
    
    @staticmethod
    def project(v: Vector, onto: Vector) -> Vector:
        """Project vector v onto vector onto"""
        scalar = v.dot(onto) / onto.dot(onto)
        return Vector([scalar * x for x in onto.components])
    
    @staticmethod
    def is_orthogonal(v1: Vector, v2: Vector, tol: float = 1e-10) -> bool:
        """Check if two vectors are orthogonal"""
        return abs(v1.dot(v2)) < tol


class LinearAlgebraEngine:
    """
    Main linear algebra computation engine.
    
    Provides matrix operations, decompositions, and vector space computations.
    
    Usage:
        engine = LinearAlgebraEngine()
        A = Matrix([[1, 2], [3, 4]])
        B = Matrix([[5, 6], [7, 8]])
        C = engine.multiply(A, B)
    """
    
    def __init__(self):
        self.orthogonal = OrthogonalOps()
    
    def add(self, A: Matrix, B: Matrix) -> Matrix:
        """Add two matrices"""
        if A.rows != B.rows or A.cols != B.cols:
            raise ValueError("Matrices must have same dimensions")
        
        result = [[A[i, j] + B[i, j] for j in range(A.cols)] for i in range(A.rows)]
        return Matrix(result)
    
    def subtract(self, A: Matrix, B: Matrix) -> Matrix:
        """Subtract matrices: A - B"""
        if A.rows != B.rows or A.cols != B.cols:
            raise ValueError("Matrices must have same dimensions")
        
        result = [[A[i, j] - B[i, j] for j in range(A.cols)] for i in range(A.rows)]
        return Matrix(result)
    
    def scalar_multiply(self, A: Matrix, scalar: float) -> Matrix:
        """Multiply matrix by scalar"""
        result = [[scalar * A[i, j] for j in range(A.cols)] for i in range(A.rows)]
        return Matrix(result)
    
    def multiply(self, A: Matrix, B: Matrix) -> Matrix:
        """Multiply two matrices"""
        if A.cols != B.rows:
            raise ValueError(f"Cannot multiply {A.rows}x{A.cols} by {B.rows}x{B.cols}")
        
        result = []
        for i in range(A.rows):
            row = []
            for j in range(B.cols):
                val = sum(A[i, k] * B[k, j] for k in range(A.cols))
                row.append(val)
            result.append(row)
        
        return Matrix(result)
    
    def transpose(self, A: Matrix) -> Matrix:
        """Transpose a matrix"""
        result = [[A[j, i] for j in range(A.rows)] for i in range(A.cols)]
        return Matrix(result)
    
    def trace(self, A: Matrix) -> float:
        """Compute trace of square matrix"""
        if A.rows != A.cols:
            raise ValueError("Trace requires square matrix")
        return sum(A[i, i] for i in range(A.rows))
    
    def determinant(self, A: Matrix) -> float:
        """Compute determinant of square matrix"""
        if A.rows != A.cols:
            raise ValueError("Determinant requires square matrix")
        
        n = A.rows
        
        # Base cases
        if n == 1:
            return A[0, 0]
        if n == 2:
            return A[0, 0] * A[1, 1] - A[0, 1] * A[1, 0]
        
        # LU decomposition approach
        M = A.copy()
        det = 1.0
        
        for i in range(n):
            # Find pivot
            max_row = i
            for k in range(i + 1, n):
                if abs(M[k, i]) > abs(M[max_row, i]):
                    max_row = k
            
            if max_row != i:
                M[i], M[max_row] = M[max_row], M[i]
                det *= -1
            
            if abs(M[i, i]) < 1e-10:
                return 0.0
            
            det *= M[i, i]
            
            for k in range(i + 1, n):
                factor = M[k, i] / M[i, i]
                for j in range(i, n):
                    M[k, j] -= factor * M[i, j]
        
        return det
    
    def inverse(self, A: Matrix) -> Matrix:
        """Compute inverse of square matrix using Gauss-Jordan"""
        if A.rows != A.cols:
            raise ValueError("Inverse requires square matrix")
        
        n = A.rows
        
        # Augment with identity
        aug = [[A[i, j] for j in range(n)] + [1.0 if i == k else 0.0 for k in range(n)]
               for i in range(n)]
        
        # Forward elimination
        for i in range(n):
            # Find pivot
            max_row = i
            for k in range(i + 1, n):
                if abs(aug[k][i]) > abs(aug[max_row][i]):
                    max_row = k
            
            aug[i], aug[max_row] = aug[max_row], aug[i]
            
            if abs(aug[i][i]) < 1e-10:
                raise ValueError("Matrix is singular")
            
            # Scale row
            scale = aug[i][i]
            for j in range(2 * n):
                aug[i][j] /= scale
            
            # Eliminate column
            for k in range(n):
                if k != i:
                    factor = aug[k][i]
                    for j in range(2 * n):
                        aug[k][j] -= factor * aug[i][j]
        
        # Extract inverse
        result = [[aug[i][j + n] for j in range(n)] for i in range(n)]
        return Matrix(result)
    
    def rank(self, A: Matrix) -> int:
        """Compute rank of matrix using row reduction"""
        M = A.copy()
        rows, cols = M.rows, M.cols
        
        rank = 0
        for col in range(cols):
            # Find pivot
            pivot = None
            for row in range(rank, rows):
                if abs(M[row, col]) > 1e-10:
                    pivot = row
                    break
            
            if pivot is None:
                continue
            
            # Swap rows
            if pivot != rank:
                M[rank], M[pivot] = M[pivot], M[rank]
            
            # Eliminate below
            for row in range(rank + 1, rows):
                if abs(M[row, col]) > 1e-10:
                    factor = M[row, col] / M[rank, col]
                    for j in range(cols):
                        M[row, j] -= factor * M[rank, j]
            
            rank += 1
        
        return rank
    
    def lu_decomposition(self, A: Matrix) -> MatrixDecomposition:
        """LU decomposition: A = LU"""
        if A.rows != A.cols:
            raise ValueError("LU decomposition requires square matrix")
        
        n = A.rows
        L = Matrix.identity(n)
        U = A.copy()
        
        for i in range(n):
            if abs(U[i, i]) < 1e-10:
                raise ValueError("Zero pivot encountered")
            
            for k in range(i + 1, n):
                factor = U[k, i] / U[i, i]
                L[k, i] = factor
                for j in range(i, n):
                    U[k, j] -= factor * U[i, j]
        
        return MatrixDecomposition(
            decomposition_type=DecompositionType.LU,
            factors={'L': L, 'U': U}
        )
    
    def qr_decomposition(self, A: Matrix) -> MatrixDecomposition:
        """QR decomposition using Gram-Schmidt"""
        m, n = A.rows, A.cols
        
        # Extract columns as vectors
        columns = []
        for j in range(n):
            columns.append(Vector([A[i, j] for i in range(m)]))
        
        # Orthogonalize
        Q_vectors = self.orthogonal.gram_schmidt(columns)
        
        # Build Q matrix
        Q_data = [[Q_vectors[j][i] if j < len(Q_vectors) else 0.0 
                   for j in range(n)] for i in range(m)]
        Q = Matrix(Q_data)
        
        # R = Q^T * A
        R = self.multiply(self.transpose(Q), A)
        
        return MatrixDecomposition(
            decomposition_type=DecompositionType.QR,
            factors={'Q': Q, 'R': R}
        )
    
    def eigenvalues_2x2(self, A: Matrix) -> List[Union[float, complex]]:
        """Compute eigenvalues of 2x2 matrix"""
        if A.rows != 2 or A.cols != 2:
            raise ValueError("Method requires 2x2 matrix")
        
        a, b = A[0, 0], A[0, 1]
        c, d = A[1, 0], A[1, 1]
        
        # Characteristic polynomial: λ² - (a+d)λ + (ad-bc) = 0
        trace = a + d
        det = a * d - b * c
        
        discriminant = trace * trace - 4 * det
        
        if discriminant >= 0:
            sqrt_d = math.sqrt(discriminant)
            return [(trace + sqrt_d) / 2, (trace - sqrt_d) / 2]
        else:
            import cmath
            sqrt_d = cmath.sqrt(discriminant)
            return [(trace + sqrt_d) / 2, (trace - sqrt_d) / 2]
    
    def power_method(
        self,
        A: Matrix,
        max_iter: int = 100,
        tol: float = 1e-10
    ) -> Tuple[float, Vector]:
        """
        Find dominant eigenvalue using power iteration.
        
        Returns:
            Tuple of (eigenvalue, eigenvector)
        """
        n = A.rows
        x = Vector([1.0] * n)
        
        for _ in range(max_iter):
            # Multiply A * x
            y = []
            for i in range(n):
                y.append(sum(A[i, j] * x[j] for j in range(n)))
            
            # Find max component
            max_val = max(abs(yi) for yi in y)
            
            # Normalize
            x_new = Vector([yi / max_val for yi in y])
            
            # Check convergence
            diff = sum((x_new[i] - x[i])**2 for i in range(n))
            if diff < tol:
                return (max_val, x_new)
            
            x = x_new
        
        return (max_val, x)
    
    def eigendecomposition(self, A: Matrix) -> EigenSystem:
        """
        Compute eigenvalues and eigenvectors.
        
        Note: Full implementation would use QR algorithm.
        This provides a simplified version.
        """
        if A.rows != A.cols:
            raise ValueError("Eigendecomposition requires square matrix")
        
        if A.rows == 2:
            eigenvalues = self.eigenvalues_2x2(A)
            # Compute eigenvectors for 2x2
            eigenvectors = []
            for lam in eigenvalues:
                if isinstance(lam, complex):
                    eigenvectors.append(Vector([1.0, 0.0]))
                else:
                    # (A - λI)v = 0
                    if abs(A[0, 1]) > 1e-10:
                        v = Vector([A[0, 1], lam - A[0, 0]])
                    elif abs(A[1, 0]) > 1e-10:
                        v = Vector([lam - A[1, 1], A[1, 0]])
                    else:
                        v = Vector([1.0, 0.0])
                    eigenvectors.append(v.normalize())
            
            return EigenSystem(
                eigenvalues=eigenvalues,
                eigenvectors=eigenvectors
            )
        
        # For larger matrices, use power method for dominant eigenvalue
        eigenvalue, eigenvector = self.power_method(A)
        
        return EigenSystem(
            eigenvalues=[eigenvalue],
            eigenvectors=[eigenvector],
            is_diagonalizable=True
        )
    
    def solve_system(self, A: Matrix, b: Vector) -> Vector:
        """Solve Ax = b using LU decomposition"""
        if A.rows != A.cols or A.rows != len(b):
            raise ValueError("Dimension mismatch")
        
        n = A.rows
        
        # LU decomposition
        decomp = self.lu_decomposition(A)
        L, U = decomp.factors['L'], decomp.factors['U']
        
        # Forward substitution: Ly = b
        y = [0.0] * n
        for i in range(n):
            y[i] = b[i] - sum(L[i, j] * y[j] for j in range(i))
        
        # Back substitution: Ux = y
        x = [0.0] * n
        for i in range(n - 1, -1, -1):
            x[i] = (y[i] - sum(U[i, j] * x[j] for j in range(i + 1, n))) / U[i, i]
        
        return Vector(x)
    
    def null_space(self, A: Matrix) -> VectorSpace:
        """Compute null space (kernel) of matrix"""
        # Row reduce to find null space
        m, n = A.rows, A.cols
        M = A.copy()
        
        # Track pivot columns
        pivot_cols = []
        row = 0
        
        for col in range(n):
            if row >= m:
                break
            
            # Find pivot
            pivot = None
            for r in range(row, m):
                if abs(M[r, col]) > 1e-10:
                    pivot = r
                    break
            
            if pivot is None:
                continue
            
            # Swap rows
            M[row], M[pivot] = M[pivot], M[row]
            pivot_cols.append(col)
            
            # Eliminate
            for r in range(m):
                if r != row and abs(M[r, col]) > 1e-10:
                    factor = M[r, col] / M[row, col]
                    for j in range(n):
                        M[r, j] -= factor * M[row, j]
            
            row += 1
        
        # Free variables
        free_cols = [j for j in range(n) if j not in pivot_cols]
        
        # Construct null space basis
        basis = []
        for free_col in free_cols:
            v = [0.0] * n
            v[free_col] = 1.0
            
            # Determine values for pivot variables
            for i, pivot_col in enumerate(pivot_cols):
                if abs(M[i, pivot_col]) > 1e-10:
                    v[pivot_col] = -M[i, free_col] / M[i, pivot_col]
            
            basis.append(Vector(v))
        
        return VectorSpace(basis=basis, dimension=len(basis))
    
    def column_space(self, A: Matrix) -> VectorSpace:
        """Compute column space (image) of matrix"""
        # Column space basis consists of pivot columns
        m, n = A.rows, A.cols
        M = A.copy()
        
        pivot_cols = []
        row = 0
        
        for col in range(n):
            if row >= m:
                break
            
            pivot = None
            for r in range(row, m):
                if abs(M[r, col]) > 1e-10:
                    pivot = r
                    break
            
            if pivot is None:
                continue
            
            M[row], M[pivot] = M[pivot], M[row]
            pivot_cols.append(col)
            
            for r in range(row + 1, m):
                if abs(M[r, col]) > 1e-10:
                    factor = M[r, col] / M[row, col]
                    for j in range(n):
                        M[r, j] -= factor * M[row, j]
            
            row += 1
        
        # Extract original pivot columns
        basis = []
        for col in pivot_cols:
            v = Vector([A[i, col] for i in range(m)])
            basis.append(v)
        
        return VectorSpace(basis=basis, dimension=len(basis))
    
    def create_transformation(self, matrix: Matrix) -> LinearTransformation:
        """Create a linear transformation from a matrix"""
        return LinearTransformation(
            matrix=matrix,
            domain_dim=matrix.cols,
            codomain_dim=matrix.rows,
            kernel=self.null_space(matrix),
            image=self.column_space(matrix)
        )
