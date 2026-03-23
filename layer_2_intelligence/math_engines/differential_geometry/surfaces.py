"""
Module 186: Surfaces & Manifolds
Advanced Mathematical Analysis System - Differential Geometry Subsystem

This module implements differential geometry of surfaces in 3D space:
- Parametric surfaces: r(u,v) = (x(u,v), y(u,v), z(u,v))
- First fundamental form: I = E du² + 2F du dv + G dv²
- Second fundamental form: II = L du² + 2M du dv + N dv²
- Gaussian curvature: K = (LN - M²)/(EG - F²)
- Mean curvature: H = (EN + GL - 2FM)/(2(EG - F²))
- Principal curvatures: κ₁, κ₂
- Surface normals and tangent planes

Features:
- Pure Python implementation with zero dependencies
- Numerical partial derivatives
- Complete curvature analysis
- Special surfaces (sphere, cylinder, torus, etc.)

Mathematical Foundations:
- First fundamental form: Metric tensor for surface
- Second fundamental form: Curvature information
- Gaussian curvature: Intrinsic curvature (K = κ₁κ₂)
- Mean curvature: H = (κ₁ + κ₂)/2
- Normal vector: n = r_u × r_v / ||r_u × r_v||

Author: Veritaxis Framework
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import List, Tuple, Callable, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.intelligence.differential_geometry.curves_3d import Point3D


@dataclass
class FundamentalForms:
    """
    First and second fundamental forms.
    
    First form (metric): I = E du² + 2F du dv + G dv²
    Second form (curvature): II = L du² + 2M du dv + N dv²
    """
    E: float  # <r_u, r_u>
    F: float  # <r_u, r_v>
    G: float  # <r_v, r_v>
    L: float  # <r_uu, n>
    M: float  # <r_uv, n>
    N: float  # <r_vv, n>


@dataclass
class CurvatureData:
    """Surface curvature information."""
    gaussian: float  # K = (LN - M²)/(EG - F²)
    mean: float      # H = (EN + GL - 2FM)/(2(EG - F²))
    principal_1: float  # κ₁
    principal_2: float  # κ₂


class ParametricSurface:
    """
    Parametric surface in 3D: r(u,v) = (x(u,v), y(u,v), z(u,v))
    """
    
    def __init__(self, r: Callable[[float, float], Point3D], h: float = 1e-5):
        """
        Initialize parametric surface.
        
        Args:
            r: Function mapping (u, v) to Point3D
            h: Step size for numerical differentiation
        """
        self.r = r
        self.h = h
    
    def point(self, u: float, v: float) -> Point3D:
        """Evaluate surface at parameters (u, v)."""
        return self.r(u, v)
    
    def partial_u(self, u: float, v: float) -> Point3D:
        """
        Partial derivative with respect to u: ∂r/∂u
        
        Uses central differences: r_u ≈ (r(u+h,v) - r(u-h,v))/(2h)
        """
        r_plus = self.r(u + self.h, v)
        r_minus = self.r(u - self.h, v)
        return (r_plus - r_minus) * (1.0 / (2 * self.h))
    
    def partial_v(self, u: float, v: float) -> Point3D:
        """
        Partial derivative with respect to v: ∂r/∂v
        
        Uses central differences: r_v ≈ (r(u,v+h) - r(u,v-h))/(2h)
        """
        r_plus = self.r(u, v + self.h)
        r_minus = self.r(u, v - self.h)
        return (r_plus - r_minus) * (1.0 / (2 * self.h))
    
    def partial_uu(self, u: float, v: float) -> Point3D:
        """Second partial derivative: ∂²r/∂u²"""
        r_plus = self.r(u + self.h, v)
        r_0 = self.r(u, v)
        r_minus = self.r(u - self.h, v)
        return (r_plus - r_0 * 2 + r_minus) * (1.0 / (self.h ** 2))
    
    def partial_vv(self, u: float, v: float) -> Point3D:
        """Second partial derivative: ∂²r/∂v²"""
        r_plus = self.r(u, v + self.h)
        r_0 = self.r(u, v)
        r_minus = self.r(u, v - self.h)
        return (r_plus - r_0 * 2 + r_minus) * (1.0 / (self.h ** 2))
    
    def partial_uv(self, u: float, v: float) -> Point3D:
        """
        Mixed partial derivative: ∂²r/∂u∂v
        
        Uses central differences in both directions.
        """
        r_pp = self.r(u + self.h, v + self.h)
        r_pm = self.r(u + self.h, v - self.h)
        r_mp = self.r(u - self.h, v + self.h)
        r_mm = self.r(u - self.h, v - self.h)
        return (r_pp - r_pm - r_mp + r_mm) * (1.0 / (4 * self.h ** 2))
    
    def normal(self, u: float, v: float) -> Point3D:
        """
        Unit normal vector: n = (r_u × r_v) / ||r_u × r_v||
        
        Args:
            u, v: Surface parameters
            
        Returns:
            Unit normal vector
        """
        r_u = self.partial_u(u, v)
        r_v = self.partial_v(u, v)
        n = r_u.cross(r_v)
        return n.normalize()


class SurfaceCurvature:
    """
    Curvature analysis for parametric surfaces.
    """
    
    def __init__(self, surface: ParametricSurface):
        """Initialize with parametric surface."""
        self.surface = surface
    
    def fundamental_forms(self, u: float, v: float) -> FundamentalForms:
        """
        Compute first and second fundamental forms.
        
        First form coefficients:
        - E = <r_u, r_u>
        - F = <r_u, r_v>
        - G = <r_v, r_v>
        
        Second form coefficients:
        - L = <r_uu, n>
        - M = <r_uv, n>
        - N = <r_vv, n>
        
        Args:
            u, v: Surface parameters
            
        Returns:
            FundamentalForms with E, F, G, L, M, N
        """
        # First partials
        r_u = self.surface.partial_u(u, v)
        r_v = self.surface.partial_v(u, v)
        
        # Second partials
        r_uu = self.surface.partial_uu(u, v)
        r_vv = self.surface.partial_vv(u, v)
        r_uv = self.surface.partial_uv(u, v)
        
        # Normal vector
        n = self.surface.normal(u, v)
        
        # First fundamental form
        E = r_u.dot(r_u)
        F = r_u.dot(r_v)
        G = r_v.dot(r_v)
        
        # Second fundamental form
        L = r_uu.dot(n)
        M = r_uv.dot(n)
        N = r_vv.dot(n)
        
        return FundamentalForms(E, F, G, L, M, N)
    
    def gaussian_curvature(self, u: float, v: float) -> float:
        """
        Gaussian curvature: K = (LN - M²)/(EG - F²)
        
        Gaussian curvature is an intrinsic property (independent of embedding).
        
        Args:
            u, v: Surface parameters
            
        Returns:
            Gaussian curvature K
        """
        forms = self.fundamental_forms(u, v)
        
        numerator = forms.L * forms.N - forms.M ** 2
        denominator = forms.E * forms.G - forms.F ** 2
        
        if abs(denominator) < 1e-15:
            return 0.0
        
        return numerator / denominator
    
    def mean_curvature(self, u: float, v: float) -> float:
        """
        Mean curvature: H = (EN + GL - 2FM)/(2(EG - F²))
        
        Mean curvature is extrinsic (depends on embedding).
        
        Args:
            u, v: Surface parameters
            
        Returns:
            Mean curvature H
        """
        forms = self.fundamental_forms(u, v)
        
        numerator = forms.E * forms.N + forms.G * forms.L - 2 * forms.F * forms.M
        denominator = 2 * (forms.E * forms.G - forms.F ** 2)
        
        if abs(denominator) < 1e-15:
            return 0.0
        
        return numerator / denominator
    
    def principal_curvatures(self, u: float, v: float) -> Tuple[float, float]:
        """
        Principal curvatures κ₁ and κ₂.
        
        Related to Gaussian and mean curvature:
        - K = κ₁ κ₂
        - H = (κ₁ + κ₂)/2
        
        Solving: κ² - 2Hκ + K = 0
        κ = H ± √(H² - K)
        
        Args:
            u, v: Surface parameters
            
        Returns:
            (κ₁, κ₂) with κ₁ ≥ κ₂
        """
        K = self.gaussian_curvature(u, v)
        H = self.mean_curvature(u, v)
        
        # Discriminant
        disc = H ** 2 - K
        
        if disc < 0:
            # Complex curvatures (shouldn't happen for real surfaces)
            disc = 0
        
        sqrt_disc = disc ** 0.5
        
        kappa_1 = H + sqrt_disc
        kappa_2 = H - sqrt_disc
        
        return (kappa_1, kappa_2)
    
    def curvature_analysis(self, u: float, v: float) -> CurvatureData:
        """
        Complete curvature analysis.
        
        Args:
            u, v: Surface parameters
            
        Returns:
            CurvatureData with K, H, κ₁, κ₂
        """
        K = self.gaussian_curvature(u, v)
        H = self.mean_curvature(u, v)
        kappa_1, kappa_2 = self.principal_curvatures(u, v)
        
        return CurvatureData(K, H, kappa_1, kappa_2)


class SpecialSurfaces:
    """
    Factory for common parametric surfaces.
    """
    
    @staticmethod
    def sphere(radius: float = 1.0, center: Point3D = None) -> ParametricSurface:
        """
        Sphere: r(u,v) = R(sin(u)cos(v), sin(u)sin(v), cos(u))
        
        Parameters: u ∈ [0, π], v ∈ [0, 2π]
        
        Args:
            radius: Sphere radius
            center: Center point (default: origin)
            
        Returns:
            Sphere surface
        """
        if center is None:
            center = Point3D(0, 0, 0)
        
        def r(u: float, v: float) -> Point3D:
            import math
            return Point3D(
                center.x + radius * math.sin(u) * math.cos(v),
                center.y + radius * math.sin(u) * math.sin(v),
                center.z + radius * math.cos(u)
            )
        
        return ParametricSurface(r)
    
    @staticmethod
    def plane(normal: Point3D = None, distance: float = 0.0) -> ParametricSurface:
        """
        Plane: r(u,v) = (u, v, 0) for z = 0 plane
        
        Args:
            normal: Normal vector (default: z-axis)
            distance: Distance from origin
            
        Returns:
            Plane surface
        """
        def r(u: float, v: float) -> Point3D:
            return Point3D(u, v, distance)
        
        return ParametricSurface(r)
    
    @staticmethod
    def cylinder(radius: float = 1.0, axis: str = 'z') -> ParametricSurface:
        """
        Circular cylinder.
        
        Args:
            radius: Cylinder radius
            axis: Axis of cylinder ('x', 'y', or 'z')
            
        Returns:
            Cylinder surface
        """
        def r(u: float, v: float) -> Point3D:
            import math
            if axis == 'z':
                return Point3D(radius * math.cos(u), radius * math.sin(u), v)
            elif axis == 'y':
                return Point3D(radius * math.cos(u), v, radius * math.sin(u))
            else:  # 'x'
                return Point3D(v, radius * math.cos(u), radius * math.sin(u))
        
        return ParametricSurface(r)
    
    @staticmethod
    def torus(major_radius: float = 2.0, minor_radius: float = 1.0) -> ParametricSurface:
        """
        Torus: r(u,v) = ((R + r cos(v))cos(u), (R + r cos(v))sin(u), r sin(v))
        
        Args:
            major_radius: Distance from origin to tube center (R)
            minor_radius: Tube radius (r)
            
        Returns:
            Torus surface
        """
        R = major_radius
        r = minor_radius
        
        def surface_r(u: float, v: float) -> Point3D:
            import math
            return Point3D(
                (R + r * math.cos(v)) * math.cos(u),
                (R + r * math.cos(v)) * math.sin(u),
                r * math.sin(v)
            )
        
        return ParametricSurface(surface_r)
    
    @staticmethod
    def paraboloid(a: float = 1.0) -> ParametricSurface:
        """
        Paraboloid: z = a(x² + y²)
        
        Args:
            a: Scaling parameter
            
        Returns:
            Paraboloid surface
        """
        def r(u: float, v: float) -> Point3D:
            import math
            # Use polar coordinates: u = r, v = θ
            x = u * math.cos(v)
            y = u * math.sin(v)
            z = a * (x**2 + y**2)
            return Point3D(x, y, z)
        
        return ParametricSurface(r)


class SurfaceAnalysis:
    """
    Unified interface for surface analysis.
    """
    
    def __init__(self, surface: ParametricSurface):
        """Initialize with surface."""
        self.surface = surface
        self.curvature = SurfaceCurvature(surface)
    
    def evaluate(self, u: float, v: float) -> Point3D:
        """Evaluate surface at (u, v)."""
        return self.surface.point(u, v)
    
    def normal(self, u: float, v: float) -> Point3D:
        """Unit normal vector."""
        return self.surface.normal(u, v)
    
    def tangent_u(self, u: float, v: float) -> Point3D:
        """Tangent vector in u-direction."""
        return self.surface.partial_u(u, v)
    
    def tangent_v(self, u: float, v: float) -> Point3D:
        """Tangent vector in v-direction."""
        return self.surface.partial_v(u, v)
    
    def fundamental_forms(self, u: float, v: float) -> FundamentalForms:
        """Compute fundamental forms."""
        return self.curvature.fundamental_forms(u, v)
    
    def gaussian_curvature(self, u: float, v: float) -> float:
        """Gaussian curvature K."""
        return self.curvature.gaussian_curvature(u, v)
    
    def mean_curvature(self, u: float, v: float) -> float:
        """Mean curvature H."""
        return self.curvature.mean_curvature(u, v)
    
    def principal_curvatures(self, u: float, v: float) -> Tuple[float, float]:
        """Principal curvatures (κ₁, κ₂)."""
        return self.curvature.principal_curvatures(u, v)
    
    def curvature_data(self, u: float, v: float) -> CurvatureData:
        """Complete curvature analysis."""
        return self.curvature.curvature_analysis(u, v)


# Example usage
if __name__ == "__main__":
    import math
    
    print("Module 186: Surfaces & Manifolds")
    print("=" * 60)
    
    # Create a sphere
    sphere = SpecialSurfaces.sphere(radius=1.0)
    analysis = SurfaceAnalysis(sphere)
    
    u, v = math.pi/4, math.pi/4
    
    print(f"\n1. Sphere (R=1) at u=π/4, v=π/4")
    point = analysis.evaluate(u, v)
    print(f"   Position: ({point.x:.4f}, {point.y:.4f}, {point.z:.4f})")
    
    normal = analysis.normal(u, v)
    print(f"   Normal: ({normal.x:.4f}, {normal.y:.4f}, {normal.z:.4f})")
    
    print(f"\n2. Fundamental Forms")
    forms = analysis.fundamental_forms(u, v)
    print(f"   First form:  E={forms.E:.4f}, F={forms.F:.4f}, G={forms.G:.4f}")
    print(f"   Second form: L={forms.L:.4f}, M={forms.M:.4f}, N={forms.N:.4f}")
    
    print(f"\n3. Curvature")
    curvature = analysis.curvature_data(u, v)
    print(f"   Gaussian K: {curvature.gaussian:.4f}")
    print(f"   Mean H: {curvature.mean:.4f}")
    print(f"   Principal: κ₁={curvature.principal_1:.4f}, κ₂={curvature.principal_2:.4f}")
    
    print("\n" + "=" * 60)
    print("Module 186 implementation complete!")
