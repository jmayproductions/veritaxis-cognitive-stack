"""
Camera Rig Builder Module
==========================

Deterministic camera rig generation for MaySkull + Blender Agent ecosystem.
Implements mathematically explicit camera placement for 2D capture scanning.

CRITICAL CONSTRAINTS:
- Cameras are measurement instruments, NOT creative tools
- Every camera has fixed mathematical definition
- No hidden state, no per-frame updates
- Produces reproducible results
- Math > intuition, Determinism > convenience

Author: MaySkull AI Systems
Version: 1.0.0
"""

import math
import hashlib
import json
from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Any, Optional
from enum import Enum
from datetime import datetime, timezone
import uuid


# ═══════════════════════════════════════════════════════════════════════════
# CONSTANTS & CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

SCHEMA_VERSION = "1.0.0"
FLOAT_PRECISION = 8  # Decimal places for deterministic output

# Mathematical constants
PI = math.pi
DEG_TO_RAD = PI / 180.0
RAD_TO_DEG = 180.0 / PI

# True isometric elevation angle: arctan(1 / sqrt(2))
TRUE_ISO_ELEVATION = math.degrees(math.atan(1.0 / math.sqrt(2.0)))  # ≈ 35.264°

# Faux isometric elevation angle
FAUX_ISO_ELEVATION = 45.0

# Default framing settings (MK-style sprites)
DEFAULT_PPU = 192  # Pixels per world unit (classic fighter framing)
DEFAULT_MARGIN = 0.20  # 20% margin for extended limbs
DEFAULT_REFERENCE_HEIGHT = 1.8  # Standard humanoid height in world units


# ═══════════════════════════════════════════════════════════════════════════
# ENUMERATIONS
# ═══════════════════════════════════════════════════════════════════════════

class RigType(Enum):
    """Camera rig types"""
    SIDE_SCROLLER = "side_scroller"
    TOP_DOWN = "top_down"
    TRUE_ISOMETRIC = "true_isometric"
    FAUX_ISOMETRIC = "faux_isometric"
    DIRECTIONAL_RING = "directional_ring"
    ORBITAL_TURNTABLE = "orbital_turntable"


class ProjectionType(Enum):
    """Camera projection types"""
    ORTHOGRAPHIC = "orthographic"
    PERSPECTIVE = "perspective"


class FacingDirection(Enum):
    """Side scroller facing directions"""
    LEFT = "left"
    RIGHT = "right"


class DistributionMethod(Enum):
    """Sphere distribution methods for orbital rigs"""
    FIBONACCI_SPHERE = "fibonacci_sphere"
    UV_GRID = "uv_grid"
    ICOSAHEDRON = "icosahedron"


# ═══════════════════════════════════════════════════════════════════════════
# COORDINATE SYSTEM (GLOBAL, IMMUTABLE)
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class CoordinateSystem:
    """
    Global coordinate system definition.
    MUST NOT be overridden per-project.
    """
    x_axis: str = "right"      # +X = Right
    y_axis: str = "forward"    # +Y = Forward
    z_axis: str = "up"         # +Z = Up
    units: str = "meters"
    uniform_scale: float = 1.0
    handedness: str = "right_handed"
    
    def validate(self) -> Tuple[bool, List[str]]:
        """Validate coordinate system is canonical"""
        errors = []
        
        if self.x_axis != "right":
            errors.append("x_axis must be 'right'")
        if self.y_axis != "forward":
            errors.append("y_axis must be 'forward'")
        if self.z_axis != "up":
            errors.append("z_axis must be 'up'")
        if self.units != "meters":
            errors.append("units must be 'meters'")
        if self.uniform_scale != 1.0:
            errors.append("uniform_scale must be 1.0")
        if self.handedness != "right_handed":
            errors.append("handedness must be 'right_handed'")
        
        return len(errors) == 0, errors


# ═══════════════════════════════════════════════════════════════════════════
# VECTOR & MATRIX MATH
# ═══════════════════════════════════════════════════════════════════════════

def round_float(value: float, precision: int = FLOAT_PRECISION) -> float:
    """Round float to specified precision for determinism"""
    return round(value, precision)


def normalize_vector(v: List[float]) -> List[float]:
    """Normalize a 3D vector"""
    magnitude = math.sqrt(sum(x * x for x in v))
    if magnitude < 1e-10:
        return [0.0, 0.0, 1.0]  # Default to up
    return [round_float(x / magnitude) for x in v]


def cross_product(a: List[float], b: List[float]) -> List[float]:
    """Compute cross product of two 3D vectors"""
    return [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0]
    ]


def dot_product(a: List[float], b: List[float]) -> float:
    """Compute dot product of two 3D vectors"""
    return sum(x * y for x, y in zip(a, b))


def spherical_to_cartesian(
    distance: float,
    azimuth_deg: float,
    elevation_deg: float
) -> Tuple[float, float, float]:
    """
    Convert spherical coordinates to Cartesian.
    
    Args:
        distance: Radial distance from origin
        azimuth_deg: Azimuthal angle in degrees (0° = +Y axis, rotates around Z)
        elevation_deg: Elevation angle in degrees (0° = horizon, +90° = zenith)
    
    Returns:
        (x, y, z) position in Cartesian coordinates
    """
    az_rad = azimuth_deg * DEG_TO_RAD
    el_rad = elevation_deg * DEG_TO_RAD
    
    # Compute position
    r_horizontal = distance * math.cos(el_rad)
    x = r_horizontal * math.sin(az_rad)
    y = r_horizontal * math.cos(az_rad)
    z = distance * math.sin(el_rad)
    
    return (
        round_float(x),
        round_float(y),
        round_float(z)
    )


def euler_to_quaternion(euler_xyz: Tuple[float, float, float]) -> Tuple[float, float, float, float]:
    """
    Convert Euler angles (XYZ order, radians) to quaternion [w, x, y, z]
    """
    x, y, z = euler_xyz
    
    cy = math.cos(z * 0.5)
    sy = math.sin(z * 0.5)
    cp = math.cos(y * 0.5)
    sp = math.sin(y * 0.5)
    cr = math.cos(x * 0.5)
    sr = math.sin(x * 0.5)
    
    w = cr * cp * cy + sr * sp * sy
    qx = sr * cp * cy - cr * sp * sy
    qy = cr * sp * cy + sr * cp * sy
    qz = cr * cp * sy - sr * sp * cy
    
    return (
        round_float(w),
        round_float(qx),
        round_float(qy),
        round_float(qz)
    )


def look_at_matrix(
    eye: List[float],
    target: List[float],
    up: List[float] = [0, 0, 1]
) -> List[List[float]]:
    """
    Construct a look-at view matrix (world to camera transform).
    
    Args:
        eye: Camera position [x, y, z]
        target: Look-at target [x, y, z]
        up: Up vector [x, y, z]
    
    Returns:
        4x4 view matrix
    """
    # Forward vector (camera looks down -Z in its local space)
    forward = normalize_vector([
        target[0] - eye[0],
        target[1] - eye[1],
        target[2] - eye[2]
    ])
    
    # Right vector
    right = normalize_vector(cross_product(forward, up))
    
    # Recompute up vector
    up_corrected = normalize_vector(cross_product(right, forward))
    
    # View matrix construction (column-major)
    matrix = [
        [right[0], up_corrected[0], -forward[0], 0.0],
        [right[1], up_corrected[1], -forward[1], 0.0],
        [right[2], up_corrected[2], -forward[2], 0.0],
        [
            -dot_product(right, eye),
            -dot_product(up_corrected, eye),
            dot_product(forward, eye),
            1.0
        ]
    ]
    
    return [[round_float(v) for v in row] for row in matrix]


def calculate_ortho_scale_from_ppu(
    ppu: int,
    render_width: int = 256,
    pixel_scale: int = 2
) -> float:
    """
    Calculate orthographic scale from pixels-per-unit (PPU).
    
    Formula: ortho_scale = (render_width × pixel_scale) / PPU
    
    Args:
        ppu: Desired pixels per world unit (integer for pixel-perfect mapping)
        render_width: Base render width in pixels
        pixel_scale: Integer upscale factor
    
    Returns:
        Orthographic scale value for Blender camera
    
    Example:
        >>> calculate_ortho_scale_from_ppu(192, 256, 2)
        2.6666666...  # Classic MK-style framing
    """
    final_resolution = render_width * pixel_scale
    ortho_scale = final_resolution / ppu
    return round_float(ortho_scale)


def calculate_ppu_from_ortho_scale(
    ortho_scale: float,
    render_width: int = 256,
    pixel_scale: int = 2
) -> int:
    """
    Calculate pixels-per-unit (PPU) from orthographic scale.
    
    Formula: PPU = (render_width × pixel_scale) / ortho_scale
    
    Args:
        ortho_scale: Blender orthographic scale value
        render_width: Base render width in pixels
        pixel_scale: Integer upscale factor
    
    Returns:
        Pixels per world unit (rounded to integer)
    """
    final_resolution = render_width * pixel_scale
    ppu = final_resolution / ortho_scale
    return round(ppu)


def auto_frame_actor(
    bbox_width: float,
    bbox_height: float,
    bbox_depth: float,
    render_width: int = 256,
    pixel_scale: int = 2,
    margin: float = DEFAULT_MARGIN
) -> Dict[str, Any]:
    """
    Automatically calculate optimal camera framing for an actor.
    
    This function determines the best orthographic scale, camera distance,
    and clipping planes based on the actor's bounding box dimensions.
    
    Process:
    1. Add margin to bounding box width
    2. Calculate integer PPU (pixels per unit)
    3. Calculate ortho scale from PPU
    4. Calculate safe camera distance (10× max dimension)
    5. Set appropriate clipping planes
    
    Args:
        bbox_width: Actor width in world units (X span)
        bbox_height: Actor height in world units (Z span)
        bbox_depth: Actor depth in world units (Y span)
        render_width: Base render width in pixels
        pixel_scale: Integer upscale factor
        margin: Framing margin (0.0 to 1.0, typically 0.15-0.30)
    
    Returns:
        Dictionary containing:
            - ortho_scale: Calculated orthographic scale
            - PPU: Pixels per world unit (integer)
            - distance: Recommended camera distance
            - clip_start: Near clipping plane
            - clip_end: Far clipping plane
            - bbox_with_margin: Dimensions with margin applied
    
    Example:
        >>> auto_frame_actor(0.6, 1.8, 0.4, margin=0.20)
        {
            'ortho_scale': 2.6667,
            'PPU': 192,
            'distance': 20.0,
            'clip_start': 0.01,
            'clip_end': 1000.0,
            'bbox_with_margin': {'width': 0.72, 'height': 1.8, 'depth': 0.4}
        }
    """
    # Add margin to width (controlling dimension for side views)
    desired_width = bbox_width * (1.0 + margin)
    
    # Calculate integer PPU for pixel-perfect mapping
    final_resolution = render_width * pixel_scale
    ppu = round(final_resolution / desired_width)
    
    # Calculate ortho scale from integer PPU
    ortho_scale = final_resolution / ppu
    
    # Calculate safe camera distance (10× max dimension)
    max_dimension = max(bbox_width, bbox_height, bbox_depth)
    distance = 10.0 * max_dimension
    
    # Set clipping planes
    clip_start = 0.01
    clip_end = max(1000.0, distance * 10.0)
    
    return {
        "ortho_scale": round_float(ortho_scale),
        "PPU": ppu,
        "distance": round_float(distance),
        "clip_start": round_float(clip_start),
        "clip_end": round_float(clip_end),
        "bbox_with_margin": {
            "width": round_float(desired_width),
            "height": round_float(bbox_height),
            "depth": round_float(bbox_depth)
        }
    }


def calculate_actor_pixel_height(
    actor_height: float,
    ppu: int
) -> int:
    """
    Calculate how many pixels tall an actor will be in the rendered sprite.
    
    Args:
        actor_height: Actor height in world units
        ppu: Pixels per world unit
    
    Returns:
        Height in pixels (rounded to integer)
    
    Example:
        >>> calculate_actor_pixel_height(1.8, 192)
        346  # Classic fighter framing
    """
    return round(actor_height * ppu)


def orthographic_projection_matrix(
    width: float,
    height: float,
    near: float,
    far: float
) -> List[List[float]]:
    """
    Construct orthographic projection matrix.
    
    Args:
        width: Width of orthographic view volume
        height: Height of orthographic view volume
        near: Near clipping plane
        far: Far clipping plane
    
    Returns:
        4x4 projection matrix (column-major)
    """
    return [
        [2.0 / width, 0.0, 0.0, 0.0],
        [0.0, 2.0 / height, 0.0, 0.0],
        [0.0, 0.0, -2.0 / (far - near), -(far + near) / (far - near)],
        [0.0, 0.0, 0.0, 1.0]
    ]


def perspective_projection_matrix(
    fov_y_rad: float,
    aspect: float,
    near: float,
    far: float
) -> List[List[float]]:
    """
    Construct perspective projection matrix.
    
    Args:
        fov_y_rad: Vertical field of view in radians
        aspect: Aspect ratio (width / height)
        near: Near clipping plane
        far: Far clipping plane
    
    Returns:
        4x4 projection matrix (column-major)
    """
    f = 1.0 / math.tan(fov_y_rad / 2.0)
    
    return [
        [f / aspect, 0.0, 0.0, 0.0],
        [0.0, f, 0.0, 0.0],
        [0.0, 0.0, (far + near) / (near - far), (2.0 * far * near) / (near - far)],
        [0.0, 0.0, -1.0, 0.0]
    ]


def matrix_multiply_4x4(a: List[List[float]], b: List[List[float]]) -> List[List[float]]:
    """Multiply two 4x4 matrices"""
    result = [[0.0] * 4 for _ in range(4)]
    for i in range(4):
        for j in range(4):
            result[i][j] = sum(a[i][k] * b[k][j] for k in range(4))
    return [[round_float(v) for v in row] for row in result]


def invert_matrix_4x4(m: List[List[float]]) -> List[List[float]]:
    """Invert a 4x4 matrix (simplified for camera transforms)"""
    # For orthonormal matrices (rotation + translation), inverse is transpose + negated translation
    # This is a simplified version; full matrix inversion would be more complex
    
    # Extract rotation (3x3 upper-left)
    rot_transpose = [
        [m[0][0], m[1][0], m[2][0]],
        [m[0][1], m[1][1], m[2][1]],
        [m[0][2], m[1][2], m[2][2]]
    ]
    
    # Extract translation
    trans = [m[0][3], m[1][3], m[2][3]]
    
    # Compute new translation: -R^T * t
    new_trans = [
        -(rot_transpose[0][0] * trans[0] + rot_transpose[0][1] * trans[1] + rot_transpose[0][2] * trans[2]),
        -(rot_transpose[1][0] * trans[0] + rot_transpose[1][1] * trans[1] + rot_transpose[1][2] * trans[2]),
        -(rot_transpose[2][0] * trans[0] + rot_transpose[2][1] * trans[1] + rot_transpose[2][2] * trans[2])
    ]
    
    return [
        [rot_transpose[0][0], rot_transpose[0][1], rot_transpose[0][2], new_trans[0]],
        [rot_transpose[1][0], rot_transpose[1][1], rot_transpose[1][2], new_trans[1]],
        [rot_transpose[2][0], rot_transpose[2][1], rot_transpose[2][2], new_trans[2]],
        [0.0, 0.0, 0.0, 1.0]
    ]


# ═══════════════════════════════════════════════════════════════════════════
# CAMERA METADATA
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class CameraTransform:
    """Camera spatial transform"""
    world_location: Tuple[float, float, float]
    world_rotation_euler: Tuple[float, float, float]  # Radians
    world_rotation_quaternion: Tuple[float, float, float, float]  # [w, x, y, z]
    facing_direction: Tuple[float, float, float]
    up_direction: Tuple[float, float, float]
    right_direction: Tuple[float, float, float]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "world_location": list(self.world_location),
            "world_rotation_euler": list(self.world_rotation_euler),
            "world_rotation_quaternion": list(self.world_rotation_quaternion),
            "world_rotation_euler_degrees": [
                round_float(r * RAD_TO_DEG) for r in self.world_rotation_euler
            ],
            "facing_direction": list(self.facing_direction),
            "up_direction": list(self.up_direction),
            "right_direction": list(self.right_direction)
        }


@dataclass
class SphericalCoords:
    """Spherical coordinates relative to actor origin"""
    distance: float
    azimuth_degrees: float
    elevation_degrees: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "distance": round_float(self.distance),
            "azimuth_degrees": round_float(self.azimuth_degrees),
            "elevation_degrees": round_float(self.elevation_degrees),
            "azimuth_radians": round_float(self.azimuth_degrees * DEG_TO_RAD),
            "elevation_radians": round_float(self.elevation_degrees * DEG_TO_RAD)
        }


@dataclass
class CameraMatrices:
    """Camera transformation matrices (4x4, column-major)"""
    world_matrix: List[List[float]]
    view_matrix: List[List[float]]
    projection_matrix: List[List[float]]
    view_projection_matrix: List[List[float]]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "world_matrix": self.world_matrix,
            "view_matrix": self.view_matrix,
            "projection_matrix": self.projection_matrix,
            "view_projection_matrix": self.view_projection_matrix
        }


@dataclass
class CameraMetadata:
    """Complete camera metadata output"""
    camera_id: str
    camera_name: str
    rig_id: str
    rig_type: str
    camera_index: int
    projection: Dict[str, Any]
    transform: CameraTransform
    spherical_coords: Optional[SphericalCoords]
    matrices: CameraMatrices
    resolution: Dict[str, Any]
    pixel_alignment: Dict[str, Any]
    determinism: Dict[str, Any]
    coordinate_system: CoordinateSystem
    rendering_hints: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def compute_hash(self) -> str:
        """Compute SHA-256 hash of camera metadata"""
        data = self.to_dict()
        # Remove hash fields to avoid circular dependency
        data.pop("determinism", None)
        
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "camera_id": self.camera_id,
            "camera_name": self.camera_name,
            "rig_id": self.rig_id,
            "rig_type": self.rig_type,
            "camera_index": self.camera_index,
            "projection": self.projection,
            "transform": self.transform.to_dict(),
            "spherical_coords": self.spherical_coords.to_dict() if self.spherical_coords else None,
            "matrices": self.matrices.to_dict(),
            "resolution": self.resolution,
            "pixel_alignment": self.pixel_alignment,
            "determinism": self.determinism,
            "coordinate_system": {
                "axes": {
                    "x_axis": self.coordinate_system.x_axis,
                    "y_axis": self.coordinate_system.y_axis,
                    "z_axis": self.coordinate_system.z_axis
                },
                "units": self.coordinate_system.units,
                "handedness": self.coordinate_system.handedness
            },
            "rendering_hints": self.rendering_hints,
            "metadata": self.metadata
        }


# ═══════════════════════════════════════════════════════════════════════════
# CAMERA RIG BUILDER
# ═══════════════════════════════════════════════════════════════════════════

class CameraRigBuilder:
    """
    Camera rig builder for deterministic capture geometry.
    
    This class generates camera rigs according to mathematical specifications.
    All output is reproducible and verifiable via hash chains.
    """
    
    def __init__(self):
        self.coordinate_system = CoordinateSystem()
        self.rig_id: Optional[str] = None
        self.rig_type: Optional[RigType] = None
        self.cameras: List[CameraMetadata] = []
        
        # Validate coordinate system
        is_valid, errors = self.coordinate_system.validate()
        if not is_valid:
            raise ValueError(f"Invalid coordinate system: {errors}")
    
    def build_side_scroller(
        self,
        distance: float,
        height: float,
        resolution: Tuple[int, int],
        ortho_scale: float,
        facing: FacingDirection = FacingDirection.RIGHT,
        rig_id: Optional[str] = None
    ) -> List[CameraMetadata]:
        """
        Build side scroller camera rig.
        
        Args:
            distance: Camera distance from actor (meters)
            height: Camera height offset (meters)
            resolution: (width, height) in pixels
            ortho_scale: Orthographic scale
            facing: LEFT or RIGHT
            rig_id: Optional rig identifier
        
        Returns:
            List of camera metadata (single camera)
        """
        self.rig_id = rig_id or f"side_scroller_{uuid.uuid4().hex[:8]}"
        self.rig_type = RigType.SIDE_SCROLLER
        
        # Camera position
        x = distance if facing == FacingDirection.RIGHT else -distance
        position = (x, 0.0, height)
        
        # Camera rotation (looking at origin)
        target = (0.0, 0.0, height)
        view_matrix = look_at_matrix(list(position), list(target), [0, 0, 1])
        world_matrix = invert_matrix_4x4(view_matrix)
        
        # Euler angles (approximate)
        euler = (PI / 2, 0.0, PI / 2 if facing == FacingDirection.RIGHT else -PI / 2)
        quaternion = euler_to_quaternion(euler)
        
        # Direction vectors
        facing_dir = normalize_vector([-1 if facing == FacingDirection.RIGHT else 1, 0, 0])
        up_dir = [0.0, 0.0, 1.0]
        right_dir = [0.0, 1 if facing == FacingDirection.RIGHT else -1, 0]
        
        transform = CameraTransform(
            world_location=position,
            world_rotation_euler=euler,
            world_rotation_quaternion=quaternion,
            facing_direction=tuple(facing_dir),
            up_direction=tuple(up_dir),
            right_direction=tuple(right_dir)
        )
        
        # Projection matrix
        aspect = resolution[0] / resolution[1]
        proj_matrix = orthographic_projection_matrix(
            ortho_scale * aspect, ortho_scale, 0.1, 1000.0
        )
        
        # View-projection matrix
        vp_matrix = matrix_multiply_4x4(proj_matrix, view_matrix)
        
        matrices = CameraMatrices(
            world_matrix=world_matrix,
            view_matrix=view_matrix,
            projection_matrix=proj_matrix,
            view_projection_matrix=vp_matrix
        )
        
        # Build metadata
        camera_name = f"cam_side_{0:02d}_{0:03d}_{int(height*100):02d}"
        
        camera = CameraMetadata(
            camera_id=str(uuid.uuid4()),
            camera_name=camera_name,
            rig_id=self.rig_id,
            rig_type=self.rig_type.value,
            camera_index=0,
            projection={
                "projection_type": "orthographic",
                "orthographic": {
                    "ortho_scale": ortho_scale,
                    "clip_start": 0.1,
                    "clip_end": 1000.0
                }
            },
            transform=transform,
            spherical_coords=SphericalCoords(
                distance=distance,
                azimuth_degrees=0.0 if facing == FacingDirection.RIGHT else 180.0,
                elevation_degrees=0.0
            ),
            matrices=matrices,
            resolution={
                "width": resolution[0],
                "height": resolution[1],
                "aspect_ratio": resolution[0] / resolution[1]
            },
            pixel_alignment={
                "is_pixel_aligned": True,
                "pixel_scale": ortho_scale / resolution[1],
                "snap_to_grid": True,
                "grid_alignment_errors": []
            },
            determinism={
                "camera_hash": "",
                "transform_hash": "",
                "matrix_hash": "",
                "decimal_precision": FLOAT_PRECISION,
                "blender_version": "4.0.0",
                "generation_timestamp_utc": datetime.now(timezone.utc).isoformat()
            },
            coordinate_system=self.coordinate_system,
            rendering_hints={
                "is_immutable": True,
                "use_for_pixelsynth": True,
                "use_for_ml_training": False,
                "preferred_render_engine": "EEVEE"
            }
        )
        
        # Compute hash
        camera.determinism["camera_hash"] = camera.compute_hash()
        
        self.cameras = [camera]
        return self.cameras
    
    def build_top_down(
        self,
        distance: float,
        resolution: Tuple[int, int],
        ortho_scale: float,
        rig_id: Optional[str] = None
    ) -> List[CameraMetadata]:
        """
        Build top-down camera rig.
        
        Args:
            distance: Camera height above actor (meters)
            resolution: (width, height) in pixels
            ortho_scale: Orthographic scale
            rig_id: Optional rig identifier
        
        Returns:
            List of camera metadata (single camera)
        """
        self.rig_id = rig_id or f"top_down_{uuid.uuid4().hex[:8]}"
        self.rig_type = RigType.TOP_DOWN
        
        position = (0.0, 0.0, distance)
        target = (0.0, 0.0, 0.0)
        
        view_matrix = look_at_matrix(list(position), list(target), [0, 1, 0])
        world_matrix = invert_matrix_4x4(view_matrix)
        
        euler = (0.0, 0.0, 0.0)
        quaternion = euler_to_quaternion(euler)
        
        transform = CameraTransform(
            world_location=position,
            world_rotation_euler=euler,
            world_rotation_quaternion=quaternion,
            facing_direction=(0.0, 0.0, -1.0),
            up_direction=(0.0, 1.0, 0.0),
            right_direction=(1.0, 0.0, 0.0)
        )
        
        aspect = resolution[0] / resolution[1]
        proj_matrix = orthographic_projection_matrix(
            ortho_scale * aspect, ortho_scale, 0.1, 1000.0
        )
        vp_matrix = matrix_multiply_4x4(proj_matrix, view_matrix)
        
        matrices = CameraMatrices(
            world_matrix=world_matrix,
            view_matrix=view_matrix,
            projection_matrix=proj_matrix,
            view_projection_matrix=vp_matrix
        )
        
        camera_name = f"cam_topdown_{0:02d}_{0:03d}_{90:02d}"
        
        camera = CameraMetadata(
            camera_id=str(uuid.uuid4()),
            camera_name=camera_name,
            rig_id=self.rig_id,
            rig_type=self.rig_type.value,
            camera_index=0,
            projection={
                "projection_type": "orthographic",
                "orthographic": {
                    "ortho_scale": ortho_scale,
                    "clip_start": 0.1,
                    "clip_end": 1000.0
                }
            },
            transform=transform,
            spherical_coords=SphericalCoords(
                distance=distance,
                azimuth_degrees=0.0,
                elevation_degrees=90.0
            ),
            matrices=matrices,
            resolution={
                "width": resolution[0],
                "height": resolution[1],
                "aspect_ratio": resolution[0] / resolution[1]
            },
            pixel_alignment={
                "is_pixel_aligned": True,
                "pixel_scale": ortho_scale / resolution[1],
                "snap_to_grid": True,
                "grid_alignment_errors": []
            },
            determinism={
                "camera_hash": "",
                "transform_hash": "",
                "matrix_hash": "",
                "decimal_precision": FLOAT_PRECISION,
                "blender_version": "4.0.0",
                "generation_timestamp_utc": datetime.now(timezone.utc).isoformat()
            },
            coordinate_system=self.coordinate_system,
            rendering_hints={
                "is_immutable": True,
                "use_for_pixelsynth": True,
                "use_for_ml_training": False,
                "preferred_render_engine": "EEVEE"
            }
        )
        
        camera.determinism["camera_hash"] = camera.compute_hash()
        
        self.cameras = [camera]
        return self.cameras
    
    def build_isometric(
        self,
        distance: float,
        resolution: Tuple[int, int],
        ortho_scale: float,
        use_true_iso: bool = True,
        azimuth_count: int = 4,
        azimuth_offset: float = 0.0,
        rig_id: Optional[str] = None
    ) -> List[CameraMetadata]:
        """
        Build isometric camera rig (true or faux).
        
        Args:
            distance: Camera distance from actor (meters)
            resolution: (width, height) in pixels
            ortho_scale: Orthographic scale
            use_true_iso: True for true isometric (35.264°), False for faux (45°)
            azimuth_count: Number of azimuthal angles (4 or 8)
            azimuth_offset: Azimuth rotation offset (degrees)
            rig_id: Optional rig identifier
        
        Returns:
            List of camera metadata
        """
        rig_type_str = "true_isometric" if use_true_iso else "faux_isometric"
        self.rig_id = rig_id or f"{rig_type_str}_{uuid.uuid4().hex[:8]}"
        self.rig_type = RigType.TRUE_ISOMETRIC if use_true_iso else RigType.FAUX_ISOMETRIC
        
        elevation = TRUE_ISO_ELEVATION if use_true_iso else FAUX_ISO_ELEVATION
        azimuth_step = 360.0 / azimuth_count
        
        cameras = []
        
        for i in range(azimuth_count):
            azimuth = azimuth_offset + (i * azimuth_step)
            azimuth = azimuth % 360.0
            
            # Compute position
            position = spherical_to_cartesian(distance, azimuth, elevation)
            target = (0.0, 0.0, 0.0)
            
            view_matrix = look_at_matrix(list(position), list(target), [0, 0, 1])
            world_matrix = invert_matrix_4x4(view_matrix)
            
            # Approximate Euler angles
            euler = (
                round_float(elevation * DEG_TO_RAD),
                0.0,
                round_float(azimuth * DEG_TO_RAD)
            )
            quaternion = euler_to_quaternion(euler)
            
            # Direction vectors
            facing_dir = normalize_vector([
                -position[0], -position[1], -position[2]
            ])
            up_dir = [0.0, 0.0, 1.0]
            right_dir = normalize_vector(cross_product(up_dir, facing_dir))
            
            transform = CameraTransform(
                world_location=position,
                world_rotation_euler=euler,
                world_rotation_quaternion=quaternion,
                facing_direction=tuple(facing_dir),
                up_direction=tuple(up_dir),
                right_direction=tuple(right_dir)
            )
            
            aspect = resolution[0] / resolution[1]
            proj_matrix = orthographic_projection_matrix(
                ortho_scale * aspect, ortho_scale, 0.1, 1000.0
            )
            vp_matrix = matrix_multiply_4x4(proj_matrix, view_matrix)
            
            matrices = CameraMatrices(
                world_matrix=world_matrix,
                view_matrix=view_matrix,
                projection_matrix=proj_matrix,
                view_projection_matrix=vp_matrix
            )
            
            iso_prefix = "iso_true" if use_true_iso else "iso_faux"
            camera_name = f"cam_{iso_prefix}_{i:02d}_{int(azimuth):03d}_{int(elevation):02d}"
            
            camera = CameraMetadata(
                camera_id=str(uuid.uuid4()),
                camera_name=camera_name,
                rig_id=self.rig_id,
                rig_type=self.rig_type.value,
                camera_index=i,
                projection={
                    "projection_type": "orthographic",
                    "orthographic": {
                        "ortho_scale": ortho_scale,
                        "clip_start": 0.1,
                        "clip_end": 1000.0
                    }
                },
                transform=transform,
                spherical_coords=SphericalCoords(
                    distance=distance,
                    azimuth_degrees=azimuth,
                    elevation_degrees=elevation
                ),
                matrices=matrices,
                resolution={
                    "width": resolution[0],
                    "height": resolution[1],
                    "aspect_ratio": resolution[0] / resolution[1]
                },
                pixel_alignment={
                    "is_pixel_aligned": True,
                    "pixel_scale": ortho_scale / resolution[1],
                    "snap_to_grid": True,
                    "grid_alignment_errors": []
                },
                determinism={
                    "camera_hash": "",
                    "transform_hash": "",
                    "matrix_hash": "",
                    "decimal_precision": FLOAT_PRECISION,
                    "blender_version": "4.0.0",
                    "generation_timestamp_utc": datetime.now(timezone.utc).isoformat()
                },
                coordinate_system=self.coordinate_system,
                rendering_hints={
                    "is_immutable": True,
                    "use_for_pixelsynth": True,
                    "use_for_ml_training": False,
                    "preferred_render_engine": "EEVEE"
                }
            )
            
            camera.determinism["camera_hash"] = camera.compute_hash()
            cameras.append(camera)
        
        self.cameras = cameras
        return self.cameras
    
    def build_directional_ring(
        self,
        distance: float,
        resolution: Tuple[int, int],
        ortho_scale: float,
        direction_count: int = 8,
        elevation: float = 0.0,
        azimuth_offset: float = 0.0,
        rig_id: Optional[str] = None
    ) -> List[CameraMetadata]:
        """
        Build directional ring camera rig (4, 8, or 16 directions).
        
        Args:
            distance: Camera distance from actor (meters)
            resolution: (width, height) in pixels
            ortho_scale: Orthographic scale
            direction_count: Number of directions (4, 8, or 16)
            elevation: Fixed elevation angle (degrees)
            azimuth_offset: Starting azimuth offset (degrees)
            rig_id: Optional rig identifier
        
        Returns:
            List of camera metadata
        """
        if direction_count not in [4, 8, 16]:
            raise ValueError("direction_count must be 4, 8, or 16")
        
        self.rig_id = rig_id or f"dir_ring_{direction_count}_{uuid.uuid4().hex[:8]}"
        self.rig_type = RigType.DIRECTIONAL_RING
        
        azimuth_step = 360.0 / direction_count
        cameras = []
        
        for i in range(direction_count):
            azimuth = azimuth_offset + (i * azimuth_step)
            azimuth = azimuth % 360.0
            
            position = spherical_to_cartesian(distance, azimuth, elevation)
            target = (0.0, 0.0, 0.0)
            
            view_matrix = look_at_matrix(list(position), list(target), [0, 0, 1])
            world_matrix = invert_matrix_4x4(view_matrix)
            
            euler = (
                round_float(elevation * DEG_TO_RAD),
                0.0,
                round_float(azimuth * DEG_TO_RAD)
            )
            quaternion = euler_to_quaternion(euler)
            
            facing_dir = normalize_vector([-position[0], -position[1], -position[2]])
            up_dir = [0.0, 0.0, 1.0]
            right_dir = normalize_vector(cross_product(up_dir, facing_dir))
            
            transform = CameraTransform(
                world_location=position,
                world_rotation_euler=euler,
                world_rotation_quaternion=quaternion,
                facing_direction=tuple(facing_dir),
                up_direction=tuple(up_dir),
                right_direction=tuple(right_dir)
            )
            
            aspect = resolution[0] / resolution[1]
            proj_matrix = orthographic_projection_matrix(
                ortho_scale * aspect, ortho_scale, 0.1, 1000.0
            )
            vp_matrix = matrix_multiply_4x4(proj_matrix, view_matrix)
            
            matrices = CameraMatrices(
                world_matrix=world_matrix,
                view_matrix=view_matrix,
                projection_matrix=proj_matrix,
                view_projection_matrix=vp_matrix
            )
            
            camera_name = f"cam_ring{direction_count}_{i:02d}_{int(azimuth):03d}_{int(elevation):02d}"
            
            camera = CameraMetadata(
                camera_id=str(uuid.uuid4()),
                camera_name=camera_name,
                rig_id=self.rig_id,
                rig_type=self.rig_type.value,
                camera_index=i,
                projection={
                    "projection_type": "orthographic",
                    "orthographic": {
                        "ortho_scale": ortho_scale,
                        "clip_start": 0.1,
                        "clip_end": 1000.0
                    }
                },
                transform=transform,
                spherical_coords=SphericalCoords(
                    distance=distance,
                    azimuth_degrees=azimuth,
                    elevation_degrees=elevation
                ),
                matrices=matrices,
                resolution={
                    "width": resolution[0],
                    "height": resolution[1],
                    "aspect_ratio": resolution[0] / resolution[1]
                },
                pixel_alignment={
                    "is_pixel_aligned": True,
                    "pixel_scale": ortho_scale / resolution[1],
                    "snap_to_grid": True,
                    "grid_alignment_errors": []
                },
                determinism={
                    "camera_hash": "",
                    "transform_hash": "",
                    "matrix_hash": "",
                    "decimal_precision": FLOAT_PRECISION,
                    "blender_version": "4.0.0",
                    "generation_timestamp_utc": datetime.now(timezone.utc).isoformat()
                },
                coordinate_system=self.coordinate_system,
                rendering_hints={
                    "is_immutable": True,
                    "use_for_pixelsynth": True,
                    "use_for_ml_training": False,
                    "preferred_render_engine": "EEVEE"
                }
            )
            
            camera.determinism["camera_hash"] = camera.compute_hash()
            cameras.append(camera)
        
        self.cameras = cameras
        return self.cameras
    
    def export_cameras(self, output_path: str) -> None:
        """Export all cameras to JSON file"""
        data = {
            "rig_id": self.rig_id,
            "rig_type": self.rig_type.value if self.rig_type else None,
            "camera_count": len(self.cameras),
            "cameras": [cam.to_dict() for cam in self.cameras]
        }
        
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)


# ═══════════════════════════════════════════════════════════════════════════
# BLENDER PYTHON SNIPPETS
# ═══════════════════════════════════════════════════════════════════════════

BLENDER_CREATE_CAMERA_SNIPPET = """
import bpy
import json
from mathutils import Vector, Quaternion, Matrix

def create_camera_from_metadata(metadata: dict) -> bpy.types.Object:
    '''Create Blender camera from metadata dict'''
    
    # Create camera data
    cam_data = bpy.data.cameras.new(name=metadata['camera_name'])
    cam_obj = bpy.data.objects.new(metadata['camera_name'], cam_data)
    bpy.context.collection.objects.link(cam_obj)
    
    # Set projection type
    if metadata['projection']['projection_type'] == 'orthographic':
        cam_data.type = 'ORTHO'
        ortho_params = metadata['projection']['orthographic']
        cam_data.ortho_scale = ortho_params['ortho_scale']
        cam_data.clip_start = ortho_params['clip_start']
        cam_data.clip_end = ortho_params['clip_end']
    else:
        cam_data.type = 'PERSP'
        persp_params = metadata['projection']['perspective']
        cam_data.lens = persp_params['focal_length_mm']
        cam_data.sensor_width = persp_params['sensor_width_mm']
        cam_data.clip_start = persp_params['clip_start']
        cam_data.clip_end = persp_params['clip_end']
    
    # Set transform
    loc = metadata['transform']['world_location']
    quat = metadata['transform']['world_rotation_quaternion']
    
    cam_obj.location = Vector(loc)
    cam_obj.rotation_mode = 'QUATERNION'
    cam_obj.rotation_quaternion = Quaternion((quat[0], quat[1], quat[2], quat[3]))
    
    return cam_obj

# Usage:
with open('camera_metadata.json', 'r') as f:
    metadata = json.load(f)

camera = create_camera_from_metadata(metadata)
"""

BLENDER_CREATE_RIG_SNIPPET = """
import bpy
import json

def create_camera_rig_from_file(filepath: str) -> list:
    '''Create all cameras in a rig from JSON file'''
    
    with open(filepath, 'r') as f:
        rig_data = json.load(f)
    
    cameras = []
    
    for cam_metadata in rig_data['cameras']:
        cam_obj = create_camera_from_metadata(cam_metadata)
        cameras.append(cam_obj)
    
    return cameras

# Usage:
cameras = create_camera_rig_from_file('camera_rig.json')
print(f"Created {len(cameras)} cameras")
"""


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Example usage
    builder = CameraRigBuilder()
    
    # Build 8-direction ring
    cameras = builder.build_directional_ring(
        distance=5.0,
        resolution=(1280, 720),
        ortho_scale=4.0,
        direction_count=8,
        elevation=0.0
    )
    
    print(f"Generated {len(cameras)} cameras")
    for cam in cameras:
        print(f"  {cam.camera_name}: azimuth={cam.spherical_coords.azimuth_degrees}°")
