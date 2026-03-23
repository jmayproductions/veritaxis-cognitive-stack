"""
Module 185: Curves in 3D Space
Advanced Mathematical Analysis System - Differential Geometry Subsystem

This module implements differential geometry of curves in 3D space:
- Parametric curves: r(t) = (x(t), y(t), z(t))
- Arc length computation: s = ∫ ||r'(t)|| dt
- Curvature: κ(t) measures rate of turning
- Torsion: τ(t) measures rate of twisting out of plane
- Frenet-Serret frame: Tangent (T), Normal (N), Binormal (B) vectors
- Geometric properties: radius of curvature, osculating plane, etc.

Features:
- Pure Python implementation with zero dependencies
- Numerical differentiation for derivatives
- Arc length parameterization
- Complete Frenet-Serret apparatus

Mathematical Foundations:
- Tangent: T = r' / ||r'||
- Curvature: κ = ||r' × r''|| / ||r'||³
- Normal: N = T' / ||T'||
- Binormal: B = T × N
- Torsion: τ = -(B' · N)

Author: Veritaxis Framework
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import List, Tuple, Callable, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


@dataclass
class Point3D:
    """Point in 3D space."""
    x: float
    y: float
    z: float
    
    def __add__(self, other: 'Point3D') -> 'Point3D':
        """Vector addition."""
        return Point3D(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other: 'Point3D') -> 'Point3D':
        """Vector subtraction."""
        return Point3D(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar: float) -> 'Point3D':
        """Scalar multiplication."""
        return Point3D(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def __rmul__(self, scalar: float) -> 'Point3D':
        """Right scalar multiplication."""
        return self.__mul__(scalar)
    
    def dot(self, other: 'Point3D') -> float:
        """Dot product."""
        return self.x * other.x + self.y * other.y + self.z * other.z
    
    def cross(self, other: 'Point3D') -> 'Point3D':
        """Cross product."""
        return Point3D(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )
    
    def norm(self) -> float:
        """Euclidean norm."""
        return (self.x**2 + self.y**2 + self.z**2) ** 0.5
    
    def normalize(self) -> 'Point3D':
        """Return unit vector."""
        n = self.norm()
        if n < 1e-15:
            return Point3D(0, 0, 0)
        return Point3D(self.x / n, self.y / n, self.z / n)
    
    def to_list(self) -> List[float]:
        """Convert to list."""
        return [self.x, self.y, self.z]


@dataclass
class FrenetFrame:
    """
    Frenet-Serret frame at a point on a curve.
    
    T: Unit tangent vector
    N: Unit normal vector
    B: Unit binormal vector
    """
    T: Point3D
    N: Point3D
    B: Point3D
    curvature: float
    torsion: float


class ParametricCurve:
    """
    Parametric curve in 3D space: r(t) = (x(t), y(t), z(t))
    """
    
    def __init__(self, r: Callable[[float], Point3D], h: float = 1e-5):
        """
        Initialize parametric curve.
        
        Args:
            r: Function mapping parameter t to Point3D
            h: Step size for numerical differentiation
        """
        self.r = r
        self.h = h
    
    def point(self, t: float) -> Point3D:
        """Evaluate curve at parameter t."""
        return self.r(t)
    
    def derivative(self, t: float, order: int = 1) -> Point3D:
        """
        Compute derivative using central differences.
        
        Args:
            t: Parameter value
            order: Derivative order (1, 2, or 3)
            
        Returns:
            Derivative vector
        """
        if order == 1:
            # r'(t) ≈ (r(t+h) - r(t-h)) / (2h)
            r_plus = self.r(t + self.h)
            r_minus = self.r(t - self.h)
            return (r_plus - r_minus) * (1.0 / (2 * self.h))
        
        elif order == 2:
            # r''(t) ≈ (r(t+h) - 2r(t) + r(t-h)) / h²
            r_plus = self.r(t + self.h)
            r_t = self.r(t)
            r_minus = self.r(t - self.h)
            return (r_plus - r_t * 2 + r_minus) * (1.0 / (self.h**2))
        
        elif order == 3:
            # r'''(t) ≈ (r(t+2h) - 2r(t+h) + 2r(t-h) - r(t-2h)) / (2h³)
            r_2plus = self.r(t + 2*self.h)
            r_plus = self.r(t + self.h)
            r_minus = self.r(t - self.h)
            r_2minus = self.r(t - 2*self.h)
            return (r_2plus - r_plus * 2 + r_minus * 2 - r_2minus) * (1.0 / (2 * self.h**3))
        
        else:
            raise ValueError(f"Order {order} not supported")
    
    def velocity(self, t: float) -> Point3D:
        """Velocity vector: r'(t)"""
        return self.derivative(t, order=1)
    
    def acceleration(self, t: float) -> Point3D:
        """Acceleration vector: r''(t)"""
        return self.derivative(t, order=2)
    
    def speed(self, t: float) -> float:
        """Speed: ||r'(t)||"""
        v = self.velocity(t)
        return v.norm()
    
    def arc_length(self, t0: float, t1: float, n_steps: int = 1000) -> float:
        """
        Compute arc length: s = ∫[t0,t1] ||r'(t)|| dt
        
        Uses trapezoidal rule for integration.
        
        Args:
            t0: Start parameter
            t1: End parameter
            n_steps: Number of integration steps
            
        Returns:
            Arc length
        """
        dt = (t1 - t0) / n_steps
        length = 0.0
        
        # Trapezoidal rule
        for i in range(n_steps):
            t_curr = t0 + i * dt
            t_next = t_curr + dt
            
            speed_curr = self.speed(t_curr)
            speed_next = self.speed(t_next)
            
            length += 0.5 * (speed_curr + speed_next) * dt
        
        return length


class CurvatureAnalysis:
    """
    Curvature and torsion analysis for 3D curves.
    """
    
    def __init__(self, curve: ParametricCurve):
        """Initialize with parametric curve."""
        self.curve = curve
    
    def curvature(self, t: float) -> float:
        """
        Compute curvature: κ = ||r' × r''|| / ||r'||³
        
        Args:
            t: Parameter value
            
        Returns:
            Curvature
        """
        r_prime = self.curve.velocity(t)
        r_double_prime = self.curve.acceleration(t)
        
        numerator = r_prime.cross(r_double_prime).norm()
        denominator = r_prime.norm() ** 3
        
        if denominator < 1e-15:
            return 0.0
        
        return numerator / denominator
    
    def radius_of_curvature(self, t: float) -> float:
        """
        Radius of curvature: ρ = 1/κ
        
        Args:
            t: Parameter value
            
        Returns:
            Radius of curvature (∞ if κ = 0)
        """
        kappa = self.curvature(t)
        if abs(kappa) < 1e-15:
            return float('inf')
        return 1.0 / kappa
    
    def torsion(self, t: float) -> float:
        """
        Compute torsion: τ = (r' × r'') · r''' / ||r' × r''||²
        
        Torsion measures how much the curve twists out of its osculating plane.
        
        Args:
            t: Parameter value
            
        Returns:
            Torsion
        """
        r_prime = self.curve.velocity(t)
        r_double_prime = self.curve.acceleration(t)
        r_triple_prime = self.curve.derivative(t, order=3)
        
        cross = r_prime.cross(r_double_prime)
        numerator = cross.dot(r_triple_prime)
        denominator = cross.norm() ** 2
        
        if denominator < 1e-15:
            return 0.0
        
        return numerator / denominator
    
    def frenet_frame(self, t: float) -> FrenetFrame:
        """
        Compute Frenet-Serret frame {T, N, B} at parameter t.
        
        T = r' / ||r'|| (unit tangent)
        N = T' / ||T'|| (unit normal)
        B = T × N (unit binormal)
        
        Args:
            t: Parameter value
            
        Returns:
            FrenetFrame with T, N, B, curvature, torsion
        """
        # Unit tangent
        r_prime = self.curve.velocity(t)
        T = r_prime.normalize()
        
        # Compute curvature and torsion
        kappa = self.curvature(t)
        tau = self.torsion(t)
        
        # Unit normal (from derivative of tangent)
        # T' ≈ (T(t+h) - T(t-h)) / (2h)
        h = self.curve.h
        T_plus = self.curve.velocity(t + h).normalize()
        T_minus = self.curve.velocity(t - h).normalize()
        T_prime = (T_plus - T_minus) * (1.0 / (2 * h))
        
        N = T_prime.normalize()
        
        # Unit binormal
        B = T.cross(N)
        
        return FrenetFrame(T, N, B, kappa, tau)


class SpecialCurves:
    """
    Factory for common parametric curves.
    """
    
    @staticmethod
    def helix(radius: float = 1.0, pitch: float = 1.0) -> ParametricCurve:
        """
        Circular helix: r(t) = (R cos(t), R sin(t), ct)
        
        Args:
            radius: Radius of helix
            pitch: Vertical rise per 2π
            
        Returns:
            Helix curve
        """
        c = pitch / (2 * 3.14159265359)
        
        def r(t: float) -> Point3D:
            import math
            return Point3D(
                radius * math.cos(t),
                radius * math.sin(t),
                c * t
            )
        
        return ParametricCurve(r)
    
    @staticmethod
    def circle(radius: float = 1.0, center: Point3D = None) -> ParametricCurve:
        """
        Circle in xy-plane: r(t) = (R cos(t), R sin(t), 0)
        
        Args:
            radius: Circle radius
            center: Center point (default: origin)
            
        Returns:
            Circle curve
        """
        if center is None:
            center = Point3D(0, 0, 0)
        
        def r(t: float) -> Point3D:
            import math
            return Point3D(
                center.x + radius * math.cos(t),
                center.y + radius * math.sin(t),
                center.z
            )
        
        return ParametricCurve(r)
    
    @staticmethod
    def line(point: Point3D, direction: Point3D) -> ParametricCurve:
        """
        Straight line: r(t) = p + t*d
        
        Args:
            point: Point on line
            direction: Direction vector
            
        Returns:
            Line curve
        """
        def r(t: float) -> Point3D:
            return point + direction * t
        
        return ParametricCurve(r)
    
    @staticmethod
    def viviani_curve() -> ParametricCurve:
        """
        Viviani's curve (intersection of sphere and cylinder).
        
        r(t) = (cos²(t), cos(t)sin(t), sin(t))
        
        Returns:
            Viviani curve
        """
        def r(t: float) -> Point3D:
            import math
            c = math.cos(t)
            s = math.sin(t)
            return Point3D(c * c, c * s, s)
        
        return ParametricCurve(r)


class CurveAnalysis:
    """
    Unified interface for curve analysis.
    """
    
    def __init__(self, curve: ParametricCurve):
        """Initialize with curve."""
        self.curve = curve
        self.curvature_analysis = CurvatureAnalysis(curve)
    
    def evaluate(self, t: float) -> Point3D:
        """Evaluate curve at t."""
        return self.curve.point(t)
    
    def tangent(self, t: float) -> Point3D:
        """Unit tangent vector."""
        return self.curve.velocity(t).normalize()
    
    def velocity(self, t: float) -> Point3D:
        """Velocity vector."""
        return self.curve.velocity(t)
    
    def speed(self, t: float) -> float:
        """Speed."""
        return self.curve.speed(t)
    
    def arc_length(self, t0: float, t1: float, n_steps: int = 1000) -> float:
        """Arc length from t0 to t1."""
        return self.curve.arc_length(t0, t1, n_steps)
    
    def curvature(self, t: float) -> float:
        """Curvature κ."""
        return self.curvature_analysis.curvature(t)
    
    def torsion(self, t: float) -> float:
        """Torsion τ."""
        return self.curvature_analysis.torsion(t)
    
    def frenet_frame(self, t: float) -> FrenetFrame:
        """Frenet-Serret frame."""
        return self.curvature_analysis.frenet_frame(t)
    
    def radius_of_curvature(self, t: float) -> float:
        """Radius of curvature ρ = 1/κ."""
        return self.curvature_analysis.radius_of_curvature(t)


# Example usage
if __name__ == "__main__":
    import math
    
    print("Module 185: Curves in 3D Space")
    print("=" * 60)
    
    # Create a helix
    helix = SpecialCurves.helix(radius=1.0, pitch=2*math.pi)
    analysis = CurveAnalysis(helix)
    
    t = math.pi / 4
    
    print(f"\n1. Helix at t = π/4")
    point = analysis.evaluate(t)
    print(f"   Position: ({point.x:.4f}, {point.y:.4f}, {point.z:.4f})")
    
    velocity = analysis.velocity(t)
    print(f"   Velocity: ({velocity.x:.4f}, {velocity.y:.4f}, {velocity.z:.4f})")
    
    speed = analysis.speed(t)
    print(f"   Speed: {speed:.4f}")
    
    print(f"\n2. Geometric Properties")
    kappa = analysis.curvature(t)
    tau = analysis.torsion(t)
    print(f"   Curvature κ: {kappa:.4f}")
    print(f"   Torsion τ: {tau:.4f}")
    print(f"   Radius of curvature: {analysis.radius_of_curvature(t):.4f}")
    
    print(f"\n3. Frenet-Serret Frame")
    frame = analysis.frenet_frame(t)
    print(f"   Tangent T: ({frame.T.x:.4f}, {frame.T.y:.4f}, {frame.T.z:.4f})")
    print(f"   Normal N:  ({frame.N.x:.4f}, {frame.N.y:.4f}, {frame.N.z:.4f})")
    print(f"   Binormal B: ({frame.B.x:.4f}, {frame.B.y:.4f}, {frame.B.z:.4f})")
    
    print(f"\n4. Arc Length")
    length = analysis.arc_length(0, 2*math.pi)
    print(f"   Arc length (0 to 2π): {length:.4f}")
    
    print("\n" + "=" * 60)
    print("Module 185 implementation complete!")
