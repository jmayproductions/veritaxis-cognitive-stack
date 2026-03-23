"""
Module 189: Tensor Calculus
============================

Implements covariant derivatives, Christoffel symbols, parallel transport,
and geodesics on Riemannian manifolds.

Mathematical Foundation:
- Christoffel symbols: Γ^k_{ij} = ½ g^{kl} (∂g_{il}/∂x^j + ∂g_{jl}/∂x^i - ∂g_{ij}/∂x^l)
- Covariant derivative: ∇_j v^i = ∂v^i/∂x^j + Γ^i_{jk} v^k
- Parallel transport: ∇_u v = 0 along curve
- Geodesics: Curves with ∇_u u = 0

Key Components:
1. ChristoffelSymbols: Computation from metric
2. CovariantDerivative: Derivative operator
3. ParallelTransport: Vector transport along curves
4. Geodesic: Geodesic equation solver
5. Connection: Affine connection operations

Author: Veritaxis Framework
Version: 1.0.0
Date: 2025-11-02
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Callable, List, Tuple, Optional
from dataclasses import dataclass
import math

# Import from tensor algebra
from tensor_analysis.tensor_algebra import (
    Tensor, TensorShape, create_vector, MetricTensor
)


class ChristoffelSymbols:
    """
    Christoffel symbols of the second kind: Γ^k_{ij}.
    
    Γ^k_{ij} = ½ g^{kl} (∂g_{il}/∂x^j + ∂g_{jl}/∂x^i - ∂g_{ij}/∂x^l)
    
    These encode the connection on a Riemannian manifold.
    """
    
    def __init__(self, metric_fn: Callable, dimension: int, h: float = 1e-5):
        """
        Initialize Christoffel symbols from metric.
        
        Args:
            metric_fn: Function(point) -> Tensor (metric at point)
            dimension: Manifold dimension
            h: Step size for numerical derivatives
        """
        self.metric_fn = metric_fn
        self.dimension = dimension
        self.h = h
    
    def compute(self, point: Tuple[float, ...]) -> Tensor:
        """
        Compute Γ^k_{ij} at a point.
        
        Returns (1,2) tensor.
        """
        n = self.dimension
        shape = TensorShape(contravariant=1, covariant=2, dimension=n)
        gamma = Tensor(shape)
        
        # Get metric and inverse at point
        g = self.metric_fn(point)
        g_inv = MetricTensor.inverse(g)
        
        # Compute metric derivatives
        dg = self._metric_derivatives(point)
        
        # Γ^k_{ij} = ½ g^{kl} (∂g_{il}/∂x^j + ∂g_{jl}/∂x^i - ∂g_{ij}/∂x^l)
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    value = 0.0
                    for l in range(n):
                        # ∂g_{il}/∂x^j
                        term1 = dg[i, l, j]
                        # ∂g_{jl}/∂x^i
                        term2 = dg[j, l, i]
                        # ∂g_{ij}/∂x^l
                        term3 = dg[i, j, l]
                        
                        value += 0.5 * g_inv[k, l] * (term1 + term2 - term3)
                    
                    gamma[k, i, j] = value
        
        return gamma
    
    def _metric_derivatives(self, point: Tuple[float, ...]) -> Tensor:
        """
        Compute ∂g_{ij}/∂x^k at point.
        
        Returns (0,3) tensor.
        """
        n = self.dimension
        shape = TensorShape(contravariant=0, covariant=3, dimension=n)
        dg = Tensor(shape)
        
        # Numerical derivatives via central difference
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    # ∂g_{ij}/∂x^k
                    point_plus = list(point)
                    point_minus = list(point)
                    point_plus[k] += self.h
                    point_minus[k] -= self.h
                    
                    g_plus = self.metric_fn(tuple(point_plus))
                    g_minus = self.metric_fn(tuple(point_minus))
                    
                    deriv = (g_plus[i, j] - g_minus[i, j]) / (2 * self.h)
                    dg[i, j, k] = deriv
        
        return dg
    
    def __call__(self, point: Tuple[float, ...]) -> Tensor:
        """Shorthand for compute."""
        return self.compute(point)


class CovariantDerivative:
    """
    Covariant derivative operator ∇.
    
    For vector field: ∇_j v^i = ∂v^i/∂x^j + Γ^i_{jk} v^k
    For covector: ∇_j ω_i = ∂ω_i/∂x^j - Γ^k_{ji} ω_k
    """
    
    def __init__(self, christoffel: ChristoffelSymbols):
        """
        Initialize with Christoffel symbols.
        
        Args:
            christoffel: ChristoffelSymbols object
        """
        self.christoffel = christoffel
        self.dimension = christoffel.dimension
        self.h = christoffel.h
    
    def derivative_vector(
        self,
        vector_field: Callable[[Tuple[float, ...]], Tensor],
        point: Tuple[float, ...],
        direction: int
    ) -> Tensor:
        """
        Compute ∇_j v^i for contravariant vector field.
        
        Args:
            vector_field: Function(point) -> vector
            point: Point at which to compute derivative
            direction: Index j (direction of derivative)
        
        Returns:
            ∇_j v (vector)
        """
        n = self.dimension
        
        # Get Christoffel symbols at point
        gamma = self.christoffel(point)
        
        # Get vector at point
        v = vector_field(point)
        
        # Result vector
        result = create_vector(n, [0.0] * n, contravariant=True)
        
        # ∇_j v^i = ∂v^i/∂x^j + Γ^i_{jk} v^k
        for i in range(n):
            # Partial derivative ∂v^i/∂x^j
            point_plus = list(point)
            point_minus = list(point)
            point_plus[direction] += self.h
            point_minus[direction] -= self.h
            
            v_plus = vector_field(tuple(point_plus))
            v_minus = vector_field(tuple(point_minus))
            
            partial = (v_plus[i] - v_minus[i]) / (2 * self.h)
            
            # Christoffel term: Γ^i_{jk} v^k
            christoffel_term = 0.0
            for k in range(n):
                christoffel_term += gamma[i, direction, k] * v[k]
            
            result[i] = partial + christoffel_term
        
        return result
    
    def derivative_covector(
        self,
        covector_field: Callable[[Tuple[float, ...]], Tensor],
        point: Tuple[float, ...],
        direction: int
    ) -> Tensor:
        """
        Compute ∇_j ω_i for covariant vector field.
        
        ∇_j ω_i = ∂ω_i/∂x^j - Γ^k_{ji} ω_k
        """
        n = self.dimension
        
        gamma = self.christoffel(point)
        omega = covector_field(point)
        
        result = create_vector(n, [0.0] * n, contravariant=False)
        
        for i in range(n):
            # Partial derivative
            point_plus = list(point)
            point_minus = list(point)
            point_plus[direction] += self.h
            point_minus[direction] -= self.h
            
            omega_plus = covector_field(tuple(point_plus))
            omega_minus = covector_field(tuple(point_minus))
            
            partial = (omega_plus[i] - omega_minus[i]) / (2 * self.h)
            
            # Christoffel term: -Γ^k_{ji} ω_k
            christoffel_term = 0.0
            for k in range(n):
                christoffel_term -= gamma[k, direction, i] * omega[k]
            
            result[i] = partial + christoffel_term
        
        return result


class ParallelTransport:
    """
    Parallel transport of vectors along curves.
    
    A vector v is parallel transported if ∇_u v = 0 along curve.
    """
    
    def __init__(self, christoffel: ChristoffelSymbols):
        """Initialize with Christoffel symbols."""
        self.christoffel = christoffel
        self.dimension = christoffel.dimension
    
    def transport(
        self,
        vector_initial: Tensor,
        curve: Callable[[float], Tuple[float, ...]],
        t_start: float,
        t_end: float,
        n_steps: int = 100
    ) -> Tensor:
        """
        Parallel transport vector along curve.
        
        Solves: dv^i/dt + Γ^i_{jk} v^j dx^k/dt = 0
        
        Args:
            vector_initial: Initial vector v(t_start)
            curve: Curve γ(t)
            t_start: Starting parameter
            t_end: Ending parameter
            n_steps: Number of integration steps
        
        Returns:
            Transported vector at t_end
        """
        n = self.dimension
        dt = (t_end - t_start) / n_steps
        
        # Current vector
        v_current = [vector_initial[i] for i in range(n)]
        
        # Euler integration
        for step in range(n_steps):
            t = t_start + step * dt
            
            # Current position on curve
            point = curve(t)
            
            # Curve velocity: dγ/dt
            h = 1e-5
            point_plus = curve(t + h)
            point_minus = curve(t - h)
            
            velocity = [(point_plus[i] - point_minus[i]) / (2 * h) for i in range(n)]
            
            # Christoffel symbols at current point
            gamma = self.christoffel(point)
            
            # Compute dv^i/dt = -Γ^i_{jk} v^j dγ^k/dt
            dv_dt = [0.0] * n
            for i in range(n):
                for j in range(n):
                    for k in range(n):
                        dv_dt[i] -= gamma[i, j, k] * v_current[j] * velocity[k]
            
            # Update vector
            for i in range(n):
                v_current[i] += dv_dt[i] * dt
        
        # Return as Tensor
        result = create_vector(n, v_current, contravariant=True)
        return result


class Geodesic:
    """
    Geodesic curves: curves with ∇_u u = 0.
    
    Geodesic equation: d²γ^i/dt² + Γ^i_{jk} dγ^j/dt dγ^k/dt = 0
    """
    
    def __init__(self, christoffel: ChristoffelSymbols):
        """Initialize with Christoffel symbols."""
        self.christoffel = christoffel
        self.dimension = christoffel.dimension
    
    def compute(
        self,
        position_initial: Tuple[float, ...],
        velocity_initial: Tuple[float, ...],
        t_end: float,
        n_steps: int = 100
    ) -> List[Tuple[float, ...]]:
        """
        Compute geodesic with initial position and velocity.
        
        Solves: d²γ^i/dt² + Γ^i_{jk} dγ^j/dt dγ^k/dt = 0
        
        Args:
            position_initial: γ(0)
            velocity_initial: dγ/dt(0)
            t_end: End time
            n_steps: Number of steps
        
        Returns:
            List of points along geodesic
        """
        n = self.dimension
        dt = t_end / n_steps
        
        # State: position and velocity
        position = list(position_initial)
        velocity = list(velocity_initial)
        
        # Store trajectory
        trajectory = [tuple(position)]
        
        # Runge-Kutta 4th order integration
        for step in range(n_steps):
            # k1
            k1_pos = [v * dt for v in velocity]
            k1_vel = self._acceleration(tuple(position), tuple(velocity), dt)
            
            # k2
            pos_k2 = [position[i] + 0.5 * k1_pos[i] for i in range(n)]
            vel_k2 = [velocity[i] + 0.5 * k1_vel[i] for i in range(n)]
            k2_pos = [v * dt for v in vel_k2]
            k2_vel = self._acceleration(tuple(pos_k2), tuple(vel_k2), dt)
            
            # k3
            pos_k3 = [position[i] + 0.5 * k2_pos[i] for i in range(n)]
            vel_k3 = [velocity[i] + 0.5 * k2_vel[i] for i in range(n)]
            k3_pos = [v * dt for v in vel_k3]
            k3_vel = self._acceleration(tuple(pos_k3), tuple(vel_k3), dt)
            
            # k4
            pos_k4 = [position[i] + k3_pos[i] for i in range(n)]
            vel_k4 = [velocity[i] + k3_vel[i] for i in range(n)]
            k4_pos = [v * dt for v in vel_k4]
            k4_vel = self._acceleration(tuple(pos_k4), tuple(vel_k4), dt)
            
            # Update
            for i in range(n):
                position[i] += (k1_pos[i] + 2*k2_pos[i] + 2*k3_pos[i] + k4_pos[i]) / 6
                velocity[i] += (k1_vel[i] + 2*k2_vel[i] + 2*k3_vel[i] + k4_vel[i]) / 6
            
            trajectory.append(tuple(position))
        
        return trajectory
    
    def _acceleration(
        self,
        position: Tuple[float, ...],
        velocity: Tuple[float, ...],
        dt: float
    ) -> List[float]:
        """
        Compute acceleration: d²γ^i/dt² = -Γ^i_{jk} dγ^j/dt dγ^k/dt.
        """
        n = self.dimension
        gamma = self.christoffel(position)
        
        accel = [0.0] * n
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    accel[i] -= gamma[i, j, k] * velocity[j] * velocity[k]
        
        return [a * dt for a in accel]


class Connection:
    """Affine connection operations."""
    
    @staticmethod
    def torsion(christoffel_fn: Callable, point: Tuple[float, ...]) -> Tensor:
        """
        Compute torsion tensor: T^i_{jk} = Γ^i_{jk} - Γ^i_{kj}.
        
        For Levi-Civita connection (derived from metric), torsion is zero.
        """
        gamma = christoffel_fn(point)
        n = gamma.shape.dimension
        
        shape = TensorShape(contravariant=1, covariant=2, dimension=n)
        torsion = Tensor(shape)
        
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    torsion[i, j, k] = gamma[i, j, k] - gamma[i, k, j]
        
        return torsion
    
    @staticmethod
    def is_metric_compatible(
        christoffel_fn: Callable,
        metric_fn: Callable,
        point: Tuple[float, ...],
        tol: float = 1e-4
    ) -> bool:
        """
        Check if connection is metric compatible: ∇_k g_{ij} = 0.
        
        For Levi-Civita connection, this should be true.
        """
        n = len(point)
        gamma = christoffel_fn(point)
        g = metric_fn(point)
        
        # Compute metric derivatives
        h = 1e-5
        dg = [[[0.0] * n for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    point_plus = list(point)
                    point_minus = list(point)
                    point_plus[k] += h
                    point_minus[k] -= h
                    
                    g_plus = metric_fn(tuple(point_plus))
                    g_minus = metric_fn(tuple(point_minus))
                    
                    dg[i][j][k] = (g_plus[i, j] - g_minus[i, j]) / (2 * h)
        
        # Check ∇_k g_{ij} = ∂_k g_{ij} - Γ^l_{ki} g_{lj} - Γ^l_{kj} g_{il}
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    covariant_deriv = dg[i][j][k]
                    
                    for l in range(n):
                        covariant_deriv -= gamma[l, k, i] * g[l, j]
                        covariant_deriv -= gamma[l, k, j] * g[i, l]
                    
                    if abs(covariant_deriv) > tol:
                        return False
        
        return True


# Convenience functions

def create_flat_metric(dimension: int) -> Callable:
    """Create flat (Euclidean) metric function."""
    def metric_fn(point: Tuple[float, ...]):
        return MetricTensor.create_euclidean(dimension)
    return metric_fn


def create_sphere_metric(radius: float) -> Callable:
    """
    Create metric for sphere of radius R.
    
    In (θ, φ) coordinates:
    ds² = R² (dθ² + sin²θ dφ²)
    g = [[R², 0], [0, R² sin²θ]]
    """
    def metric_fn(point: Tuple[float, ...]):
        theta = point[0]
        
        shape = TensorShape(contravariant=0, covariant=2, dimension=2)
        g = Tensor(shape)
        
        g[0, 0] = radius ** 2
        g[0, 1] = 0.0
        g[1, 0] = 0.0
        g[1, 1] = (radius * math.sin(theta)) ** 2
        
        return g
    
    return metric_fn


def create_polar_metric() -> Callable:
    """
    Create metric for polar coordinates in plane.
    
    ds² = dr² + r² dθ²
    g = [[1, 0], [0, r²]]
    """
    def metric_fn(point: Tuple[float, ...]):
        r = point[0]
        
        shape = TensorShape(contravariant=0, covariant=2, dimension=2)
        g = Tensor(shape)
        
        g[0, 0] = 1.0
        g[0, 1] = 0.0
        g[1, 0] = 0.0
        g[1, 1] = r ** 2
        
        return g
    
    return metric_fn


if __name__ == "__main__":
    print("Module 189: Tensor Calculus")
    print("=" * 50)
    print("\nTensor calculus implementation ready.")
    print("\nKey features:")
    print("- ChristoffelSymbols: Γ^k_{ij} computation from metric")
    print("- CovariantDerivative: ∇ operator")
    print("- ParallelTransport: Vector transport along curves")
    print("- Geodesic: Geodesic equation solver")
    print("- Connection: Torsion and metric compatibility")
    print("\nExample usage:")
    
    # Flat space
    metric = create_flat_metric(2)
    christoffel = ChristoffelSymbols(metric, 2)
    
    point = (1.0, 2.0)
    gamma = christoffel(point)
    
    print(f"\nFlat space at {point}:")
    print(f"Γ^0_{{00}} = {gamma[0, 0, 0]:.6f} (expected 0)")
    
    # Sphere
    sphere_metric = create_sphere_metric(radius=1.0)
    christoffel_sphere = ChristoffelSymbols(sphere_metric, 2)
    
    point_sphere = (math.pi/4, 0.0)  # 45° from north pole
    gamma_sphere = christoffel_sphere(point_sphere)
    
    print(f"\nSphere at θ={point_sphere[0]:.3f}:")
    print(f"Γ^1_{{01}} = {gamma_sphere[1, 0, 1]:.6f}")
    
    print("\n✓ Module 189 operational")
