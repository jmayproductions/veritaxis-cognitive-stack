"""
PIXELSYNTH STUDIO
=================

Pixel art sprite generation for 2D games.

Modules used:
- pixel_shader: Pixel art shaders, dithering
- pixel_synth_capture: Multi-angle sprite capture
- camera_array: Orthographic camera arrays
- animation: Animation playback
- post_process: Outline, color quantization

Usage:
    from blender_agent.products.pixelsynth import PixelSynthPipeline
    
    pipeline = PixelSynthPipeline()
    pipeline.generate_sprite_sheet(
        character="hero",
        directions=8,
        animations=["idle", "walk", "attack"]
    )
"""

from typing import List, Dict, Any, Optional
from pathlib import Path
import sys

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class PixelSynthPipeline:
    """
    High-level API for pixel art sprite generation.
    
    This is the main entry point for the PixelSynth product.
    """
    
    REQUIRED_MODULES = [
        "pixel_shader",
        "pixel_synth_capture", 
        "camera_array",
        "animation",
        "post_process",
        "scene",
        "lighting",
        "render"
    ]
    
    def __init__(self, registry=None):
        """
        Initialize PixelSynth pipeline.
        
        Args:
            registry: Optional ModuleRegistry. If None, creates default.
        """
        self.registry = registry
        self._initialized = False
    
    def generate_sprite_sheet(
        self,
        character: str,
        directions: int = 8,
        animations: Optional[List[str]] = None,
        output_dir: str = "./sprites",
        resolution: int = 64,
        palette_size: int = 16
    ) -> Dict[str, Any]:
        """
        Generate complete sprite sheet for a character.
        
        Args:
            character: Character/object name in scene
            directions: Number of rotation directions (4 or 8)
            animations: List of animation names to capture
            output_dir: Output directory for sprites
            resolution: Sprite resolution in pixels
            palette_size: Max colors in palette
            
        Returns:
            Dict with paths to generated assets
        """
        animations = animations or ["idle"]
        
        result = {
            "character": character,
            "directions": directions,
            "animations": animations,
            "sprites": [],
            "metadata_path": None,
            "status": "pending"
        }
        
        # This would integrate with the DAG executor
        # For now, return the planned structure
        for anim in animations:
            for direction in range(directions):
                angle = direction * (360 / directions)
                sprite_name = f"{character}_{anim}_{int(angle):03d}.png"
                result["sprites"].append({
                    "animation": anim,
                    "direction": direction,
                    "angle": angle,
                    "path": f"{output_dir}/{sprite_name}"
                })
        
        result["status"] = "planned"
        result["sprite_count"] = len(result["sprites"])
        
        return result
    
    def configure_pixel_shader(
        self,
        outline_color: tuple = (0, 0, 0, 1),
        outline_width: float = 1.0,
        dither_pattern: str = "bayer4x4",
        color_depth: int = 16
    ) -> Dict[str, Any]:
        """Configure pixel shader settings."""
        return {
            "outline_color": outline_color,
            "outline_width": outline_width,
            "dither_pattern": dither_pattern,
            "color_depth": color_depth
        }
    
    def setup_camera_array(
        self,
        directions: int = 8,
        distance: float = 5.0,
        elevation: float = 30.0,
        ortho_scale: float = 2.0
    ) -> Dict[str, Any]:
        """Setup orthographic camera array."""
        cameras = []
        for i in range(directions):
            angle = i * (360 / directions)
            cameras.append({
                "index": i,
                "angle": angle,
                "distance": distance,
                "elevation": elevation,
                "ortho_scale": ortho_scale
            })
        return {"cameras": cameras, "count": directions}


# Convenience function
def create_pipeline(**kwargs) -> PixelSynthPipeline:
    """Create a PixelSynth pipeline instance."""
    return PixelSynthPipeline(**kwargs)


__all__ = ["PixelSynthPipeline", "create_pipeline"]
