"""
Vector and Matrix Mathematics
Foundation for 3D transformations, physics calculations, and game math
"""

import math
from typing import Tuple, List, Optional
from dataclasses import dataclass


@dataclass
class Vector2D:
    """2D Vector for 2D games and UI"""
    x: float
    y: float
    
    def __add__(self, other: 'Vector2D') -> 'Vector2D':
        return Vector2D(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other: 'Vector2D') -> 'Vector2D':
        return Vector2D(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar: float) -> 'Vector2D':
        return Vector2D(self.x * scalar, self.y * scalar)
    
    def __truediv__(self, scalar: float) -> 'Vector2D':
        return Vector2D(self.x / scalar, self.y / scalar)
    
    def magnitude(self) -> float:
        """Calculate vector length"""
        return math.sqrt(self.x ** 2 + self.y ** 2)
    
    def normalize(self) -> 'Vector2D':
        """Return unit vector"""
        mag = self.magnitude()
        if mag == 0:
            return Vector2D(0, 0)
        return self / mag
    
    def dot(self, other: 'Vector2D') -> float:
        """Dot product"""
        return self.x * other.x + self.y * other.y
    
    def lerp(self, other: 'Vector2D', t: float) -> 'Vector2D':
        """Linear interpolation"""
        return self + (other - self) * t


@dataclass
class Vector3D:
    """3D Vector for 3D games, physics, and camera math"""
    x: float
    y: float
    z: float
    
    def __add__(self, other: 'Vector3D') -> 'Vector3D':
        return Vector3D(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other: 'Vector3D') -> 'Vector3D':
        return Vector3D(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar: float) -> 'Vector3D':
        return Vector3D(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def __truediv__(self, scalar: float) -> 'Vector3D':
        return Vector3D(self.x / scalar, self.y / scalar, self.z / scalar)
    
    def magnitude(self) -> float:
        """Calculate vector length"""
        return math.sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)
    
    def normalize(self) -> 'Vector3D':
        """Return unit vector"""
        mag = self.magnitude()
        if mag == 0:
            return Vector3D(0, 0, 0)
        return self / mag
    
    def dot(self, other: 'Vector3D') -> float:
        """Dot product"""
        return self.x * other.x + self.y * other.y + self.z * other.z
    
    def cross(self, other: 'Vector3D') -> 'Vector3D':
        """Cross product (perpendicular vector)"""
        return Vector3D(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )
    
    def lerp(self, other: 'Vector3D', t: float) -> 'Vector3D':
        """Linear interpolation"""
        return self + (other - self) * t


class Matrix3x3:
    """3x3 Matrix for 2D transformations"""
    
    def __init__(self, values: List[List[float]] = None):
        if values is None:
            # Identity matrix
            self.m = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        else:
            self.m = values
    
    @staticmethod
    def rotation(angle_radians: float) -> 'Matrix3x3':
        """Create rotation matrix"""
        c = math.cos(angle_radians)
        s = math.sin(angle_radians)
        return Matrix3x3([
            [c, -s, 0],
            [s, c, 0],
            [0, 0, 1]
        ])
    
    @staticmethod
    def scale(sx: float, sy: float) -> 'Matrix3x3':
        """Create scale matrix"""
        return Matrix3x3([
            [sx, 0, 0],
            [0, sy, 0],
            [0, 0, 1]
        ])
    
    @staticmethod
    def translation(tx: float, ty: float) -> 'Matrix3x3':
        """Create translation matrix"""
        return Matrix3x3([
            [1, 0, tx],
            [0, 1, ty],
            [0, 0, 1]
        ])
    
    def multiply(self, other: 'Matrix3x3') -> 'Matrix3x3':
        """Matrix multiplication"""
        result = [[0, 0, 0] for _ in range(3)]
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    result[i][j] += self.m[i][k] * other.m[k][j]
        return Matrix3x3(result)
    
    def transform_vector(self, v: Vector2D) -> Vector2D:
        """Transform 2D vector"""
        x = self.m[0][0] * v.x + self.m[0][1] * v.y + self.m[0][2]
        y = self.m[1][0] * v.x + self.m[1][1] * v.y + self.m[1][2]
        return Vector2D(x, y)


class Interpolation:
    """Interpolation and easing functions for smooth motion"""
    
    @staticmethod
    def lerp(a: float, b: float, t: float) -> float:
        """Linear interpolation"""
        return a + (b - a) * t
    
    @staticmethod
    def ease_in_quad(t: float) -> float:
        """Quadratic ease in"""
        return t * t
    
    @staticmethod
    def ease_out_quad(t: float) -> float:
        """Quadratic ease out"""
        return 1 - (1 - t) * (1 - t)
    
    @staticmethod
    def ease_in_out_quad(t: float) -> float:
        """Quadratic ease in-out"""
        if t < 0.5:
            return 2 * t * t
        return 1 - (-2 * t + 2) ** 2 / 2
    
    @staticmethod
    def ease_out_elastic(t: float) -> float:
        """Elastic ease out (bounce effect)"""
        if t == 0 or t == 1:
            return t
        c4 = (2 * math.pi) / 3
        return math.pow(2, -10 * t) * math.sin((t * 10 - 0.75) * c4) + 1
    
    @staticmethod
    def smoothstep(t: float) -> float:
        """Smooth Hermite interpolation"""
        t = max(0, min(1, t))
        return t * t * (3 - 2 * t)
    
    @staticmethod
    def smootherstep(t: float) -> float:
        """Smoother step (6th order)"""
        t = max(0, min(1, t))
        return t * t * t * (t * (t * 6 - 15) + 10)


class BezierCurve:
    """Bezier curves for smooth paths and animations"""
    
    @staticmethod
    def quadratic(p0: Vector2D, p1: Vector2D, p2: Vector2D, t: float) -> Vector2D:
        """Quadratic Bezier curve"""
        u = 1 - t
        return p0 * (u * u) + p1 * (2 * u * t) + p2 * (t * t)
    
    @staticmethod
    def cubic(p0: Vector2D, p1: Vector2D, p2: Vector2D, p3: Vector2D, t: float) -> Vector2D:
        """Cubic Bezier curve"""
        u = 1 - t
        return (
            p0 * (u * u * u) +
            p1 * (3 * u * u * t) +
            p2 * (3 * u * t * t) +
            p3 * (t * t * t)
        )
    
    @staticmethod
    def sample_curve(control_points: List[Vector2D], samples: int = 100) -> List[Vector2D]:
        """Sample bezier curve at regular intervals"""
        points = []
        for i in range(samples + 1):
            t = i / samples
            if len(control_points) == 3:
                points.append(BezierCurve.quadratic(*control_points, t))
            elif len(control_points) == 4:
                points.append(BezierCurve.cubic(*control_points, t))
        return points
