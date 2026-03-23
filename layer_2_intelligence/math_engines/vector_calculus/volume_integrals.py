"""
Module 176: Volume Integrals & Theorems

Provides triple integration over 3D regions and the fundamental theorems
of vector calculus: Divergence Theorem, Stokes' Theorem, and Green's Theorem.

Classes:
    Region3D: 3D region defined by bounds
    TripleIntegral: Compute triple integrals
    DivergenceTheorem: Verify ∭(∇·F)dV = ∬F·n dS
    StokesTheorem: Verify ∬(∇×F)·n dS = ∮F·dr
    GreensTheorem: Verify ∮P dx + Q dy = ∬(∂Q/∂x - ∂P/∂y) dA
    RegionGenerator: Generate common 3D regions

Usage:
    # Triple integral
    region = RegionGenerator.box((0,0,0), (1,1,1))
    integral = TripleIntegral.integrate(scalar_field, region, n_x=30)
    
    # Divergence Theorem
    div_thm = DivergenceTheorem(vector_field, closed_surface, region)
    result = div_thm.verify(n_vol=30, n_surf=30)
"""

import sys
import os
from typing import Callable, Tuple, List, Optional
from dataclasses import dataclass
import math

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from vector_calculus.vector_fields import (
    Vector3D, Point3D, ScalarField, VectorField
)
from vector_calculus.line_integrals import Curve, VectorLineIntegral
from vector_calculus.surface_integrals import Surface, VectorSurfaceIntegral


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class TripleIntegralResult:
    """Result of a triple integral computation"""
    value: float
    volume: float
    num_samples_x: int
    num_samples_y: int
    num_samples_z: int
    method: str = "midpoint"


@dataclass
class TheoremVerificationResult:
    """Result of theorem verification"""
    volume_integral: float  # LHS of theorem
    surface_integral: float  # RHS of theorem
    difference: float
    relative_error: float
    verified: bool
    tolerance: float


# ============================================================================
# 3D REGION DEFINITION
# ============================================================================

class Region3D:
    """
    Represents a 3D region for triple integration.
    
    Region can be defined in several ways:
    1. Rectangular box: x ∈ [x_min, x_max], y ∈ [y_min, y_max], z ∈ [z_min, z_max]
    2. General region: z bounds can depend on (x,y), y bounds on x
    
    For general regions:
        x ∈ [x_min, x_max]
        y ∈ [y_min(x), y_max(x)]
        z ∈ [z_min(x,y), z_max(x,y)]
    """
    
    def __init__(
        self,
        x_min: float,
        x_max: float,
        y_min: Callable[[float], float] | float,
        y_max: Callable[[float], float] | float,
        z_min: Callable[[float, float], float] | float,
        z_max: Callable[[float, float], float] | float
    ):
        self.x_min = x_min
        self.x_max = x_max
        
        # Convert constants to functions
        if isinstance(y_min, (int, float)):
            self.y_min = lambda x: float(y_min)
        else:
            self.y_min = y_min
            
        if isinstance(y_max, (int, float)):
            self.y_max = lambda x: float(y_max)
        else:
            self.y_max = y_max
            
        if isinstance(z_min, (int, float)):
            self.z_min = lambda x, y: float(z_min)
        else:
            self.z_min = z_min
            
        if isinstance(z_max, (int, float)):
            self.z_max = lambda x, y: float(z_max)
        else:
            self.z_max = z_max
    
    def contains(self, x: float, y: float, z: float) -> bool:
        """Check if point is inside region"""
        if not (self.x_min <= x <= self.x_max):
            return False
        if not (self.y_min(x) <= y <= self.y_max(x)):
            return False
        if not (self.z_min(x, y) <= z <= self.z_max(x, y)):
            return False
        return True
    
    def volume(self, n_x: int = 50, n_y: int = 50, n_z: int = 50) -> float:
        """Compute volume of region using triple integral of 1"""
        constant_field = ScalarField(lambda x, y, z: 1.0)
        result = TripleIntegral.integrate(
            constant_field, self, n_x, n_y, n_z
        )
        return result.value


# ============================================================================
# TRIPLE INTEGRATION
# ============================================================================

class TripleIntegral:
    """Compute triple integrals over 3D regions"""
    
    @staticmethod
    def integrate(
        scalar_field: ScalarField,
        region: Region3D,
        n_x: int = 30,
        n_y: int = 30,
        n_z: int = 30
    ) -> TripleIntegralResult:
        """
        Compute triple integral ∭_R f(x,y,z) dV
        
        Uses midpoint rule for numerical integration.
        
        Args:
            scalar_field: Function f(x,y,z) to integrate
            region: 3D region of integration
            n_x, n_y, n_z: Number of subdivisions in each direction
            
        Returns:
            TripleIntegralResult with value and metadata
        """
        integral_sum = 0.0
        volume = 0.0
        
        dx = (region.x_max - region.x_min) / n_x
        
        for i in range(n_x):
            x = region.x_min + (i + 0.5) * dx
            
            y_min = region.y_min(x)
            y_max = region.y_max(x)
            dy = (y_max - y_min) / n_y if y_max > y_min else 0
            
            for j in range(n_y):
                if dy == 0:
                    continue
                    
                y = y_min + (j + 0.5) * dy
                
                z_min = region.z_min(x, y)
                z_max = region.z_max(x, y)
                dz = (z_max - z_min) / n_z if z_max > z_min else 0
                
                for k in range(n_z):
                    if dz == 0:
                        continue
                        
                    z = z_min + (k + 0.5) * dz
                    
                    # Evaluate integrand
                    f_val = scalar_field.evaluate(x, y, z)
                    
                    # Add contribution
                    dV = dx * dy * dz
                    integral_sum += f_val * dV
                    volume += dV
        
        return TripleIntegralResult(
            value=integral_sum,
            volume=volume,
            num_samples_x=n_x,
            num_samples_y=n_y,
            num_samples_z=n_z,
            method="midpoint"
        )


# ============================================================================
# DIVERGENCE THEOREM
# ============================================================================

class DivergenceTheorem:
    """
    Divergence Theorem (Gauss's Theorem):
    
    ∭_V (∇·F) dV = ∬_S F·n dS
    
    The flux of a vector field through a closed surface equals
    the integral of the divergence over the enclosed volume.
    """
    
    def __init__(
        self,
        vector_field: VectorField,
        closed_surface: Surface,
        region: Region3D
    ):
        """
        Args:
            vector_field: Vector field F
            closed_surface: Closed surface S bounding the region
            region: Volume V enclosed by surface
        """
        self.vector_field = vector_field
        self.surface = closed_surface
        self.region = region
    
    def volume_integral(
        self,
        n_x: int = 30,
        n_y: int = 30,
        n_z: int = 30,
        h: float = 1e-6
    ) -> float:
        """
        Compute left side: ∭_V (∇·F) dV
        
        Args:
            n_x, n_y, n_z: Grid resolution
            h: Step size for divergence calculation
            
        Returns:
            Value of volume integral
        """
        # Create scalar field from divergence
        def divergence_func(x, y, z):
            return self.vector_field.divergence(x, y, z, h)
        
        div_field = ScalarField(divergence_func)
        
        result = TripleIntegral.integrate(
            div_field, self.region, n_x, n_y, n_z
        )
        
        return result.value
    
    def surface_integral(self, n_u: int = 40, n_v: int = 40) -> float:
        """
        Compute right side: ∬_S F·n dS
        
        Args:
            n_u, n_v: Surface grid resolution
            
        Returns:
            Value of surface integral (outward flux)
        """
        flux = VectorSurfaceIntegral.outward_flux(
            self.vector_field, self.surface, n_u, n_v
        )
        return flux
    
    def verify(
        self,
        n_vol: int = 30,
        n_surf: int = 40,
        tolerance: float = 0.1,
        h: float = 1e-6
    ) -> TheoremVerificationResult:
        """
        Verify the Divergence Theorem
        
        Args:
            n_vol: Volume grid resolution (used for n_x, n_y, n_z)
            n_surf: Surface grid resolution (used for n_u, n_v)
            tolerance: Relative error tolerance for verification
            h: Step size for derivatives
            
        Returns:
            TheoremVerificationResult
        """
        vol_int = self.volume_integral(n_vol, n_vol, n_vol, h)
        surf_int = self.surface_integral(n_surf, n_surf)
        
        difference = abs(vol_int - surf_int)
        
        # Use maximum to avoid division by zero
        max_val = max(abs(vol_int), abs(surf_int), 1e-10)
        relative_error = difference / max_val
        
        verified = relative_error < tolerance
        
        return TheoremVerificationResult(
            volume_integral=vol_int,
            surface_integral=surf_int,
            difference=difference,
            relative_error=relative_error,
            verified=verified,
            tolerance=tolerance
        )


# ============================================================================
# STOKES' THEOREM
# ============================================================================

class StokesTheorem:
    """
    Stokes' Theorem:
    
    ∬_S (∇×F)·n dS = ∮_C F·dr
    
    The flux of the curl through a surface equals the circulation
    around the boundary curve.
    """
    
    def __init__(
        self,
        vector_field: VectorField,
        surface: Surface,
        boundary_curve: Curve
    ):
        """
        Args:
            vector_field: Vector field F
            surface: Surface S
            boundary_curve: Boundary curve C of surface (oriented consistently)
        """
        self.vector_field = vector_field
        self.surface = surface
        self.boundary = boundary_curve
    
    def surface_integral(
        self,
        n_u: int = 40,
        n_v: int = 40,
        h: float = 1e-6
    ) -> float:
        """
        Compute left side: ∬_S (∇×F)·n dS
        
        Args:
            n_u, n_v: Surface grid resolution
            h: Step size for curl calculation
            
        Returns:
            Value of surface integral
        """
        # Create vector field from curl
        def curl_field_func(x, y, z):
            curl = self.vector_field.curl(x, y, z, h)
            return (curl.x, curl.y, curl.z)
        
        curl_field = VectorField(curl_field_func)
        
        # Compute flux of curl through surface
        result = VectorSurfaceIntegral.flux(
            curl_field, self.surface, n_u, n_v, outward=True
        )
        
        return result.value
    
    def line_integral(self, n_points: int = 500) -> float:
        """
        Compute right side: ∮_C F·dr
        
        Args:
            n_points: Number of points for line integral
            
        Returns:
            Value of circulation around boundary
        """
        circulation = VectorLineIntegral.circulation(
            self.vector_field, self.boundary, n_points
        )
        return circulation
    
    def verify(
        self,
        n_surf: int = 40,
        n_curve: int = 500,
        tolerance: float = 0.15,
        h: float = 1e-6
    ) -> TheoremVerificationResult:
        """
        Verify Stokes' Theorem
        
        Args:
            n_surf: Surface grid resolution
            n_curve: Number of points on boundary curve
            tolerance: Relative error tolerance
            h: Step size for curl
            
        Returns:
            TheoremVerificationResult
        """
        surf_int = self.surface_integral(n_surf, n_surf, h)
        line_int = self.line_integral(n_curve)
        
        difference = abs(surf_int - line_int)
        max_val = max(abs(surf_int), abs(line_int), 1e-10)
        relative_error = difference / max_val
        
        verified = relative_error < tolerance
        
        return TheoremVerificationResult(
            volume_integral=surf_int,  # Using same field names
            surface_integral=line_int,
            difference=difference,
            relative_error=relative_error,
            verified=verified,
            tolerance=tolerance
        )


# ============================================================================
# GREEN'S THEOREM
# ============================================================================

class GreensTheorem:
    """
    Green's Theorem (2D special case of Stokes):
    
    ∮_C P dx + Q dy = ∬_R (∂Q/∂x - ∂P/∂y) dA
    
    Relates line integral around closed curve in plane to
    double integral over enclosed region.
    """
    
    def __init__(
        self,
        P: Callable[[float, float], float],
        Q: Callable[[float, float], float],
        boundary_curve: Curve,
        region_2d: Tuple[float, float, float, float]  # x_min, x_max, y_min, y_max
    ):
        """
        Args:
            P: Function P(x, y) (coefficient of dx)
            Q: Function Q(x, y) (coefficient of dy)
            boundary_curve: Boundary curve C (in xy-plane, z=0)
            region_2d: Rectangular region (x_min, x_max, y_min, y_max)
        """
        self.P = P
        self.Q = Q
        self.boundary = boundary_curve
        self.x_min, self.x_max, self.y_min, self.y_max = region_2d
    
    def line_integral(self, n_points: int = 500) -> float:
        """
        Compute right side: ∮_C F·dr
        
        Args:
            n_points: Number of points for line integral
            
        Returns:
            Value of circulation around boundary
        """
        # Create vector field F = (P, Q, 0) for Green's theorem
        F = VectorField(lambda x, y, z: (self.P(x, y), self.Q(x, y), 0.0))
        
        circulation = VectorLineIntegral.circulation(F, self.boundary, n_points)
        return circulation
    
    def area_integral(
        self,
        n_x: int = 50,
        n_y: int = 50,
        h: float = 1e-6
    ) -> float:
        """
        Compute right side: ∬_R (∂Q/∂x - ∂P/∂y) dA
        
        Args:
            n_x, n_y: Grid resolution
            h: Step size for partial derivatives
            
        Returns:
            Value of area integral
        """
        integral_sum = 0.0
        
        dx = (self.x_max - self.x_min) / n_x
        dy = (self.y_max - self.y_min) / n_y
        dA = dx * dy
        
        for i in range(n_x):
            x = self.x_min + (i + 0.5) * dx
            
            for j in range(n_y):
                y = self.y_min + (j + 0.5) * dy
                
                # Compute ∂Q/∂x
                Q_right = self.Q(x + h, y)
                Q_left = self.Q(x - h, y)
                dQ_dx = (Q_right - Q_left) / (2 * h)
                
                # Compute ∂P/∂y
                P_up = self.P(x, y + h)
                P_down = self.P(x, y - h)
                dP_dy = (P_up - P_down) / (2 * h)
                
                # Add contribution
                integrand = dQ_dx - dP_dy
                integral_sum += integrand * dA
        
        return integral_sum
    
    def verify(
        self,
        n_curve: int = 500,
        n_area: int = 50,
        tolerance: float = 0.1,
        h: float = 1e-6
    ) -> TheoremVerificationResult:
        """
        Verify Green's Theorem
        
        Args:
            n_curve: Number of points on boundary
            n_area: Grid resolution for area integral
            tolerance: Relative error tolerance
            h: Step size for derivatives
            
        Returns:
            TheoremVerificationResult
        """
        line_int = self.line_integral(n_curve)
        area_int = self.area_integral(n_area, n_area, h)
        
        difference = abs(line_int - area_int)
        max_val = max(abs(line_int), abs(area_int), 1e-10)
        relative_error = difference / max_val
        
        verified = relative_error < tolerance
        
        return TheoremVerificationResult(
            volume_integral=area_int,
            surface_integral=line_int,
            difference=difference,
            relative_error=relative_error,
            verified=verified,
            tolerance=tolerance
        )


# ============================================================================
# REGION GENERATORS
# ============================================================================

class RegionGenerator:
    """Generate common 3D regions for volume integration"""
    
    @staticmethod
    def box(
        corner1: Tuple[float, float, float],
        corner2: Tuple[float, float, float]
    ) -> Region3D:
        """
        Create rectangular box region
        
        Args:
            corner1: (x_min, y_min, z_min)
            corner2: (x_max, y_max, z_max)
            
        Returns:
            Region3D for box
        """
        x_min, y_min, z_min = corner1
        x_max, y_max, z_max = corner2
        
        return Region3D(x_min, x_max, y_min, y_max, z_min, z_max)
    
    @staticmethod
    def sphere(center: Tuple[float, float, float], radius: float) -> Region3D:
        """
        Create spherical region
        
        Region: x² + y² + z² ≤ r²
        
        Args:
            center: (cx, cy, cz)
            radius: Sphere radius
            
        Returns:
            Region3D for sphere
        """
        cx, cy, cz = center
        r = radius
        
        # x ∈ [cx-r, cx+r]
        # y ∈ [cy - √(r² - (x-cx)²), cy + √(r² - (x-cx)²)]
        # z ∈ [cz - √(r² - (x-cx)² - (y-cy)²), cz + √(r² - (x-cx)² - (y-cy)²)]
        
        def y_min(x):
            dx2 = (x - cx)**2
            if dx2 > r**2:
                return cy
            return cy - math.sqrt(r**2 - dx2)
        
        def y_max(x):
            dx2 = (x - cx)**2
            if dx2 > r**2:
                return cy
            return cy + math.sqrt(r**2 - dx2)
        
        def z_min(x, y):
            dx2 = (x - cx)**2
            dy2 = (y - cy)**2
            sum_sq = dx2 + dy2
            if sum_sq > r**2:
                return cz
            return cz - math.sqrt(r**2 - sum_sq)
        
        def z_max(x, y):
            dx2 = (x - cx)**2
            dy2 = (y - cy)**2
            sum_sq = dx2 + dy2
            if sum_sq > r**2:
                return cz
            return cz + math.sqrt(r**2 - sum_sq)
        
        return Region3D(cx - r, cx + r, y_min, y_max, z_min, z_max)
    
    @staticmethod
    def cylinder(
        center: Tuple[float, float, float],
        radius: float,
        height: float,
        axis: str = 'z'
    ) -> Region3D:
        """
        Create cylindrical region
        
        Args:
            center: (cx, cy, cz) - center of base
            radius: Cylinder radius
            height: Cylinder height
            axis: 'x', 'y', or 'z' for cylinder axis
            
        Returns:
            Region3D for cylinder
        """
        cx, cy, cz = center
        r = radius
        h = height
        
        if axis == 'z':
            # x² + y² ≤ r², z ∈ [cz, cz+h]
            def y_min(x):
                dx2 = (x - cx)**2
                if dx2 > r**2:
                    return cy
                return cy - math.sqrt(r**2 - dx2)
            
            def y_max(x):
                dx2 = (x - cx)**2
                if dx2 > r**2:
                    return cy
                return cy + math.sqrt(r**2 - dx2)
            
            return Region3D(
                cx - r, cx + r,
                y_min, y_max,
                cz, cz + h
            )
        
        elif axis == 'y':
            # x² + z² ≤ r², y ∈ [cy, cy+h]
            def z_min(x, y):
                dx2 = (x - cx)**2
                if dx2 > r**2:
                    return cz
                return cz - math.sqrt(r**2 - dx2)
            
            def z_max(x, y):
                dx2 = (x - cx)**2
                if dx2 > r**2:
                    return cz
                return cz + math.sqrt(r**2 - dx2)
            
            return Region3D(
                cx - r, cx + r,
                cy, cy + h,
                z_min, z_max
            )
        
        else:  # axis == 'x'
            # y² + z² ≤ r², x ∈ [cx, cx+h]
            def z_min(x, y):
                dy2 = (y - cy)**2
                if dy2 > r**2:
                    return cz
                return cz - math.sqrt(r**2 - dy2)
            
            def z_max(x, y):
                dy2 = (y - cy)**2
                if dy2 > r**2:
                    return cz
                return cz + math.sqrt(r**2 - dy2)
            
            return Region3D(
                cx, cx + h,
                cy - r, cy + r,
                z_min, z_max
            )
    
    @staticmethod
    def cone(
        apex: Tuple[float, float, float],
        base_radius: float,
        height: float
    ) -> Region3D:
        """
        Create conical region (apex at bottom)
        
        Cone: x² + y² ≤ (r/h × z)², z ∈ [0, h]
        
        Args:
            apex: (ax, ay, az) - apex location
            base_radius: Radius at top
            height: Height from apex to base
            
        Returns:
            Region3D for cone
        """
        ax, ay, az = apex
        r = base_radius
        h = height
        
        def y_min(x):
            return ay - r
        
        def y_max(x):
            return ay + r
        
        def z_min(x, y):
            # Radius at this (x,y) determines minimum z
            dx2 = (x - ax)**2
            dy2 = (y - ay)**2
            rho = math.sqrt(dx2 + dy2)
            
            if rho > r:
                return az + h  # Outside base
            
            # z ≥ (h/r) × rho
            return az + (h / r) * rho
        
        def z_max(x, y):
            return az + h
        
        return Region3D(
            ax - r, ax + r,
            y_min, y_max,
            z_min, z_max
        )


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def triple_integral(
    scalar_field: ScalarField,
    region: Region3D,
    n_x: int = 30,
    n_y: int = 30,
    n_z: int = 30
) -> float:
    """
    Convenience function for triple integral
    
    Returns just the value (not full result object)
    """
    result = TripleIntegral.integrate(scalar_field, region, n_x, n_y, n_z)
    return result.value


def verify_divergence_theorem(
    vector_field: VectorField,
    closed_surface: Surface,
    region: Region3D,
    n_vol: int = 30,
    n_surf: int = 40,
    tolerance: float = 0.1
) -> bool:
    """
    Convenience function to verify Divergence Theorem
    
    Returns True if theorem is verified within tolerance
    """
    theorem = DivergenceTheorem(vector_field, closed_surface, region)
    result = theorem.verify(n_vol, n_surf, tolerance)
    return result.verified


def verify_stokes_theorem(
    vector_field: VectorField,
    surface: Surface,
    boundary_curve: Curve,
    n_surf: int = 40,
    n_curve: int = 500,
    tolerance: float = 0.15
) -> bool:
    """
    Convenience function to verify Stokes' Theorem
    
    Returns True if theorem is verified within tolerance
    """
    theorem = StokesTheorem(vector_field, surface, boundary_curve)
    result = theorem.verify(n_surf, n_curve, tolerance)
    return result.verified


def verify_greens_theorem(
    P: Callable[[float, float], float],
    Q: Callable[[float, float], float],
    boundary_curve: Curve,
    region_2d: Tuple[float, float, float, float],
    n_curve: int = 500,
    n_area: int = 50,
    tolerance: float = 0.1
) -> bool:
    """
    Convenience function to verify Green's Theorem
    
    Returns True if theorem is verified within tolerance
    """
    theorem = GreensTheorem(P, Q, boundary_curve, region_2d)
    result = theorem.verify(n_curve, n_area, tolerance)
    return result.verified
