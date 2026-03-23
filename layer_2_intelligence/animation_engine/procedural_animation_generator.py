#!/usr/bin/env python3
"""
PixelLoop Procedural Animation Generator

Uses ROM behavioral data and AI-assisted frame generation to create
authentic game character animations based on real game logic.
"""

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import logging
import cv2
import asyncio

# Import existing PixelLoop components
import sys
sys.path.append('S:/dev/pixelloop')
from scripts.animation.choreography.dance_factory import DanceFactory, AnimationSequence
from loop_verifier import LoopVerifier, LoopMetrics
from hue_ramp_engine import HueRampEngine

logger = logging.getLogger(__name__)

@dataclass
class AnimationFrame:
    """Single animation frame with metadata"""
    image: Image.Image
    frame_number: int
    timing: float  # Duration in seconds
    offset_x: int = 0
    offset_y: int = 0
    metadata: Optional[Dict] = None

@dataclass
class AnimationSequence:
    """Complete animation sequence"""
    name: str
    frames: List[AnimationFrame]
    loop_point: int = -1  # Frame to loop back to (-1 = no loop)
    total_duration: float = 0.0
    archetype: str = ""
    style: str = ""

@dataclass
class ROMBehavior:
    """Behavioral data extracted from ROM analysis"""
    movement_patterns: Dict[str, List[Tuple[int, int]]]  # movement_type -> frame_offsets
    timing_data: Dict[str, List[float]]  # animation_type -> frame_timings
    physics_properties: Dict[str, float]  # gravity, acceleration, etc.
    sprite_dimensions: Tuple[int, int]
    color_palette: List[str]

class ProceduralAnimationGenerator:
    """Generate authentic game animations using ROM behavioral data"""
    
    def __init__(self, workspace_path: str = "S:/dev/pixelloop"):
        self.workspace_path = Path(workspace_path)
        self.rom_data_path = self.workspace_path / "rag_pipeline" / "raw_rom"
        self.sprite_data_path = self.workspace_path / "rag_pipeline" / "raw_sprites"
        
        # Initialize components
        self.dance_factory = DanceFactory()
        self.loop_verifier = LoopVerifier()
        self.hue_engine = HueRampEngine()
        
        # Load ROM behavioral data
        self.behavioral_templates = self.load_behavioral_templates()
        
        # Animation archetypes with ROM-based parameters
        self.animation_archetypes = {
            'platformer': {
                'animations': {
                    'idle': {'frames': 4, 'fps': 8, 'loop': True},
                    'walk': {'frames': 8, 'fps': 12, 'loop': True},
                    'run': {'frames': 6, 'fps': 15, 'loop': True},
                    'jump': {'frames': 4, 'fps': 10, 'loop': False},
                    'fall': {'frames': 2, 'fps': 8, 'loop': False},
                    'land': {'frames': 3, 'fps': 12, 'loop': False}
                },
                'physics': {'gravity': 0.8, 'jump_force': -12, 'friction': 0.85},
                'rom_reference': 'mario'
            },
            'fighter': {
                'animations': {
                    'idle': {'frames': 6, 'fps': 8, 'loop': True},
                    'walk': {'frames': 8, 'fps': 10, 'loop': True},
                    'punch': {'frames': 5, 'fps': 15, 'loop': False},
                    'kick': {'frames': 6, 'fps': 12, 'loop': False},
                    'block': {'frames': 2, 'fps': 4, 'loop': True},
                    'hurt': {'frames': 3, 'fps': 8, 'loop': False}
                },
                'physics': {'knockback': 5, 'recovery_time': 0.3},
                'rom_reference': 'street_fighter'
            },
            'rpg': {
                'animations': {
                    'idle': {'frames': 4, 'fps': 6, 'loop': True},
                    'walk': {'frames': 8, 'fps': 8, 'loop': True},
                    'attack': {'frames': 6, 'fps': 10, 'loop': False},
                    'cast_spell': {'frames': 8, 'fps': 8, 'loop': False},
                    'defend': {'frames': 2, 'fps': 4, 'loop': True}
                },
                'physics': {'turn_based': True, 'grid_movement': True},
                'rom_reference': 'final_fantasy'
            },
            'shooter': {
                'animations': {
                    'idle': {'frames': 2, 'fps': 4, 'loop': True},
                    'walk': {'frames': 6, 'fps': 12, 'loop': True},
                    'shoot': {'frames': 3, 'fps': 15, 'loop': False},
                    'reload': {'frames': 4, 'fps': 8, 'loop': False},
                    'crouch': {'frames': 1, 'fps': 1, 'loop': True}
                },
                'physics': {'recoil': 2, 'muzzle_flash': True},
                'rom_reference': 'contra'
            }
        }
    
    def load_behavioral_templates(self) -> Dict[str, ROMBehavior]:
        """Load behavioral data from ROM analysis"""
        templates = {}
        
        # Check for existing ROM analysis data
        metadata_files = list(self.sprite_data_path.glob("**/meta.json"))
        
        for meta_file in metadata_files:
            try:
                with open(meta_file, 'r') as f:
                    meta_data = json.load(f)
                
                # Extract behavioral information
                game_name = meta_file.parent.name
                if 'movement_patterns' in meta_data:
                    templates[game_name] = ROMBehavior(
                        movement_patterns=meta_data.get('movement_patterns', {}),
                        timing_data=meta_data.get('timing_data', {}),
                        physics_properties=meta_data.get('physics', {}),
                        sprite_dimensions=tuple(meta_data.get('sprite_size', [32, 32])),
                        color_palette=meta_data.get('palette', [])
                    )
            except Exception as e:
                logger.warning(f"Could not load ROM data from {meta_file}: {e}")
        
        # Add default templates if no ROM data found
        if not templates:
            templates = self.create_default_templates()
        
        logger.info(f"📊 Loaded {len(templates)} behavioral templates")
        return templates
    
    def create_default_templates(self) -> Dict[str, ROMBehavior]:
        """Create default behavioral templates based on common game patterns"""
        return {
            'mario': ROMBehavior(
                movement_patterns={
                    'walk': [(0, 0), (-1, 0), (0, 1), (1, 0), (0, -1), (-1, 0), (0, 1), (1, 0)],
                    'jump': [(0, 0), (0, -3), (0, -2), (0, 1), (0, 3)]
                },
                timing_data={
                    'walk': [0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1],
                    'jump': [0.1, 0.15, 0.2, 0.15, 0.1]
                },
                physics_properties={'gravity': 0.8, 'jump_force': -12},
                sprite_dimensions=(16, 32),
                color_palette=['#FF0000', '#0000FF', '#FFFF00', '#8B4513']
            ),
            'street_fighter': ROMBehavior(
                movement_patterns={
                    'punch': [(0, 0), (2, 0), (4, 0), (2, 0), (0, 0)],
                    'kick': [(0, 0), (1, 0), (3, -1), (4, 0), (2, 0), (0, 0)]
                },
                timing_data={
                    'punch': [0.1, 0.05, 0.05, 0.1, 0.1],
                    'kick': [0.1, 0.08, 0.05, 0.08, 0.1, 0.1]
                },
                physics_properties={'knockback': 5, 'hitstun': 0.3},
                sprite_dimensions=(32, 48),
                color_palette=['#FFFFFF', '#FF0000', '#0000FF', '#FFFF00']
            )
        }
    
    async def generate_animation_sequence(self,
                                        base_sprite: Image.Image,
                                        animation_name: str,
                                        archetype: str,
                                        style: str = 'retro') -> AnimationSequence:
        """Generate complete animation sequence with ROM-based authenticity"""
        
        if archetype not in self.animation_archetypes:
            raise ValueError(f"Unknown archetype: {archetype}")
        
        archetype_data = self.animation_archetypes[archetype]
        
        if animation_name not in archetype_data['animations']:
            raise ValueError(f"Animation {animation_name} not supported for {archetype}")
        
        anim_config = archetype_data['animations'][animation_name]
        
        logger.info(f"🎬 Generating {animation_name} animation for {archetype}")
        
        # Get ROM behavioral template
        rom_ref = archetype_data['rom_reference']
        behavior = self.behavioral_templates.get(rom_ref, self.behavioral_templates['mario'])
        
        # Generate frames based on ROM patterns
        frames = await self.generate_frames_with_rom_behavior(
            base_sprite, animation_name, anim_config, behavior, style
        )
        
        # Verify and optimize loops
        if anim_config['loop']:
            frames = await self.optimize_loop(frames, animation_name)
        
        # Calculate total duration
        total_duration = sum(frame.timing for frame in frames)
        
        sequence = AnimationSequence(
            name=animation_name,
            frames=frames,
            loop_point=0 if anim_config['loop'] else -1,
            total_duration=total_duration,
            archetype=archetype,
            style=style
        )
        
        logger.info(f"✅ Generated {len(frames)} frames for {animation_name}")
        return sequence
    
    async def generate_frames_with_rom_behavior(self,
                                              base_sprite: Image.Image,
                                              animation_name: str,
                                              config: Dict,
                                              behavior: ROMBehavior,
                                              style: str) -> List[AnimationFrame]:
        """Generate frames using authentic ROM movement patterns"""
        
        frames = []
        frame_count = config['frames']
        fps = config['fps']
        frame_duration = 1.0 / fps
        
        # Get movement pattern from ROM data
        movement_pattern = behavior.movement_patterns.get(
            animation_name, 
            self.generate_default_movement_pattern(animation_name, frame_count)
        )
        
        # Get timing data from ROM
        timing_pattern = behavior.timing_data.get(
            animation_name,
            [frame_duration] * frame_count
        )
        
        for i in range(frame_count):
            # Calculate movement offset
            if i < len(movement_pattern):
                offset_x, offset_y = movement_pattern[i]
            else:
                offset_x, offset_y = 0, 0
            
            # Calculate timing
            if i < len(timing_pattern):
                timing = timing_pattern[i]
            else:
                timing = frame_duration
            
            # Generate frame with transformations
            frame_image = await self.apply_frame_transformations(
                base_sprite, animation_name, i, frame_count, offset_x, offset_y, style
            )
            
            # Create frame object
            frame = AnimationFrame(
                image=frame_image,
                frame_number=i,
                timing=timing,
                offset_x=offset_x,
                offset_y=offset_y,
                metadata={
                    'animation': animation_name,
                    'progress': i / (frame_count - 1) if frame_count > 1 else 0
                }
            )
            
            frames.append(frame)
        
        return frames
    
    def generate_default_movement_pattern(self, animation_name: str, frame_count: int) -> List[Tuple[int, int]]:
        """Generate default movement pattern when ROM data is unavailable"""
        patterns = {
            'walk': lambda i, n: (int(2 * np.sin(2 * np.pi * i / n)), int(1 * np.sin(4 * np.pi * i / n))),
            'run': lambda i, n: (int(3 * np.sin(2 * np.pi * i / n)), int(1 * np.sin(6 * np.pi * i / n))),
            'idle': lambda i, n: (0, int(1 * np.sin(2 * np.pi * i / n))),
            'jump': lambda i, n: (0, int(-10 * np.sin(np.pi * i / n)) if i < n//2 else int(5 * (i - n//2) / (n//2))),
            'punch': lambda i, n: (int(4 * (i / n)) if i < n//2 else int(4 * (1 - i / n)), 0),
            'kick': lambda i, n: (int(2 * np.sin(np.pi * i / n)), int(-1 * np.sin(np.pi * i / n)))
        }
        
        pattern_func = patterns.get(animation_name, patterns['idle'])
        return [pattern_func(i, frame_count) for i in range(frame_count)]
    
    async def apply_frame_transformations(self,
                                        base_sprite: Image.Image,
                                        animation_name: str,
                                        frame_index: int,
                                        total_frames: int,
                                        offset_x: int,
                                        offset_y: int,
                                        style: str) -> Image.Image:
        """Apply frame-specific transformations to create animation"""
        
        # Start with base sprite
        frame = base_sprite.copy()
        
        # Apply animation-specific transformations
        if animation_name == 'walk':
            frame = await self.apply_walk_transformations(frame, frame_index, total_frames)
        elif animation_name == 'run':
            frame = await self.apply_run_transformations(frame, frame_index, total_frames)
        elif animation_name == 'jump':
            frame = await self.apply_jump_transformations(frame, frame_index, total_frames)
        elif animation_name == 'punch':
            frame = await self.apply_punch_transformations(frame, frame_index, total_frames)
        elif animation_name == 'kick':
            frame = await self.apply_kick_transformations(frame, frame_index, total_frames)
        elif animation_name == 'idle':
            frame = await self.apply_idle_transformations(frame, frame_index, total_frames)
        
        # Apply positional offset
        if offset_x != 0 or offset_y != 0:
            frame = self.shift_sprite(frame, offset_x, offset_y)
        
        # Apply style-specific enhancements
        frame = self.apply_style_enhancements(frame, style)
        
        return frame
    
    async def apply_walk_transformations(self, sprite: Image.Image, frame: int, total: int) -> Image.Image:
        """Apply walk cycle transformations"""
        progress = frame / total
        
        # Leg alternation simulation - slight horizontal skew
        if frame % 2 == 0:
            # Left foot forward
            sprite = self.apply_subtle_skew(sprite, -0.5, 0)
        else:
            # Right foot forward
            sprite = self.apply_subtle_skew(sprite, 0.5, 0)
        
        # Body bob - vertical oscillation
        bob_amount = int(1 * np.sin(4 * np.pi * progress))
        sprite = self.shift_sprite(sprite, 0, bob_amount)
        
        return sprite
    
    async def apply_run_transformations(self, sprite: Image.Image, frame: int, total: int) -> Image.Image:
        """Apply running transformations - more exaggerated than walk"""
        progress = frame / total
        
        # More pronounced leg movement
        leg_offset = int(2 * np.sin(6 * np.pi * progress))
        sprite = self.apply_subtle_skew(sprite, leg_offset * 0.3, 0)
        
        # Forward lean simulation
        lean_amount = -1  # Slight forward lean
        sprite = self.apply_subtle_skew(sprite, 0, lean_amount)
        
        # More pronounced body bob
        bob_amount = int(2 * np.sin(6 * np.pi * progress))
        sprite = self.shift_sprite(sprite, 0, bob_amount)
        
        return sprite
    
    async def apply_jump_transformations(self, sprite: Image.Image, frame: int, total: int) -> Image.Image:
        """Apply jump transformations"""
        progress = frame / total
        
        if progress < 0.3:
            # Crouch before jump
            sprite = self.apply_compression(sprite, 0.9)
        elif progress < 0.7:
            # Stretch during jump
            sprite = self.apply_compression(sprite, 1.1)
        else:
            # Prepare for landing
            sprite = self.apply_compression(sprite, 0.95)
        
        return sprite
    
    async def apply_punch_transformations(self, sprite: Image.Image, frame: int, total: int) -> Image.Image:
        """Apply punch transformations"""
        progress = frame / total
        
        if progress < 0.3:
            # Wind up
            sprite = self.apply_subtle_skew(sprite, -1, 0)
        elif progress < 0.6:
            # Punch extension
            sprite = self.apply_subtle_skew(sprite, 2, 0)
            sprite = self.apply_compression(sprite, 1.05)  # Slight stretch
        else:
            # Recovery
            sprite = self.apply_subtle_skew(sprite, 0.5, 0)
        
        return sprite
    
    async def apply_kick_transformations(self, sprite: Image.Image, frame: int, total: int) -> Image.Image:
        """Apply kick transformations"""
        progress = frame / total
        
        if progress < 0.2:
            # Lift leg
            sprite = self.apply_subtle_skew(sprite, 0, -0.5)
        elif progress < 0.5:
            # Extend kick
            sprite = self.apply_subtle_skew(sprite, 1, -1)
        else:
            # Retract and balance
            sprite = self.apply_subtle_skew(sprite, -0.5, 0)
        
        return sprite
    
    async def apply_idle_transformations(self, sprite: Image.Image, frame: int, total: int) -> Image.Image:
        """Apply idle breathing animation"""
        progress = frame / total
        
        # Gentle breathing motion
        breath_amount = 0.02 * np.sin(2 * np.pi * progress)
        sprite = self.apply_compression(sprite, 1 + breath_amount)
        
        return sprite
    
    def shift_sprite(self, sprite: Image.Image, offset_x: int, offset_y: int) -> Image.Image:
        """Apply positional shift to sprite"""
        if offset_x == 0 and offset_y == 0:
            return sprite
        
        # Create new image with same size
        shifted = Image.new('RGBA', sprite.size, (0, 0, 0, 0))
        
        # Calculate paste position
        paste_x = max(0, offset_x)
        paste_y = max(0, offset_y)
        
        # Create crop box for source
        crop_x = max(0, -offset_x)
        crop_y = max(0, -offset_y)
        crop_w = min(sprite.width, sprite.width - abs(offset_x))
        crop_h = min(sprite.height, sprite.height - abs(offset_y))
        
        if crop_w > 0 and crop_h > 0:
            cropped = sprite.crop((crop_x, crop_y, crop_x + crop_w, crop_y + crop_h))
            shifted.paste(cropped, (paste_x, paste_y))
        
        return shifted
    
    def apply_subtle_skew(self, sprite: Image.Image, skew_x: float, skew_y: float) -> Image.Image:
        """Apply subtle skew transformation"""
        if abs(skew_x) < 0.1 and abs(skew_y) < 0.1:
            return sprite
        
        # Convert to array for transformation
        sprite_array = np.array(sprite)
        height, width = sprite_array.shape[:2]
        
        # Create transformation matrix
        # For subtle skew, we just shift pixels slightly
        skewed = sprite_array.copy()
        
        if abs(skew_x) > 0.1:
            shift_amount = int(skew_x)
            if shift_amount != 0:
                if shift_amount > 0:
                    skewed[:, shift_amount:] = sprite_array[:, :-shift_amount]
                    skewed[:, :shift_amount] = 0
                else:
                    skewed[:, :shift_amount] = sprite_array[:, -shift_amount:]
                    skewed[:, shift_amount:] = 0
        
        return Image.fromarray(skewed)
    
    def apply_compression(self, sprite: Image.Image, scale_factor: float) -> Image.Image:
        """Apply vertical compression/expansion"""
        if abs(scale_factor - 1.0) < 0.01:
            return sprite
        
        width, height = sprite.size
        new_height = int(height * scale_factor)
        
        # Resize with compression
        compressed = sprite.resize((width, new_height), Image.Resampling.NEAREST)
        
        # Center in original size canvas
        result = Image.new('RGBA', sprite.size, (0, 0, 0, 0))
        paste_y = (height - new_height) // 2
        result.paste(compressed, (0, paste_y))
        
        return result
    
    def apply_style_enhancements(self, sprite: Image.Image, style: str) -> Image.Image:
        """Apply style-specific enhancements"""
        if style == 'retro':
            # Enhance contrast for retro look
            enhancer = ImageEnhance.Contrast(sprite)
            sprite = enhancer.enhance(1.2)
        elif style == 'modern_pixel':
            # Slight smoothing for modern pixel art
            sprite = sprite.filter(ImageFilter.SMOOTH_MORE)
        
        return sprite
    
    async def optimize_loop(self, frames: List[AnimationFrame], animation_name: str) -> List[AnimationFrame]:
        """Optimize animation for smooth looping"""
        if len(frames) < 2:
            return frames
        
        # Use existing loop verifier
        loop_metrics = await self.verify_loop_quality(frames)
        
        if loop_metrics.quality_score < 0.8:
            # Adjust last frame to better match first frame
            frames[-1] = await self.blend_frames_for_loop(frames[0], frames[-1])
        
        return frames
    
    async def verify_loop_quality(self, frames: List[AnimationFrame]) -> LoopMetrics:
        """Verify loop quality using existing loop verifier"""
        # Convert frames to format expected by loop verifier
        frame_images = [frame.image for frame in frames]
        
        # Create temporary GIF for analysis
        temp_path = Path("temp_loop.gif")
        frame_images[0].save(
            temp_path,
            save_all=True,
            append_images=frame_images[1:],
            duration=100,
            loop=0
        )
        
        # Analyze with loop verifier
        metrics = self.loop_verifier.analyze_loop(str(temp_path))
        
        # Clean up
        temp_path.unlink(missing_ok=True)
        
        return metrics
    
    async def blend_frames_for_loop(self, first_frame: AnimationFrame, last_frame: AnimationFrame) -> AnimationFrame:
        """Blend last frame with first frame for smooth looping"""
        # Simple alpha blending to smooth transition
        first_array = np.array(first_frame.image)
        last_array = np.array(last_frame.image)
        
        # Blend with 20% of first frame
        blended = (0.8 * last_array + 0.2 * first_array).astype(np.uint8)
        
        blended_image = Image.fromarray(blended)
        
        return AnimationFrame(
            image=blended_image,
            frame_number=last_frame.frame_number,
            timing=last_frame.timing,
            offset_x=last_frame.offset_x,
            offset_y=last_frame.offset_y,
            metadata=last_frame.metadata
        )

# Integration function
async def generate_character_animations(base_sprite: Image.Image, 
                                      archetype: str = 'platformer',
                                      style: str = 'retro') -> Dict[str, AnimationSequence]:
    """Generate complete set of animations for a character"""
    
    generator = ProceduralAnimationGenerator()
    animations = {}
    
    archetype_data = generator.animation_archetypes[archetype]
    
    for animation_name in archetype_data['animations']:
        sequence = await generator.generate_animation_sequence(
            base_sprite, animation_name, archetype, style
        )
        animations[animation_name] = sequence
    
    return animations

# Test function
async def test_animation_generation():
    """Test the animation generation system"""
    # Load test sprite
    test_sprite = Image.open("S:/dev/pixelloop/test_sprite.png")
    
    # Generate animations
    animations = await generate_character_animations(test_sprite, 'platformer', 'retro')
    
    # Save test animations
    output_dir = Path("S:/dev/pixelloop/test_animations")
    output_dir.mkdir(exist_ok=True)
    
    for anim_name, sequence in animations.items():
        # Save as GIF
        frames = [frame.image for frame in sequence.frames]
        durations = [int(frame.timing * 1000) for frame in sequence.frames]
        
        gif_path = output_dir / f"{anim_name}.gif"
        frames[0].save(
            gif_path,
            save_all=True,
            append_images=frames[1:],
            duration=durations,
            loop=0
        )
    
    print(f"✅ Generated {len(animations)} test animations")

if __name__ == "__main__":
    asyncio.run(test_animation_generation())