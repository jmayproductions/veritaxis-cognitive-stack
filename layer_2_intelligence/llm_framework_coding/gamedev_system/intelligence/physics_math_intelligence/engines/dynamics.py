"""
Dynamics Engine - Forces, momentum, and realistic physics
For advanced physics simulation and realistic movement
"""

import math
from typing import List, Tuple, Optional
from dataclasses import dataclass
from ..core.vector_math import Vector2D


@dataclass
class RigidBody2D:
    """2D Rigid body for physics simulation"""
    position: Vector2D
    velocity: Vector2D
    acceleration: Vector2D
    mass: float
    friction: float = 0.8
    restitution: float = 0.5  # Bounciness
    
    def apply_force(self, force: Vector2D):
        """Apply force: F = ma, so a = F/m"""
        self.acceleration = self.acceleration + (force / self.mass)
    
    def update(self, dt: float):
        """Integrate physics (Euler integration)"""
        # Update velocity
        self.velocity = self.velocity + self.acceleration * dt
        
        # Apply friction
        self.velocity = self.velocity * self.friction
        
        # Update position
        self.position = self.position + self.velocity * dt
        
        # Reset acceleration
        self.acceleration = Vector2D(0, 0)


@dataclass
class ScreenShakeData:
    """Screen shake oscillation data"""
    amplitude: float
    frequency: float
    decay: float
    samples: List[Vector2D]


class DynamicsEngine:
    """
    Handles force-based physics simulation.
    For realistic movement, collisions, and 'juice'.
    """
    
    def __init__(self, gravity: float = 9.8):
        self.gravity = gravity
    
    def simulate_screen_shake(
        self,
        impact_force: float,
        duration: float = 0.5,
        framerate: int = 60
    ) -> ScreenShakeData:
        """
        Physics-based screen shake using damped harmonic oscillator.
        Creates realistic, smooth shake that feels natural.
        
        Args:
            impact_force: Strength of impact
            duration: Shake duration
            framerate: Samples per second
            
        Returns:
            Screen shake offset samples
        """
        # Damped harmonic oscillator parameters
        mass = 1.0
        spring_constant = 50.0
        damping_coefficient = 5.0
        
        # Initial displacement from impact
        amplitude = impact_force / spring_constant
        
        # Natural frequency
        omega = math.sqrt(spring_constant / mass)
        
        # Damping ratio
        zeta = damping_coefficient / (2 * math.sqrt(spring_constant * mass))
        
        # Damped frequency
        omega_d = omega * math.sqrt(1 - zeta ** 2)
        
        samples = []
        frames = int(duration * framerate)
        
        for frame in range(frames):
            t = frame / framerate
            
            # Damped oscillation equation
            decay = math.exp(-zeta * omega * t)
            oscillation = math.cos(omega_d * t)
            
            # 2D shake (x and y)
            x_offset = amplitude * decay * oscillation
            y_offset = amplitude * decay * math.sin(omega_d * t)
            
            samples.append(Vector2D(x_offset, y_offset))
        
        return ScreenShakeData(
            amplitude=amplitude,
            frequency=omega_d,
            decay=zeta,
            samples=samples
        )
    
    def calculate_friction_motion(
        self,
        initial_velocity: float,
        friction_coefficient: float,
        surface_type: str = "normal"
    ) -> List[float]:
        """
        Calculate motion with surface friction.
        For ice, mud, normal ground, etc.
        
        Args:
            initial_velocity: Starting speed
            friction_coefficient: Friction amount (0-1)
            surface_type: Surface name (for presets)
            
        Returns:
            Velocity values until stopped
        """
        # Surface presets
        surfaces = {
            "ice": 0.98,
            "normal": 0.85,
            "mud": 0.6,
            "sticky": 0.4
        }
        
        friction = surfaces.get(surface_type, friction_coefficient)
        
        velocity = initial_velocity
        velocities = []
        
        while abs(velocity) > 0.01:
            velocities.append(velocity)
            velocity *= friction
        
        return velocities
    
    def calculate_spring_motion(
        self,
        displacement: float,
        spring_constant: float = 100.0,
        damping: float = 10.0,
        mass: float = 1.0,
        duration: float = 2.0,
        framerate: int = 60
    ) -> List[float]:
        """
        Calculate spring/bounce motion (for UI, platforms, etc).
        
        Args:
            displacement: Initial stretch/compression
            spring_constant: Spring stiffness
            damping: Energy loss rate
            mass: Object mass
            duration: Simulation time
            framerate: Samples per second
            
        Returns:
            Position samples over time
        """
        position = displacement
        velocity = 0.0
        positions = []
        
        dt = 1.0 / framerate
        frames = int(duration * framerate)
        
        for _ in range(frames):
            # Spring force: F = -kx
            spring_force = -spring_constant * position
            
            # Damping force: F = -cv
            damping_force = -damping * velocity
            
            # Total acceleration: a = F/m
            acceleration = (spring_force + damping_force) / mass
            
            # Integrate
            velocity += acceleration * dt
            position += velocity * dt
            
            positions.append(position)
        
        return positions
    
    def calculate_impulse_response(
        self,
        body: RigidBody2D,
        impulse: Vector2D
    ) -> RigidBody2D:
        """
        Apply impulse (instant velocity change).
        For hits, explosions, jumps.
        
        Args:
            body: Rigid body to affect
            impulse: Impulse vector
            
        Returns:
            Updated rigid body
        """
        # Impulse equation: J = m * Δv
        velocity_change = impulse / body.mass
        body.velocity = body.velocity + velocity_change
        return body
    
    def simulate_collision_response(
        self,
        body_a: RigidBody2D,
        body_b: RigidBody2D,
        collision_normal: Vector2D
    ) -> Tuple[RigidBody2D, RigidBody2D]:
        """
        Calculate collision response between two bodies.
        
        Args:
            body_a: First body
            body_b: Second body
            collision_normal: Normalized collision direction
            
        Returns:
            Updated bodies after collision
        """
        # Relative velocity
        relative_velocity = body_a.velocity - body_b.velocity
        
        # Velocity along collision normal
        velocity_along_normal = relative_velocity.dot(collision_normal)
        
        # Don't resolve if separating
        if velocity_along_normal > 0:
            return body_a, body_b
        
        # Restitution (bounciness) - use minimum
        e = min(body_a.restitution, body_b.restitution)
        
        # Impulse magnitude
        impulse_magnitude = -(1 + e) * velocity_along_normal
        impulse_magnitude /= (1 / body_a.mass + 1 / body_b.mass)
        
        # Apply impulse
        impulse = collision_normal * impulse_magnitude
        
        body_a.velocity = body_a.velocity + (impulse / body_a.mass)
        body_b.velocity = body_b.velocity - (impulse / body_b.mass)
        
        return body_a, body_b
    
    def calculate_momentum_transfer(
        self,
        moving_body: RigidBody2D,
        stationary_body: RigidBody2D
    ) -> Tuple[float, float]:
        """
        Calculate momentum transfer in collision.
        For impact effects, knockback calculations.
        
        Args:
            moving_body: Body in motion
            stationary_body: Body at rest
            
        Returns:
            Final velocities (moving, stationary)
        """
        # Conservation of momentum: m1v1 + m2v2 = m1v1' + m2v2'
        m1 = moving_body.mass
        m2 = stationary_body.mass
        v1 = moving_body.velocity.magnitude()
        
        # Final velocities (elastic collision)
        v1_final = ((m1 - m2) / (m1 + m2)) * v1
        v2_final = (2 * m1 / (m1 + m2)) * v1
        
        return v1_final, v2_final
