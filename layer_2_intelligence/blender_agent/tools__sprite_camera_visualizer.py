"""
Sprite Camera Calibration Visualizer
=====================================

Visualize and verify sprite camera calibration without Blender.
Creates calibration reports with:
- Framebuffer preview
- Camera frustum diagrams
- Orthographic bounds visualization
- Direction vector confirmation
- Scale factor validation
"""

import json
import math
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
from pathlib import Path
from enum import Enum


class CameraType(Enum):
    """Camera projection types"""
    ORTHOGRAPHIC = "orthographic"
    PERSPECTIVE = "perspective"


@dataclass
class CameraConfig:
    """Camera configuration for sprite capture"""
    name: str
    location: Tuple[float, float, float]  # (x, y, z)
    rotation_euler: Tuple[float, float, float]  # (x, y, z) in radians
    ortho_scale: float = 10.0
    focal_length: float = 50.0
    sensor_width: float = 36.0
    camera_type: CameraType = CameraType.ORTHOGRAPHIC
    
    def get_forward_vector(self) -> Tuple[float, float, float]:
        """Get camera forward direction vector"""
        rx, ry, rz = self.rotation_euler
        # Simplified: assuming common rotation order (XYZ)
        # Forward is typically -Z in camera space
        cx, cy, cz = math.cos(rx), math.cos(ry), math.cos(rz)
        sx, sy, sz = math.sin(rx), math.sin(ry), math.sin(rz)
        
        # Compute forward vector
        forward_x = -sy
        forward_y = sx * cy
        forward_z = cx * cy
        
        return (forward_x, forward_y, forward_z)
    
    def get_up_vector(self) -> Tuple[float, float, float]:
        """Get camera up direction vector"""
        rx, ry, rz = self.rotation_euler
        cx, cy, cz = math.cos(rx), math.cos(ry), math.cos(rz)
        sx, sy, sz = math.sin(rx), math.sin(ry), math.sin(rz)
        
        # Compute up vector
        up_x = sx * sz + cx * sy * cz
        up_y = cx * cz - sx * sy * sz
        up_z = cy * sx
        
        return (up_x, up_y, up_z)
    
    def get_right_vector(self) -> Tuple[float, float, float]:
        """Get camera right direction vector"""
        rx, ry, rz = self.rotation_euler
        cx, cy, cz = math.cos(rx), math.cos(ry), math.cos(rz)
        sx, sy, sz = math.sin(rx), math.sin(ry), math.sin(rz)
        
        # Compute right vector
        right_x = cz * cy
        right_y = sx * sy * cz + cx * sz
        right_z = sx * sz - cx * sy * cz
        
        return (right_x, right_y, right_z)


@dataclass
class SpriteFrameSpec:
    """Sprite frame dimensions and expectations"""
    resolution_width: int = 64
    resolution_height: int = 64
    pixels_per_unit: float = 64.0  # How many pixels = 1 Blender unit
    expected_character_height: float = 2.0  # In Blender units


class SpriteCameraVisualizer:
    """Visualize sprite camera calibration and validate setup"""
    
    def __init__(self, camera: CameraConfig, frame_spec: SpriteFrameSpec):
        self.camera = camera
        self.frame_spec = frame_spec
    
    def generate_calibration_report(self, output_path: Optional[Path] = None) -> Dict:
        """Generate comprehensive calibration report"""
        
        report = {
            "timestamp": "2026-01-05T00:00:00Z",
            "camera_name": self.camera.name,
            "camera_type": self.camera.camera_type.value,
            "sections": {
                "location": self._analyze_location(),
                "rotation": self._analyze_rotation(),
                "orthographic_bounds": self._analyze_ortho_bounds(),
                "direction_vectors": self._analyze_direction_vectors(),
                "frame_coverage": self._analyze_frame_coverage(),
                "validation": self._validate_setup(),
                "ascii_visualization": self._generate_ascii_view(),
                "calibration_checklist": self._generate_checklist()
            }
        }
        
        if output_path:
            with open(output_path, 'w') as f:
                json.dump(report, f, indent=2)
        
        return report
    
    def _analyze_location(self) -> Dict:
        """Analyze camera location"""
        x, y, z = self.camera.location
        distance_from_origin = math.sqrt(x**2 + y**2 + z**2)
        
        return {
            "position_xyz": {"x": x, "y": y, "z": z},
            "distance_from_origin": round(distance_from_origin, 3),
            "notes": [
                "X: Left/Right (positive = right)" if x != 0 else "X: Centered",
                "Y: Forward/Back (negative = forward for side view)" if y != 0 else "Y: Centered",
                "Z: Up/Down (typically > 0 for overhead)" if z > 0 else "Z: Below origin"
            ]
        }
    
    def _analyze_rotation(self) -> Dict:
        """Analyze camera rotation"""
        rx, ry, rz = self.camera.rotation_euler
        rx_deg = math.degrees(rx)
        ry_deg = math.degrees(ry)
        rz_deg = math.degrees(rz)
        
        return {
            "rotation_radians": {
                "x": round(rx, 4),
                "y": round(ry, 4),
                "z": round(rz, 4)
            },
            "rotation_degrees": {
                "x": round(rx_deg, 1),
                "y": round(ry_deg, 1),
                "z": round(rz_deg, 1)
            },
            "rotation_type": self._classify_rotation(rx_deg, ry_deg, rz_deg)
        }
    
    def _classify_rotation(self, rx_deg: float, ry_deg: float, rz_deg: float) -> str:
        """Classify the type of camera rotation"""
        if abs(rx_deg) < 10 and abs(ry_deg - 90) < 10 and abs(rz_deg) < 10:
            return "SIDE_SCROLLER (90° right view)"
        elif abs(rx_deg - 90) < 10 and abs(ry_deg) < 10 and abs(rz_deg) < 10:
            return "TOP_DOWN (90° down view)"
        elif 30 < abs(rx_deg) < 50 and 30 < abs(ry_deg) < 50:
            return "ISOMETRIC (3/4 view)"
        else:
            return "CUSTOM (non-standard angle)"
    
    def _analyze_ortho_bounds(self) -> Dict:
        """Analyze orthographic camera bounds"""
        # For orthographic camera, the visible area depends on ortho_scale and aspect ratio
        ortho_scale = self.camera.ortho_scale
        aspect_ratio = self.frame_spec.resolution_width / self.frame_spec.resolution_height
        
        # Orthographic camera bounds
        width_units = ortho_scale * aspect_ratio
        height_units = ortho_scale
        
        return {
            "ortho_scale": self.camera.ortho_scale,
            "visible_width_units": round(width_units, 3),
            "visible_height_units": round(height_units, 3),
            "visible_area_sq_units": round(width_units * height_units, 3),
            "character_fill_ratio": round(
                self.frame_spec.expected_character_height / height_units * 100, 1
            ),
            "notes": [
                f"At {self.frame_spec.resolution_width}x{self.frame_spec.resolution_height}px resolution",
                f"Character height: {self.frame_spec.expected_character_height} units",
                f"Character fill: {round(self.frame_spec.expected_character_height / height_units * 100, 1)}% of frame height"
            ]
        }
    
    def _analyze_direction_vectors(self) -> Dict:
        """Analyze camera direction vectors"""
        forward = self.camera.get_forward_vector()
        up = self.camera.get_up_vector()
        right = self.camera.get_right_vector()
        
        def normalize(v: Tuple[float, float, float]) -> Tuple[float, float, float]:
            length = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
            if length == 0:
                return (0, 0, 0)
            return (v[0]/length, v[1]/length, v[2]/length)
        
        forward_norm = normalize(forward)
        up_norm = normalize(up)
        right_norm = normalize(right)
        
        return {
            "forward": {
                "vector": [round(x, 4) for x in forward_norm],
                "interpretation": self._interpret_direction(forward_norm)
            },
            "up": {
                "vector": [round(x, 4) for x in up_norm],
                "interpretation": self._interpret_direction(up_norm)
            },
            "right": {
                "vector": [round(x, 4) for x in right_norm],
                "interpretation": self._interpret_direction(right_norm)
            },
            "orthogonality_check": {
                "forward_dot_up": round(sum(a*b for a,b in zip(forward_norm, up_norm)), 4),
                "forward_dot_right": round(sum(a*b for a,b in zip(forward_norm, right_norm)), 4),
                "up_dot_right": round(sum(a*b for a,b in zip(up_norm, right_norm)), 4),
                "notes": "Values should be ~0 for orthogonal axes"
            }
        }
    
    def _interpret_direction(self, direction: Tuple[float, float, float]) -> str:
        """Interpret what a direction vector means"""
        x, y, z = direction
        parts = []
        if abs(x) > 0.7:
            parts.append("+X" if x > 0 else "-X")
        if abs(y) > 0.7:
            parts.append("+Y" if y > 0 else "-Y")
        if abs(z) > 0.7:
            parts.append("+Z" if z > 0 else "-Z")
        
        if not parts:
            parts = ["(diagonal)"]
        
        return " ".join(parts)
    
    def _analyze_frame_coverage(self) -> Dict:
        """Analyze how much of the frame a character takes up"""
        char_pixels = int(self.frame_spec.expected_character_height * 
                         self.frame_spec.pixels_per_unit)
        frame_height = self.frame_spec.resolution_height
        
        fill_percentage = (char_pixels / frame_height) * 100
        
        return {
            "character_height_pixels": char_pixels,
            "frame_height_pixels": frame_height,
            "fill_percentage": round(fill_percentage, 1),
            "recommendation": self._recommend_scale(fill_percentage),
            "pixel_density": round(self.frame_spec.pixels_per_unit, 1)
        }
    
    def _recommend_scale(self, fill_pct: float) -> str:
        """Recommend adjustments based on fill percentage"""
        if fill_pct < 30:
            return "TOO SMALL - Increase pixels_per_unit or decrease ortho_scale"
        elif 30 <= fill_pct < 50:
            return "SMALL - May want tighter framing"
        elif 50 <= fill_pct < 75:
            return "GOOD - Well-framed character"
        elif 75 <= fill_pct < 90:
            return "TIGHT - Limited headroom, risky"
        else:
            return "TOO LARGE - Character will be cut off"
    
    def _validate_setup(self) -> Dict:
        """Validate the camera setup"""
        issues = []
        warnings = []
        successes = []
        
        # Check orthogonal vectors
        forward_norm = self._normalize(self.camera.get_forward_vector())
        up_norm = self._normalize(self.camera.get_up_vector())
        forward_dot_up = sum(a*b for a,b in zip(forward_norm, up_norm))
        
        if abs(forward_dot_up) > 0.1:
            issues.append(f"Forward and Up vectors not orthogonal (dot={forward_dot_up:.3f})")
        else:
            successes.append("Direction vectors are properly orthogonal")
        
        # Check ortho scale
        ortho_scale = self.camera.ortho_scale
        if ortho_scale <= 0:
            issues.append("Orthographic scale must be positive")
        elif ortho_scale > 100:
            warnings.append("Very large ortho_scale - may result in blurry output")
        else:
            successes.append(f"Orthographic scale is reasonable: {ortho_scale}")
        
        # Check character fill
        ortho_height = self.camera.ortho_scale
        fill = (self.frame_spec.expected_character_height / ortho_height) * 100
        if fill < 20:
            warnings.append(f"Character only fills {fill:.1f}% of frame - may appear small")
        elif fill > 90:
            issues.append(f"Character fills {fill:.1f}% of frame - will be cut off")
        else:
            successes.append(f"Character fill ratio is good: {fill:.1f}%")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
            "successes": successes,
            "summary": f"{len(successes)} checks passed, {len(warnings)} warnings, {len(issues)} issues"
        }
    
    def _normalize(self, v: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Normalize a vector"""
        length = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        if length == 0:
            return (0, 0, 0)
        return (v[0]/length, v[1]/length, v[2]/length)
    
    def _generate_ascii_view(self) -> str:
        """Generate ASCII diagram of camera setup"""
        # Side view diagram
        lines = [
            "╔════════════════════════════════════════╗",
            "║       SPRITE CAMERA SIDE VIEW          ║",
            "╠════════════════════════════════════════╣",
        ]
        
        # Add diagram
        cam_x, cam_y, cam_z = self.camera.location
        char_height = self.frame_spec.expected_character_height
        
        # Simple ASCII representation
        lines.extend([
            f"║  Camera at: ({cam_x:.1f}, {cam_y:.1f}, {cam_z:.1f})  │",
            f"║  Looking at origin                      │",
            f"║  Orthoscale: {self.camera.ortho_scale:.1f}                      │",
            f"║  Character height: {char_height:.1f} units             │",
            "║                                        ║",
            "║     CAM                                ║",
            "║      \\                                 ║",
            "║       \\→ [====CHAR====]                ║",
            "║                                        ║",
            "╚════════════════════════════════════════╝",
        ])
        
        return "\n".join(lines)
    
    def _generate_checklist(self) -> Dict:
        """Generate calibration checklist"""
        return {
            "setup_verification": [
                {"item": "Camera location is sensible", "done": False},
                {"item": "Camera rotation matches expected angle", "done": False},
                {"item": "Orthographic scale is set (not perspective)", "done": False},
                {"item": "Character fills 50-80% of frame", "done": False},
            ],
            "capture_preparation": [
                {"item": "Pose library is loaded", "done": False},
                {"item": "Character model is in correct position", "done": False},
                {"item": "Lighting is set up", "done": False},
                {"item": "Background is configured", "done": False},
            ],
            "validation": [
                {"item": "Test render shows correct framing", "done": False},
                {"item": "Animation loops cleanly", "done": False},
                {"item": "Sprite sheet alignment is perfect", "done": False},
                {"item": "All 8 directions render correctly", "done": False},
            ]
        }


def main():
    """Example usage"""
    
    # Side-scroller camera (common for 2D games)
    side_camera = CameraConfig(
        name="side_scroller_cam",
        location=(0, -10, 1.7),  # 10 units back, 1.7 units up
        rotation_euler=(math.radians(0), math.radians(90), 0),  # 90° to look at origin
        ortho_scale=3.5,
        camera_type=CameraType.ORTHOGRAPHIC
    )
    
    frame_spec = SpriteFrameSpec(
        resolution_width=64,
        resolution_height=64,
        pixels_per_unit=64.0,
        expected_character_height=2.0
    )
    
    visualizer = SpriteCameraVisualizer(side_camera, frame_spec)
    report = visualizer.generate_calibration_report(Path("camera_calibration.json"))
    
    # Print ASCII visualization
    print(visualizer._generate_ascii_view())
    
    # Print validation
    validation = report["sections"]["validation"]
    print(f"\n{'='*50}")
    print("VALIDATION RESULTS")
    print(f"{'='*50}")
    print(f"Valid: {validation['valid']}")
    print(f"\nSuccesses:")
    for success in validation['successes']:
        print(f"  ✓ {success}")
    
    if validation['warnings']:
        print(f"\nWarnings:")
        for warning in validation['warnings']:
            print(f"  ⚠ {warning}")
    
    if validation['issues']:
        print(f"\nIssues:")
        for issue in validation['issues']:
            print(f"  ✗ {issue}")
    
    print(f"\nFrame Coverage:")
    coverage = report["sections"]["frame_coverage"]
    print(f"  Character: {coverage['character_height_pixels']}px / {coverage['frame_height_pixels']}px")
    print(f"  Fill: {coverage['fill_percentage']}%")
    print(f"  {coverage['recommendation']}")
    
    print(f"\nFull report written to: camera_calibration.json")


if __name__ == "__main__":
    main()
