"""
Smoke tests for layer_2_intelligence.physics_math_intelligence
Tests 3 engines: DynamicsEngine, KinematicsEngine, PhysicsMathEngine
"""

import pytest
from layer_2_intelligence.physics_math_intelligence import (
    DynamicsEngine,
    KinematicsEngine,
    PhysicsMathEngine,
    Vector2D,
    Vector3D,
    RigidBody2D,
    AABB,
)


@pytest.fixture
def dynamics_engine():
    return DynamicsEngine()


@pytest.fixture
def kinematics_engine():
    return KinematicsEngine()


@pytest.fixture
def physics_math_engine():
    return PhysicsMathEngine()


# DynamicsEngine Tests
def test_dynamics_engine_init(dynamics_engine):
    """DynamicsEngine instantiates"""
    assert dynamics_engine is not None
    assert dynamics_engine.gravity == 9.8


def test_calculate_friction_motion(dynamics_engine):
    """Test friction motion calculation"""
    result = dynamics_engine.calculate_friction_motion(
        initial_velocity=10.0,
        friction_coefficient=0.5,
        surface_type='normal'
    )
    assert isinstance(result, list)
    assert len(result) > 0
    assert result[0] == 10.0  # Initial velocity


def test_calculate_spring_motion(dynamics_engine):
    """Test spring motion calculation"""
    result = dynamics_engine.calculate_spring_motion(
        displacement=1.0,
        spring_constant=100.0,
        damping=10.0,
        mass=1.0,
        duration=1.0,
        framerate=60
    )
    assert isinstance(result, list)
    assert len(result) == 60  # 1 second at 60 FPS


def test_simulate_screen_shake(dynamics_engine):
    """Test screen shake simulation"""
    result = dynamics_engine.simulate_screen_shake(
        impact_force=5.0,
        duration=0.5,
        framerate=60
    )
    assert result is not None
    assert hasattr(result, 'amplitude')
    assert hasattr(result, 'samples')


def test_calculate_impulse_response(dynamics_engine):
    """Test impulse response on rigid body"""
    body = RigidBody2D(
        position=Vector2D(0.0, 0.0),
        velocity=Vector2D(0.0, 0.0),
        acceleration=Vector2D(0.0, 0.0),
        mass=1.0
    )
    impulse = Vector2D(10.0, 5.0)
    
    result = dynamics_engine.calculate_impulse_response(body, impulse)
    assert isinstance(result, RigidBody2D)
    assert result.velocity.x != 0.0  # Velocity should change


def test_simulate_collision_response(dynamics_engine):
    """Test collision response between two bodies"""
    body_a = RigidBody2D(
        position=Vector2D(0.0, 0.0),
        velocity=Vector2D(5.0, 0.0),
        acceleration=Vector2D(0.0, 0.0),
        mass=1.0
    )
    body_b = RigidBody2D(
        position=Vector2D(10.0, 0.0),
        velocity=Vector2D(-5.0, 0.0),
        acceleration=Vector2D(0.0, 0.0),
        mass=1.0
    )
    collision_normal = Vector2D(1.0, 0.0)
    
    result_a, result_b = dynamics_engine.simulate_collision_response(
        body_a, body_b, collision_normal
    )
    assert isinstance(result_a, RigidBody2D)
    assert isinstance(result_b, RigidBody2D)


def test_calculate_momentum_transfer(dynamics_engine):
    """Test momentum transfer calculation"""
    moving = RigidBody2D(
        position=Vector2D(0.0, 0.0),
        velocity=Vector2D(10.0, 0.0),
        acceleration=Vector2D(0.0, 0.0),
        mass=2.0
    )
    stationary = RigidBody2D(
        position=Vector2D(5.0, 0.0),
        velocity=Vector2D(0.0, 0.0),
        acceleration=Vector2D(0.0, 0.0),
        mass=1.0
    )
    
    v1_final, v2_final = dynamics_engine.calculate_momentum_transfer(moving, stationary)
    assert isinstance(v1_final, float)
    assert isinstance(v2_final, float)


# KinematicsEngine Tests
def test_kinematics_engine_init(kinematics_engine):
    """KinematicsEngine instantiates"""
    assert kinematics_engine is not None


def test_calculate_jump_arc(kinematics_engine):
    """Test jump arc calculation"""
    result = kinematics_engine.calculate_jump_arc(
        jump_height=5.0,
        jump_duration=1.0,
        gravity_multiplier=1.0,
        framerate=60
    )
    assert result is not None
    assert hasattr(result, 'arc_points')
    assert hasattr(result, 'max_height')


def test_calculate_acceleration_curve(kinematics_engine):
    """Test acceleration curve calculation"""
    result = kinematics_engine.calculate_acceleration_curve(
        max_speed=10.0,
        acceleration_time=2.0,
        framerate=60
    )
    assert isinstance(result, list)
    assert len(result) > 0  # Returns variable size list


def test_calculate_dash_motion(kinematics_engine):
    """Test dash motion calculation"""
    result = kinematics_engine.calculate_dash_motion(
        dash_distance=5.0,
        dash_duration=0.2,
        ease_type='ease_out_quad'
    )
    assert isinstance(result, list)
    assert len(result) > 0


def test_calculate_knockback(kinematics_engine):
    """Test knockback calculation"""
    result = kinematics_engine.calculate_knockback(
        impact_force=10.0,
        mass=1.0,
        friction=0.8
    )
    assert isinstance(result, list)
    assert len(result) > 0


def test_calculate_projectile_motion(kinematics_engine):
    """Test projectile motion calculation"""
    result = kinematics_engine.calculate_projectile_motion(
        start_pos=Vector2D(0.0, 0.0),
        velocity=Vector2D(10.0, 15.0),
        gravity_multiplier=1.0,
        max_time=3.0,
        framerate=60
    )
    assert result is not None
    assert hasattr(result, 'trajectory')
    assert len(result.trajectory) > 0


def test_calculate_variable_jump(kinematics_engine):
    """Test variable jump height calculation"""
    result = kinematics_engine.calculate_variable_jump(
        min_height=2.0,
        max_height=5.0,
        hold_duration=0.5,
        gravity_multiplier=1.0
    )
    assert isinstance(result, dict)
    assert 'min_velocity' in result
    assert 'max_velocity' in result
    assert 'implementation' in result


# PhysicsMathEngine Tests
def test_physics_math_engine_init(physics_math_engine):
    """PhysicsMathEngine instantiates"""
    assert physics_math_engine is not None


def test_calculate_movement_physics(physics_math_engine):
    """Test movement physics calculation"""
    result = physics_math_engine.calculate_movement_physics(
        max_speed=10.0,
        acceleration_time=1.5,
        friction_coefficient=0.85,
        surface_type='normal'
    )
    assert isinstance(result, dict)
    assert 'max_speed' in result
    assert 'acceleration_curve' in result
    assert 'implementation' in result


def test_calculate_dash_physics(physics_math_engine):
    """Test dash physics calculation"""
    result = physics_math_engine.calculate_dash_physics(
        dash_distance=5.0,
        dash_duration=0.2
    )
    assert isinstance(result, list)
    assert len(result) > 0


def test_calculate_knockback_physics(physics_math_engine):
    """Test knockback physics calculation"""
    result = physics_math_engine.calculate_knockback_physics(
        knockback_force=10.0,
        entity_mass=1.0
    )
    assert isinstance(result, list)
    assert len(result) > 0


def test_calculate_screen_shake_physics(physics_math_engine):
    """Test screen shake physics calculation"""
    result = physics_math_engine.calculate_screen_shake_physics(
        impact_force=5.0,
        duration=0.5
    )
    assert result is not None
    assert hasattr(result, 'amplitude')
    assert hasattr(result, 'samples')


def test_optimize_jump_physics(physics_math_engine):
    """Test jump physics optimization"""
    result = physics_math_engine.optimize_jump_physics(
        jump_height=5.0,
        jump_duration=1.0,
        gravity_multiplier=1.0,
        enable_variable_jump=True
    )
    assert isinstance(result, dict)
    assert 'gravity' in result
    assert 'initial_velocity' in result


def test_interpolate_ease(physics_math_engine):
    """Test easing interpolation"""
    result = physics_math_engine.interpolate_ease(
        start=0.0,
        end=10.0,
        t=0.5,
        ease_type='smoothstep'
    )
    assert isinstance(result, float)
    assert 0.0 <= result <= 10.0


def test_create_spring_animation(physics_math_engine):
    """Test spring animation creation"""
    result = physics_math_engine.create_spring_animation(
        displacement=1.0,
        stiffness=100.0,
        damping=10.0
    )
    assert isinstance(result, list)
    assert len(result) > 0


def test_generate_bsp_dungeon(physics_math_engine):
    """Test BSP dungeon generation"""
    result = physics_math_engine.generate_bsp_dungeon(
        width=100.0,
        height=100.0,
        split_iterations=3,
        min_room_size=10.0
    )
    assert isinstance(result, dict)
    assert 'rooms' in result
    assert 'room_count' in result
    assert 'bsp_tree' in result


def test_check_room_overlap(physics_math_engine):
    """Test room overlap detection"""
    room = AABB(min=Vector2D(0.0, 0.0), max=Vector2D(10.0, 10.0))
    existing = [AABB(min=Vector2D(20.0, 20.0), max=Vector2D(30.0, 30.0))]
    
    result = physics_math_engine.check_room_overlap(room, existing)
    assert isinstance(result, bool)
    assert result is False  # No overlap


def test_find_room_connections(physics_math_engine):
    """Test finding room connections"""
    rooms = [
        AABB(min=Vector2D(0.0, 0.0), max=Vector2D(10.0, 10.0)),
        AABB(min=Vector2D(15.0, 0.0), max=Vector2D(25.0, 10.0))
    ]
    
    result = physics_math_engine.find_room_connections(rooms, max_distance=20.0)
    assert isinstance(result, list)


def test_calculate_isometric_projection(physics_math_engine):
    """Test isometric projection calculation"""
    world_pos = Vector3D(10.0, 0.0, 5.0)
    result = physics_math_engine.calculate_isometric_projection(
        world_pos=world_pos,
        angle=30.0
    )
    assert isinstance(result, Vector2D)


def test_calculate_sprite_transform(physics_math_engine):
    """Test sprite transform calculation"""
    result = physics_math_engine.calculate_sprite_transform(
        position=Vector2D(10.0, 20.0),
        rotation_degrees=45.0,
        scale=Vector2D(2.0, 2.0)
    )
    assert result is not None
    # Matrix3x3 returned


def test_create_smooth_camera_path(physics_math_engine):
    """Test smooth camera path generation"""
    waypoints = [
        Vector2D(0.0, 0.0),
        Vector2D(10.0, 10.0),
        Vector2D(20.0, 0.0)
    ]
    result = physics_math_engine.create_smooth_camera_path(
        waypoints=waypoints,
        smoothness=50
    )
    assert isinstance(result, list)
    assert len(result) > len(waypoints)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
