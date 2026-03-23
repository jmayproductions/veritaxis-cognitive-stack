"""
Module 173: Vector Fields & Operations

Provides comprehensive vector calculus operations including gradient, divergence,
curl, Laplacian, and vector field analysis for the Veritaxis mathematical framework.

Core mathematical operations:
- Gradient (∇f): Scalar field → Vector field
- Divergence (∇·F): Vector field → Scalar field  
- Curl (∇×F): Vector field → Vector field
- Laplacian (∇²f): Scalar field → Scalar field
- Directional derivatives
- Vector identities verification

Author: Veritaxis Team
Date: 2025
"""

from typing import Callable, Tuple, List, Optional, Union
from dataclasses import dataclass
import math
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


# ============================================================================
# TYPE DEFINITIONS
# ============================================================================

# Scalar field: R³ → R
ScalarFieldFunc = Callable[[float, float, float], float]

# Vector field: R³ → R³
VectorFieldFunc = Callable[[float, float, float], Tuple[float, float, float]]


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class Point3D:
    """3D point in Cartesian coordinates."""
    x: float
    y: float
    z: float
    
    def to_tuple(self) -> Tuple[float, float, float]:
        """Convert to tuple."""
        return (self.x, self.y, self.z)
    
    def __add__(self, other: 'Point3D') -> 'Point3D':
        """Add two points."""
        return Point3D(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other: 'Point3D') -> 'Point3D':
        """Subtract two points."""
        return Point3D(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar: float) -> 'Point3D':
        """Scalar multiplication."""
        return Point3D(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def __truediv__(self, scalar: float) -> 'Point3D':
        """Scalar division."""
        return Point3D(self.x / scalar, self.y / scalar, self.z / scalar)


@dataclass
class Vector3D:
    """3D vector in Cartesian coordinates."""
    x: float
    y: float
    z: float
    
    def magnitude(self) -> float:
        """Calculate vector magnitude."""
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)
    
    def normalize(self) -> 'Vector3D':
        """Return unit vector in same direction."""
        mag = self.magnitude()
        if mag == 0:
            return Vector3D(0, 0, 0)
        return Vector3D(self.x / mag, self.y / mag, self.z / mag)
    
    def dot(self, other: 'Vector3D') -> float:
        """Dot product."""
        return self.x * other.x + self.y * other.y + self.z * other.z
    
    def cross(self, other: 'Vector3D') -> 'Vector3D':
        """Cross product."""
        return Vector3D(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )
    
    def __add__(self, other: 'Vector3D') -> 'Vector3D':
        """Vector addition."""
        return Vector3D(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other: 'Vector3D') -> 'Vector3D':
        """Vector subtraction."""
        return Vector3D(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar: float) -> 'Vector3D':
        """Scalar multiplication."""
        return Vector3D(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def __truediv__(self, scalar: float) -> 'Vector3D':
        """Scalar division."""
        return Vector3D(self.x / scalar, self.y / scalar, self.z / scalar)
    
    def __neg__(self) -> 'Vector3D':
        """Negation."""
        return Vector3D(-self.x, -self.y, -self.z)
    
    def to_tuple(self) -> Tuple[float, float, float]:
        """Convert to tuple."""
        return (self.x, self.y, self.z)


# ============================================================================
# SCALAR FIELDS
# ============================================================================

class ScalarField:
    """
    Scalar field f: R³ → R
    
    Represents a function that maps each point in 3D space to a scalar value.
    Examples: temperature distribution, pressure field, potential energy.
    """
    
    def __init__(self, func: ScalarFieldFunc):
        """
        Initialize scalar field.
        
        Args:
            func: Function (x, y, z) → scalar
        """
        self.func = func
    
    def evaluate(self, x: float, y: float, z: float) -> float:
        """
        Evaluate field at point (x, y, z).
        
        Args:
            x, y, z: Coordinates
            
        Returns:
            Scalar value at point
        """
        return self.func(x, y, z)
    
    def evaluate_point(self, point: Point3D) -> float:
        """Evaluate at Point3D."""
        return self.func(point.x, point.y, point.z)
    
    def gradient(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> Vector3D:
        """
        Calculate gradient ∇f at point (x, y, z).
        
        ∇f = (∂f/∂x, ∂f/∂y, ∂f/∂z)
        
        Uses central difference approximation:
        ∂f/∂x ≈ (f(x+h) - f(x-h)) / (2h)
        
        Args:
            x, y, z: Point coordinates
            h: Step size for numerical derivative
            
        Returns:
            Gradient vector at point
        """
        # Partial derivative with respect to x
        df_dx = (self.func(x + h, y, z) - self.func(x - h, y, z)) / (2 * h)
        
        # Partial derivative with respect to y
        df_dy = (self.func(x, y + h, z) - self.func(x, y - h, z)) / (2 * h)
        
        # Partial derivative with respect to z
        df_dz = (self.func(x, y, z + h) - self.func(x, y, z - h)) / (2 * h)
        
        return Vector3D(df_dx, df_dy, df_dz)
    
    def laplacian(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-5
    ) -> float:
        """
        Calculate Laplacian ∇²f at point (x, y, z).
        
        ∇²f = ∂²f/∂x² + ∂²f/∂y² + ∂²f/∂z²
        
        Uses finite difference approximation:
        ∂²f/∂x² ≈ (f(x+h) - 2f(x) + f(x-h)) / h²
        
        Args:
            x, y, z: Point coordinates
            h: Step size for numerical derivative
            
        Returns:
            Laplacian value at point
        """
        f_center = self.func(x, y, z)
        
        # Second partial derivative with respect to x
        d2f_dx2 = (self.func(x + h, y, z) - 2 * f_center + self.func(x - h, y, z)) / (h**2)
        
        # Second partial derivative with respect to y
        d2f_dy2 = (self.func(x, y + h, z) - 2 * f_center + self.func(x, y - h, z)) / (h**2)
        
        # Second partial derivative with respect to z
        d2f_dz2 = (self.func(x, y, z + h) - 2 * f_center + self.func(x, y, z - h)) / (h**2)
        
        return d2f_dx2 + d2f_dy2 + d2f_dz2
    
    def directional_derivative(
        self,
        x: float,
        y: float,
        z: float,
        direction: Vector3D,
        h: float = 1e-6
    ) -> float:
        """
        Calculate directional derivative D_v f at point in given direction.
        
        D_v f = ∇f · v̂ (gradient dot unit direction vector)
        
        Args:
            x, y, z: Point coordinates
            direction: Direction vector
            h: Step size for gradient calculation
            
        Returns:
            Directional derivative value
        """
        grad = self.gradient(x, y, z, h)
        unit_direction = direction.normalize()
        return grad.dot(unit_direction)
    
    def __add__(self, other: 'ScalarField') -> 'ScalarField':
        """Add two scalar fields."""
        return ScalarField(lambda x, y, z: self.func(x, y, z) + other.func(x, y, z))
    
    def __sub__(self, other: 'ScalarField') -> 'ScalarField':
        """Subtract two scalar fields."""
        return ScalarField(lambda x, y, z: self.func(x, y, z) - other.func(x, y, z))
    
    def __mul__(self, scalar: float) -> 'ScalarField':
        """Multiply scalar field by constant."""
        return ScalarField(lambda x, y, z: self.func(x, y, z) * scalar)


# ============================================================================
# VECTOR FIELDS
# ============================================================================

class VectorField:
    """
    Vector field F: R³ → R³
    
    Represents a function that maps each point in 3D space to a vector.
    Examples: velocity field, force field, electromagnetic field.
    """
    
    def __init__(self, func: VectorFieldFunc):
        """
        Initialize vector field.
        
        Args:
            func: Function (x, y, z) → (F_x, F_y, F_z)
        """
        self.func = func
    
    def evaluate(self, x: float, y: float, z: float) -> Vector3D:
        """
        Evaluate field at point (x, y, z).
        
        Args:
            x, y, z: Coordinates
            
        Returns:
            Vector at point
        """
        fx, fy, fz = self.func(x, y, z)
        return Vector3D(fx, fy, fz)
    
    def evaluate_point(self, point: Point3D) -> Vector3D:
        """Evaluate at Point3D."""
        fx, fy, fz = self.func(point.x, point.y, point.z)
        return Vector3D(fx, fy, fz)
    
    def divergence(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> float:
        """
        Calculate divergence ∇·F at point (x, y, z).
        
        ∇·F = ∂F_x/∂x + ∂F_y/∂y + ∂F_z/∂z
        
        Measures the "source" or "sink" strength at a point.
        Positive divergence = source, negative = sink.
        
        Args:
            x, y, z: Point coordinates
            h: Step size for numerical derivative
            
        Returns:
            Divergence value at point
        """
        # ∂F_x/∂x
        fx_plus = self.func(x + h, y, z)[0]
        fx_minus = self.func(x - h, y, z)[0]
        dFx_dx = (fx_plus - fx_minus) / (2 * h)
        
        # ∂F_y/∂y
        fy_plus = self.func(x, y + h, z)[1]
        fy_minus = self.func(x, y - h, z)[1]
        dFy_dy = (fy_plus - fy_minus) / (2 * h)
        
        # ∂F_z/∂z
        fz_plus = self.func(x, y, z + h)[2]
        fz_minus = self.func(x, y, z - h)[2]
        dFz_dz = (fz_plus - fz_minus) / (2 * h)
        
        return dFx_dx + dFy_dy + dFz_dz
    
    def curl(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> Vector3D:
        """
        Calculate curl ∇×F at point (x, y, z).
        
        ∇×F = (∂F_z/∂y - ∂F_y/∂z, ∂F_x/∂z - ∂F_z/∂x, ∂F_y/∂x - ∂F_x/∂y)
        
        Measures the rotation or circulation at a point.
        
        Args:
            x, y, z: Point coordinates
            h: Step size for numerical derivative
            
        Returns:
            Curl vector at point
        """
        # Get field components at neighboring points
        F_xp = self.func(x + h, y, z)
        F_xm = self.func(x - h, y, z)
        F_yp = self.func(x, y + h, z)
        F_ym = self.func(x, y - h, z)
        F_zp = self.func(x, y, z + h)
        F_zm = self.func(x, y, z - h)
        
        # Curl x-component: ∂F_z/∂y - ∂F_y/∂z
        dFz_dy = (F_yp[2] - F_ym[2]) / (2 * h)
        dFy_dz = (F_zp[1] - F_zm[1]) / (2 * h)
        curl_x = dFz_dy - dFy_dz
        
        # Curl y-component: ∂F_x/∂z - ∂F_z/∂x
        dFx_dz = (F_zp[0] - F_zm[0]) / (2 * h)
        dFz_dx = (F_xp[2] - F_xm[2]) / (2 * h)
        curl_y = dFx_dz - dFz_dx
        
        # Curl z-component: ∂F_y/∂x - ∂F_x/∂y
        dFy_dx = (F_xp[1] - F_xm[1]) / (2 * h)
        dFx_dy = (F_yp[0] - F_ym[0]) / (2 * h)
        curl_z = dFy_dx - dFx_dy
        
        return Vector3D(curl_x, curl_y, curl_z)
    
    def is_conservative(
        self,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-5,
        h: float = 1e-6
    ) -> bool:
        """
        Check if vector field is conservative.
        
        A field is conservative if ∇×F = 0 everywhere (curl is zero).
        Conservative fields are path-independent and have a potential function.
        
        Args:
            test_points: Points to test (should cover the domain)
            tolerance: Tolerance for curl magnitude
            h: Step size for curl calculation
            
        Returns:
            True if field appears conservative at test points
        """
        for x, y, z in test_points:
            curl_vec = self.curl(x, y, z, h)
            curl_magnitude = curl_vec.magnitude()
            if curl_magnitude > tolerance:
                return False
        return True
    
    def __add__(self, other: 'VectorField') -> 'VectorField':
        """Add two vector fields."""
        def combined_func(x, y, z):
            f1 = self.func(x, y, z)
            f2 = other.func(x, y, z)
            return (f1[0] + f2[0], f1[1] + f2[1], f1[2] + f2[2])
        return VectorField(combined_func)
    
    def __sub__(self, other: 'VectorField') -> 'VectorField':
        """Subtract two vector fields."""
        def combined_func(x, y, z):
            f1 = self.func(x, y, z)
            f2 = other.func(x, y, z)
            return (f1[0] - f2[0], f1[1] - f2[1], f1[2] - f2[2])
        return VectorField(combined_func)
    
    def __mul__(self, scalar: float) -> 'VectorField':
        """Multiply vector field by constant."""
        def scaled_func(x, y, z):
            f = self.func(x, y, z)
            return (f[0] * scalar, f[1] * scalar, f[2] * scalar)
        return VectorField(scaled_func)


# ============================================================================
# OPERATORS
# ============================================================================

class Gradient:
    """Gradient operator: scalar field → vector field."""
    
    @staticmethod
    def apply(
        scalar_field: ScalarField,
        h: float = 1e-6
    ) -> VectorField:
        """
        Apply gradient to scalar field to create vector field.
        
        ∇f creates a vector field pointing in direction of steepest ascent.
        
        Args:
            scalar_field: Input scalar field
            h: Step size for numerical derivatives
            
        Returns:
            Vector field representing gradient
        """
        def grad_func(x, y, z):
            grad_vec = scalar_field.gradient(x, y, z, h)
            return grad_vec.to_tuple()
        
        return VectorField(grad_func)


class Divergence:
    """Divergence operator: vector field → scalar field."""
    
    @staticmethod
    def apply(
        vector_field: VectorField,
        h: float = 1e-6
    ) -> ScalarField:
        """
        Apply divergence to vector field to create scalar field.
        
        ∇·F measures source/sink strength.
        
        Args:
            vector_field: Input vector field
            h: Step size for numerical derivatives
            
        Returns:
            Scalar field representing divergence
        """
        def div_func(x, y, z):
            return vector_field.divergence(x, y, z, h)
        
        return ScalarField(div_func)


class Curl:
    """Curl operator: vector field → vector field."""
    
    @staticmethod
    def apply(
        vector_field: VectorField,
        h: float = 1e-6
    ) -> VectorField:
        """
        Apply curl to vector field to create new vector field.
        
        ∇×F measures rotation/circulation.
        
        Args:
            vector_field: Input vector field
            h: Step size for numerical derivatives
            
        Returns:
            Vector field representing curl
        """
        def curl_func(x, y, z):
            curl_vec = vector_field.curl(x, y, z, h)
            return curl_vec.to_tuple()
        
        return VectorField(curl_func)


class Laplacian:
    """Laplacian operator: scalar field → scalar field."""
    
    @staticmethod
    def apply(
        scalar_field: ScalarField,
        h: float = 1e-5
    ) -> ScalarField:
        """
        Apply Laplacian to scalar field.
        
        ∇²f = ∇·∇f measures concavity/convexity.
        
        Args:
            scalar_field: Input scalar field
            h: Step size for numerical derivatives
            
        Returns:
            Scalar field representing Laplacian
        """
        def laplacian_func(x, y, z):
            return scalar_field.laplacian(x, y, z, h)
        
        return ScalarField(laplacian_func)


# ============================================================================
# VECTOR IDENTITIES
# ============================================================================

class VectorIdentities:
    """Verify fundamental vector calculus identities."""
    
    @staticmethod
    def curl_of_gradient_is_zero(
        scalar_field: ScalarField,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-4,
        h: float = 1e-5
    ) -> bool:
        """
        Verify: ∇×(∇f) = 0
        
        The curl of a gradient is always zero.
        
        Args:
            scalar_field: Scalar field to test
            test_points: Points to test identity
            tolerance: Acceptable error
            h: Step size
            
        Returns:
            True if identity holds within tolerance
        """
        grad_field = Gradient.apply(scalar_field, h)
        
        for x, y, z in test_points:
            curl_grad = grad_field.curl(x, y, z, h)
            if curl_grad.magnitude() > tolerance:
                return False
        return True
    
    @staticmethod
    def divergence_of_curl_is_zero(
        vector_field: VectorField,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-4,
        h: float = 1e-5
    ) -> bool:
        """
        Verify: ∇·(∇×F) = 0
        
        The divergence of a curl is always zero.
        
        Args:
            vector_field: Vector field to test
            test_points: Points to test identity
            tolerance: Acceptable error
            h: Step size
            
        Returns:
            True if identity holds within tolerance
        """
        curl_field = Curl.apply(vector_field, h)
        
        for x, y, z in test_points:
            div_curl = curl_field.divergence(x, y, z, h)
            if abs(div_curl) > tolerance:
                return False
        return True
    
    @staticmethod
    def laplacian_of_product(
        f: ScalarField,
        g: ScalarField,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-3,
        h: float = 1e-4
    ) -> bool:
        """
        Verify: ∇²(fg) ≈ f∇²g + g∇²f + 2∇f·∇g
        
        Product rule for Laplacian.
        
        Args:
            f, g: Scalar fields
            test_points: Points to test
            tolerance: Acceptable error
            h: Step size
            
        Returns:
            True if identity holds within tolerance
        """
        fg = ScalarField(lambda x, y, z: f.func(x, y, z) * g.func(x, y, z))
        
        for x, y, z in test_points:
            # Left side: ∇²(fg)
            lhs = fg.laplacian(x, y, z, h)
            
            # Right side: f∇²g + g∇²f + 2∇f·∇g
            f_val = f.func(x, y, z)
            g_val = g.func(x, y, z)
            lap_f = f.laplacian(x, y, z, h)
            lap_g = g.laplacian(x, y, z, h)
            grad_f = f.gradient(x, y, z, h)
            grad_g = g.gradient(x, y, z, h)
            
            rhs = f_val * lap_g + g_val * lap_f + 2 * grad_f.dot(grad_g)
            
            if abs(lhs - rhs) > tolerance:
                return False
        return True


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def gradient(scalar_field: ScalarField, x: float, y: float, z: float, h: float = 1e-6) -> Vector3D:
    """Quick gradient calculation."""
    return scalar_field.gradient(x, y, z, h)


def divergence(vector_field: VectorField, x: float, y: float, z: float, h: float = 1e-6) -> float:
    """Quick divergence calculation."""
    return vector_field.divergence(x, y, z, h)


def curl(vector_field: VectorField, x: float, y: float, z: float, h: float = 1e-6) -> Vector3D:
    """Quick curl calculation."""
    return vector_field.curl(x, y, z, h)


def laplacian(scalar_field: ScalarField, x: float, y: float, z: float, h: float = 1e-5) -> float:
    """Quick Laplacian calculation."""
    return scalar_field.laplacian(x, y, z, h)
