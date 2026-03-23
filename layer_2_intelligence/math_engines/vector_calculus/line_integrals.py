"""
Module 174: Line Integrals & Path Independence

Provides line integral calculations for scalar and vector fields, including:
- Line integrals along curves
- Work and circulation integrals
- Path independence testing
- Conservative field analysis
- Potential function recovery

Mathematical foundations:
- Scalar line integral: ∫_C f ds
- Vector line integral: ∫_C F·dr (work integral)
- Circulation: ∮_C F·dr
- Path independence: ∫_C F·dr depends only on endpoints

Author: Veritaxis Team
Date: 2025
"""

from typing import Callable, List, Tuple, Optional, Union
from dataclasses import dataclass
import math
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.intelligence.vector_calculus.vector_fields import (
    Point3D, Vector3D, ScalarField, VectorField
)


# ============================================================================
# TYPE DEFINITIONS
# ============================================================================

# Parametric curve: t → (x(t), y(t), z(t))
ParametricCurve = Callable[[float], Tuple[float, float, float]]


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class Curve:
    """
    Parametric curve in 3D space.
    
    Represents a curve C parameterized as r(t) = (x(t), y(t), z(t))
    for t in [a, b].
    """
    
    parametric_func: ParametricCurve
    t_start: float
    t_end: float
    
    def evaluate(self, t: float) -> Point3D:
        """Evaluate curve at parameter t."""
        x, y, z = self.parametric_func(t)
        return Point3D(x, y, z)
    
    def derivative(self, t: float, h: float = 1e-6) -> Vector3D:
        """
        Calculate dr/dt at parameter t.
        
        Uses central difference approximation.
        
        Args:
            t: Parameter value
            h: Step size
            
        Returns:
            Tangent vector dr/dt
        """
        if t - h < self.t_start:
            # Forward difference at start
            r1 = Point3D(*self.parametric_func(t))
            r2 = Point3D(*self.parametric_func(t + h))
            return Vector3D(
                (r2.x - r1.x) / h,
                (r2.y - r1.y) / h,
                (r2.z - r1.z) / h
            )
        elif t + h > self.t_end:
            # Backward difference at end
            r1 = Point3D(*self.parametric_func(t - h))
            r2 = Point3D(*self.parametric_func(t))
            return Vector3D(
                (r2.x - r1.x) / h,
                (r2.y - r1.y) / h,
                (r2.z - r1.z) / h
            )
        else:
            # Central difference
            r_plus = Point3D(*self.parametric_func(t + h))
            r_minus = Point3D(*self.parametric_func(t - h))
            return Vector3D(
                (r_plus.x - r_minus.x) / (2 * h),
                (r_plus.y - r_minus.y) / (2 * h),
                (r_plus.z - r_minus.z) / (2 * h)
            )
    
    def speed(self, t: float, h: float = 1e-6) -> float:
        """
        Calculate speed |dr/dt| at parameter t.
        
        Args:
            t: Parameter value
            h: Step size
            
        Returns:
            Speed (magnitude of velocity)
        """
        drdt = self.derivative(t, h)
        return drdt.magnitude()
    
    def arc_length(self, n_points: int = 1000) -> float:
        """
        Calculate arc length of curve.
        
        L = ∫_a^b |dr/dt| dt
        
        Args:
            n_points: Number of integration points
            
        Returns:
            Total arc length
        """
        dt = (self.t_end - self.t_start) / n_points
        length = 0.0
        
        for i in range(n_points):
            t = self.t_start + i * dt
            length += self.speed(t) * dt
        
        return length


@dataclass
class LineIntegralResult:
    """Result from a line integral calculation."""
    
    value: float  # Integral value
    curve_length: float  # Arc length of curve
    num_samples: int  # Number of integration points used
    method: str  # Integration method used


# ============================================================================
# LINE INTEGRALS - SCALAR FIELDS
# ============================================================================

class ScalarLineIntegral:
    """
    Line integral of scalar field along curve.
    
    ∫_C f ds = ∫_a^b f(r(t)) |dr/dt| dt
    
    Applications:
    - Mass of a wire with variable density
    - Work against scalar field
    """
    
    @staticmethod
    def integrate(
        scalar_field: ScalarField,
        curve: Curve,
        n_points: int = 1000
    ) -> LineIntegralResult:
        """
        Compute line integral ∫_C f ds.
        
        Uses trapezoidal rule for numerical integration.
        
        Args:
            scalar_field: Scalar field f(x,y,z)
            curve: Curve C to integrate along
            n_points: Number of integration points
            
        Returns:
            Line integral result
        """
        dt = (curve.t_end - curve.t_start) / n_points
        integral = 0.0
        arc_length = 0.0
        
        # Trapezoidal rule
        for i in range(n_points):
            t1 = curve.t_start + i * dt
            t2 = curve.t_start + (i + 1) * dt
            
            # Evaluate at both endpoints
            p1 = curve.evaluate(t1)
            p2 = curve.evaluate(t2)
            
            f1 = scalar_field.evaluate(p1.x, p1.y, p1.z)
            f2 = scalar_field.evaluate(p2.x, p2.y, p2.z)
            
            # Speed at midpoint
            t_mid = (t1 + t2) / 2
            speed = curve.speed(t_mid)
            
            # Trapezoidal contribution
            integral += (f1 + f2) / 2 * speed * dt
            arc_length += speed * dt
        
        return LineIntegralResult(
            value=integral,
            curve_length=arc_length,
            num_samples=n_points,
            method="trapezoidal"
        )


# ============================================================================
# LINE INTEGRALS - VECTOR FIELDS
# ============================================================================

class VectorLineIntegral:
    """
    Line integral of vector field along curve.
    
    ∫_C F·dr = ∫_a^b F(r(t))·(dr/dt) dt
    
    Applications:
    - Work done by force field
    - Circulation around closed curve
    """
    
    @staticmethod
    def integrate(
        vector_field: VectorField,
        curve: Curve,
        n_points: int = 1000
    ) -> LineIntegralResult:
        """
        Compute line integral ∫_C F·dr (work integral).
        
        Uses trapezoidal rule for numerical integration.
        
        Args:
            vector_field: Vector field F(x,y,z)
            curve: Curve C to integrate along
            n_points: Number of integration points
            
        Returns:
            Line integral result
        """
        dt = (curve.t_end - curve.t_start) / n_points
        integral = 0.0
        arc_length = 0.0
        
        for i in range(n_points):
            t = curve.t_start + i * dt
            
            # Evaluate curve and its derivative
            point = curve.evaluate(t)
            drdt = curve.derivative(t)
            
            # Evaluate vector field at curve point
            F = vector_field.evaluate(point.x, point.y, point.z)
            
            # Dot product F·(dr/dt)
            integrand = F.dot(drdt)
            
            # Add contribution
            integral += integrand * dt
            arc_length += drdt.magnitude() * dt
        
        return LineIntegralResult(
            value=integral,
            curve_length=arc_length,
            num_samples=n_points,
            method="riemann"
        )
    
    @staticmethod
    def circulation(
        vector_field: VectorField,
        curve: Curve,
        n_points: int = 1000
    ) -> float:
        """
        Compute circulation ∮_C F·dr around closed curve.
        
        For closed curves, this measures the tendency to circulate.
        If ∮_C F·dr = 0 for all closed curves, field is conservative.
        
        Args:
            vector_field: Vector field F(x,y,z)
            curve: Closed curve C
            n_points: Number of integration points
            
        Returns:
            Circulation value
        """
        result = VectorLineIntegral.integrate(vector_field, curve, n_points)
        return result.value
    
    @staticmethod
    def work(
        force_field: VectorField,
        curve: Curve,
        n_points: int = 1000
    ) -> float:
        """
        Compute work done by force field along curve.
        
        W = ∫_C F·dr
        
        Args:
            force_field: Force vector field
            curve: Path taken
            n_points: Number of integration points
            
        Returns:
            Work done
        """
        result = VectorLineIntegral.integrate(force_field, curve, n_points)
        return result.value


# ============================================================================
# PATH INDEPENDENCE
# ============================================================================

class PathIndependence:
    """
    Test path independence of vector field line integrals.
    
    A vector field F is conservative (path-independent) if:
    1. ∇×F = 0 (curl is zero)
    2. ∫_C F·dr depends only on endpoints, not path
    3. ∮_C F·dr = 0 for all closed curves
    4. F = ∇f for some potential function f
    """
    
    @staticmethod
    def test_two_paths(
        vector_field: VectorField,
        curve1: Curve,
        curve2: Curve,
        tolerance: float = 1e-4,
        n_points: int = 1000
    ) -> Tuple[bool, float, float]:
        """
        Test if two curves with same endpoints give same integral.
        
        Args:
            vector_field: Vector field to test
            curve1: First path
            curve2: Second path
            tolerance: Acceptable difference
            n_points: Integration points
            
        Returns:
            Tuple of (is_independent, integral1, integral2)
        """
        result1 = VectorLineIntegral.integrate(vector_field, curve1, n_points)
        result2 = VectorLineIntegral.integrate(vector_field, curve2, n_points)
        
        difference = abs(result1.value - result2.value)
        is_independent = difference < tolerance
        
        return is_independent, result1.value, result2.value
    
    @staticmethod
    def test_closed_curve(
        vector_field: VectorField,
        closed_curve: Curve,
        tolerance: float = 1e-4,
        n_points: int = 1000
    ) -> Tuple[bool, float]:
        """
        Test if circulation around closed curve is zero.
        
        For conservative fields, ∮_C F·dr = 0.
        
        Args:
            vector_field: Vector field to test
            closed_curve: Closed curve
            tolerance: Acceptable circulation value
            n_points: Integration points
            
        Returns:
            Tuple of (is_zero, circulation_value)
        """
        circulation = VectorLineIntegral.circulation(
            vector_field, closed_curve, n_points
        )
        
        is_zero = abs(circulation) < tolerance
        return is_zero, circulation


# ============================================================================
# CONSERVATIVE FIELDS & POTENTIAL FUNCTIONS
# ============================================================================

class ConservativeField:
    """
    Analysis and recovery of conservative vector fields.
    
    A conservative field F has a potential function f where F = ∇f.
    """
    
    @staticmethod
    def is_conservative_curl(
        vector_field: VectorField,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-5
    ) -> bool:
        """
        Test if field is conservative using curl test.
        
        Conservative ⟺ ∇×F = 0
        
        Args:
            vector_field: Vector field to test
            test_points: Points to sample
            tolerance: Curl magnitude tolerance
            
        Returns:
            True if curl is zero at all test points
        """
        for x, y, z in test_points:
            curl_vec = vector_field.curl(x, y, z)
            if curl_vec.magnitude() > tolerance:
                return False
        return True
    
    @staticmethod
    def find_potential_function(
        vector_field: VectorField,
        base_point: Tuple[float, float, float] = (0, 0, 0),
        grid_size: int = 10,
        domain_size: float = 5.0
    ) -> Optional[ScalarField]:
        """
        Attempt to recover potential function f where F = ∇f.
        
        For conservative fields, we can integrate to find f.
        Uses line integrals from base point.
        
        Args:
            vector_field: Conservative vector field
            base_point: Reference point where f = 0
            grid_size: Grid resolution for sampling
            domain_size: Size of domain to sample
            
        Returns:
            Potential function (if field is conservative)
        """
        # Test if field is conservative
        test_points = [
            (i, j, k)
            for i in range(-2, 3)
            for j in range(-2, 3)
            for k in range(-2, 3)
        ]
        
        if not ConservativeField.is_conservative_curl(vector_field, test_points):
            return None
        
        # Create potential function by line integration
        # f(x,y,z) = ∫_{base}^{(x,y,z)} F·dr
        
        x0, y0, z0 = base_point
        
        def potential_func(x: float, y: float, z: float) -> float:
            """
            Calculate potential at (x,y,z) by line integral.
            
            Use simple path: (x0,y0,z0) → (x,y0,z0) → (x,y,z0) → (x,y,z)
            """
            # Path segment 1: (x0,y0,z0) → (x,y0,z0)
            curve1 = Curve(
                lambda t: (x0 + t * (x - x0), y0, z0),
                0, 1
            )
            
            # Path segment 2: (x,y0,z0) → (x,y,z0)
            curve2 = Curve(
                lambda t: (x, y0 + t * (y - y0), z0),
                0, 1
            )
            
            # Path segment 3: (x,y,z0) → (x,y,z)
            curve3 = Curve(
                lambda t: (x, y, z0 + t * (z - z0)),
                0, 1
            )
            
            # Integrate along each segment
            int1 = VectorLineIntegral.integrate(vector_field, curve1, 100).value
            int2 = VectorLineIntegral.integrate(vector_field, curve2, 100).value
            int3 = VectorLineIntegral.integrate(vector_field, curve3, 100).value
            
            return int1 + int2 + int3
        
        return ScalarField(potential_func)
    
    @staticmethod
    def verify_potential(
        vector_field: VectorField,
        potential: ScalarField,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-3
    ) -> bool:
        """
        Verify that F = ∇f.
        
        Args:
            vector_field: Vector field F
            potential: Potential function f
            test_points: Points to test
            tolerance: Acceptable error
            
        Returns:
            True if F ≈ ∇f at all test points
        """
        for x, y, z in test_points:
            F = vector_field.evaluate(x, y, z)
            grad_f = potential.gradient(x, y, z)
            
            diff = Vector3D(
                F.x - grad_f.x,
                F.y - grad_f.y,
                F.z - grad_f.z
            )
            
            if diff.magnitude() > tolerance:
                return False
        
        return True


# ============================================================================
# FUNDAMENTAL THEOREM FOR LINE INTEGRALS
# ============================================================================

class FundamentalTheoremLineIntegrals:
    """
    Fundamental Theorem for Line Integrals.
    
    If F = ∇f (conservative field), then:
    ∫_C F·dr = f(B) - f(A)
    
    where A and B are endpoints of curve C.
    """
    
    @staticmethod
    def evaluate_by_endpoints(
        potential: ScalarField,
        point_A: Tuple[float, float, float],
        point_B: Tuple[float, float, float]
    ) -> float:
        """
        Evaluate ∫_C ∇f·dr = f(B) - f(A).
        
        For conservative fields, integral depends only on endpoints.
        
        Args:
            potential: Potential function f
            point_A: Starting point
            point_B: Ending point
            
        Returns:
            f(B) - f(A)
        """
        f_A = potential.evaluate(*point_A)
        f_B = potential.evaluate(*point_B)
        
        return f_B - f_A
    
    @staticmethod
    def verify_fundamental_theorem(
        vector_field: VectorField,
        potential: ScalarField,
        curve: Curve,
        tolerance: float = 1e-3,
        n_points: int = 1000
    ) -> Tuple[bool, float, float]:
        """
        Verify fundamental theorem: ∫_C F·dr = f(B) - f(A).
        
        Args:
            vector_field: Vector field F = ∇f
            potential: Potential function f
            curve: Curve from A to B
            tolerance: Acceptable error
            n_points: Integration points
            
        Returns:
            Tuple of (theorem_holds, integral_value, endpoint_difference)
        """
        # Calculate line integral
        integral_result = VectorLineIntegral.integrate(
            vector_field, curve, n_points
        )
        integral_value = integral_result.value
        
        # Calculate f(B) - f(A)
        point_A = curve.evaluate(curve.t_start)
        point_B = curve.evaluate(curve.t_end)
        
        endpoint_diff = FundamentalTheoremLineIntegrals.evaluate_by_endpoints(
            potential,
            point_A.to_tuple(),
            point_B.to_tuple()
        )
        
        # Check if they match
        difference = abs(integral_value - endpoint_diff)
        theorem_holds = difference < tolerance
        
        return theorem_holds, integral_value, endpoint_diff


# ============================================================================
# CURVE GENERATORS
# ============================================================================

class CurveGenerator:
    """Generate common parametric curves for testing."""
    
    @staticmethod
    def line_segment(
        point_A: Tuple[float, float, float],
        point_B: Tuple[float, float, float]
    ) -> Curve:
        """
        Straight line from A to B.
        
        r(t) = A + t(B - A), t ∈ [0,1]
        """
        x0, y0, z0 = point_A
        x1, y1, z1 = point_B
        
        return Curve(
            lambda t: (
                x0 + t * (x1 - x0),
                y0 + t * (y1 - y0),
                z0 + t * (z1 - z0)
            ),
            0, 1
        )
    
    @staticmethod
    def circle_xy(
        center: Tuple[float, float, float],
        radius: float
    ) -> Curve:
        """
        Circle in xy-plane.
        
        r(t) = (cx + r*cos(t), cy + r*sin(t), cz), t ∈ [0, 2π]
        """
        cx, cy, cz = center
        
        return Curve(
            lambda t: (
                cx + radius * math.cos(t),
                cy + radius * math.sin(t),
                cz
            ),
            0, 2 * math.pi
        )
    
    @staticmethod
    def helix(
        radius: float,
        pitch: float,
        turns: float = 1.0
    ) -> Curve:
        """
        Helix curve.
        
        r(t) = (r*cos(t), r*sin(t), (pitch/2π)*t), t ∈ [0, 2π*turns]
        """
        return Curve(
            lambda t: (
                radius * math.cos(t),
                radius * math.sin(t),
                (pitch / (2 * math.pi)) * t
            ),
            0, 2 * math.pi * turns
        )
    
    @staticmethod
    def parabolic_path(
        start: Tuple[float, float, float],
        end: Tuple[float, float, float],
        height: float
    ) -> Curve:
        """
        Parabolic path from start to end with given peak height.
        
        Useful for testing path independence.
        """
        x0, y0, z0 = start
        x1, y1, z1 = end
        
        return Curve(
            lambda t: (
                x0 + t * (x1 - x0),
                y0 + t * (y1 - y0),
                z0 + t * (z1 - z0) + 4 * height * t * (1 - t)
            ),
            0, 1
        )


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def line_integral_scalar(
    scalar_field: ScalarField,
    curve: Curve,
    n_points: int = 1000
) -> float:
    """Quick scalar line integral."""
    result = ScalarLineIntegral.integrate(scalar_field, curve, n_points)
    return result.value


def line_integral_vector(
    vector_field: VectorField,
    curve: Curve,
    n_points: int = 1000
) -> float:
    """Quick vector line integral (work)."""
    result = VectorLineIntegral.integrate(vector_field, curve, n_points)
    return result.value


def circulation(
    vector_field: VectorField,
    closed_curve: Curve,
    n_points: int = 1000
) -> float:
    """Quick circulation calculation."""
    return VectorLineIntegral.circulation(vector_field, closed_curve, n_points)
