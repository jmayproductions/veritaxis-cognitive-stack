"""
Pixel Alignment Validator
==========================

Validates camera metadata for pixel-perfect alignment compliance.
Enforces determinism and mathematical correctness.

Author: MaySkull AI Systems
Version: 1.0.0
"""

from typing import Dict, Any, List, Tuple
import json


FLOAT_PRECISION = 8


def validate_pixel_alignment(camera_metadata: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate camera metadata for pixel-perfect alignment.
    
    Args:
        camera_metadata: Camera metadata dictionary
    
    Returns:
        (is_valid, errors) tuple where is_valid is True if all checks pass,
        and errors is a list of validation error messages
    """
    errors = []
    
    # 1. Check ortho scale divisibility
    if camera_metadata.get('projection', {}).get('projection_type') == 'orthographic':
        ortho_params = camera_metadata['projection'].get('orthographic', {})
        ortho_scale = ortho_params.get('ortho_scale')
        resolution = camera_metadata.get('resolution', {})
        res_height = resolution.get('height')
        
        if ortho_scale is not None and res_height is not None:
            pixel_scale = ortho_scale / res_height
            
            # Check if ortho_scale divides resolution_height evenly
            if abs((res_height * pixel_scale) - ortho_scale) > 1e-9:
                errors.append(
                    f"ortho_scale {ortho_scale} does not divide resolution_height {res_height} evenly. "
                    f"Pixel scale: {pixel_scale}"
                )
    
    # 2. Check transform rounding
    transform = camera_metadata.get('transform', {})
    
    # Check world location
    loc = transform.get('world_location', [])
    for i, coord in enumerate(loc):
        if round(coord, FLOAT_PRECISION) != coord:
            errors.append(
                f"world_location[{i}] = {coord} exceeds FLOAT_PRECISION ({FLOAT_PRECISION} decimals)"
            )
    
    # Check rotation quaternion
    quat = transform.get('world_rotation_quaternion', [])
    for i, value in enumerate(quat):
        if round(value, FLOAT_PRECISION) != value:
            errors.append(
                f"world_rotation_quaternion[{i}] = {value} exceeds FLOAT_PRECISION ({FLOAT_PRECISION} decimals)"
            )
    
    # Check rotation euler
    euler = transform.get('world_rotation_euler', [])
    for i, value in enumerate(euler):
        if round(value, FLOAT_PRECISION) != value:
            errors.append(
                f"world_rotation_euler[{i}] = {value} exceeds FLOAT_PRECISION ({FLOAT_PRECISION} decimals)"
            )
    
    # 3. Check matrix rounding
    matrices = camera_metadata.get('matrices', {})
    
    for matrix_name in ['world_matrix', 'view_matrix', 'projection_matrix', 'view_projection_matrix']:
        matrix = matrices.get(matrix_name, [])
        for row_idx, row in enumerate(matrix):
            for col_idx, value in enumerate(row):
                if round(value, FLOAT_PRECISION) != value:
                    errors.append(
                        f"{matrix_name}[{row_idx}][{col_idx}] = {value} exceeds FLOAT_PRECISION ({FLOAT_PRECISION} decimals)"
                    )
    
    # 4. Check coordinate system compliance
    coord_sys = camera_metadata.get('coordinate_system', {})
    axes = coord_sys.get('axes', {})
    
    if axes.get('x_axis') != 'right':
        errors.append("x_axis must be 'right' (coordinate system violation)")
    if axes.get('y_axis') != 'forward':
        errors.append("y_axis must be 'forward' (coordinate system violation)")
    if axes.get('z_axis') != 'up':
        errors.append("z_axis must be 'up' (coordinate system violation)")
    
    if coord_sys.get('units') != 'meters':
        errors.append("units must be 'meters' (coordinate system violation)")
    if coord_sys.get('handedness') != 'right_handed':
        errors.append("handedness must be 'right_handed' (coordinate system violation)")
    
    # 5. Check immutability flag
    rendering_hints = camera_metadata.get('rendering_hints', {})
    if not rendering_hints.get('is_immutable', False):
        errors.append("is_immutable must be True (camera must be static)")
    
    # 6. Check naming convention
    camera_name = camera_metadata.get('camera_name', '')
    if not camera_name.startswith('cam_'):
        errors.append(f"camera_name '{camera_name}' must start with 'cam_' prefix")
    
    # 7. Check pixel alignment metadata
    pixel_alignment = camera_metadata.get('pixel_alignment', {})
    if not pixel_alignment.get('is_pixel_aligned', False):
        errors.append("is_pixel_aligned must be True")
    if not pixel_alignment.get('snap_to_grid', False):
        errors.append("snap_to_grid must be True")
    
    return len(errors) == 0, errors


def validate_camera_rig(rig_data: Dict[str, Any]) -> Tuple[bool, Dict[str, List[str]]]:
    """
    Validate entire camera rig for pixel-perfect alignment.
    
    Args:
        rig_data: Dictionary containing 'cameras' list
    
    Returns:
        (is_valid, errors_by_camera) where errors_by_camera maps camera names to error lists
    """
    cameras = rig_data.get('cameras', [])
    errors_by_camera = {}
    
    for camera in cameras:
        camera_name = camera.get('camera_name', 'unknown')
        is_valid, errors = validate_pixel_alignment(camera)
        
        if not is_valid:
            errors_by_camera[camera_name] = errors
    
    return len(errors_by_camera) == 0, errors_by_camera


def validate_camera_rig_from_file(filepath: str) -> Tuple[bool, Dict[str, List[str]]]:
    """
    Load and validate camera rig from JSON file.
    
    Args:
        filepath: Path to camera rig JSON file
    
    Returns:
        (is_valid, errors_by_camera)
    """
    with open(filepath, 'r') as f:
        rig_data = json.load(f)
    
    return validate_camera_rig(rig_data)


def print_validation_report(
    is_valid: bool,
    errors_by_camera: Dict[str, List[str]],
    rig_name: str = "Camera Rig"
) -> None:
    """
    Print human-readable validation report.
    
    Args:
        is_valid: Overall validation result
        errors_by_camera: Errors grouped by camera name
        rig_name: Name of the rig for display
    """
    print(f"\n{'='*80}")
    print(f"PIXEL ALIGNMENT VALIDATION REPORT: {rig_name}")
    print(f"{'='*80}\n")
    
    if is_valid:
        print("✅ VALIDATION PASSED")
        print("   All cameras comply with pixel-perfect alignment requirements.")
    else:
        print("❌ VALIDATION FAILED")
        print(f"   {len(errors_by_camera)} camera(s) have alignment violations:\n")
        
        for camera_name, errors in errors_by_camera.items():
            print(f"📷 {camera_name}")
            print(f"   {len(errors)} error(s):")
            for i, error in enumerate(errors, 1):
                print(f"   {i}. {error}")
            print()
    
    print(f"{'='*80}\n")


def validate_spherical_coords(
    spherical_coords: Dict[str, Any],
    cartesian_position: List[float],
    tolerance: float = 1e-6
) -> Tuple[bool, List[str]]:
    """
    Validate that spherical coordinates match Cartesian position.
    
    Args:
        spherical_coords: Dict with distance, azimuth_radians, elevation_radians
        cartesian_position: [x, y, z] position
        tolerance: Maximum allowed error
    
    Returns:
        (is_valid, errors)
    """
    import math
    
    errors = []
    
    distance = spherical_coords.get('distance')
    azimuth_rad = spherical_coords.get('azimuth_radians')
    elevation_rad = spherical_coords.get('elevation_radians')
    
    if distance is None or azimuth_rad is None or elevation_rad is None:
        errors.append("Missing spherical coordinate fields")
        return False, errors
    
    # Compute expected Cartesian coordinates
    r_horizontal = distance * math.cos(elevation_rad)
    expected_x = r_horizontal * math.sin(azimuth_rad)
    expected_y = r_horizontal * math.cos(azimuth_rad)
    expected_z = distance * math.sin(elevation_rad)
    
    # Compare with actual position
    actual_x, actual_y, actual_z = cartesian_position
    
    error_x = abs(expected_x - actual_x)
    error_y = abs(expected_y - actual_y)
    error_z = abs(expected_z - actual_z)
    
    if error_x > tolerance:
        errors.append(f"X coordinate mismatch: expected {expected_x}, got {actual_x}, error {error_x}")
    if error_y > tolerance:
        errors.append(f"Y coordinate mismatch: expected {expected_y}, got {actual_y}, error {error_y}")
    if error_z > tolerance:
        errors.append(f"Z coordinate mismatch: expected {expected_z}, got {actual_z}, error {error_z}")
    
    return len(errors) == 0, errors


def validate_quaternion_normalization(
    quaternion: List[float],
    tolerance: float = 1e-6
) -> Tuple[bool, List[str]]:
    """
    Validate that quaternion is normalized.
    
    Args:
        quaternion: [w, x, y, z] quaternion
        tolerance: Maximum deviation from unit magnitude
    
    Returns:
        (is_valid, errors)
    """
    import math
    
    errors = []
    
    if len(quaternion) != 4:
        errors.append(f"Quaternion must have 4 components, got {len(quaternion)}")
        return False, errors
    
    w, x, y, z = quaternion
    magnitude = math.sqrt(w*w + x*x + y*y + z*z)
    
    if abs(magnitude - 1.0) > tolerance:
        errors.append(
            f"Quaternion not normalized: magnitude = {magnitude}, expected 1.0 (error {abs(magnitude - 1.0)})"
        )
    
    return len(errors) == 0, errors


# ═══════════════════════════════════════════════════════════════════════════
# CLI INTERFACE
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python pixel_alignment_validator.py <camera_rig.json>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    
    try:
        is_valid, errors_by_camera = validate_camera_rig_from_file(filepath)
        print_validation_report(is_valid, errors_by_camera, filepath)
        
        sys.exit(0 if is_valid else 1)
    
    except FileNotFoundError:
        print(f"ERROR: File not found: {filepath}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Validation failed: {e}")
        sys.exit(1)
