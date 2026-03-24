"""
Physics & Mathematics Intelligence Engine
Module #157

Integrates mathematical foundations and physics simulation
for game development systems.
"""

from .engines.kinematics import KinematicsEngine, JumpArc, ParabolicMotion
from .engines.dynamics import DynamicsEngine, RigidBody2D, ScreenShakeData
from .engines.collision import (
    CollisionDetector, AABB, Circle, BSPTree
)
from .core.vector_math import (
    Vector2D, Vector3D, Matrix3x3,
    Interpolation, BezierCurve
)


class PhysicsMathEngine:
    """
    Main engine integrating all physics and math systems.
    Designed to enhance game_design_intelligence module.
    """
    
    def __init__(self, gravity: float = 9.8):
        """
        Initialize physics and math engines.
        
        Args:
            gravity: Gravity constant (default 9.8 m/s²)
        """
        self.kinematics = KinematicsEngine()
        self.dynamics = DynamicsEngine(gravity)
        self.collision = CollisionDetector()
        
        self.gravity = gravity
    
    # ========== GAME FEEL INTEGRATION ==========
    
    def optimize_jump_physics(
        self,
        jump_height: float,
        jump_duration: float,
        gravity_multiplier: float = 1.0,
        enable_variable_jump: bool = True
    ) -> dict:
        """
        Calculate complete jump physics for platformers.
        Replaces placeholder GameFeelOptimizer.optimize_jump().
        
        Returns:
            Complete jump implementation data
        """
        # Calculate base jump arc
        arc = self.kinematics.calculate_jump_arc(
            jump_height=jump_height,
            jump_duration=jump_duration,
            gravity_multiplier=gravity_multiplier
        )
        
        result = {
            'arc': arc,
            'initial_velocity': arc.initial_velocity,
            'gravity': arc.gravity,
            'time_to_apex': arc.time_to_apex,
            'arc_points': arc.arc_points,
            'implementation': {
                'on_jump_pressed': f'velocity.y = {arc.initial_velocity:.2f}',
                'every_frame': f'velocity.y -= {arc.gravity:.2f} * deltaTime',
                'collision_ground': 'if (position.y <= 0) velocity.y = 0',
                'variable_jump_logic': 'if (jumpButtonHeld) velocity.y += gainRate * deltaTime'
            }
        }
        
        # Add variable jump height
        if enable_variable_jump:
            variable = self.kinematics.calculate_variable_jump(
                min_height=jump_height * 0.4,
                max_height=jump_height,
                hold_duration=0.2,
                gravity_multiplier=gravity_multiplier
            )
            result['variable_jump'] = variable
        
        return result
    
    def calculate_screen_shake_physics(
        self,
        impact_force: float,
        duration: float = 0.5
    ) -> ScreenShakeData:
        """
        Physics-based screen shake (damped harmonic oscillator).
        Replaces placeholder screen shake values.
        """
        return self.dynamics.simulate_screen_shake(impact_force, duration)
    
    def calculate_movement_physics(
        self,
        max_speed: float,
        acceleration_time: float,
        friction_coefficient: float = 0.85,
        surface_type: str = "normal"
    ) -> dict:
        """
        Calculate realistic movement with acceleration and friction.
        For responsive character control.
        """
        # Acceleration curve
        acceleration_curve = self.kinematics.calculate_acceleration_curve(
            max_speed=max_speed,
            acceleration_time=acceleration_time
        )
        
        # Deceleration with friction
        friction_curve = self.dynamics.calculate_friction_motion(
            initial_velocity=max_speed,
            friction_coefficient=friction_coefficient,
            surface_type=surface_type
        )
        
        return {
            'acceleration_curve': acceleration_curve,
            'friction_curve': friction_curve,
            'max_speed': max_speed,
            'implementation': {
                'accelerate': 'Use acceleration_curve values per frame',
                'decelerate': 'velocity *= friction_coefficient each frame',
                'stop_threshold': 0.01
            }
        }
    
    def calculate_dash_physics(
        self,
        dash_distance: float,
        dash_duration: float = 0.2
    ) -> list:
        """
        Calculate juicy dash with easing.
        """
        return self.kinematics.calculate_dash_motion(
            dash_distance=dash_distance,
            dash_duration=dash_duration,
            ease_type="ease_out_quad"
        )
    
    def calculate_knockback_physics(
        self,
        knockback_force: float,
        entity_mass: float = 1.0
    ) -> list:
        """
        Calculate knockback motion from hits.
        """
        return self.kinematics.calculate_knockback(
            impact_force=knockback_force,
            mass=entity_mass,
            friction=0.8
        )
    
    # ========== PROCEDURAL GENERATION INTEGRATION ==========
    
    def generate_bsp_dungeon(
        self,
        width: float,
        height: float,
        split_iterations: int = 4,
        min_room_size: float = 5.0
    ) -> dict:
        """
        Generate dungeon using Binary Space Partitioning.
        For ProceduralContentGenerator agent.
        """
        bsp = BSPTree(0, 0, width, height)
        bsp.split_recursive(split_iterations, min_room_size)
        bsp.create_rooms(min_room_ratio=0.6)
        
        rooms = bsp.get_all_rooms()
        
        return {
            'bsp_tree': bsp,
            'rooms': rooms,
            'room_count': len(rooms),
            'collision_free': True  # BSP guarantees no overlaps
        }
    
    def check_room_overlap(
        self,
        new_room: AABB,
        existing_rooms: list
    ) -> bool:
        """
        Check if new room overlaps with existing rooms.
        For procedural generation validation.
        """
        for room in existing_rooms:
            if self.collision.check_aabb_collision(new_room, room):
                return True
        return False
    
    def find_room_connections(
        self,
        rooms: list,
        max_distance: float = 50.0
    ) -> list:
        """
        Find optimal room connections for corridors.
        Returns list of (room_a, room_b) pairs.
        """
        connections = []
        
        for i, room_a in enumerate(rooms):
            nearest = None
            min_dist = max_distance
            
            for j, room_b in enumerate(rooms):
                if i >= j:
                    continue
                
                dist = (room_a.center - room_b.center).magnitude()
                if dist < min_dist:
                    min_dist = dist
                    nearest = room_b
            
            if nearest:
                connections.append((room_a, nearest))
        
        return connections
    
    # ========== VISUAL/CAMERA MATH ==========
    
    def calculate_isometric_projection(
        self,
        world_pos: Vector3D,
        angle: float = 30.0
    ) -> Vector2D:
        """
        Convert 3D world coordinates to isometric 2D screen space.
        For isometric games.
        """
        angle_rad = math.radians(angle)
        
        screen_x = (world_pos.x - world_pos.z) * math.cos(angle_rad)
        screen_y = (world_pos.x + world_pos.z) * math.sin(angle_rad) - world_pos.y
        
        return Vector2D(screen_x, screen_y)
    
    def create_smooth_camera_path(
        self,
        waypoints: list,
        smoothness: int = 100
    ) -> list:
        """
        Create smooth camera path using Bezier curves.
        For cinematics, camera movement.
        """
        if len(waypoints) < 3:
            return waypoints
        
        # Use waypoints as Bezier control points
        return BezierCurve.sample_curve(waypoints, smoothness)
    
    def calculate_sprite_transform(
        self,
        position: Vector2D,
        rotation_degrees: float,
        scale: Vector2D
    ) -> Matrix3x3:
        """
        Calculate complete sprite transformation matrix.
        For retro console sprite rendering.
        """
        # Create transformation matrices
        translation = Matrix3x3.translation(position.x, position.y)
        rotation = Matrix3x3.rotation(math.radians(rotation_degrees))
        scale_matrix = Matrix3x3.scale(scale.x, scale.y)
        
        # Combine: Scale -> Rotate -> Translate
        transform = translation.multiply(rotation).multiply(scale_matrix)
        
        return transform
    
    # ========== UTILITY FUNCTIONS ==========
    
    def interpolate_ease(
        self,
        start: float,
        end: float,
        t: float,
        ease_type: str = "smoothstep"
    ) -> float:
        """
        Interpolate with easing function.
        For smooth animations and transitions.
        """
        ease_func = getattr(Interpolation, ease_type, Interpolation.smoothstep)
        eased_t = ease_func(t)
        return Interpolation.lerp(start, end, eased_t)
    
    def create_spring_animation(
        self,
        displacement: float,
        stiffness: float = 100.0,
        damping: float = 10.0
    ) -> list:
        """
        Create springy animation for UI or platforms.
        """
        return self.dynamics.calculate_spring_motion(
            displacement=displacement,
            spring_constant=stiffness,
            damping=damping
        )


import math

__all__ = [
    'PhysicsMathEngine',
    'Vector2D',
    'Vector3D',
    'Matrix3x3',
    'AABB',
    'Circle',
    'JumpArc',
    'RigidBody2D',
    'Interpolation',
    'BezierCurve'
]
