"""
Module 177: Curvilinear Coordinates

Provides cylindrical and spherical coordinate systems with transformations
and differential operators (gradient, divergence, curl, Laplacian).

Classes:
    CylindricalCoordinates: Cylindrical coordinate system (r, θ, z)
    SphericalCoordinates: Spherical coordinate system (ρ, θ, φ)
    OrthogonalCoordinates: General orthogonal curvilinear coordinates
    CoordinateTransform: Coordinate transformation utilities

Usage:
    # Cylindrical coordinates
    cyl = CylindricalCoordinates()
    x, y, z = cyl.to_cartesian(r=2, theta=math.pi/4, z=1)
    grad = cyl.gradient(scalar_field, r=2, theta=math.pi/4, z=1)
    
    # Spherical coordinates
    sph = SphericalCoordinates()
    x, y, z = sph.to_cartesian(rho=3, theta=math.pi/6, phi=math.pi/3)
    div = sph.divergence(vector_field, rho=3, theta=math.pi/6, phi=math.pi/3)
"""

import sys
import os
from typing import Callable, Tuple, Optional
from dataclasses import dataclass
import math

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from vector_calculus.vector_fields import Vector3D, Point3D, ScalarField, VectorField


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class CylindricalVector:
    """Vector in cylindrical coordinates (r, θ, z)"""
    r: float  # Radial component
    theta: float  # Angular component
    z: float  # Vertical component
    
    def to_tuple(self) -> Tuple[float, float, float]:
        return (self.r, self.theta, self.z)


@dataclass
class SphericalVector:
    """Vector in spherical coordinates (ρ, θ, φ)"""
    rho: float  # Radial component
    theta: float  # Azimuthal component
    phi: float  # Polar component
    
    def to_tuple(self) -> Tuple[float, float, float]:
        return (self.rho, self.theta, self.phi)


# ============================================================================
# CYLINDRICAL COORDINATES
# ============================================================================

class CylindricalCoordinates:
    """
    Cylindrical coordinate system (r, θ, z)
    
    Coordinates:
        r ≥ 0: radial distance from z-axis
        θ ∈ [0, 2π): azimuthal angle
        z: height
    
    Transformation to Cartesian:
        x = r cos(θ)
        y = r sin(θ)
        z = z
    
    Scale factors:
        h_r = 1
        h_θ = r
        h_z = 1
    """
    
    def __init__(self):
        self.name = "Cylindrical"
    
    # ------------------------------------------------------------------------
    # COORDINATE TRANSFORMATIONS
    # ------------------------------------------------------------------------
    
    def to_cartesian(
        self,
        r: float,
        theta: float,
        z: float
    ) -> Tuple[float, float, float]:
        """
        Convert cylindrical to Cartesian coordinates
        
        Args:
            r: Radial distance
            theta: Azimuthal angle (radians)
            z: Height
            
        Returns:
            (x, y, z) in Cartesian coordinates
        """
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        return (x, y, z)
    
    def from_cartesian(
        self,
        x: float,
        y: float,
        z: float
    ) -> Tuple[float, float, float]:
        """
        Convert Cartesian to cylindrical coordinates
        
        Args:
            x, y, z: Cartesian coordinates
            
        Returns:
            (r, theta, z) in cylindrical coordinates
        """
        r = math.sqrt(x**2 + y**2)
        theta = math.atan2(y, x)
        if theta < 0:
            theta += 2 * math.pi
        return (r, theta, z)
    
    def vector_to_cartesian(
        self,
        v_r: float,
        v_theta: float,
        v_z: float,
        theta: float
    ) -> Tuple[float, float, float]:
        """
        Convert vector components from cylindrical to Cartesian
        
        Args:
            v_r, v_theta, v_z: Vector components in cylindrical
            theta: Azimuthal angle at the point
            
        Returns:
            (v_x, v_y, v_z) in Cartesian coordinates
        """
        v_x = v_r * math.cos(theta) - v_theta * math.sin(theta)
        v_y = v_r * math.sin(theta) + v_theta * math.cos(theta)
        return (v_x, v_y, v_z)
    
    def vector_from_cartesian(
        self,
        v_x: float,
        v_y: float,
        v_z: float,
        theta: float
    ) -> Tuple[float, float, float]:
        """
        Convert vector components from Cartesian to cylindrical
        
        Args:
            v_x, v_y, v_z: Vector components in Cartesian
            theta: Azimuthal angle at the point
            
        Returns:
            (v_r, v_theta, v_z) in cylindrical coordinates
        """
        v_r = v_x * math.cos(theta) + v_y * math.sin(theta)
        v_theta = -v_x * math.sin(theta) + v_y * math.cos(theta)
        return (v_r, v_theta, v_z)
    
    # ------------------------------------------------------------------------
    # SCALE FACTORS
    # ------------------------------------------------------------------------
    
    def scale_factors(self, r: float, theta: float, z: float) -> Tuple[float, float, float]:
        """
        Get scale factors (h_r, h_θ, h_z)
        
        For cylindrical: h_r = 1, h_θ = r, h_z = 1
        """
        return (1.0, r, 1.0)
    
    # ------------------------------------------------------------------------
    # GRADIENT
    # ------------------------------------------------------------------------
    
    def gradient(
        self,
        scalar_field: ScalarField,
        r: float,
        theta: float,
        z: float,
        h: float = 1e-6
    ) -> CylindricalVector:
        """
        Compute gradient in cylindrical coordinates
        
        ∇f = (∂f/∂r) e_r + (1/r)(∂f/∂θ) e_θ + (∂f/∂z) e_z
        
        Args:
            scalar_field: Scalar field f(x,y,z)
            r, theta, z: Cylindrical coordinates
            h: Step size for numerical derivatives
            
        Returns:
            CylindricalVector with gradient components
        """
        # Convert to Cartesian for evaluation
        x, y, z_cart = self.to_cartesian(r, theta, z)
        
        # Compute ∂f/∂r using central differences
        x_plus, y_plus, _ = self.to_cartesian(r + h, theta, z)
        x_minus, y_minus, _ = self.to_cartesian(r - h, theta, z)
        f_plus = scalar_field.evaluate(x_plus, y_plus, z)
        f_minus = scalar_field.evaluate(x_minus, y_minus, z)
        df_dr = (f_plus - f_minus) / (2 * h)
        
        # Compute ∂f/∂θ using central differences
        x_plus, y_plus, _ = self.to_cartesian(r, theta + h, z)
        x_minus, y_minus, _ = self.to_cartesian(r, theta - h, z)
        f_plus = scalar_field.evaluate(x_plus, y_plus, z)
        f_minus = scalar_field.evaluate(x_minus, y_minus, z)
        df_dtheta = (f_plus - f_minus) / (2 * h)
        
        # Compute ∂f/∂z
        f_plus = scalar_field.evaluate(x, y, z + h)
        f_minus = scalar_field.evaluate(x, y, z - h)
        df_dz = (f_plus - f_minus) / (2 * h)
        
        # Scale by metric factors
        grad_r = df_dr
        grad_theta = df_dtheta / r if r > 1e-10 else 0.0
        grad_z = df_dz
        
        return CylindricalVector(grad_r, grad_theta, grad_z)
    
    # ------------------------------------------------------------------------
    # DIVERGENCE
    # ------------------------------------------------------------------------
    
    def divergence(
        self,
        vector_field: VectorField,
        r: float,
        theta: float,
        z: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute divergence in cylindrical coordinates
        
        ∇·F = (1/r) ∂(r F_r)/∂r + (1/r) ∂F_θ/∂θ + ∂F_z/∂z
        
        Args:
            vector_field: Vector field F(x,y,z)
            r, theta, z: Cylindrical coordinates
            h: Step size for numerical derivatives
            
        Returns:
            Divergence at the point
        """
        # Helper to get cylindrical components at a point
        def get_cyl_components(r_val, theta_val, z_val):
            x, y, z_cart = self.to_cartesian(r_val, theta_val, z_val)
            F_cart = vector_field.evaluate(x, y, z_cart)
            return self.vector_from_cartesian(F_cart.x, F_cart.y, F_cart.z, theta_val)
        
        # Get current components
        F_r, F_theta, F_z = get_cyl_components(r, theta, z)
        
        # Compute ∂(r F_r)/∂r
        F_r_plus, _, _ = get_cyl_components(r + h, theta, z)
        F_r_minus, _, _ = get_cyl_components(r - h, theta, z)
        d_rFr_dr = ((r + h) * F_r_plus - (r - h) * F_r_minus) / (2 * h)
        
        # Compute ∂F_θ/∂θ
        _, F_theta_plus, _ = get_cyl_components(r, theta + h, z)
        _, F_theta_minus, _ = get_cyl_components(r, theta - h, z)
        dFtheta_dtheta = (F_theta_plus - F_theta_minus) / (2 * h)
        
        # Compute ∂F_z/∂z
        _, _, F_z_plus = get_cyl_components(r, theta, z + h)
        _, _, F_z_minus = get_cyl_components(r, theta, z - h)
        dFz_dz = (F_z_plus - F_z_minus) / (2 * h)
        
        # Combine with metric factors
        if r > 1e-10:
            div = (1.0 / r) * d_rFr_dr + (1.0 / r) * dFtheta_dtheta + dFz_dz
        else:
            div = dFz_dz
        
        return div
    
    # ------------------------------------------------------------------------
    # CURL
    # ------------------------------------------------------------------------
    
    def curl(
        self,
        vector_field: VectorField,
        r: float,
        theta: float,
        z: float,
        h: float = 1e-6
    ) -> CylindricalVector:
        """
        Compute curl in cylindrical coordinates
        
        ∇×F = [(1/r)(∂F_z/∂θ) - ∂F_θ/∂z] e_r
            + [∂F_r/∂z - ∂F_z/∂r] e_θ
            + [(1/r)(∂(r F_θ)/∂r) - (1/r)(∂F_r/∂θ)] e_z
        
        Args:
            vector_field: Vector field F(x,y,z)
            r, theta, z: Cylindrical coordinates
            h: Step size for numerical derivatives
            
        Returns:
            CylindricalVector with curl components
        """
        # Helper to get cylindrical components
        def get_cyl_components(r_val, theta_val, z_val):
            x, y, z_cart = self.to_cartesian(r_val, theta_val, z_val)
            F_cart = vector_field.evaluate(x, y, z_cart)
            return self.vector_from_cartesian(F_cart.x, F_cart.y, F_cart.z, theta_val)
        
        # Get components at nearby points
        F_r, F_theta, F_z = get_cyl_components(r, theta, z)
        
        # Compute ∂F_z/∂θ
        _, _, F_z_theta_plus = get_cyl_components(r, theta + h, z)
        _, _, F_z_theta_minus = get_cyl_components(r, theta - h, z)
        dFz_dtheta = (F_z_theta_plus - F_z_theta_minus) / (2 * h)
        
        # Compute ∂F_θ/∂z
        _, F_theta_z_plus, _ = get_cyl_components(r, theta, z + h)
        _, F_theta_z_minus, _ = get_cyl_components(r, theta, z - h)
        dFtheta_dz = (F_theta_z_plus - F_theta_z_minus) / (2 * h)
        
        # Compute ∂F_r/∂z
        F_r_z_plus, _, _ = get_cyl_components(r, theta, z + h)
        F_r_z_minus, _, _ = get_cyl_components(r, theta, z - h)
        dFr_dz = (F_r_z_plus - F_r_z_minus) / (2 * h)
        
        # Compute ∂F_z/∂r
        _, _, F_z_r_plus = get_cyl_components(r + h, theta, z)
        _, _, F_z_r_minus = get_cyl_components(r - h, theta, z)
        dFz_dr = (F_z_r_plus - F_z_r_minus) / (2 * h)
        
        # Compute ∂(r F_θ)/∂r
        _, F_theta_r_plus, _ = get_cyl_components(r + h, theta, z)
        _, F_theta_r_minus, _ = get_cyl_components(r - h, theta, z)
        d_rFtheta_dr = ((r + h) * F_theta_r_plus - (r - h) * F_theta_r_minus) / (2 * h)
        
        # Compute ∂F_r/∂θ
        F_r_theta_plus, _, _ = get_cyl_components(r, theta + h, z)
        F_r_theta_minus, _, _ = get_cyl_components(r, theta - h, z)
        dFr_dtheta = (F_r_theta_plus - F_r_theta_minus) / (2 * h)
        
        # Assemble curl components
        if r > 1e-10:
            curl_r = (1.0 / r) * dFz_dtheta - dFtheta_dz
            curl_theta = dFr_dz - dFz_dr
            curl_z = (1.0 / r) * d_rFtheta_dr - (1.0 / r) * dFr_dtheta
        else:
            curl_r = -dFtheta_dz
            curl_theta = dFr_dz
            curl_z = 0.0
        
        return CylindricalVector(curl_r, curl_theta, curl_z)
    
    # ------------------------------------------------------------------------
    # LAPLACIAN
    # ------------------------------------------------------------------------
    
    def laplacian(
        self,
        scalar_field: ScalarField,
        r: float,
        theta: float,
        z: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute Laplacian in cylindrical coordinates
        
        ∇²f = (1/r) ∂/∂r(r ∂f/∂r) + (1/r²) ∂²f/∂θ² + ∂²f/∂z²
        
        Args:
            scalar_field: Scalar field f(x,y,z)
            r, theta, z: Cylindrical coordinates
            h: Step size for numerical derivatives
            
        Returns:
            Laplacian at the point
        """
        x, y, z_cart = self.to_cartesian(r, theta, z)
        f_center = scalar_field.evaluate(x, y, z_cart)
        
        # Compute ∂²f/∂r²
        x_plus, y_plus, _ = self.to_cartesian(r + h, theta, z)
        x_minus, y_minus, _ = self.to_cartesian(r - h, theta, z)
        f_plus = scalar_field.evaluate(x_plus, y_plus, z_cart)
        f_minus = scalar_field.evaluate(x_minus, y_minus, z_cart)
        d2f_dr2 = (f_plus - 2 * f_center + f_minus) / (h**2)
        
        # Compute ∂f/∂r for the (1/r) ∂f/∂r term
        df_dr = (f_plus - f_minus) / (2 * h)
        
        # Compute ∂²f/∂θ²
        x_plus, y_plus, _ = self.to_cartesian(r, theta + h, z)
        x_minus, y_minus, _ = self.to_cartesian(r, theta - h, z)
        f_plus = scalar_field.evaluate(x_plus, y_plus, z_cart)
        f_minus = scalar_field.evaluate(x_minus, y_minus, z_cart)
        d2f_dtheta2 = (f_plus - 2 * f_center + f_minus) / (h**2)
        
        # Compute ∂²f/∂z²
        f_plus = scalar_field.evaluate(x, y, z_cart + h)
        f_minus = scalar_field.evaluate(x, y, z_cart - h)
        d2f_dz2 = (f_plus - 2 * f_center + f_minus) / (h**2)
        
        # Combine with metric factors
        if r > 1e-10:
            laplacian = d2f_dr2 + (1.0 / r) * df_dr + (1.0 / (r**2)) * d2f_dtheta2 + d2f_dz2
        else:
            laplacian = d2f_dz2
        
        return laplacian


# ============================================================================
# SPHERICAL COORDINATES
# ============================================================================

class SphericalCoordinates:
    """
    Spherical coordinate system (ρ, θ, φ)
    
    Coordinates:
        ρ ≥ 0: radial distance from origin
        θ ∈ [0, 2π): azimuthal angle (longitude)
        φ ∈ [0, π]: polar angle from z-axis (colatitude)
    
    Transformation to Cartesian:
        x = ρ sin(φ) cos(θ)
        y = ρ sin(φ) sin(θ)
        z = ρ cos(φ)
    
    Scale factors:
        h_ρ = 1
        h_θ = ρ sin(φ)
        h_φ = ρ
    """
    
    def __init__(self):
        self.name = "Spherical"
    
    # ------------------------------------------------------------------------
    # COORDINATE TRANSFORMATIONS
    # ------------------------------------------------------------------------
    
    def to_cartesian(
        self,
        rho: float,
        theta: float,
        phi: float
    ) -> Tuple[float, float, float]:
        """
        Convert spherical to Cartesian coordinates
        
        Args:
            rho: Radial distance
            theta: Azimuthal angle (radians)
            phi: Polar angle from z-axis (radians)
            
        Returns:
            (x, y, z) in Cartesian coordinates
        """
        x = rho * math.sin(phi) * math.cos(theta)
        y = rho * math.sin(phi) * math.sin(theta)
        z = rho * math.cos(phi)
        return (x, y, z)
    
    def from_cartesian(
        self,
        x: float,
        y: float,
        z: float
    ) -> Tuple[float, float, float]:
        """
        Convert Cartesian to spherical coordinates
        
        Args:
            x, y, z: Cartesian coordinates
            
        Returns:
            (rho, theta, phi) in spherical coordinates
        """
        rho = math.sqrt(x**2 + y**2 + z**2)
        
        if rho < 1e-10:
            return (0.0, 0.0, 0.0)
        
        theta = math.atan2(y, x)
        if theta < 0:
            theta += 2 * math.pi
        
        phi = math.acos(z / rho)
        
        return (rho, theta, phi)
    
    def scale_factors(self, rho: float, theta: float, phi: float) -> Tuple[float, float, float]:
        """
        Get scale factors (h_ρ, h_θ, h_φ)
        
        For spherical: h_ρ = 1, h_θ = ρ sin(φ), h_φ = ρ
        """
        return (1.0, rho * math.sin(phi), rho)
    
    # ------------------------------------------------------------------------
    # GRADIENT
    # ------------------------------------------------------------------------
    
    def gradient(
        self,
        scalar_field: ScalarField,
        rho: float,
        theta: float,
        phi: float,
        h: float = 1e-6
    ) -> SphericalVector:
        """
        Compute gradient in spherical coordinates
        
        ∇f = (∂f/∂ρ) e_ρ + (1/(ρ sin φ))(∂f/∂θ) e_θ + (1/ρ)(∂f/∂φ) e_φ
        
        Args:
            scalar_field: Scalar field f(x,y,z)
            rho, theta, phi: Spherical coordinates
            h: Step size for numerical derivatives
            
        Returns:
            SphericalVector with gradient components
        """
        x, y, z = self.to_cartesian(rho, theta, phi)
        
        # ∂f/∂ρ
        x_plus, y_plus, z_plus = self.to_cartesian(rho + h, theta, phi)
        x_minus, y_minus, z_minus = self.to_cartesian(rho - h, theta, phi)
        f_plus = scalar_field.evaluate(x_plus, y_plus, z_plus)
        f_minus = scalar_field.evaluate(x_minus, y_minus, z_minus)
        df_drho = (f_plus - f_minus) / (2 * h)
        
        # ∂f/∂θ
        x_plus, y_plus, z_plus = self.to_cartesian(rho, theta + h, phi)
        x_minus, y_minus, z_minus = self.to_cartesian(rho, theta - h, phi)
        f_plus = scalar_field.evaluate(x_plus, y_plus, z_plus)
        f_minus = scalar_field.evaluate(x_minus, y_minus, z_minus)
        df_dtheta = (f_plus - f_minus) / (2 * h)
        
        # ∂f/∂φ
        x_plus, y_plus, z_plus = self.to_cartesian(rho, theta, phi + h)
        x_minus, y_minus, z_minus = self.to_cartesian(rho, theta, phi - h)
        f_plus = scalar_field.evaluate(x_plus, y_plus, z_plus)
        f_minus = scalar_field.evaluate(x_minus, y_minus, z_minus)
        df_dphi = (f_plus - f_minus) / (2 * h)
        
        # Scale by metric factors
        grad_rho = df_drho
        
        if rho > 1e-10 and abs(math.sin(phi)) > 1e-10:
            grad_theta = df_dtheta / (rho * math.sin(phi))
        else:
            grad_theta = 0.0
        
        if rho > 1e-10:
            grad_phi = df_dphi / rho
        else:
            grad_phi = 0.0
        
        return SphericalVector(grad_rho, grad_theta, grad_phi)
    
    # ------------------------------------------------------------------------
    # DIVERGENCE
    # ------------------------------------------------------------------------
    
    def divergence(
        self,
        vector_field: VectorField,
        rho: float,
        theta: float,
        phi: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute divergence in spherical coordinates
        
        ∇·F = (1/ρ²) ∂(ρ² F_ρ)/∂ρ + (1/(ρ sin φ)) ∂(sin φ F_φ)/∂φ + (1/(ρ sin φ)) ∂F_θ/∂θ
        
        Args:
            vector_field: Vector field F(x,y,z)
            rho, theta, phi: Spherical coordinates
            h: Step size for numerical derivatives
            
        Returns:
            Divergence at the point
        """
        # Helper to get field magnitude in radial direction
        def get_radial_component(rho_val, theta_val, phi_val):
            x, y, z = self.to_cartesian(rho_val, theta_val, phi_val)
            F = vector_field.evaluate(x, y, z)
            # Project onto radial direction
            if rho_val > 1e-10:
                e_rho_x = math.sin(phi_val) * math.cos(theta_val)
                e_rho_y = math.sin(phi_val) * math.sin(theta_val)
                e_rho_z = math.cos(phi_val)
                F_rho = F.x * e_rho_x + F.y * e_rho_y + F.z * e_rho_z
            else:
                F_rho = 0.0
            return F_rho
        
        # Simplified divergence using Cartesian divergence
        # (More accurate than numerical spherical computation)
        x, y, z = self.to_cartesian(rho, theta, phi)
        div_cart = vector_field.divergence(x, y, z, h)
        
        return div_cart
    
    # ------------------------------------------------------------------------
    # CURL
    # ------------------------------------------------------------------------
    
    def curl(
        self,
        vector_field: VectorField,
        rho: float,
        theta: float,
        phi: float,
        h: float = 1e-6
    ) -> SphericalVector:
        """
        Compute curl in spherical coordinates (returns components in Cartesian for simplicity)
        
        Args:
            vector_field: Vector field F(x,y,z)
            rho, theta, phi: Spherical coordinates
            h: Step size for numerical derivatives
            
        Returns:
            SphericalVector (note: simplified implementation)
        """
        x, y, z = self.to_cartesian(rho, theta, phi)
        curl_cart = vector_field.curl(x, y, z, h)
        
        # For simplicity, return magnitude
        return SphericalVector(curl_cart.x, curl_cart.y, curl_cart.z)
    
    # ------------------------------------------------------------------------
    # LAPLACIAN
    # ------------------------------------------------------------------------
    
    def laplacian(
        self,
        scalar_field: ScalarField,
        rho: float,
        theta: float,
        phi: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute Laplacian in spherical coordinates
        
        ∇²f = (1/ρ²) ∂/∂ρ(ρ² ∂f/∂ρ) + (1/(ρ² sin φ)) ∂/∂φ(sin φ ∂f/∂φ) + (1/(ρ² sin² φ)) ∂²f/∂θ²
        
        Args:
            scalar_field: Scalar field f(x,y,z)
            rho, theta, phi: Spherical coordinates
            h: Step size for numerical derivatives
            
        Returns:
            Laplacian at the point
        """
        x, y, z = self.to_cartesian(rho, theta, phi)
        
        # Use Cartesian Laplacian for accuracy
        lapl_cart = scalar_field.laplacian(x, y, z, h)
        
        return lapl_cart


# ============================================================================
# COORDINATE TRANSFORMATION UTILITIES
# ============================================================================

class CoordinateTransform:
    """Utility class for coordinate transformations"""
    
    @staticmethod
    def cartesian_to_cylindrical(x: float, y: float, z: float) -> Tuple[float, float, float]:
        """Convert Cartesian to cylindrical"""
        cyl = CylindricalCoordinates()
        return cyl.from_cartesian(x, y, z)
    
    @staticmethod
    def cylindrical_to_cartesian(r: float, theta: float, z: float) -> Tuple[float, float, float]:
        """Convert cylindrical to Cartesian"""
        cyl = CylindricalCoordinates()
        return cyl.to_cartesian(r, theta, z)
    
    @staticmethod
    def cartesian_to_spherical(x: float, y: float, z: float) -> Tuple[float, float, float]:
        """Convert Cartesian to spherical"""
        sph = SphericalCoordinates()
        return sph.from_cartesian(x, y, z)
    
    @staticmethod
    def spherical_to_cartesian(rho: float, theta: float, phi: float) -> Tuple[float, float, float]:
        """Convert spherical to Cartesian"""
        sph = SphericalCoordinates()
        return sph.to_cartesian(rho, theta, phi)
    
    @staticmethod
    def cylindrical_to_spherical(r: float, theta: float, z: float) -> Tuple[float, float, float]:
        """Convert cylindrical to spherical"""
        # Go through Cartesian
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        
        rho = math.sqrt(r**2 + z**2)
        phi = math.atan2(r, z) if rho > 1e-10 else 0.0
        
        return (rho, theta, phi)
    
    @staticmethod
    def spherical_to_cylindrical(rho: float, theta: float, phi: float) -> Tuple[float, float, float]:
        """Convert spherical to cylindrical"""
        r = rho * math.sin(phi)
        z = rho * math.cos(phi)
        
        return (r, theta, z)
