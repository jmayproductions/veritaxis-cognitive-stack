# Dance Factory Adapter
# blender_agent/motion_adapters/dance_factory_adapter.py
#
# Integrate dance_factory.py (6892 lines) motion library with PixelSynth pipeline.
# Provides 50+ dance styles: swing, twerk, reggaeton, bollywood, hip-hop, etc.

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

# Add module path for dance_factory import
MODULES_DIR = Path(__file__).parent.parent.parent
if str(MODULES_DIR) not in sys.path:
    sys.path.insert(0, str(MODULES_DIR))

# =============================================================================
# DANCE STYLE REGISTRY (from dance_factory.py)
# =============================================================================

# These are the styles available in dance_factory.py
AVAILABLE_DANCE_STYLES = [
    # Swing/Jazz
    "swing_basic", "charleston", "lindy_hop", "jazz_hands",
    
    # Latin
    "salsa", "bachata", "merengue", "cumbia", "reggaeton",
    
    # Hip-Hop/Urban
    "hip_hop_basic", "breaking", "popping", "locking", "krump",
    
    # Modern/Contemporary
    "contemporary", "modern_dance", "lyrical",
    
    # South Asian
    "bollywood", "bhangra", "kathak",
    
    # African
    "afrobeat", "kizomba", "kuduro",
    
    # Caribbean
    "dancehall", "soca", "twerk",
    
    # Club/Electronic
    "house", "techno_shuffle", "voguing", "waacking",
    
    # Traditional
    "waltz", "tango", "foxtrot", "polka",
    
    # Specialty
    "belly_dance", "flamenco", "capoeira", "breakdance"
]

# =============================================================================
# MOTION FRAME SCHEMA
# =============================================================================

@dataclass
class MotionFrame:
    """Single frame of motion data"""
    frame_index: int
    bone_positions: Dict[str, List[float]]  # bone_name -> [x, y, z]
    bone_rotations: Dict[str, List[float]]  # bone_name -> [w, x, y, z] quaternion
    root_offset: List[float]  # [x, y, z]
    metadata: Dict[str, Any]

# =============================================================================
# DANCE FACTORY ADAPTER
# =============================================================================

class DanceFactoryAdapter:
    """
    Adapter for integrating dance_factory.py with PixelSynth pipeline.
    
    Provides:
    - 50+ dance style generators
    - Frame-by-frame pose data
    - Conversion to PoseLibrary format
    - Parameterized motion generation
    """
    
    def __init__(self, modules_dir: str = None):
        self.modules_dir = Path(modules_dir) if modules_dir else MODULES_DIR
        self.dance_factory = None
        self.registry = None
        self._load_dance_factory()
    
    def _load_dance_factory(self):
        """Dynamically load dance_factory module"""
        try:
            # Try direct import
            import dance_factory
            self.dance_factory = dance_factory
            self.registry = getattr(dance_factory, 'REGISTRY', {})
        except ImportError:
            # Fallback: load from file path
            dance_factory_path = self.modules_dir / "dance_factory.py"
            if dance_factory_path.exists():
                import importlib.util
                spec = importlib.util.spec_from_file_location(
                    "dance_factory", 
                    dance_factory_path
                )
                self.dance_factory = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(self.dance_factory)
                self.registry = getattr(self.dance_factory, 'REGISTRY', {})
            else:
                print(f"[DanceFactoryAdapter] Warning: dance_factory.py not found at {dance_factory_path}")
                self.registry = {}
    
    def get_available_styles(self) -> List[str]:
        """Return list of available dance styles"""
        if self.registry:
            return list(self.registry.keys())
        return AVAILABLE_DANCE_STYLES
    
    def generate_motion_data(
        self,
        style: str,
        output_dir: str = None,
        **params
    ) -> Dict:
        """
        Generate motion frame data for specified dance style.
        
        Args:
            style: Dance style name (e.g., "reggaeton", "swing_basic")
            output_dir: Optional output directory for export
            **params: Style-specific parameters
            
        Returns:
            Motion data dictionary with frames
        """
        if not self.dance_factory:
            return self._generate_fallback_motion(style, **params)
        
        try:
            # Use dance_factory's export function if available
            export_func = getattr(self.dance_factory, 'export_guides_and_meta', None)
            if export_func and output_dir:
                return export_func(style, output_dir, **params)
            
            # Otherwise generate directly
            if style in self.registry:
                ParamsCls, generator = self.registry[style]
                
                # Coerce params
                coerce_func = getattr(self.dance_factory, '_coerce_params', None)
                if coerce_func:
                    params_obj = coerce_func(ParamsCls, params)
                else:
                    params_obj = ParamsCls(**{k: v for k, v in params.items() 
                                              if hasattr(ParamsCls, k)})
                
                return generator(params_obj)
            else:
                return self._generate_fallback_motion(style, **params)
                
        except Exception as e:
            print(f"[DanceFactoryAdapter] Error generating {style}: {e}")
            return self._generate_fallback_motion(style, **params)
    
    def convert_to_pose_library(
        self,
        style: str,
        frame_count: int = 60,
        **params
    ) -> List[Dict]:
        """
        Convert dance style to PoseLibrary format for PixelSynth.
        
        Args:
            style: Dance style name
            frame_count: Number of frames to generate
            **params: Style-specific parameters
            
        Returns:
            List of pose dictionaries in PoseLibrary format
        """
        # Generate raw motion data
        motion_data = self.generate_motion_data(style, **params)
        
        if not motion_data:
            return []
        
        poses = []
        raw_frames = motion_data.get("frames", [])
        
        # Limit or extend to requested frame_count
        while len(raw_frames) < frame_count:
            raw_frames.extend(motion_data.get("frames", []))
        raw_frames = raw_frames[:frame_count]
        
        for i, frame in enumerate(raw_frames):
            pose = {
                "pose_id": f"{style}_frame_{i:03d}",
                "semantic_type": "PHASED",
                "phase_index": i,
                "phase_count": len(raw_frames),
                "bone_transforms": self._convert_frame_to_bones(frame),
                "metadata": {
                    "style": style,
                    "frame_index": i,
                    "source": "dance_factory",
                    "category": self._get_style_category(style)
                }
            }
            poses.append(pose)
        
        return poses
    
    def _convert_frame_to_bones(self, frame_data: Dict) -> Dict:
        """
        Convert dance_factory frame format to bone transforms.
        
        Maps dance_factory properties to standard skeleton bones.
        """
        bone_transforms = {}
        
        # Map common dance_factory properties to bones
        property_bone_map = {
            "pelvis": "Pelvis",
            "hip": "Pelvis",
            "torso": "Spine_01",
            "chest": "Spine_02",
            "spine": "Spine_01",
            "head": "Head",
            "neck": "Neck",
            "left_shoulder": "UpperArm_L",
            "right_shoulder": "UpperArm_R",
            "left_arm": "UpperArm_L",
            "right_arm": "UpperArm_R",
            "left_elbow": "LowerArm_L",
            "right_elbow": "LowerArm_R",
            "left_hand": "Hand_L",
            "right_hand": "Hand_R",
            "left_hip": "Thigh_L",
            "right_hip": "Thigh_R",
            "left_knee": "Calf_L",
            "right_knee": "Calf_R",
            "left_foot": "Foot_L",
            "right_foot": "Foot_R"
        }
        
        for prop_name, bone_name in property_bone_map.items():
            if prop_name in frame_data:
                prop_value = frame_data[prop_name]
                
                if isinstance(prop_value, dict):
                    # Dictionary with dx, dy, dz or rotation
                    transform = {
                        "location": [
                            prop_value.get("dx", 0),
                            prop_value.get("dy", 0),
                            prop_value.get("dz", 0)
                        ],
                        "rotation_euler": [
                            prop_value.get("rx", 0),
                            prop_value.get("ry", 0),
                            prop_value.get("rz", 0)
                        ],
                        "rotation_quaternion": [1, 0, 0, 0],  # Default
                        "scale": [1, 1, 1]
                    }
                elif isinstance(prop_value, (list, tuple)):
                    # Direct position/rotation values
                    if len(prop_value) >= 3:
                        transform = {
                            "location": list(prop_value[:3]),
                            "rotation_quaternion": [1, 0, 0, 0],
                            "scale": [1, 1, 1]
                        }
                    else:
                        continue
                else:
                    # Single value (angle or offset)
                    transform = {
                        "location": [0, 0, 0],
                        "rotation_euler": [0, 0, float(prop_value)],
                        "scale": [1, 1, 1]
                    }
                
                bone_transforms[bone_name] = transform
        
        return bone_transforms
    
    def _generate_fallback_motion(self, style: str, **params) -> Dict:
        """
        Generate fallback motion when dance_factory is unavailable.
        
        Creates basic bounce/sway motion for any style.
        """
        import math
        
        frame_count = params.get("frame_count", 60)
        bpm = params.get("bpm", 120)
        amplitude = params.get("amplitude", 0.1)
        
        frames = []
        
        for i in range(frame_count):
            t = i / frame_count
            phase = t * 2 * math.pi * 4  # 4 cycles
            
            frame = {
                "pelvis": {
                    "dx": 0,
                    "dy": math.sin(phase) * amplitude * 0.5,
                    "dz": abs(math.sin(phase * 2)) * amplitude
                },
                "torso": {
                    "rx": math.sin(phase) * 0.1,
                    "ry": 0,
                    "rz": math.cos(phase) * 0.05
                },
                "left_arm": {
                    "rz": math.sin(phase + 0.5) * 0.3
                },
                "right_arm": {
                    "rz": math.sin(phase - 0.5) * 0.3
                }
            }
            
            frames.append(frame)
        
        return {
            "style": style,
            "frames": frames,
            "metadata": {
                "source": "fallback",
                "bpm": bpm,
                "frame_count": frame_count
            }
        }
    
    def _get_style_category(self, style: str) -> str:
        """Get category for dance style"""
        
        categories = {
            "latin": ["salsa", "bachata", "merengue", "cumbia", "reggaeton"],
            "urban": ["hip_hop", "breaking", "popping", "locking", "krump"],
            "swing": ["swing", "charleston", "lindy_hop"],
            "south_asian": ["bollywood", "bhangra", "kathak"],
            "african": ["afrobeat", "kizomba", "kuduro"],
            "caribbean": ["dancehall", "soca", "twerk"],
            "ballroom": ["waltz", "tango", "foxtrot"],
            "club": ["house", "techno", "voguing"]
        }
        
        for category, styles in categories.items():
            if any(s in style.lower() for s in styles):
                return category
        
        return "general"
    
    def get_style_parameters(self, style: str) -> Dict:
        """Get available parameters for a dance style"""
        
        if not self.registry or style not in self.registry:
            return {
                "bpm": {"type": "int", "default": 120, "min": 60, "max": 200},
                "amplitude": {"type": "float", "default": 1.0, "min": 0.1, "max": 2.0},
                "frame_count": {"type": "int", "default": 60, "min": 16, "max": 300}
            }
        
        ParamsCls, _ = self.registry[style]
        
        params = {}
        for field_name in dir(ParamsCls):
            if not field_name.startswith('_'):
                default_value = getattr(ParamsCls, field_name, None)
                if default_value is not None and not callable(default_value):
                    param_type = type(default_value).__name__
                    params[field_name] = {
                        "type": param_type,
                        "default": default_value
                    }
        
        return params
