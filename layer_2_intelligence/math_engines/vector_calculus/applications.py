"""
Module 178: Vector Calculus Applications

Physical applications of vector calculus including fluid dynamics,
electromagnetics, heat conduction, and wave equations.

Classes:
    FluidDynamics: Incompressible flow, streamlines, vorticity
    Electromagnetics: Maxwell's equations, electric/magnetic fields
    HeatConduction: Heat equation, diffusion, steady-state solutions
    WaveEquation: Wave propagation, d'Alembert solution
    StressTensor: Stress analysis, strain, equilibrium

Usage:
    # Fluid flow
    fluid = FluidDynamics(velocity_field)
    is_incompressible = fluid.is_incompressible()
    vorticity = fluid.vorticity(x, y, z)
    
    # Electromagnetics
    em = Electromagnetics(E_field, B_field)
    is_valid = em.verify_gauss_law(charge_density)
    
    # Heat diffusion
    heat = HeatConduction(thermal_conductivity=1.0)
    temp_change = heat.heat_flux_divergence(temperature_field, x, y, z)
"""

import sys
import os
from typing import Callable, Tuple, Optional, List
from dataclasses import dataclass
import math

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from vector_calculus.vector_fields import (
    Vector3D, Point3D, ScalarField, VectorField
)
from vector_calculus.line_integrals import Curve
from vector_calculus.surface_integrals import Surface, VectorSurfaceIntegral


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class FluidProperties:
    """Properties of a fluid"""
    density: float = 1.0  # kg/m³
    viscosity: float = 0.001  # Pa·s
    compressibility: float = 0.0  # 1/Pa


@dataclass
class ElectromagneticConstants:
    """Physical constants for electromagnetics"""
    epsilon_0: float = 8.854e-12  # Permittivity of free space (F/m)
    mu_0: float = 1.257e-6  # Permeability of free space (H/m)
    c: float = 2.998e8  # Speed of light (m/s)


# ============================================================================
# FLUID DYNAMICS
# ============================================================================

class FluidDynamics:
    """
    Fluid dynamics using vector calculus
    
    Key equations:
    - Continuity: ∂ρ/∂t + ∇·(ρv) = 0
    - Incompressibility: ∇·v = 0
    - Vorticity: ω = ∇×v
    - Circulation: Γ = ∮ v·dr
    """
    
    def __init__(
        self,
        velocity_field: VectorField,
        properties: Optional[FluidProperties] = None
    ):
        """
        Args:
            velocity_field: Fluid velocity field v(x,y,z)
            properties: Fluid properties (density, viscosity, etc.)
        """
        self.velocity = velocity_field
        self.properties = properties or FluidProperties()
    
    def is_incompressible(
        self,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-3,
        h: float = 1e-6
    ) -> bool:
        """
        Test if flow is incompressible: ∇·v = 0
        
        Args:
            test_points: Points to test
            tolerance: Maximum allowed divergence
            h: Step size for divergence calculation
            
        Returns:
            True if incompressible
        """
        for x, y, z in test_points:
            div = self.velocity.divergence(x, y, z, h)
            if abs(div) > tolerance:
                return False
        return True
    
    def vorticity(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> Vector3D:
        """
        Compute vorticity: ω = ∇×v
        
        Vorticity measures local rotation of the fluid.
        
        Args:
            x, y, z: Point coordinates
            h: Step size for curl calculation
            
        Returns:
            Vorticity vector
        """
        return self.velocity.curl(x, y, z, h)
    
    def circulation(
        self,
        curve: Curve,
        n_points: int = 500
    ) -> float:
        """
        Compute circulation around a closed curve: Γ = ∮ v·dr
        
        By Stokes' theorem: Γ = ∬ ω·n dS
        
        Args:
            curve: Closed curve
            n_points: Number of integration points
            
        Returns:
            Circulation
        """
        from vector_calculus.line_integrals import VectorLineIntegral
        return VectorLineIntegral.circulation(self.velocity, curve, n_points)
    
    def streamline(
        self,
        start_point: Tuple[float, float, float],
        t_max: float = 10.0,
        dt: float = 0.01
    ) -> List[Tuple[float, float, float]]:
        """
        Compute streamline starting from a point
        
        Streamline: dx/dt = v(x,y,z)
        
        Uses simple Euler integration.
        
        Args:
            start_point: Starting (x, y, z)
            t_max: Maximum time
            dt: Time step
            
        Returns:
            List of points along streamline
        """
        points = [start_point]
        x, y, z = start_point
        
        n_steps = int(t_max / dt)
        for _ in range(n_steps):
            v = self.velocity.evaluate(x, y, z)
            
            # Euler step
            x += v.x * dt
            y += v.y * dt
            z += v.z * dt
            
            points.append((x, y, z))
        
        return points
    
    def mass_flux(
        self,
        surface: Surface,
        density_field: ScalarField,
        n_u: int = 40,
        n_v: int = 40
    ) -> float:
        """
        Compute mass flux through surface: ∬ ρv·n dS
        
        Args:
            surface: Surface
            density_field: Density ρ(x,y,z)
            n_u, n_v: Grid resolution
            
        Returns:
            Mass flux (kg/s)
        """
        # Create combined field ρv
        def rho_v_func(x, y, z):
            rho = density_field.evaluate(x, y, z)
            v = self.velocity.evaluate(x, y, z)
            return (rho * v.x, rho * v.y, rho * v.z)
        
        rho_v_field = VectorField(rho_v_func)
        
        flux = VectorSurfaceIntegral.flux(rho_v_field, surface, n_u, n_v)
        return flux.value


# ============================================================================
# ELECTROMAGNETICS
# ============================================================================

class Electromagnetics:
    """
    Electromagnetics using Maxwell's equations
    
    Maxwell's equations:
    1. Gauss's law: ∇·E = ρ/ε₀
    2. Gauss's law (magnetic): ∇·B = 0
    3. Faraday's law: ∇×E = -∂B/∂t
    4. Ampère's law: ∇×B = μ₀J + μ₀ε₀ ∂E/∂t
    """
    
    def __init__(
        self,
        E_field: VectorField,
        B_field: VectorField,
        constants: Optional[ElectromagneticConstants] = None
    ):
        """
        Args:
            E_field: Electric field E(x,y,z)
            B_field: Magnetic field B(x,y,z)
            constants: Physical constants
        """
        self.E = E_field
        self.B = B_field
        self.const = constants or ElectromagneticConstants()
    
    def electric_field_divergence(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute ∇·E
        
        By Gauss's law: ∇·E = ρ/ε₀
        """
        return self.E.divergence(x, y, z, h)
    
    def magnetic_field_divergence(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute ∇·B
        
        Should be zero (no magnetic monopoles)
        """
        return self.B.divergence(x, y, z, h)
    
    def electric_field_curl(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> Vector3D:
        """
        Compute ∇×E
        
        By Faraday's law: ∇×E = -∂B/∂t
        """
        return self.E.curl(x, y, z, h)
    
    def magnetic_field_curl(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> Vector3D:
        """
        Compute ∇×B
        
        By Ampère's law: ∇×B = μ₀J + μ₀ε₀ ∂E/∂t
        """
        return self.B.curl(x, y, z, h)
    
    def verify_gauss_law(
        self,
        charge_density: ScalarField,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 0.1,
        h: float = 1e-6
    ) -> bool:
        """
        Verify Gauss's law: ∇·E = ρ/ε₀
        
        Args:
            charge_density: Charge density ρ(x,y,z)
            test_points: Points to test
            tolerance: Relative error tolerance
            h: Step size
            
        Returns:
            True if Gauss's law is satisfied
        """
        for x, y, z in test_points:
            div_E = self.E.divergence(x, y, z, h)
            rho = charge_density.evaluate(x, y, z)
            expected = rho / self.const.epsilon_0
            
            if abs(expected) > 1e-10:
                error = abs(div_E - expected) / abs(expected)
                if error > tolerance:
                    return False
            else:
                if abs(div_E) > tolerance:
                    return False
        
        return True
    
    def verify_no_magnetic_monopoles(
        self,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-6,
        h: float = 1e-6
    ) -> bool:
        """
        Verify ∇·B = 0 (no magnetic monopoles)
        
        Args:
            test_points: Points to test
            tolerance: Maximum allowed divergence
            h: Step size
            
        Returns:
            True if ∇·B ≈ 0 everywhere
        """
        for x, y, z in test_points:
            div_B = self.B.divergence(x, y, z, h)
            if abs(div_B) > tolerance:
                return False
        return True
    
    def poynting_vector(
        self,
        x: float,
        y: float,
        z: float
    ) -> Vector3D:
        """
        Compute Poynting vector: S = (1/μ₀) E × B
        
        Represents electromagnetic energy flux.
        
        Args:
            x, y, z: Point coordinates
            
        Returns:
            Poynting vector
        """
        E = self.E.evaluate(x, y, z)
        B = self.B.evaluate(x, y, z)
        
        cross = E.cross(B)
        factor = 1.0 / self.const.mu_0
        
        return Vector3D(
            factor * cross.x,
            factor * cross.y,
            factor * cross.z
        )
    
    def energy_density(
        self,
        x: float,
        y: float,
        z: float
    ) -> float:
        """
        Compute electromagnetic energy density:
        u = (ε₀/2)|E|² + (1/2μ₀)|B|²
        
        Args:
            x, y, z: Point coordinates
            
        Returns:
            Energy density (J/m³)
        """
        E = self.E.evaluate(x, y, z)
        B = self.B.evaluate(x, y, z)
        
        E_energy = 0.5 * self.const.epsilon_0 * E.magnitude()**2
        B_energy = 0.5 * (1.0 / self.const.mu_0) * B.magnitude()**2
        
        return E_energy + B_energy


# ============================================================================
# HEAT CONDUCTION
# ============================================================================

class HeatConduction:
    """
    Heat conduction and diffusion
    
    Heat equation: ∂T/∂t = α ∇²T
    
    Where:
    - T: Temperature
    - α: Thermal diffusivity = k/(ρc)
    - k: Thermal conductivity
    - ρ: Density
    - c: Specific heat
    
    Fourier's law: q = -k ∇T (heat flux)
    """
    
    def __init__(
        self,
        thermal_conductivity: float = 1.0,
        density: float = 1.0,
        specific_heat: float = 1.0
    ):
        """
        Args:
            thermal_conductivity: k (W/(m·K))
            density: ρ (kg/m³)
            specific_heat: c (J/(kg·K))
        """
        self.k = thermal_conductivity
        self.rho = density
        self.c = specific_heat
        self.alpha = thermal_conductivity / (density * specific_heat)
    
    def heat_flux(
        self,
        temperature: ScalarField,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> Vector3D:
        """
        Compute heat flux: q = -k ∇T
        
        Args:
            temperature: Temperature field T(x,y,z)
            x, y, z: Point coordinates
            h: Step size for gradient
            
        Returns:
            Heat flux vector (W/m²)
        """
        grad_T = temperature.gradient(x, y, z, h)
        
        return Vector3D(
            -self.k * grad_T.x,
            -self.k * grad_T.y,
            -self.k * grad_T.z
        )
    
    def heat_flux_divergence(
        self,
        temperature: ScalarField,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute ∇·q = -k ∇²T
        
        By heat equation: ∂T/∂t = -∇·q / (ρc)
        
        Args:
            temperature: Temperature field T(x,y,z)
            x, y, z: Point coordinates
            h: Step size
            
        Returns:
            Heat source/sink rate
        """
        laplacian = temperature.laplacian(x, y, z, h)
        return -self.k * laplacian
    
    def temperature_rate_of_change(
        self,
        temperature: ScalarField,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute ∂T/∂t = α ∇²T
        
        Args:
            temperature: Temperature field T(x,y,z)
            x, y, z: Point coordinates
            h: Step size
            
        Returns:
            Rate of temperature change (K/s)
        """
        laplacian = temperature.laplacian(x, y, z, h)
        return self.alpha * laplacian
    
    def is_steady_state(
        self,
        temperature: ScalarField,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-6,
        h: float = 1e-6
    ) -> bool:
        """
        Check if temperature distribution is steady-state: ∇²T = 0
        
        Args:
            temperature: Temperature field
            test_points: Points to test
            tolerance: Maximum allowed Laplacian
            h: Step size
            
        Returns:
            True if steady-state
        """
        for x, y, z in test_points:
            laplacian = temperature.laplacian(x, y, z, h)
            if abs(laplacian) > tolerance:
                return False
        return True


# ============================================================================
# WAVE EQUATION
# ============================================================================

class WaveEquation:
    """
    Wave equation and propagation
    
    Wave equation: ∂²u/∂t² = c² ∇²u
    
    Where:
    - u: Wave amplitude
    - c: Wave speed
    
    d'Alembert solution (1D): u(x,t) = f(x - ct) + g(x + ct)
    """
    
    def __init__(self, wave_speed: float = 1.0):
        """
        Args:
            wave_speed: Wave propagation speed c
        """
        self.c = wave_speed
    
    def wave_operator(
        self,
        field: ScalarField,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute wave operator: ∇²u
        
        In wave equation: ∂²u/∂t² = c² ∇²u
        
        Args:
            field: Wave field u(x,y,z)
            x, y, z: Point coordinates
            h: Step size
            
        Returns:
            Laplacian (spatial part of wave operator)
        """
        return field.laplacian(x, y, z, h)
    
    def temporal_acceleration(
        self,
        field: ScalarField,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> float:
        """
        Compute required temporal acceleration: ∂²u/∂t² = c² ∇²u
        
        Args:
            field: Wave field u(x,y,z)
            x, y, z: Point coordinates
            h: Step size
            
        Returns:
            ∂²u/∂t²
        """
        laplacian = field.laplacian(x, y, z, h)
        return self.c**2 * laplacian
    
    def is_wave_solution(
        self,
        field: ScalarField,
        temporal_field: ScalarField,  # ∂²u/∂t²
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 0.1,
        h: float = 1e-6
    ) -> bool:
        """
        Verify if field satisfies wave equation
        
        Args:
            field: Spatial field u(x,y,z,t)
            temporal_field: Second time derivative ∂²u/∂t²
            test_points: Points to test
            tolerance: Relative error tolerance
            h: Step size
            
        Returns:
            True if wave equation satisfied
        """
        for x, y, z in test_points:
            spatial = self.c**2 * field.laplacian(x, y, z, h)
            temporal = temporal_field.evaluate(x, y, z)
            
            if abs(spatial) > 1e-10:
                error = abs(spatial - temporal) / abs(spatial)
                if error > tolerance:
                    return False
            else:
                if abs(temporal) > tolerance:
                    return False
        
        return True


# ============================================================================
# STRESS TENSOR
# ============================================================================

class StressTensor:
    """
    Stress and strain analysis
    
    Stress tensor σ (3×3 symmetric matrix):
    σ = [[σ_xx, σ_xy, σ_xz],
         [σ_xy, σ_yy, σ_yz],
         [σ_xz, σ_yz, σ_zz]]
    
    Equilibrium: ∇·σ + f = 0 (no body force)
    """
    
    def __init__(
        self,
        sigma_xx: ScalarField,
        sigma_yy: ScalarField,
        sigma_zz: ScalarField,
        sigma_xy: ScalarField,
        sigma_xz: ScalarField,
        sigma_yz: ScalarField
    ):
        """
        Args:
            sigma_xx, sigma_yy, sigma_zz: Normal stresses
            sigma_xy, sigma_xz, sigma_yz: Shear stresses
        """
        self.sigma_xx = sigma_xx
        self.sigma_yy = sigma_yy
        self.sigma_zz = sigma_zz
        self.sigma_xy = sigma_xy
        self.sigma_xz = sigma_xz
        self.sigma_yz = sigma_yz
    
    def stress_at_point(
        self,
        x: float,
        y: float,
        z: float
    ) -> List[List[float]]:
        """
        Get stress tensor at a point
        
        Returns:
            3×3 stress tensor matrix
        """
        return [
            [self.sigma_xx.evaluate(x, y, z), 
             self.sigma_xy.evaluate(x, y, z),
             self.sigma_xz.evaluate(x, y, z)],
            [self.sigma_xy.evaluate(x, y, z),
             self.sigma_yy.evaluate(x, y, z),
             self.sigma_yz.evaluate(x, y, z)],
            [self.sigma_xz.evaluate(x, y, z),
             self.sigma_yz.evaluate(x, y, z),
             self.sigma_zz.evaluate(x, y, z)]
        ]
    
    def divergence(
        self,
        x: float,
        y: float,
        z: float,
        h: float = 1e-6
    ) -> Vector3D:
        """
        Compute divergence of stress tensor: ∇·σ
        
        Results in force per unit volume.
        
        Args:
            x, y, z: Point coordinates
            h: Step size for derivatives
            
        Returns:
            Force vector
        """
        # ∂σ_xx/∂x + ∂σ_xy/∂y + ∂σ_xz/∂z
        dxx_dx = (self.sigma_xx.evaluate(x+h, y, z) - 
                  self.sigma_xx.evaluate(x-h, y, z)) / (2*h)
        dxy_dy = (self.sigma_xy.evaluate(x, y+h, z) - 
                  self.sigma_xy.evaluate(x, y-h, z)) / (2*h)
        dxz_dz = (self.sigma_xz.evaluate(x, y, z+h) - 
                  self.sigma_xz.evaluate(x, y, z-h)) / (2*h)
        f_x = dxx_dx + dxy_dy + dxz_dz
        
        # ∂σ_xy/∂x + ∂σ_yy/∂y + ∂σ_yz/∂z
        dxy_dx = (self.sigma_xy.evaluate(x+h, y, z) - 
                  self.sigma_xy.evaluate(x-h, y, z)) / (2*h)
        dyy_dy = (self.sigma_yy.evaluate(x, y+h, z) - 
                  self.sigma_yy.evaluate(x, y-h, z)) / (2*h)
        dyz_dz = (self.sigma_yz.evaluate(x, y, z+h) - 
                  self.sigma_yz.evaluate(x, y, z-h)) / (2*h)
        f_y = dxy_dx + dyy_dy + dyz_dz
        
        # ∂σ_xz/∂x + ∂σ_yz/∂y + ∂σ_zz/∂z
        dxz_dx = (self.sigma_xz.evaluate(x+h, y, z) - 
                  self.sigma_xz.evaluate(x-h, y, z)) / (2*h)
        dyz_dy = (self.sigma_yz.evaluate(x, y+h, z) - 
                  self.sigma_yz.evaluate(x, y-h, z)) / (2*h)
        dzz_dz = (self.sigma_zz.evaluate(x, y, z+h) - 
                  self.sigma_zz.evaluate(x, y, z-h)) / (2*h)
        f_z = dxz_dx + dyz_dy + dzz_dz
        
        return Vector3D(f_x, f_y, f_z)
    
    def is_equilibrium(
        self,
        test_points: List[Tuple[float, float, float]],
        tolerance: float = 1e-6,
        h: float = 1e-6
    ) -> bool:
        """
        Check if stress field is in equilibrium: ∇·σ = 0
        
        Args:
            test_points: Points to test
            tolerance: Maximum allowed force
            h: Step size
            
        Returns:
            True if in equilibrium
        """
        for x, y, z in test_points:
            force = self.divergence(x, y, z, h)
            if force.magnitude() > tolerance:
                return False
        return True
    
    def von_mises_stress(
        self,
        x: float,
        y: float,
        z: float
    ) -> float:
        """
        Compute von Mises stress (failure criterion)
        
        σ_vm = √[(σ_xx - σ_yy)² + (σ_yy - σ_zz)² + (σ_zz - σ_xx)² + 6(σ_xy² + σ_yz² + σ_xz²)] / √2
        
        Args:
            x, y, z: Point coordinates
            
        Returns:
            von Mises stress
        """
        sxx = self.sigma_xx.evaluate(x, y, z)
        syy = self.sigma_yy.evaluate(x, y, z)
        szz = self.sigma_zz.evaluate(x, y, z)
        sxy = self.sigma_xy.evaluate(x, y, z)
        syz = self.sigma_yz.evaluate(x, y, z)
        sxz = self.sigma_xz.evaluate(x, y, z)
        
        term1 = (sxx - syy)**2
        term2 = (syy - szz)**2
        term3 = (szz - sxx)**2
        term4 = 6 * (sxy**2 + syz**2 + sxz**2)
        
        return math.sqrt((term1 + term2 + term3 + term4) / 2.0)
