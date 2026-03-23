"""
Motion Algorithms System
Extracted from ArtAniLogic.pdf - Foundation Layer Module

Implements physics-based motion, trajectory calculation, velocity/acceleration,
collision detection, and dynamic movement for pixel art animations.
"""

import numpy as np
from typing import Tuple, List, Optional, Callable, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
import math
import logging

logger = logging.getLogger(__name__)

class MotionType(Enum):
    """Types of motion patterns"""
    LINEAR = "linear"
    PARABOLIC = "parabolic"
    CIRCULAR = "circular"
    SINE_WAVE = "sine_wave"
    BEZIER = "bezier"
    SPRING = "spring"
    DAMPED = "damped"

class CollisionShape(Enum):
    """Collision detection shapes"""
    POINT = "point"
    CIRCLE = "circle"
    RECTANGLE = "rectangle"
    POLYGON = "polygon"

@dataclass
class Vector2D:
    """2D vector for physics calculations"""
    x: float = 0.0
    y: float = 0.0
    
    def __add__(self, other: 'Vector2D') -> 'Vector2D':
        return Vector2D(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other: 'Vector2D') -> 'Vector2D':
        return Vector2D(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar: float) -> 'Vector2D':
        return Vector2D(self.x * scalar, self.y * scalar)
    
    def __truediv__(self, scalar: float) -> 'Vector2D':
        return Vector2D(self.x / scalar, self.y / scalar)
    
    @property
    def magnitude(self) -> float:
        return math.sqrt(self.x ** 2 + self.y ** 2)
    
    @property
    def normalized(self) -> 'Vector2D':
        mag = self.magnitude
        if mag == 0:
            return Vector2D(0, 0)
        return Vector2D(self.x / mag, self.y / mag)
    
    def dot(self, other: 'Vector2D') -> float:
        return self.x * other.x + self.y * other.y
    
    def distance_to(self, other: 'Vector2D') -> float:
        return (self - other).magnitude
    
    def to_tuple(self) -> Tuple[float, float]:
        return (self.x, self.y)

@dataclass
class PhysicsBody:
    """Physics body with position, velocity, and acceleration"""
    position: Vector2D = field(default_factory=Vector2D)
    velocity: Vector2D = field(default_factory=Vector2D)
    acceleration: Vector2D = field(default_factory=Vector2D)
    mass: float = 1.0
    drag: float = 0.0
    max_velocity: Optional[float] = None
    
    def apply_force(self, force: Vector2D) -> None:
        """Apply force to body (F = ma, a = F/m)"""
        accel = force / self.mass
        self.acceleration = self.acceleration + accel
    
    def update(self, delta_time: float) -> None:
        """Update physics simulation"""
        # Apply drag
        if self.drag > 0:
            drag_force = self.velocity * -self.drag
            self.apply_force(drag_force)
        
        # Update velocity: v = v0 + at
        self.velocity = self.velocity + self.acceleration * delta_time
        
        # Clamp to max velocity
        if self.max_velocity and self.velocity.magnitude > self.max_velocity:
            self.velocity = self.velocity.normalized * self.max_velocity
        
        # Update position: p = p0 + vt
        self.position = self.position + self.velocity * delta_time
        
        # Reset acceleration
        self.acceleration = Vector2D(0, 0)

class TrajectoryCalculator:
    """Calculate trajectories for projectiles and moving objects"""
    
    @staticmethod
    def parabolic_trajectory(start: Vector2D, velocity: Vector2D, 
                            gravity: float, time: float) -> Vector2D:
        """
        Calculate position along parabolic trajectory
        
        Formula: 
        x(t) = x0 + vx * t
        y(t) = y0 + vy * t - 0.5 * g * t²
        """
        x = start.x + velocity.x * time
        y = start.y + velocity.y * time - 0.5 * gravity * time * time
        return Vector2D(x, y)
    
    @staticmethod
    def calculate_launch_velocity(start: Vector2D, target: Vector2D,
                                  gravity: float, angle: float) -> Optional[Vector2D]:
        """
        Calculate initial velocity to hit target with given angle
        
        Returns None if target is unreachable
        """
        dx = target.x - start.x
        dy = target.y - start.y
        angle_rad = math.radians(angle)
        
        # Calculate initial speed needed
        numerator = gravity * dx * dx
        denominator = 2 * (dx * math.tan(angle_rad) - dy) * math.cos(angle_rad) ** 2
        
        if denominator <= 0:
            return None  # Unreachable
        
        speed_squared = numerator / denominator
        if speed_squared < 0:
            return None
        
        speed = math.sqrt(speed_squared)
        
        vx = speed * math.cos(angle_rad)
        vy = speed * math.sin(angle_rad)
        
        return Vector2D(vx, vy)
    
    @staticmethod
    def bezier_curve(p0: Vector2D, p1: Vector2D, p2: Vector2D, 
                    p3: Vector2D, t: float) -> Vector2D:
        """
        Cubic Bezier curve
        
        Formula: B(t) = (1-t)³P0 + 3(1-t)²tP1 + 3(1-t)t²P2 + t³P3
        """
        t_inv = 1 - t
        
        x = (t_inv**3 * p0.x + 
             3 * t_inv**2 * t * p1.x + 
             3 * t_inv * t**2 * p2.x + 
             t**3 * p3.x)
        
        y = (t_inv**3 * p0.y + 
             3 * t_inv**2 * t * p1.y + 
             3 * t_inv * t**2 * p2.y + 
             t**3 * p3.y)
        
        return Vector2D(x, y)
    
    @staticmethod
    def circular_motion(center: Vector2D, radius: float, 
                       angle: float) -> Vector2D:
        """Calculate position on circular path"""
        x = center.x + radius * math.cos(angle)
        y = center.y + radius * math.sin(angle)
        return Vector2D(x, y)
    
    @staticmethod
    def sine_wave_motion(start: Vector2D, time: float,
                        amplitude: float, frequency: float,
                        direction: Vector2D) -> Vector2D:
        """Calculate position along sine wave"""
        offset = math.sin(time * frequency) * amplitude
        perpendicular = Vector2D(-direction.y, direction.x).normalized
        return start + perpendicular * offset + direction * time

class CollisionDetector:
    """Collision detection system"""
    
    @staticmethod
    def point_in_circle(point: Vector2D, center: Vector2D, 
                       radius: float) -> bool:
        """Check if point is inside circle"""
        return point.distance_to(center) <= radius
    
    @staticmethod
    def point_in_rect(point: Vector2D, rect_pos: Vector2D,
                     width: float, height: float) -> bool:
        """Check if point is inside rectangle"""
        return (rect_pos.x <= point.x <= rect_pos.x + width and
                rect_pos.y <= point.y <= rect_pos.y + height)
    
    @staticmethod
    def circle_circle(pos1: Vector2D, radius1: float,
                     pos2: Vector2D, radius2: float) -> bool:
        """Check if two circles collide"""
        distance = pos1.distance_to(pos2)
        return distance <= (radius1 + radius2)
    
    @staticmethod
    def rect_rect(pos1: Vector2D, w1: float, h1: float,
                 pos2: Vector2D, w2: float, h2: float) -> bool:
        """Check if two rectangles collide (AABB)"""
        return (pos1.x < pos2.x + w2 and
                pos1.x + w1 > pos2.x and
                pos1.y < pos2.y + h2 and
                pos1.y + h1 > pos2.y)
    
    @staticmethod
    def circle_rect(circle_pos: Vector2D, radius: float,
                   rect_pos: Vector2D, width: float, height: float) -> bool:
        """Check if circle collides with rectangle"""
        # Find closest point on rectangle to circle center
        closest_x = max(rect_pos.x, min(circle_pos.x, rect_pos.x + width))
        closest_y = max(rect_pos.y, min(circle_pos.y, rect_pos.y + height))
        closest = Vector2D(closest_x, closest_y)
        
        return circle_pos.distance_to(closest) <= radius
    
    @staticmethod
    def line_intersects_circle(line_start: Vector2D, line_end: Vector2D,
                              circle_pos: Vector2D, radius: float) -> bool:
        """Check if line segment intersects circle"""
        # Vector from start to end
        d = line_end - line_start
        # Vector from start to circle
        f = line_start - circle_pos
        
        a = d.dot(d)
        b = 2 * f.dot(d)
        c = f.dot(f) - radius * radius
        
        discriminant = b * b - 4 * a * c
        
        if discriminant < 0:
            return False
        
        discriminant = math.sqrt(discriminant)
        t1 = (-b - discriminant) / (2 * a)
        t2 = (-b + discriminant) / (2 * a)
        
        return (0 <= t1 <= 1) or (0 <= t2 <= 1)

class SpringPhysics:
    """Spring and damping physics"""
    
    @staticmethod
    def calculate_spring_force(position: Vector2D, target: Vector2D,
                              stiffness: float, damping: float,
                              velocity: Vector2D) -> Vector2D:
        """
        Calculate spring force using Hooke's law with damping
        
        Formula: F = -k(x - x0) - cv
        where k = stiffness, c = damping, v = velocity
        """
        displacement = position - target
        spring_force = displacement * -stiffness
        damping_force = velocity * -damping
        
        return spring_force + damping_force

class MotionController:
    """High-level motion control system"""
    
    def __init__(self):
        self.bodies: Dict[str, PhysicsBody] = {}
        self.trajectories: Dict[str, Callable] = {}
        self.collision_detector = CollisionDetector()
        
        logger.info("[OK] Motion Controller initialized")
    
    def add_body(self, name: str, body: PhysicsBody) -> None:
        """Add physics body to simulation"""
        self.bodies[name] = body
        logger.info(f"[OK] Added body '{name}' at {body.position.to_tuple()}")
    
    def remove_body(self, name: str) -> bool:
        """Remove body from simulation"""
        if name in self.bodies:
            del self.bodies[name]
            return True
        return False
    
    def apply_gravity(self, gravity: Vector2D = Vector2D(0, 9.8)) -> None:
        """Apply gravity to all bodies"""
        for body in self.bodies.values():
            body.apply_force(gravity * body.mass)
    
    def check_collisions(self, body1_name: str, body2_name: str,
                        radius1: float = 10.0, radius2: float = 10.0) -> bool:
        """Check collision between two bodies (circle collision)"""
        if body1_name not in self.bodies or body2_name not in self.bodies:
            return False
        
        pos1 = self.bodies[body1_name].position
        pos2 = self.bodies[body2_name].position
        
        return self.collision_detector.circle_circle(pos1, radius1, pos2, radius2)
    
    def update_all(self, delta_time: float) -> None:
        """Update all physics bodies"""
        for body in self.bodies.values():
            body.update(delta_time)
    
    def get_position(self, name: str) -> Optional[Tuple[float, float]]:
        """Get body position as tuple"""
        if name in self.bodies:
            return self.bodies[name].position.to_tuple()
        return None

class PathFollower:
    """Follow predefined paths with various motion types"""
    
    def __init__(self, path_points: List[Vector2D]):
        self.path_points = path_points
        self.current_index = 0
        self.t = 0.0  # Progress along current segment
        
    def update(self, speed: float, delta_time: float) -> Vector2D:
        """Update position along path"""
        if self.current_index >= len(self.path_points) - 1:
            return self.path_points[-1]  # End of path
        
        # Get current segment
        start = self.path_points[self.current_index]
        end = self.path_points[self.current_index + 1]
        
        # Calculate segment length
        segment_vec = end - start
        segment_length = segment_vec.magnitude
        
        if segment_length == 0:
            self.current_index += 1
            return start
        
        # Update progress
        progress_delta = (speed * delta_time) / segment_length
        self.t += progress_delta
        
        # Move to next segment if needed
        if self.t >= 1.0:
            self.t = 0.0
            self.current_index += 1
            
            if self.current_index >= len(self.path_points) - 1:
                return self.path_points[-1]
            
            start = self.path_points[self.current_index]
            end = self.path_points[self.current_index + 1]
            segment_vec = end - start
        
        # Linear interpolation along segment
        return start + segment_vec * self.t
    
    def reset(self) -> None:
        """Reset to start of path"""
        self.current_index = 0
        self.t = 0.0

logger.info("[OK] Motion Algorithms System initialized")
