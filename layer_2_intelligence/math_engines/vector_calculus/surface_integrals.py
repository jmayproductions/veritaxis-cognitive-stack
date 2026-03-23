"""
Module 175: Surface Integrals & Flux

Provides surface integral calculations for scalar and vector fields, including:
- Surface parameterization
- Surface area calculation
- Flux integrals through surfaces
- Oriented surfaces
- Surface element computations

Mathematical foundations:
- Scalar surface integral: ∬_S f dS
- Vector surface integral (flux): ∬_S F·n dS
- Surface parameterization: r(u,v) = (x(u,v), y(u,v), z(u,v))
- Normal vector: n = (∂r/∂u × ∂r/∂v) / |∂r/∂u × ∂r/∂v|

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

from core.intelligence.vector_calculus.vector_fields import (
    Point3D, Vector3D, ScalarField, VectorField
)


# ============================================================================
# TYPE DEFINITIONS
# ============================================================================

# Parametric surface: (u,v) → (x(u,v), y(u,v), z(u,v))
ParametricSurface = Callable[[float, float], Tuple[float, float, float]]


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class Surface:
    """
    Parametric surface in 3D space.
    
    Represents a surface S parameterized as r(u,v) = (x(u,v), y(u,v), z(u,v))
    for (u,v) in [u_min, u_max] × [v_min, v_max].
    """
    
    parametric_func: ParametricSurface
    u_min: float
    u_max: float
    v_min: float
    v_max: float
    
    def evaluate(self, u: float, v: float) -> Point3D:
        """Evaluate surface at parameters (u, v)."""
        x, y, z = self.parametric_func(u, v)
        return Point3D(x, y, z)
    
    def partial_u(self, u: float, v: float, h: float = 1e-6) -> Vector3D:
        """
        Calculate ∂r/∂u at (u,v).
        
        Uses central difference approximation.
        
        Args:
            u, v: Parameter values
            h: Step size
            
        Returns:
            Partial derivative ∂r/∂u
        """
        if u - h < self.u_min or u + h > self.u_max:
            # Use forward/backward difference at boundaries
            r1 = Point3D(*self.parametric_func(u, v))
            r2 = Point3D(*self.parametric_func(min(u + h, self.u_max), v))
            delta_u = min(u + h, self.u_max) - u
            if delta_u == 0:
                delta_u = h
            return Vector3D(
                (r2.x - r1.x) / delta_u,
                (r2.y - r1.y) / delta_u,
                (r2.z - r1.z) / delta_u
            )
        
        r_plus = Point3D(*self.parametric_func(u + h, v))
        r_minus = Point3D(*self.parametric_func(u - h, v))
        
        return Vector3D(
            (r_plus.x - r_minus.x) / (2 * h),
            (r_plus.y - r_minus.y) / (2 * h),
            (r_plus.z - r_minus.z) / (2 * h)
        )
    
    def partial_v(self, u: float, v: float, h: float = 1e-6) -> Vector3D:
        """
        Calculate ∂r/∂v at (u,v).
        
        Args:
            u, v: Parameter values
            h: Step size
            
        Returns:
            Partial derivative ∂r/∂v
        """
        if v - h < self.v_min or v + h > self.v_max:
            # Use forward/backward difference at boundaries
            r1 = Point3D(*self.parametric_func(u, v))
            r2 = Point3D(*self.parametric_func(u, min(v + h, self.v_max)))
            delta_v = min(v + h, self.v_max) - v
            if delta_v == 0:
                delta_v = h
            return Vector3D(
                (r2.x - r1.x) / delta_v,
                (r2.y - r1.y) / delta_v,
                (r2.z - r1.z) / delta_v
            )
        
        r_plus = Point3D(*self.parametric_func(u, v + h))
        r_minus = Point3D(*self.parametric_func(u, v - h))
        
        return Vector3D(
            (r_plus.x - r_minus.x) / (2 * h),
            (r_plus.y - r_minus.y) / (2 * h),
            (r_plus.z - r_minus.z) / (2 * h)
        )
    
    def normal_vector(
        self,
        u: float,
        v: float,
        normalized: bool = True,
        h: float = 1e-6
    ) -> Vector3D:
        """
        Calculate normal vector to surface at (u,v).
        
        n = ∂r/∂u × ∂r/∂v
        
        Args:
            u, v: Parameter values
            normalized: If True, return unit normal
            h: Step size for partial derivatives
            
        Returns:
            Normal vector (unit vector if normalized=True)
        """
        ru = self.partial_u(u, v, h)
        rv = self.partial_v(u, v, h)
        
        # Cross product
        normal = ru.cross(rv)
        
        if normalized and normal.magnitude() > 1e-10:
            return normal.normalize()
        
        return normal
    
    def surface_element(self, u: float, v: float, h: float = 1e-6) -> float:
        """
        Calculate surface area element |∂r/∂u × ∂r/∂v| at (u,v).
        
        dS = |∂r/∂u × ∂r/∂v| du dv
        
        Args:
            u, v: Parameter values
            h: Step size
            
        Returns:
            Magnitude of surface element
        """
        normal = self.normal_vector(u, v, normalized=False, h=h)
        return normal.magnitude()
    
    def area(self, n_u: int = 100, n_v: int = 100) -> float:
        """
        Calculate total surface area.
        
        A = ∬_S dS = ∬_D |∂r/∂u × ∂r/∂v| du dv
        
        Args:
            n_u, n_v: Number of subdivisions in u and v
            
        Returns:
            Surface area
        """
        du = (self.u_max - self.u_min) / n_u
        dv = (self.v_max - self.v_min) / n_v
        
        area = 0.0
        
        for i in range(n_u):
            for j in range(n_v):
                u = self.u_min + (i + 0.5) * du
                v = self.v_min + (j + 0.5) * dv
                
                dS = self.surface_element(u, v)
                area += dS * du * dv
        
        return area


@dataclass
class SurfaceIntegralResult:
    """Result from a surface integral calculation."""
    
    value: float  # Integral value
    surface_area: float  # Total surface area
    num_samples_u: int  # Subdivisions in u
    num_samples_v: int  # Subdivisions in v
    method: str  # Integration method


# ============================================================================
# SURFACE INTEGRALS - SCALAR FIELDS
# ============================================================================

class ScalarSurfaceIntegral:
    """
    Surface integral of scalar field over surface.
    
    ∬_S f dS = ∬_D f(r(u,v)) |∂r/∂u × ∂r/∂v| du dv
    
    Applications:
    - Mass of surface with variable density
    - Surface-weighted averages
    """
    
    @staticmethod
    def integrate(
        scalar_field: ScalarField,
        surface: Surface,
        n_u: int = 100,
        n_v: int = 100
    ) -> SurfaceIntegralResult:
        """
        Compute surface integral ∬_S f dS.
        
        Uses midpoint rule for numerical integration.
        
        Args:
            scalar_field: Scalar field f(x,y,z)
            surface: Surface S to integrate over
            n_u, n_v: Number of subdivisions
            
        Returns:
            Surface integral result
        """
        du = (surface.u_max - surface.u_min) / n_u
        dv = (surface.v_max - surface.v_min) / n_v
        
        integral = 0.0
        total_area = 0.0
        
        for i in range(n_u):
            for j in range(n_v):
                # Midpoint of cell
                u = surface.u_min + (i + 0.5) * du
                v = surface.v_min + (j + 0.5) * dv
                
                # Evaluate surface and field
                point = surface.evaluate(u, v)
                f_value = scalar_field.evaluate(point.x, point.y, point.z)
                
                # Surface element
                dS = surface.surface_element(u, v)
                
                # Add contribution
                integral += f_value * dS * du * dv
                total_area += dS * du * dv
        
        return SurfaceIntegralResult(
            value=integral,
            surface_area=total_area,
            num_samples_u=n_u,
            num_samples_v=n_v,
            method="midpoint"
        )


# ============================================================================
# SURFACE INTEGRALS - VECTOR FIELDS (FLUX)
# ============================================================================

class VectorSurfaceIntegral:
    """
    Surface integral of vector field (flux integral).
    
    ∬_S F·n dS = ∬_D F(r(u,v))·(∂r/∂u × ∂r/∂v) du dv
    
    Applications:
    - Flux of fluid through surface
    - Electric/magnetic flux
    - Heat flow
    """
    
    @staticmethod
    def flux(
        vector_field: VectorField,
        surface: Surface,
        n_u: int = 100,
        n_v: int = 100,
        outward: bool = True
    ) -> SurfaceIntegralResult:
        """
        Compute flux ∬_S F·n dS.
        
        Args:
            vector_field: Vector field F(x,y,z)
            surface: Surface S
            n_u, n_v: Number of subdivisions
            outward: If True, use outward-pointing normal
            
        Returns:
            Flux integral result
        """
        du = (surface.u_max - surface.u_min) / n_u
        dv = (surface.v_max - surface.v_min) / n_v
        
        flux = 0.0
        total_area = 0.0
        
        for i in range(n_u):
            for j in range(n_v):
                u = surface.u_min + (i + 0.5) * du
                v = surface.v_min + (j + 0.5) * dv
                
                # Evaluate surface
                point = surface.evaluate(u, v)
                
                # Normal vector (not normalized - includes dS)
                normal = surface.normal_vector(u, v, normalized=False)
                
                # Flip if inward normal desired
                if not outward:
                    normal = -normal
                
                # Evaluate vector field
                F = vector_field.evaluate(point.x, point.y, point.z)
                
                # F·n dS = F·(∂r/∂u × ∂r/∂v) du dv
                flux += F.dot(normal) * du * dv
                total_area += normal.magnitude() * du * dv
        
        return SurfaceIntegralResult(
            value=flux,
            surface_area=total_area,
            num_samples_u=n_u,
            num_samples_v=n_v,
            method="midpoint"
        )
    
    @staticmethod
    def outward_flux(
        vector_field: VectorField,
        closed_surface: Surface,
        n_u: int = 100,
        n_v: int = 100
    ) -> float:
        """
        Compute outward flux through closed surface.
        
        For closed surfaces, positive flux = net outflow.
        
        Args:
            vector_field: Vector field F
            closed_surface: Closed surface
            n_u, n_v: Subdivisions
            
        Returns:
            Outward flux value
        """
        result = VectorSurfaceIntegral.flux(
            vector_field, closed_surface, n_u, n_v, outward=True
        )
        return result.value


# ============================================================================
# SURFACE GENERATORS
# ============================================================================

class SurfaceGenerator:
    """Generate common parametric surfaces for testing."""
    
    @staticmethod
    def plane(
        point: Tuple[float, float, float],
        normal: Tuple[float, float, float],
        width: float = 2.0,
        height: float = 2.0
    ) -> Surface:
        """
        Rectangular plane through point with given normal.
        
        Creates a plane perpendicular to normal vector.
        """
        px, py, pz = point
        nx, ny, nz = normal
        
        # Normalize normal
        n_mag = math.sqrt(nx**2 + ny**2 + nz**2)
        nx, ny, nz = nx/n_mag, ny/n_mag, nz/n_mag
        
        # Find two perpendicular vectors in the plane
        # First tangent vector
        if abs(nx) < 0.9:
            t1x, t1y, t1z = 1, 0, 0
        else:
            t1x, t1y, t1z = 0, 1, 0
        
        # Cross product to get perpendicular vector
        t2x = t1y * nz - t1z * ny
        t2y = t1z * nx - t1x * nz
        t2z = t1x * ny - t1y * nx
        
        # Normalize
        t2_mag = math.sqrt(t2x**2 + t2y**2 + t2z**2)
        t2x, t2y, t2z = t2x/t2_mag, t2y/t2_mag, t2z/t2_mag
        
        # Cross product of normal and t2 to get t1
        t1x = ny * t2z - nz * t2y
        t1y = nz * t2x - nx * t2z
        t1z = nx * t2y - ny * t2x
        
        def plane_func(u: float, v: float) -> Tuple[float, float, float]:
            return (
                px + u * t1x + v * t2x,
                py + u * t1y + v * t2y,
                pz + u * t1z + v * t2z
            )
        
        return Surface(plane_func, -width/2, width/2, -height/2, height/2)
    
    @staticmethod
    def sphere(
        center: Tuple[float, float, float],
        radius: float
    ) -> Surface:
        """
        Sphere centered at point with given radius.
        
        Parameterization:
        x = cx + r*sin(φ)*cos(θ)
        y = cy + r*sin(φ)*sin(θ)
        z = cz + r*cos(φ)
        
        where φ ∈ [0,π] (polar angle), θ ∈ [0,2π] (azimuthal angle)
        """
        cx, cy, cz = center
        
        def sphere_func(phi: float, theta: float) -> Tuple[float, float, float]:
            return (
                cx + radius * math.sin(phi) * math.cos(theta),
                cy + radius * math.sin(phi) * math.sin(theta),
                cz + radius * math.cos(phi)
            )
        
        return Surface(sphere_func, 0, math.pi, 0, 2*math.pi)
    
    @staticmethod
    def cylinder(
        center: Tuple[float, float, float],
        radius: float,
        height: float,
        axis: str = 'z'
    ) -> Surface:
        """
        Cylindrical surface (lateral surface only).
        
        Args:
            center: Center of base
            radius: Cylinder radius
            height: Cylinder height
            axis: 'x', 'y', or 'z' (cylinder axis)
        """
        cx, cy, cz = center
        
        if axis == 'z':
            def cylinder_func(theta: float, z: float) -> Tuple[float, float, float]:
                return (
                    cx + radius * math.cos(theta),
                    cy + radius * math.sin(theta),
                    cz + z
                )
            return Surface(cylinder_func, 0, 2*math.pi, 0, height)
        
        elif axis == 'y':
            def cylinder_func(theta: float, y: float) -> Tuple[float, float, float]:
                return (
                    cx + radius * math.cos(theta),
                    cy + y,
                    cz + radius * math.sin(theta)
                )
            return Surface(cylinder_func, 0, 2*math.pi, 0, height)
        
        else:  # axis == 'x'
            def cylinder_func(theta: float, x: float) -> Tuple[float, float, float]:
                return (
                    cx + x,
                    cy + radius * math.cos(theta),
                    cz + radius * math.sin(theta)
                )
            return Surface(cylinder_func, 0, 2*math.pi, 0, height)
    
    @staticmethod
    def paraboloid(
        vertex: Tuple[float, float, float],
        a: float = 1.0,
        b: float = 1.0,
        max_radius: float = 2.0
    ) -> Surface:
        """
        Elliptic paraboloid z = a*x² + b*y².
        
        Parameterization using polar coordinates.
        """
        vx, vy, vz = vertex
        
        def paraboloid_func(r: float, theta: float) -> Tuple[float, float, float]:
            x = r * math.cos(theta)
            y = r * math.sin(theta)
            z = a * x**2 + b * y**2
            return (vx + x, vy + y, vz + z)
        
        return Surface(paraboloid_func, 0, max_radius, 0, 2*math.pi)
    
    @staticmethod
    def torus(
        center: Tuple[float, float, float],
        major_radius: float,
        minor_radius: float
    ) -> Surface:
        """
        Torus (donut shape).
        
        Args:
            center: Center point
            major_radius: Distance from center to tube center (R)
            minor_radius: Tube radius (r)
        """
        cx, cy, cz = center
        R = major_radius
        r = minor_radius
        
        def torus_func(u: float, v: float) -> Tuple[float, float, float]:
            return (
                cx + (R + r * math.cos(v)) * math.cos(u),
                cy + (R + r * math.cos(v)) * math.sin(u),
                cz + r * math.sin(v)
            )
        
        return Surface(torus_func, 0, 2*math.pi, 0, 2*math.pi)
    
    @staticmethod
    def cone(
        apex: Tuple[float, float, float],
        base_radius: float,
        height: float
    ) -> Surface:
        """
        Cone lateral surface.
        
        Args:
            apex: Cone apex (tip)
            base_radius: Radius of base circle
            height: Cone height
        """
        ax, ay, az = apex
        
        def cone_func(theta: float, t: float) -> Tuple[float, float, float]:
            # t ∈ [0,1]: t=0 is apex, t=1 is base
            r = t * base_radius
            z = -t * height
            return (
                ax + r * math.cos(theta),
                ay + r * math.sin(theta),
                az + z
            )
        
        return Surface(cone_func, 0, 2*math.pi, 0, 1)


# ============================================================================
# ORIENTED SURFACES
# ============================================================================

class OrientedSurface:
    """
    Surface with specified orientation (normal direction).
    
    Orientation is important for flux calculations:
    - Closed surfaces typically use outward-pointing normals
    - Open surfaces require choice of normal direction
    """
    
    def __init__(self, surface: Surface, outward: bool = True):
        """
        Initialize oriented surface.
        
        Args:
            surface: Underlying surface
            outward: True for outward normal, False for inward
        """
        self.surface = surface
        self.outward = outward
    
    def flux(
        self,
        vector_field: VectorField,
        n_u: int = 100,
        n_v: int = 100
    ) -> float:
        """Calculate flux with specified orientation."""
        result = VectorSurfaceIntegral.flux(
            vector_field,
            self.surface,
            n_u,
            n_v,
            outward=self.outward
        )
        return result.value


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def surface_integral_scalar(
    scalar_field: ScalarField,
    surface: Surface,
    n_u: int = 100,
    n_v: int = 100
) -> float:
    """Quick scalar surface integral."""
    result = ScalarSurfaceIntegral.integrate(scalar_field, surface, n_u, n_v)
    return result.value


def flux(
    vector_field: VectorField,
    surface: Surface,
    n_u: int = 100,
    n_v: int = 100,
    outward: bool = True
) -> float:
    """Quick flux calculation."""
    result = VectorSurfaceIntegral.flux(vector_field, surface, n_u, n_v, outward)
    return result.value


def surface_area(surface: Surface, n_u: int = 100, n_v: int = 100) -> float:
    """Quick surface area calculation."""
    return surface.area(n_u, n_v)
