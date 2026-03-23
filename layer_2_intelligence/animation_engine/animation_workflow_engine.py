"""
🎬 ANIMATION WORKFLOW ENGINE
Advanced character animation generation using your integrated AI systems:
- Marionette System for character rigging
- Neural Puppet System for pose control  
- AnimateDiff for temporal coherence
- Game Engine integration for Unity/Godot exports
"""

import os
import json
import numpy as np
from PIL import Image
import torch
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum
import cv2

# Import your existing systems
try:
    from scripts.ai_systems.marionette_system import MarionetteSystem
    from scripts.ai_systems.neural_puppet_system import NeuralPuppetSystem
    from scripts.ai_systems.animatediff_integration import AnimateDiffIntegration
    from scripts.game_engine.animation_controller import AnimationController
    from scripts.core.flux_pipeline_manager import FluxPipelineManager
    from scripts.training.lora_organized_manager import LoRAOrganizedManager
    from scripts.pixel_engine.temporal_consistency import TemporalConsistencyProcessor
    from scripts.workflows.text2sprites_generator import CharacterArchetype, AnimationState
except ImportError:
    print("[WARN] Some modules not found - using demo mode")

class AnimationStyle(Enum):
    """Animation style types"""
    REALISTIC = "realistic"
    CARTOON = "cartoon"
    PIXEL_ART = "pixel_art"
    ANIME = "anime"
    STOP_MOTION = "stop_motion"
    FLUID = "fluid"
    SNAPPY = "snappy"

class MotionType(Enum):
    """Types of motion for animation"""
    WALK_CYCLE = "walk_cycle"
    RUN_CYCLE = "run_cycle"
    IDLE_BREATHING = "idle_breathing"
    ATTACK_COMBO = "attack_combo"
    SPELL_CASTING = "spell_casting"
    DANCE_SEQUENCE = "dance_sequence"
    DEATH_ANIMATION = "death_animation"
    JUMP_SEQUENCE = "jump_sequence"
    CLIMB_MOTION = "climb_motion"
    EMOTION_CHANGE = "emotion_change"

@dataclass
class AnimationConfig:
    """Configuration for animation generation"""
    motion_type: MotionType
    style: AnimationStyle
    frame_count: int = 8
    fps: int = 12
    loop: bool = True
    sprite_size: Tuple[int, int] = (64, 64)
    smoothing_factor: float = 0.8
    temporal_consistency: float = 0.9
    physics_enabled: bool = False
    secondary_motion: bool = True  # Hair, cloth, etc.
    easing_function: str = "ease_in_out"

@dataclass
class RigConfig:
    """Configuration for character rigging"""
    skeleton_type: str = "humanoid"  # humanoid, quadruped, custom
    joint_count: int = 12
    limb_segments: int = 3
    enable_ik: bool = True
    bone_influence_radius: float = 0.3
    deformation_method: str = "arap"  # arap, linear, quaternion

@dataclass
class ExportConfig:
    """Configuration for animation export"""
    formats: List[str] = None  # unity, godot, gamemaker, spine
    include_metadata: bool = True
    include_hitboxes: bool = True
    include_sound_cues: bool = False
    compression: str = "lossless"
    
    def __post_init__(self):
        if self.formats is None:
            self.formats = ["unity", "godot"]

class AnimationWorkflowEngine:
    """
    Complete animation workflow engine integrating your AI systems
    """
    
    def __init__(self, models_path: str = "S:/dev/pixeltrainer"):
        """Initialize with your existing model infrastructure"""
        self.models_path = Path(models_path)
        self.setup_animation_systems()
        self.setup_motion_templates()
        
    def setup_animation_systems(self):
        """Initialize all your animation AI systems"""
        try:
            # Your Marionette System (self-supervised sprite learning)
            self.marionette_system = MarionetteSystem(
                model_path=self.models_path / "scripts/ai_systems/"
            )
            
            # Your Neural Puppet System (character animation control)
            self.neural_puppet = NeuralPuppetSystem(
                model_path=self.models_path / "scripts/ai_systems/"
            )
            
            # Your AnimateDiff Integration (temporal coherence)
            self.animatediff = AnimateDiffIntegration(
                model_path=self.models_path / "scripts/ai_systems/"
            )
            
            # Your Game Engine Animation Controller
            self.animation_controller = AnimationController()
            
            # Your Flux Pipeline for frame generation
            self.flux_pipeline = FluxPipelineManager(
                models_path=self.models_path / "flux_pipeline/"
            )
            
            # Your LoRA Manager for style control
            self.lora_manager = LoRAOrganizedManager(
                lora_path=self.models_path / "lora/"
            )
            
            # Your Temporal Consistency Processor
            self.temporal_processor = TemporalConsistencyProcessor()
            
            print("[OK] Animation systems initialized successfully!")
            
        except Exception as e:
            print(f"[WARN] Animation system initialization in demo mode: {e}")
            self.demo_mode = True
    
    def setup_motion_templates(self):
        """Setup predefined motion templates"""
        self.motion_templates = {
            MotionType.WALK_CYCLE: {
                "keyframes": 8,
                "key_poses": ["contact", "recoil", "passing", "high_point"],
                "timing": [0, 0.125, 0.375, 0.625],
                "physics": ["foot_plant", "weight_shift", "momentum"]
            },
            MotionType.RUN_CYCLE: {
                "keyframes": 6,
                "key_poses": ["contact", "recoil", "flight", "high_point"],
                "timing": [0, 0.167, 0.333, 0.5],
                "physics": ["ground_impact", "air_time", "forward_lean"]
            },
            MotionType.ATTACK_COMBO: {
                "keyframes": 12,
                "key_poses": ["anticipation", "contact", "follow_through", "recovery"],
                "timing": [0, 0.25, 0.5, 0.75],
                "physics": ["weapon_arc", "body_rotation", "recoil"]
            },
            MotionType.SPELL_CASTING: {
                "keyframes": 16,
                "key_poses": ["preparation", "gathering", "release", "dissipation"],
                "timing": [0, 0.3, 0.6, 0.9],
                "physics": ["magical_energy", "particle_effects", "gesture_flow"]
            }
        }
    
    def generate_animation_sequence(self,
                                   character_sprite: np.ndarray,
                                   animation_config: AnimationConfig,
                                   rig_config: RigConfig,
                                   export_config: ExportConfig,
                                   output_dir: str) -> Dict:
        """
        Main pipeline: Generate complete animation sequence
        """
        print(f"[START] Starting Animation Workflow...")
        print(f"Motion: {animation_config.motion_type.value}")
        print(f"Style: {animation_config.style.value}")
        print(f"Frames: {animation_config.frame_count} @ {animation_config.fps}fps")
        
        # Step 1: Create character rig with your Marionette system
        character_rig = self.create_character_rig(character_sprite, rig_config)
        
        # Step 2: Generate keyframe poses with your Neural Puppet system
        keyframe_poses = self.generate_keyframe_poses(character_rig, animation_config)
        
        # Step 3: Interpolate smooth animation with AnimateDiff
        interpolated_frames = self.interpolate_animation_frames(keyframe_poses, animation_config)
        
        # Step 4: Apply temporal consistency processing
        consistent_frames = self.apply_temporal_consistency(interpolated_frames, animation_config)
        
        # Step 5: Add secondary motion (hair, cloth, particles)
        enhanced_frames = self.add_secondary_motion(consistent_frames, animation_config)
        
        # Step 6: Apply physics simulation if enabled
        physics_frames = self.apply_physics_simulation(enhanced_frames, animation_config)
        
        # Step 7: Generate animation metadata and timing
        animation_metadata = self.generate_animation_metadata(physics_frames, animation_config)
        
        # Step 8: Export to multiple game engine formats
        export_results = self.export_animation_sequence(
            frames=physics_frames,
            metadata=animation_metadata,
            config=export_config,
            output_dir=output_dir
        )
        
        print("[OK] Animation sequence generated successfully!")
        return export_results
    
    def create_character_rig(self, character_sprite: np.ndarray, rig_config: RigConfig) -> Dict:
        """Create character rig using your Marionette system"""
        if hasattr(self, 'marionette_system'):
            # Use your research-grade marionette system
            character_rig = self.marionette_system.create_advanced_rig(
                sprite=character_sprite,
                skeleton_type=rig_config.skeleton_type,
                joint_count=rig_config.joint_count,
                deformation_method=rig_config.deformation_method,
                bone_influence_radius=rig_config.bone_influence_radius
            )
            
            # Enable IK if requested
            if rig_config.enable_ik:
                character_rig = self.marionette_system.setup_inverse_kinematics(character_rig)
            
        else:
            # Demo rig creation
            print("[WARN] Using demo rig system")
            character_rig = self.create_demo_rig(character_sprite, rig_config)
        
        return character_rig
    
    def create_demo_rig(self, character_sprite: np.ndarray, rig_config: RigConfig) -> Dict:
        """Create demo character rig"""
        height, width = character_sprite.shape[:2]
        
        # Basic humanoid skeleton
        skeleton = {
            "joints": {
                "root": {"x": width//2, "y": height//2, "parent": None},
                "spine": {"x": width//2, "y": height//3, "parent": "root"},
                "head": {"x": width//2, "y": height//6, "parent": "spine"},
                "left_shoulder": {"x": width//3, "y": height//3, "parent": "spine"},
                "right_shoulder": {"x": 2*width//3, "y": height//3, "parent": "spine"},
                "left_elbow": {"x": width//4, "y": height//2, "parent": "left_shoulder"},
                "right_elbow": {"x": 3*width//4, "y": height//2, "parent": "right_shoulder"},
                "left_hand": {"x": width//5, "y": 2*height//3, "parent": "left_elbow"},
                "right_hand": {"x": 4*width//5, "y": 2*height//3, "parent": "right_elbow"},
                "left_hip": {"x": width//3, "y": 2*height//3, "parent": "root"},
                "right_hip": {"x": 2*width//3, "y": 2*height//3, "parent": "root"},
                "left_knee": {"x": width//3, "y": 5*height//6, "parent": "left_hip"},
                "right_knee": {"x": 2*width//3, "y": 5*height//6, "parent": "right_hip"},
                "left_foot": {"x": width//3, "y": height-2, "parent": "left_knee"},
                "right_foot": {"x": 2*width//3, "y": height-2, "parent": "right_knee"}
            },
            "bones": [],
            "original_sprite": character_sprite,
            "config": rig_config.__dict__
        }
        
        return skeleton
    
    def generate_keyframe_poses(self, character_rig: Dict, animation_config: AnimationConfig) -> List[Dict]:
        """Generate keyframe poses using your Neural Puppet system"""
        if hasattr(self, 'neural_puppet'):
            # Use your neural puppet system for intelligent pose generation
            motion_template = self.motion_templates.get(animation_config.motion_type, {})
            
            keyframe_poses = self.neural_puppet.generate_motion_sequence(
                rig=character_rig,
                motion_type=animation_config.motion_type.value,
                key_poses=motion_template.get("key_poses", []),
                timing=motion_template.get("timing", []),
                style=animation_config.style.value
            )
        else:
            # Demo keyframe generation
            print("[WARN] Using demo keyframe generation")
            keyframe_poses = self.create_demo_keyframes(character_rig, animation_config)
        
        return keyframe_poses
    
    def create_demo_keyframes(self, character_rig: Dict, animation_config: AnimationConfig) -> List[Dict]:
        """Create demo keyframes"""
        keyframes = []
        frame_count = animation_config.frame_count
        
        if animation_config.motion_type == MotionType.WALK_CYCLE:
            # Simple walk cycle keyframes
            for i in range(frame_count):
                progress = i / frame_count
                pose = character_rig.copy()
                
                # Animate legs (simple sine wave)
                left_leg_offset = np.sin(progress * 2 * np.pi) * 5
                right_leg_offset = np.sin((progress + 0.5) * 2 * np.pi) * 5
                
                # Update joint positions
                if "joints" in pose:
                    pose["joints"]["left_foot"]["x"] += left_leg_offset
                    pose["joints"]["right_foot"]["x"] += right_leg_offset
                
                keyframes.append(pose)
        else:
            # Default: just duplicate the base pose
            for i in range(frame_count):
                keyframes.append(character_rig.copy())
        
        return keyframes
    
    def interpolate_animation_frames(self, keyframe_poses: List[Dict], animation_config: AnimationConfig) -> List[np.ndarray]:
        """Interpolate smooth animation using your AnimateDiff system"""
        if hasattr(self, 'animatediff'):
            # Use your AnimateDiff integration for temporal coherence
            interpolated_frames = self.animatediff.interpolate_keyframes(
                keyframes=keyframe_poses,
                target_frame_count=animation_config.frame_count,
                temporal_consistency=animation_config.temporal_consistency,
                smoothing_factor=animation_config.smoothing_factor,
                easing_function=animation_config.easing_function
            )
        else:
            # Demo interpolation
            print("[WARN] Using demo interpolation")
            interpolated_frames = self.create_demo_interpolation(keyframe_poses, animation_config)
        
        return interpolated_frames
    
    def create_demo_interpolation(self, keyframe_poses: List[Dict], animation_config: AnimationConfig) -> List[np.ndarray]:
        """Create demo interpolated frames"""
        frames = []
        
        for i, pose in enumerate(keyframe_poses):
            if "original_sprite" in pose:
                frame = pose["original_sprite"].copy()
                
                # Simple animation effect (color oscillation)
                if animation_config.motion_type == MotionType.WALK_CYCLE:
                    oscillation = np.sin(i / len(keyframe_poses) * 2 * np.pi) * 0.1 + 1.0
                    frame = np.clip(frame * oscillation, 0, 255).astype(np.uint8)
                
                frames.append(frame)
            else:
                # Fallback: create blank frame
                frames.append(np.zeros((animation_config.sprite_size[1], animation_config.sprite_size[0], 3), dtype=np.uint8))
        
        return frames
    
    def apply_temporal_consistency(self, frames: List[np.ndarray], animation_config: AnimationConfig) -> List[np.ndarray]:
        """Apply temporal consistency using your processing system"""
        if hasattr(self, 'temporal_processor'):
            # Use your temporal consistency processor
            consistent_frames = self.temporal_processor.ensure_temporal_consistency(
                frames=frames,
                consistency_threshold=animation_config.temporal_consistency,
                method="optical_flow_guided"
            )
        else:
            print("[WARN] Temporal consistency processing not available")
            consistent_frames = frames
        
        return consistent_frames
    
    def add_secondary_motion(self, frames: List[np.ndarray], animation_config: AnimationConfig) -> List[np.ndarray]:
        """Add secondary motion like hair, cloth, particles"""
        if not animation_config.secondary_motion:
            return frames
        
        enhanced_frames = []
        
        for i, frame in enumerate(frames):
            enhanced_frame = frame.copy()
            
            # Demo secondary motion (simple particle effect)
            if animation_config.motion_type == MotionType.SPELL_CASTING:
                # Add magical particles
                enhanced_frame = self.add_demo_particles(enhanced_frame, i, len(frames))
            elif animation_config.motion_type in [MotionType.WALK_CYCLE, MotionType.RUN_CYCLE]:
                # Add subtle motion blur
                enhanced_frame = self.add_demo_motion_blur(enhanced_frame, i)
            
            enhanced_frames.append(enhanced_frame)
        
        return enhanced_frames
    
    def add_demo_particles(self, frame: np.ndarray, frame_index: int, total_frames: int) -> np.ndarray:
        """Add demo particle effects"""
        enhanced = frame.copy()
        height, width = frame.shape[:2]
        
        # Simple sparkle effect
        num_particles = 5
        for _ in range(num_particles):
            x = np.random.randint(0, width)
            y = np.random.randint(0, height)
            
            # Bright sparkle
            if x < width-1 and y < height-1:
                enhanced[y:y+2, x:x+2] = [255, 255, 200]  # Bright yellow
        
        return enhanced
    
    def add_demo_motion_blur(self, frame: np.ndarray, frame_index: int) -> np.ndarray:
        """Add demo motion blur effect"""
        # Simple horizontal blur for motion
        kernel = np.array([[0.1, 0.8, 0.1]])
        blurred = cv2.filter2D(frame, -1, kernel)
        
        # Blend with original
        enhanced = cv2.addWeighted(frame, 0.7, blurred, 0.3, 0)
        return enhanced.astype(np.uint8)
    
    def apply_physics_simulation(self, frames: List[np.ndarray], animation_config: AnimationConfig) -> List[np.ndarray]:
        """Apply physics simulation if enabled"""
        if not animation_config.physics_enabled:
            return frames
        
        # Demo physics (gravity effect on particles)
        physics_frames = []
        
        for i, frame in enumerate(frames):
            physics_frame = frame.copy()
            
            # Simple gravity simulation for loose pixels
            if animation_config.motion_type == MotionType.JUMP_SEQUENCE:
                physics_frame = self.apply_demo_gravity(physics_frame, i)
            
            physics_frames.append(physics_frame)
        
        return physics_frames
    
    def apply_demo_gravity(self, frame: np.ndarray, frame_index: int) -> np.ndarray:
        """Apply demo gravity effect"""
        # Simple gravity: shift pixels downward over time
        gravity_strength = frame_index * 0.1
        
        if gravity_strength > 0:
            # Shift non-zero pixels downward slightly
            shift_amount = int(gravity_strength)
            if shift_amount > 0 and shift_amount < frame.shape[0]:
                shifted_frame = np.roll(frame, shift_amount, axis=0)
                # Clear top rows
                shifted_frame[:shift_amount] = 0
                return shifted_frame
        
        return frame
    
    def generate_animation_metadata(self, frames: List[np.ndarray], animation_config: AnimationConfig) -> Dict:
        """Generate comprehensive animation metadata"""
        motion_template = self.motion_templates.get(animation_config.motion_type, {})
        
        metadata = {
            "animation_name": animation_config.motion_type.value,
            "style": animation_config.style.value,
            "frame_count": len(frames),
            "fps": animation_config.fps,
            "duration": len(frames) / animation_config.fps,
            "loop": animation_config.loop,
            "sprite_size": animation_config.sprite_size,
            "easing_function": animation_config.easing_function,
            "temporal_consistency": animation_config.temporal_consistency,
            "physics_enabled": animation_config.physics_enabled,
            "secondary_motion": animation_config.secondary_motion,
            "keyframe_data": motion_template,
            "export_timestamp": str(Path.cwd()),
            "generator": "PixelTrainer Animation Workflow Engine",
            "version": "1.0"
        }
        
        # Add frame-specific metadata
        metadata["frames"] = []
        for i, frame in enumerate(frames):
            frame_meta = {
                "frame_index": i,
                "timestamp": i / animation_config.fps,
                "size": frame.shape[:2],
                "is_keyframe": i % (len(frames) // 4) == 0  # Mark every 4th frame as keyframe
            }
            metadata["frames"].append(frame_meta)
        
        return metadata
    
    def export_animation_sequence(self,
                                frames: List[np.ndarray],
                                metadata: Dict,
                                config: ExportConfig,
                                output_dir: str) -> Dict:
        """Export animation to multiple game engine formats"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        results = {
            "sprite_sheets": {},
            "metadata_files": {},
            "unity_packages": {},
            "godot_packages": {},
            "gamemaker_packages": {},
            "spine_packages": {}
        }
        
        animation_name = metadata["animation_name"]
        
        # Create sprite sheet
        sprite_sheet = self.create_animation_sprite_sheet(frames)
        sheet_path = output_path / f"{animation_name}_spritesheet.png"
        Image.fromarray(sprite_sheet).save(sheet_path)
        results["sprite_sheets"]["main"] = str(sheet_path)
        
        # Export metadata
        if config.include_metadata:
            metadata_path = output_path / f"{animation_name}_metadata.json"
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            results["metadata_files"]["main"] = str(metadata_path)
        
        # Export to requested formats
        for format_name in config.formats:
            if format_name == "unity":
                unity_result = self.export_unity_animation(frames, metadata, output_path, config)
                results["unity_packages"]["main"] = unity_result
            elif format_name == "godot":
                godot_result = self.export_godot_animation(frames, metadata, output_path, config)
                results["godot_packages"]["main"] = godot_result
            elif format_name == "gamemaker":
                gamemaker_result = self.export_gamemaker_animation(frames, metadata, output_path, config)
                results["gamemaker_packages"]["main"] = gamemaker_result
            elif format_name == "spine":
                spine_result = self.export_spine_animation(frames, metadata, output_path, config)
                results["spine_packages"]["main"] = spine_result
        
        print(f"[OK] Exported animation to {len(config.formats)} formats")
        return results
    
    def create_animation_sprite_sheet(self, frames: List[np.ndarray]) -> np.ndarray:
        """Create horizontal sprite sheet from animation frames"""
        if not frames:
            return np.zeros((32, 32, 3), dtype=np.uint8)
        
        # Get dimensions
        frame_height, frame_width = frames[0].shape[:2]
        sheet_width = len(frames) * frame_width
        sheet_height = frame_height
        
        # Create sprite sheet
        sprite_sheet = np.zeros((sheet_height, sheet_width, 3), dtype=np.uint8)
        
        for i, frame in enumerate(frames):
            x_start = i * frame_width
            x_end = x_start + frame_width
            sprite_sheet[:, x_start:x_end] = frame
        
        return sprite_sheet
    
    def export_unity_animation(self, frames: List[np.ndarray], metadata: Dict, output_path: Path, config: ExportConfig) -> str:
        """Export Unity-compatible animation"""
        unity_dir = output_path / "Unity"
        unity_dir.mkdir(exist_ok=True)
        
        # Unity Animation Clip
        animation_clip = {
            "name": metadata["animation_name"],
            "length": metadata["duration"],
            "frameRate": metadata["fps"],
            "wrapMode": "Loop" if metadata["loop"] else "ClampForever",
            "curves": []
        }
        
        # Add sprite animation curve
        for i, frame_meta in enumerate(metadata["frames"]):
            animation_clip["curves"].append({
                "time": frame_meta["timestamp"],
                "value": i,
                "inTangent": 0,
                "outTangent": 0
            })
        
        # Unity Animator Controller
        animator_controller = {
            "states": {
                metadata["animation_name"]: {
                    "motion": f"{metadata['animation_name']}_clip",
                    "speed": 1.0,
                    "loop": metadata["loop"]
                }
            },
            "transitions": [],
            "parameters": []
        }
        
        # Export files
        clip_path = unity_dir / f"{metadata['animation_name']}_clip.json"
        with open(clip_path, 'w') as f:
            json.dump(animation_clip, f, indent=2)
        
        controller_path = unity_dir / f"{metadata['animation_name']}_controller.json"
        with open(controller_path, 'w') as f:
            json.dump(animator_controller, f, indent=2)
        
        return str(unity_dir)
    
    def export_godot_animation(self, frames: List[np.ndarray], metadata: Dict, output_path: Path, config: ExportConfig) -> str:
        """Export Godot-compatible animation"""
        godot_dir = output_path / "Godot"
        godot_dir.mkdir(exist_ok=True)
        
        # Godot AnimationPlayer resource
        animation_resource = f"""[gd_resource type="Animation" format=3]

[resource]
resource_name = "{metadata['animation_name']}"
length = {metadata['duration']}
loop_mode = {"1" if metadata['loop'] else "0"}
step = {1.0 / metadata['fps']}

tracks/0/type = "value"
tracks/0/imported = false
tracks/0/enabled = true
tracks/0/path = NodePath("Sprite2D:frame")
tracks/0/interp = 0
tracks/0/loop_wrap = true
tracks/0/keys = {{
"times": PackedFloat32Array({', '.join([str(f['timestamp']) for f in metadata['frames']])}),
"transitions": PackedFloat32Array({', '.join(['1.0'] * len(metadata['frames']))}),
"update": 1,
"values": [{', '.join([str(i) for i in range(len(frames))])}]
}}
"""
        
        anim_path = godot_dir / f"{metadata['animation_name']}.tres"
        with open(anim_path, 'w') as f:
            f.write(animation_resource)
        
        return str(godot_dir)
    
    def export_gamemaker_animation(self, frames: List[np.ndarray], metadata: Dict, output_path: Path, config: ExportConfig) -> str:
        """Export GameMaker-compatible animation"""
        gm_dir = output_path / "GameMaker"
        gm_dir.mkdir(exist_ok=True)
        
        # GameMaker sprite animation data
        sprite_data = {
            "name": metadata["animation_name"],
            "width": metadata["sprite_size"][0],
            "height": metadata["sprite_size"][1],
            "frameCount": len(frames),
            "playbackSpeed": metadata["fps"],
            "playbackSpeedType": 0,
            "loop": metadata["loop"],
            "frames": [{"name": f"frame_{i}"} for i in range(len(frames))]
        }
        
        sprite_path = gm_dir / f"{metadata['animation_name']}.json"
        with open(sprite_path, 'w') as f:
            json.dump(sprite_data, f, indent=2)
        
        return str(gm_dir)
    
    def export_spine_animation(self, frames: List[np.ndarray], metadata: Dict, output_path: Path, config: ExportConfig) -> str:
        """Export Spine-compatible animation"""
        spine_dir = output_path / "Spine"
        spine_dir.mkdir(exist_ok=True)
        
        # Spine animation JSON
        spine_data = {
            "skeleton": {
                "spine": "3.8.99",
                "width": metadata["sprite_size"][0],
                "height": metadata["sprite_size"][1]
            },
            "bones": [{"name": "root"}],
            "slots": [{"name": "sprite", "bone": "root", "attachment": "sprite"}],
            "skins": {
                "default": {
                    "sprite": {
                        "sprite": {
                            "width": metadata["sprite_size"][0],
                            "height": metadata["sprite_size"][1]
                        }
                    }
                }
            },
            "animations": {
                metadata["animation_name"]: {
                    "slots": {
                        "sprite": {
                            "attachment": [
                                {"time": frame["timestamp"], "name": f"frame_{i}"}
                                for i, frame in enumerate(metadata["frames"])
                            ]
                        }
                    }
                }
            }
        }
        
        spine_path = spine_dir / f"{metadata['animation_name']}.json"
        with open(spine_path, 'w') as f:
            json.dump(spine_data, f, indent=2)
        
        return str(spine_dir)
    
    def plan_keyframes(self, base_sprite: str, animation_type: str, frame_count: int = 8) -> dict:
        """
        Plan keyframes for animation - chain compatible method.
        
        Args:
            base_sprite: Path to base sprite image or sprite data
            animation_type: Type of animation (walk, idle, attack, etc.)
            frame_count: Number of frames to generate
            
        Returns:
            Dict with keyframe plan including frame indices and transformations
        """
        # Map animation_type string to MotionType enum
        motion_map = {
            "walk": MotionType.WALK_CYCLE,
            "idle": MotionType.IDLE,
            "attack": MotionType.ATTACK,
            "jump": MotionType.JUMP,
            "run": MotionType.RUN
        }
        
        motion_type = motion_map.get(animation_type.lower(), MotionType.IDLE)
        template = self.motion_templates.get(motion_type, self.motion_templates[MotionType.IDLE])
        
        # Generate keyframe plan
        keyframe_plan = {
            "animation_type": animation_type,
            "frame_count": frame_count,
            "keyframes": [],
            "motion_type": motion_type.value if hasattr(motion_type, 'value') else str(motion_type)
        }
        
        # Determine keyframe indices (typically every 2-3 frames)
        keyframe_interval = max(2, frame_count // 4)
        for i in range(0, frame_count, keyframe_interval):
            keyframe_plan["keyframes"].append({
                "frame": i,
                "transforms": template.get("key_poses", [])[i % len(template.get("key_poses", [{}]))] if template.get("key_poses") else {},
                "is_extreme": i % (frame_count // 2) == 0
            })
        
        # Ensure last frame is a keyframe for looping
        if keyframe_plan["keyframes"][-1]["frame"] != frame_count - 1:
            keyframe_plan["keyframes"].append({
                "frame": frame_count - 1,
                "transforms": template.get("key_poses", [{}])[0] if template.get("key_poses") else {},
                "is_extreme": False
            })
        
        return keyframe_plan


# Example usage and testing
if __name__ == "__main__":
    # Initialize the animation engine
    engine = AnimationWorkflowEngine()
    
    # Create test character sprite
    test_sprite = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
    
    # Configuration for animation
    anim_config = AnimationConfig(
        motion_type=MotionType.WALK_CYCLE,
        style=AnimationStyle.PIXEL_ART,
        frame_count=8,
        fps=12,
        loop=True,
        sprite_size=(64, 64),
        secondary_motion=True,
        physics_enabled=False
    )
    
    rig_config = RigConfig(
        skeleton_type="humanoid",
        joint_count=12,
        enable_ik=True
    )
    
    export_config = ExportConfig(
        formats=["unity", "godot"],
        include_metadata=True,
        include_hitboxes=True
    )
    
    print("[TEST] Running Animation Workflow Engine test...")
    
    # Generate animation sequence
    results = engine.generate_animation_sequence(
        character_sprite=test_sprite,
        animation_config=anim_config,
        rig_config=rig_config,
        export_config=export_config,
        output_dir="output/animations"
    )
    
    print("[OK] Test completed!")
    print("Generated files:")
    for category, files in results.items():
        print(f"  {category}:")
        if isinstance(files, dict):
            for name, path in files.items():
                print(f"    - {name}: {path}")
        else:
            print(f"    - {files}")