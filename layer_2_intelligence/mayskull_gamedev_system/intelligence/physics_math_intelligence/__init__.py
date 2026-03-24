"""
Physics & Mathematics Intelligence System
Module #157

Provides mathematical foundations and physics simulation for game development.
Integrates with game_design_intelligence to add real calculations.
"""

from .engine import PhysicsMathEngine
from .core.vector_math import Vector2D, Vector3D, Matrix3x3, Interpolation, BezierCurve
from .engines.kinematics import KinematicsEngine, JumpArc, ParabolicMotion
from .engines.dynamics import DynamicsEngine, RigidBody2D, ScreenShakeData
from .engines.collision import CollisionDetector, AABB, Circle, BSPTree

__version__ = "1.0.0"
__module_id__ = 157
__module_name__ = "Physics & Mathematics Intelligence"

__all__ = [
    'PhysicsMathEngine',
    'Vector2D',
    'Vector3D',
    'Matrix3x3',
    'Interpolation',
    'BezierCurve',
    'KinematicsEngine',
    'DynamicsEngine',
    'CollisionDetector',
    'AABB',
    'Circle',
    'BSPTree',
    'JumpArc',
    'RigidBody2D',
    'ScreenShakeData'
]
