# PixelSynth ML Pipeline
# blender_agent/pixelsynth_pipeline.py
#
# Master pipeline for procedural sprite generation and ML training data export.
# Integrates: SyntheticActor, PoseLibrary, CameraRig, StyleEngine, MLExporter

import bpy
import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
import hashlib
import os

# =============================================================================
# CONFIGURATION DATACLASSES
# =============================================================================

@dataclass
class ActorConfig:
    """Actor generation configuration"""
    type: str = "HUMANOID_BASE"
    physique_profile: Optional[Dict] = None
    skeleton_variant: str = "standard"
    output_collection: str = "SyntheticActors"
    
@dataclass
class MotionConfig:
    """Motion source configuration"""
    source: str = "pose_library"  # pose_library, dance_factory, physics_sim, custom
    library_id: str = ""
    sequence_ids: List[str] = field(default_factory=list)
    frame_range: Tuple[int, int] = (0, 60)
    
@dataclass
class CameraConfig:
    """Camera rig configuration"""
    rig_type: str = "side_scroller"
    distance: float = 5.0
    direction_count: int = 4
    elevation_angle: float = 0.0

@dataclass
class StyleConfig:
    """Output style configuration"""
    output_type: str = "pixel_art"  # pixel_art, faux_3d, photorealistic
    platform: str = "modern"  # nes, snes, ps1, gba, modern
    palette_size: int = 16
    dithering: str = "none"  # none, bayer, ordered, floyd_steinberg
    resolution: Tuple[int, int] = (64, 64)
    outline: str = "none"  # none, black, colored, selective
    
@dataclass
class ExportConfig:
    """Export format configuration"""
    formats: List[str] = field(default_factory=lambda: ["sprite_sheet"])
    output_dir: str = "./output"
    include_ground_truth: bool = True
    include_masks: bool = True

@dataclass
class PipelineConfig:
    """Full pipeline configuration"""
    pipeline_id: str
    actor: ActorConfig
    motion: MotionConfig
    camera: CameraConfig
    style: StyleConfig
    export: ExportConfig

# =============================================================================
# PLATFORM PRESETS
# =============================================================================

PLATFORM_PRESETS = {
    "nes": {
        "palette_size": 4,
        "resolution": (16, 16),
        "dithering": "none",
        "colors_per_sprite": 3,
        "outline": "none"
    },
    "snes": {
        "palette_size": 16,
        "resolution": (32, 32),
        "dithering": "none",
        "colors_per_sprite": 15,
        "outline": "none"
    },
    "gba": {
        "palette_size": 256,
        "resolution": (64, 64),
        "dithering": "ordered",
        "colors_per_sprite": 256,
        "outline": "black"
    },
    "ps1": {
        "palette_size": 256,
        "resolution": (128, 128),
        "dithering": "none",
        "colors_per_sprite": 256,
        "outline": "none"
    },
    "modern": {
        "palette_size": 32,
        "resolution": (64, 64),
        "dithering": "bayer",
        "colors_per_sprite": 32,
        "outline": "selective"
    },
    "2.5d": {
        "palette_size": 64,
        "resolution": (128, 128),
        "dithering": "none",
        "colors_per_sprite": 64,
        "outline": "colored"
    }
}

# =============================================================================
# MAIN PIPELINE CLASS
# =============================================================================

class PixelSynthPipeline:
    """
    Master pipeline for procedural sprite generation and ML training data.
    
    Integrates:
    - SyntheticActorModule (geometry generation)
    - PoseLibraryModule (motion application)
    - CameraRigBuilder (deterministic cameras)
    - GroundTruthEmitter (per-frame data)
    - StyleEngine (pixel art / faux 3D / photorealistic)
    - MLDataExporter (ControlNet / AnimateDiff / LoRA)
    """
    
    VERSION = "1.0.0"
    
    def __init__(self):
        # Import sub-modules (lazy import for Blender compatibility)
        self.actor_module = None
        self.pose_library = None
        self.ground_truth = None
        self.camera_builder = None
        self.style_engine = None
        self.ml_exporter = None
        
        # Runtime state
        self.current_config = None
        self.current_actor = None
        self.current_cameras = None
        
    def _init_modules(self):
        """Initialize sub-modules (call after Blender context available)"""
        from .synthetic_actor_module import SyntheticActorModule
        from .pose_library_module import PoseLibraryModule
        from .ground_truth_emitter import GroundTruthEmitter
        from .camera_rig_builder import CameraRigBuilder
        from .style_engine import StyleEngine
        from .ml_data_exporter import MLDataExporter
        
        self.actor_module = SyntheticActorModule()
        self.pose_library = PoseLibraryModule()
        self.ground_truth = GroundTruthEmitter()
        self.camera_builder = CameraRigBuilder()
    
    def run_pipeline(self, config_path: str) -> Dict:
        """
        Execute full pipeline from configuration file.
        
        Args:
            config_path: Path to JSON configuration file
            
        Returns:
            Pipeline execution result dictionary
        """
        # Load and parse config
        with open(config_path, 'r') as f:
            raw_config = json.load(f)
        
        return self.run_pipeline_from_dict(raw_config)
    
    def run_pipeline_from_dict(self, raw_config: Dict) -> Dict:
        """
        Execute full pipeline from configuration dictionary.
        
        Args:
            raw_config: Configuration dictionary
            
        Returns:
            Pipeline execution result dictionary
        """
        # Initialize modules if needed
        if self.actor_module is None:
            self._init_modules()
        
        # Parse configuration
        config = self._parse_config(raw_config)
        self.current_config = config
        
        # Initialize style engine for this run
        from .style_engine import StyleEngine
        self.style_engine = StyleEngine(vars(config.style))
        
        # Initialize ML exporter for this run
        from .ml_data_exporter import MLDataExporter
        self.ml_exporter = MLDataExporter(vars(config.export))
        
        # Create output directory
        output_dir = Path(config.export.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "raw").mkdir(exist_ok=True)
        (output_dir / "styled").mkdir(exist_ok=True)
        
        # Stage 1: Generate Actor
        print(f"[PixelSynth] Stage 1: Generating actor...")
        actor_result = self._generate_actor(config)
        self.current_actor = actor_result
        
        # Stage 2: Setup Camera Rig
        print(f"[PixelSynth] Stage 2: Setting up cameras...")
        camera_result = self._setup_cameras(config)
        self.current_cameras = camera_result
        
        # Stage 3: Apply Motion + Capture
        print(f"[PixelSynth] Stage 3: Capturing motion sequence...")
        capture_result = self._capture_motion_sequence(config, actor_result, camera_result)
        
        # Stage 4: Apply Style Processing
        print(f"[PixelSynth] Stage 4: Applying style processing...")
        styled_result = self._apply_style_processing(config, capture_result)
        
        # Stage 5: Export ML Training Data
        print(f"[PixelSynth] Stage 5: Exporting ML data...")
        export_result = self._export_ml_data(config, styled_result, capture_result)
        
        result = {
            "pipeline_id": config.pipeline_id,
            "status": "SUCCESS",
            "version": self.VERSION,
            "actor": actor_result,
            "cameras": camera_result,
            "frames_captured": len(capture_result.get("frames", [])),
            "style_applied": styled_result.get("style_applied", "none"),
            "exports": export_result,
            "output_dir": str(output_dir),
            "timestamp": datetime.now().isoformat()
        }
        
        # Save pipeline result
        with open(output_dir / "pipeline_result.json", 'w') as f:
            json.dump(result, f, indent=2, default=str)
        
        print(f"[PixelSynth] Pipeline complete: {result['frames_captured']} frames captured")
        
        return result
    
    def _parse_config(self, raw: Dict) -> PipelineConfig:
        """Parse raw config dict into structured PipelineConfig"""
        
        # Apply platform presets if specified
        style_raw = raw.get("style", {})
        platform = style_raw.get("platform", "modern")
        if platform in PLATFORM_PRESETS:
            preset = PLATFORM_PRESETS[platform].copy()
            for key, value in style_raw.items():
                preset[key] = value
            style_raw = preset
        
        return PipelineConfig(
            pipeline_id=raw.get("pipeline_id", f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}"),
            actor=ActorConfig(**raw.get("actor", {})),
            motion=MotionConfig(**raw.get("motion", {})),
            camera=CameraConfig(**raw.get("camera", {})),
            style=StyleConfig(**style_raw),
            export=ExportConfig(**raw.get("export", {}))
        )
    
    def _generate_actor(self, config: PipelineConfig) -> Dict:
        """Generate procedural actor geometry and rig"""
        
        actor_params = {
            "actor_type": config.actor.type,
            "output_collection": config.actor.output_collection,
            "skeleton_variant": config.actor.skeleton_variant
        }
        
        # Check for physique profile integration
        if config.actor.physique_profile:
            physique = config.actor.physique_profile
            
            # Convert physique profile to proportion modifiers
            base_height = 1.8  # Standard human height in meters
            actor_params["proportion_modifiers"] = {
                "height_scale": physique.get("height", base_height) / base_height,
                "torso_scale": physique.get("torso_scale", 1.0),
                "head_scale": physique.get("head_scale", 1.0),
                "arm_scale": physique.get("arm_scale", 1.0),
                "leg_scale": physique.get("leg_scale", 1.0)
            }
            
            # Store physique metadata
            actor_params["physique_metadata"] = physique
        
        # Generate actor
        result = self.actor_module.generate_actor(json.dumps(actor_params))
        
        return result
    
    def _setup_cameras(self, config: PipelineConfig) -> Dict:
        """Setup camera rig for capture"""
        
        camera_params = {
            "rig_type": config.camera.rig_type,
            "distance": config.camera.distance,
            "direction_count": config.camera.direction_count,
            "elevation_angle": config.camera.elevation_angle
        }
        
        result = self.camera_builder.create_rig(camera_params)
        
        return result
    
    def _capture_motion_sequence(
        self,
        config: PipelineConfig,
        actor_result: Dict,
        camera_result: Dict
    ) -> Dict:
        """Capture motion sequence with ground truth per frame"""
        
        motion_config = config.motion
        
        # Get armature object
        armature_name = actor_result["blender_objects"]["armature"]
        armature = bpy.data.objects[armature_name]
        
        frames = []
        frame_range = motion_config.frame_range
        
        for frame_idx in range(frame_range[0], frame_range[1]):
            bpy.context.scene.frame_set(frame_idx)
            
            # Apply pose from library if specified
            if motion_config.source == "pose_library" and motion_config.sequence_ids:
                pose_id = self._get_pose_for_frame(motion_config, frame_idx)
                if pose_id:
                    self._apply_pose(armature, pose_id)
            
            elif motion_config.source == "dance_factory":
                # Use dance_factory adapter
                self._apply_dance_frame(armature, motion_config.library_id, frame_idx)
            
            # Capture from each camera
            frame_data = {
                "frame_index": frame_idx,
                "cameras": []
            }
            
            for camera_meta in camera_result.get("cameras", []):
                camera_obj = bpy.data.objects[camera_meta["blender_object"]]
                
                # Render frame
                render_path = self._render_frame(camera_obj, frame_idx, config)
                
                # Emit ground truth
                ground_truth = self.ground_truth.emit_frame_ground_truth(
                    frame_index=frame_idx,
                    armature_obj=armature,
                    camera_obj=camera_obj,
                    actor_id=actor_result.get("actor_id", "unknown")
                )
                
                frame_data["cameras"].append({
                    "camera_id": camera_meta["camera_id"],
                    "blender_object": camera_meta["blender_object"],
                    "render_path": render_path,
                    "ground_truth": ground_truth
                })
            
            frames.append(frame_data)
        
        return {
            "frames": frames,
            "frame_count": len(frames),
            "camera_count": len(camera_result.get("cameras", [])),
            "motion_source": motion_config.source,
            "library_id": motion_config.library_id
        }
    
    def _render_frame(
        self,
        camera: bpy.types.Object,
        frame_idx: int,
        config: PipelineConfig
    ) -> str:
        """Render single frame from camera"""
        
        scene = bpy.context.scene
        scene.camera = camera
        
        # Configure render settings based on style
        if config.style.output_type == "photorealistic":
            scene.render.engine = 'CYCLES'
            scene.cycles.samples = 128
        else:
            scene.render.engine = 'BLENDER_EEVEE'
        
        # Set resolution
        scene.render.resolution_x = config.style.resolution[0] * 4  # Oversample for quality
        scene.render.resolution_y = config.style.resolution[1] * 4
        scene.render.resolution_percentage = 100
        
        # Transparent background
        scene.render.film_transparent = True
        
        # Set render path
        output_dir = config.export.output_dir
        render_path = f"{output_dir}/raw/{camera.name}_{frame_idx:04d}.png"
        scene.render.filepath = render_path
        
        # Render
        bpy.ops.render.render(write_still=True)
        
        return render_path
    
    def _apply_style_processing(
        self,
        config: PipelineConfig,
        capture_result: Dict
    ) -> Dict:
        """Apply visual style processing to captured frames"""
        
        style_type = config.style.output_type
        
        if style_type == "pixel_art":
            return self.style_engine.apply_pixel_art(capture_result)
        elif style_type == "faux_3d":
            return self.style_engine.apply_faux_3d(capture_result)
        else:
            # Photorealistic = return raw renders
            return {
                **capture_result,
                "style_applied": "photorealistic"
            }
    
    def _export_ml_data(
        self,
        config: PipelineConfig,
        styled_result: Dict,
        capture_result: Dict
    ) -> Dict:
        """Export ML training data in requested formats"""
        
        exports = {}
        export_formats = config.export.formats
        output_dir = config.export.output_dir
        
        if "controlnet" in export_formats:
            exports["controlnet"] = self.ml_exporter.export_controlnet(
                capture_result, output_dir
            )
        
        if "animatediff" in export_formats:
            exports["animatediff"] = self.ml_exporter.export_animatediff(
                styled_result, output_dir
            )
        
        if "motion_lora" in export_formats:
            exports["motion_lora"] = self.ml_exporter.export_motion_lora(
                capture_result, output_dir
            )
        
        if "sprite_sheet" in export_formats:
            exports["sprite_sheet"] = self.ml_exporter.export_sprite_sheet(
                styled_result, output_dir
            )
        
        if "frames" in export_formats:
            exports["frames"] = self.ml_exporter.export_frames(
                styled_result, output_dir
            )
        
        return exports
    
    def _get_pose_for_frame(self, motion_config: MotionConfig, frame_idx: int) -> Optional[str]:
        """Get pose ID for frame from sequence"""
        
        sequence_ids = motion_config.sequence_ids
        if not sequence_ids:
            return None
        
        # Cycle through sequence
        seq_idx = frame_idx % len(sequence_ids)
        return sequence_ids[seq_idx]
    
    def _apply_pose(self, armature: bpy.types.Object, pose_id: str):
        """Apply pose from library to armature"""
        
        pose_data = self.pose_library.get_pose(pose_id)
        if pose_data:
            self.pose_library.apply_pose(armature, pose_data)
    
    def _apply_dance_frame(self, armature: bpy.types.Object, style: str, frame_idx: int):
        """Apply dance frame from dance_factory"""
        
        # Import dance_factory adapter
        try:
            from .motion_adapters.dance_factory_adapter import DanceFactoryAdapter
            adapter = DanceFactoryAdapter()
            poses = adapter.convert_to_pose_library(style)
            
            if poses and frame_idx < len(poses):
                self.pose_library.apply_pose(armature, poses[frame_idx])
        except ImportError:
            print(f"[PixelSynth] Warning: dance_factory_adapter not available")

# =============================================================================
# CLI ENTRY POINT
# =============================================================================

def main():
    """CLI entry point for headless Blender execution"""
    import sys
    
    # Parse command line arguments
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    
    if len(argv) < 1:
        print("Usage: blender --background --python pixelsynth_pipeline.py -- config.json")
        sys.exit(1)
    
    config_path = argv[0]
    
    # Run pipeline
    pipeline = PixelSynthPipeline()
    result = pipeline.run_pipeline(config_path)
    
    print(f"Pipeline result: {json.dumps(result, indent=2, default=str)}")

if __name__ == "__main__":
    main()
