"""
Kinematics Engine - Motion without considering forces
For jump arcs, projectiles, and basic movement
"""

import math
from typing import List, Tuple, Dict, Any
from dataclasses import dataclass
from ..core.vector_math import Vector2D, Vector3D, Interpolation


@dataclass
class JumpArc:
    """Complete jump arc data"""
    initial_velocity: float
    gravity: float
    max_height: float
    total_duration: float
    time_to_apex: float
    arc_points: List[float]  # Y positions over time
    
    def sample_at_time(self, t: float) -> float:
        """Get height at specific time"""
        if t > self.total_duration:
            return 0.0
        return (self.initial_velocity * t) - (0.5 * self.gravity * t ** 2)


@dataclass
class ParabolicMotion:
    """2D projectile motion data"""
    initial_position: Vector2D
    initial_velocity: Vector2D
    gravity: float
    duration: float
    trajectory: List[Vector2D]


class KinematicsEngine:
    """
    Handles kinematic equations for game motion.
    Perfect for platformers, jump mechanics, projectiles.
    """
    
    def __init__(self):
        self.default_gravity = 9.8
    
    def calculate_jump_arc(
        self,
        jump_height: float,
        jump_duration: float,
        gravity_multiplier: float = 1.0,
        framerate: int = 60
    ) -> JumpArc:
        """
        Calculate realistic jump arc using kinematic equations.
        
        Args:
            jump_height: Maximum jump height
            jump_duration: Total time in air (seconds)
            gravity_multiplier: Adjust gravity feel
            framerate: Samples per second
            
        Returns:
            Complete JumpArc data
        """
        # Kinematic equations for vertical motion
        # v0 = sqrt(2 * g * h) for max height
        gravity = self.default_gravity * gravity_multiplier
        initial_velocity = math.sqrt(2 * gravity * jump_height)
        
        # Time to apex: t = v0 / g
        time_to_apex = initial_velocity / gravity
        
        # Generate arc points
        arc_points = []
        total_frames = int(jump_duration * framerate)
        
        for frame in range(total_frames + 1):
            t = frame / framerate
            
            # Position equation: y = v0*t - 0.5*g*t^2
            y = (initial_velocity * t) - (0.5 * gravity * t * t)
            
            # Clamp to ground
            if y < 0:
                y = 0
                
            arc_points.append(y)
        
        return JumpArc(
            initial_velocity=initial_velocity,
            gravity=gravity,
            max_height=jump_height,
            total_duration=jump_duration,
            time_to_apex=time_to_apex,
            arc_points=arc_points
        )
    
    def calculate_variable_jump(
        self,
        min_height: float,
        max_height: float,
        hold_duration: float,
        gravity_multiplier: float = 1.0
    ) -> Dict[str, Any]:
        """
        Variable height jump (hold button = higher jump).
        Common in platformers for responsive feel.
        
        Args:
            min_height: Minimum jump (tap)
            max_height: Maximum jump (hold)
            hold_duration: Time to reach max
            gravity_multiplier: Gravity adjustment
            
        Returns:
            Jump parameters for implementation
        """
        gravity = self.default_gravity * gravity_multiplier
        
        # Calculate velocities for min/max
        min_velocity = math.sqrt(2 * gravity * min_height)
        max_velocity = math.sqrt(2 * gravity * max_height)
        
        # Velocity increase per second of hold
        velocity_gain = (max_velocity - min_velocity) / hold_duration
        
        return {
            'min_velocity': min_velocity,
            'max_velocity': max_velocity,
            'velocity_gain_per_second': velocity_gain,
            'gravity': gravity,
            'hold_duration': hold_duration,
            'implementation': 'Apply velocity_gain * hold_time, clamp to max_velocity'
        }
    
    def calculate_projectile_motion(
        self,
        start_pos: Vector2D,
        velocity: Vector2D,
        gravity_multiplier: float = 1.0,
        max_time: float = 5.0,
        framerate: int = 60
    ) -> ParabolicMotion:
        """
        Calculate 2D projectile trajectory.
        For arrows, grenades, thrown items.
        
        Args:
            start_pos: Starting position
            velocity: Initial velocity (x, y)
            gravity_multiplier: Gravity adjustment
            max_time: Maximum simulation time
            framerate: Samples per second
            
        Returns:
            Complete trajectory data
        """
        gravity = self.default_gravity * gravity_multiplier
        trajectory = []
        
        total_frames = int(max_time * framerate)
        
        for frame in range(total_frames + 1):
            t = frame / framerate
            
            # Horizontal motion (constant velocity)
            x = start_pos.x + velocity.x * t
            
            # Vertical motion (affected by gravity)
            y = start_pos.y + velocity.y * t - 0.5 * gravity * t * t
            
            # Stop if hit ground
            if y <= 0:
                y = 0
                trajectory.append(Vector2D(x, y))
                break
            
            trajectory.append(Vector2D(x, y))
        
        actual_duration = len(trajectory) / framerate
        
        return ParabolicMotion(
            initial_position=start_pos,
            initial_velocity=velocity,
            gravity=gravity,
            duration=actual_duration,
            trajectory=trajectory
        )
    
    def calculate_dash_motion(
        self,
        dash_distance: float,
        dash_duration: float,
        ease_type: str = "ease_out_quad"
    ) -> List[float]:
        """
        Calculate dash movement with easing.
        Creates responsive, juicy dash feel.
        
        Args:
            dash_distance: Total dash distance
            dash_duration: Duration in seconds
            ease_type: Easing function name
            
        Returns:
            List of position deltas per frame (60fps)
        """
        frames = int(dash_duration * 60)
        positions = []
        
        # Get easing function
        ease_func = getattr(Interpolation, ease_type, Interpolation.ease_out_quad)
        
        for frame in range(frames + 1):
            t = frame / frames
            eased_t = ease_func(t)
            position = dash_distance * eased_t
            positions.append(position)
        
        return positions
    
    def calculate_knockback(
        self,
        impact_force: float,
        mass: float = 1.0,
        friction: float = 0.8
    ) -> List[float]:
        """
        Calculate knockback motion with deceleration.
        
        Args:
            impact_force: Initial knockback force
            mass: Object mass (affects acceleration)
            friction: Deceleration rate (0-1)
            
        Returns:
            Position deltas until stopped
        """
        initial_velocity = impact_force / mass
        velocity = initial_velocity
        positions = []
        
        while abs(velocity) > 0.1:  # Stop threshold
            positions.append(velocity / 60)  # Convert to per-frame
            velocity *= friction  # Apply friction
        
        return positions
    
    def calculate_acceleration_curve(
        self,
        max_speed: float,
        acceleration_time: float,
        framerate: int = 60
    ) -> List[float]:
        """
        Calculate smooth acceleration to max speed.
        For responsive movement feel.
        
        Args:
            max_speed: Target speed
            acceleration_time: Time to reach max speed
            framerate: Samples per second
            
        Returns:
            Velocity values over time
        """
        frames = int(acceleration_time * framerate)
        velocities = []
        
        for frame in range(frames + 1):
            t = frame / frames
            # Smooth acceleration curve
            velocity = max_speed * Interpolation.smootherstep(t)
            velocities.append(velocity)
        
        return velocities
