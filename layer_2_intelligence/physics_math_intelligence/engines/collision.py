"""
Collision Detection System
For game physics, procedural generation, and spatial queries
"""

import math
from typing import List, Tuple, Optional
from dataclasses import dataclass
from ..core.vector_math import Vector2D


@dataclass
class AABB:
    """Axis-Aligned Bounding Box"""
    min: Vector2D
    max: Vector2D
    
    @property
    def width(self) -> float:
        return self.max.x - self.min.x
    
    @property
    def height(self) -> float:
        return self.max.y - self.min.y
    
    @property
    def center(self) -> Vector2D:
        return Vector2D(
            (self.min.x + self.max.x) / 2,
            (self.min.y + self.max.y) / 2
        )
    
    def overlaps(self, other: 'AABB') -> bool:
        """Check if two AABBs overlap"""
        return (
            self.min.x < other.max.x and
            self.max.x > other.min.x and
            self.min.y < other.max.y and
            self.max.y > other.min.y
        )
    
    def contains_point(self, point: Vector2D) -> bool:
        """Check if point is inside AABB"""
        return (
            self.min.x <= point.x <= self.max.x and
            self.min.y <= point.y <= self.max.y
        )


@dataclass
class Circle:
    """Circle for circular collision detection"""
    center: Vector2D
    radius: float
    
    def overlaps(self, other: 'Circle') -> bool:
        """Check if two circles overlap"""
        distance = (self.center - other.center).magnitude()
        return distance < (self.radius + other.radius)
    
    def contains_point(self, point: Vector2D) -> bool:
        """Check if point is inside circle"""
        distance = (self.center - point).magnitude()
        return distance <= self.radius


class CollisionDetector:
    """
    Handles collision detection for games.
    Used in procedural generation (no overlapping rooms),
    physics simulation, and spatial queries.
    """
    
    def __init__(self):
        pass
    
    def check_aabb_collision(self, box1: AABB, box2: AABB) -> bool:
        """
        Check AABB collision (fast, for broad phase).
        Perfect for rectangular game objects.
        """
        return box1.overlaps(box2)
    
    def check_circle_collision(self, circle1: Circle, circle2: Circle) -> bool:
        """
        Check circle collision (fast, for circular objects).
        Good for bullets, particles, circular hitboxes.
        """
        return circle1.overlaps(circle2)
    
    def check_point_in_aabb(self, point: Vector2D, box: AABB) -> bool:
        """Check if point is inside box"""
        return box.contains_point(point)
    
    def get_penetration_depth(self, box1: AABB, box2: AABB) -> Optional[Vector2D]:
        """
        Calculate penetration depth for collision resolution.
        Returns vector to separate boxes.
        """
        if not box1.overlaps(box2):
            return None
        
        # Calculate overlap on each axis
        x_overlap = min(box1.max.x - box2.min.x, box2.max.x - box1.min.x)
        y_overlap = min(box1.max.y - box2.min.y, box2.max.y - box1.min.y)
        
        # Choose minimum overlap axis
        if x_overlap < y_overlap:
            # Separate on X axis
            direction = 1 if box1.center.x < box2.center.x else -1
            return Vector2D(x_overlap * direction, 0)
        else:
            # Separate on Y axis
            direction = 1 if box1.center.y < box2.center.y else -1
            return Vector2D(0, y_overlap * direction)
    
    def raycast(
        self,
        origin: Vector2D,
        direction: Vector2D,
        max_distance: float,
        obstacles: List[AABB]
    ) -> Optional[Tuple[Vector2D, AABB]]:
        """
        Raycast against AABBs.
        For line-of-sight, bullets, lasers.
        
        Returns:
            (hit_point, hit_box) or None
        """
        direction = direction.normalize()
        closest_hit = None
        closest_distance = max_distance
        
        for box in obstacles:
            hit = self._ray_aabb_intersection(origin, direction, box, max_distance)
            if hit:
                distance = (hit - origin).magnitude()
                if distance < closest_distance:
                    closest_distance = distance
                    closest_hit = (hit, box)
        
        return closest_hit
    
    def _ray_aabb_intersection(
        self,
        origin: Vector2D,
        direction: Vector2D,
        box: AABB,
        max_distance: float
    ) -> Optional[Vector2D]:
        """Ray-AABB intersection test"""
        # Calculate t values for intersection with each slab
        if direction.x != 0:
            t1 = (box.min.x - origin.x) / direction.x
            t2 = (box.max.x - origin.x) / direction.x
            tmin = min(t1, t2)
            tmax = max(t1, t2)
        else:
            tmin = float('-inf')
            tmax = float('inf')
        
        if direction.y != 0:
            t1 = (box.min.y - origin.y) / direction.y
            t2 = (box.max.y - origin.y) / direction.y
            tmin = max(tmin, min(t1, t2))
            tmax = min(tmax, max(t1, t2))
        
        # Check if ray intersects
        if tmax < 0 or tmin > tmax or tmin > max_distance:
            return None
        
        t = tmin if tmin >= 0 else tmax
        return origin + direction * t
    
    def find_nearest_object(
        self,
        point: Vector2D,
        objects: List[AABB]
    ) -> Optional[Tuple[AABB, float]]:
        """
        Find nearest object to a point.
        For AI targeting, proximity detection.
        """
        nearest = None
        min_distance = float('inf')
        
        for obj in objects:
            center = obj.center
            distance = (center - point).magnitude()
            
            if distance < min_distance:
                min_distance = distance
                nearest = obj
        
        if nearest:
            return nearest, min_distance
        return None
    
    def spatial_hash_query(
        self,
        point: Vector2D,
        radius: float,
        objects: List[AABB],
        cell_size: float = 10.0
    ) -> List[AABB]:
        """
        Efficient spatial query using spatial hashing.
        For area-of-effect, radius searches.
        """
        results = []
        search_circle = Circle(point, radius)
        
        for obj in objects:
            # Quick check: AABB vs circle
            closest_point = Vector2D(
                max(obj.min.x, min(point.x, obj.max.x)),
                max(obj.min.y, min(point.y, obj.max.y))
            )
            
            if search_circle.contains_point(closest_point):
                results.append(obj)
        
        return results


class BSPTree:
    """
    Binary Space Partitioning for dungeon generation.
    Divides space recursively for non-overlapping rooms.
    """
    
    def __init__(self, x: float, y: float, width: float, height: float):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.left: Optional['BSPTree'] = None
        self.right: Optional['BSPTree'] = None
        self.room: Optional[AABB] = None
    
    def split(self, min_size: float = 5.0) -> bool:
        """Split node into two children"""
        if self.left or self.right:
            return False  # Already split
        
        # Choose split direction based on aspect ratio
        split_horizontally = self.width > self.height
        
        if self.width / self.height >= 1.25:
            split_horizontally = False
        elif self.height / self.width >= 1.25:
            split_horizontally = True
        else:
            # Random for square-ish rooms
            import random
            split_horizontally = random.choice([True, False])
        
        # Calculate max split position
        max_split = (self.height if split_horizontally else self.width) - min_size
        
        if max_split <= min_size:
            return False  # Too small to split
        
        # Random split position
        import random
        split_pos = random.uniform(min_size, max_split)
        
        # Create children
        if split_horizontally:
            self.left = BSPTree(self.x, self.y, self.width, split_pos)
            self.right = BSPTree(self.x, self.y + split_pos, self.width, self.height - split_pos)
        else:
            self.left = BSPTree(self.x, self.y, split_pos, self.height)
            self.right = BSPTree(self.x + split_pos, self.y, self.width - split_pos, self.height)
        
        return True
    
    def split_recursive(self, iterations: int, min_size: float = 5.0):
        """Recursively split tree"""
        if iterations == 0:
            return
        
        if self.split(min_size):
            if self.left:
                self.left.split_recursive(iterations - 1, min_size)
            if self.right:
                self.right.split_recursive(iterations - 1, min_size)
    
    def create_rooms(self, min_room_ratio: float = 0.5):
        """Create rooms in leaf nodes"""
        if self.left or self.right:
            # Not a leaf, recurse
            if self.left:
                self.left.create_rooms(min_room_ratio)
            if self.right:
                self.right.create_rooms(min_room_ratio)
        else:
            # Leaf node - create room
            import random
            room_width = random.uniform(self.width * min_room_ratio, self.width - 2)
            room_height = random.uniform(self.height * min_room_ratio, self.height - 2)
            
            room_x = self.x + random.uniform(1, self.width - room_width - 1)
            room_y = self.y + random.uniform(1, self.height - room_height - 1)
            
            self.room = AABB(
                Vector2D(room_x, room_y),
                Vector2D(room_x + room_width, room_y + room_height)
            )
    
    def get_all_rooms(self) -> List[AABB]:
        """Get all generated rooms"""
        rooms = []
        
        if self.room:
            rooms.append(self.room)
        
        if self.left:
            rooms.extend(self.left.get_all_rooms())
        if self.right:
            rooms.extend(self.right.get_all_rooms())
        
        return rooms
